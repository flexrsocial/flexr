import base64
from datetime import datetime, timedelta
from io import BytesIO
from typing import Optional

import pyotp
import qrcode
from fastapi import Depends, HTTPException, Request, status
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError, jwt
from passlib.context import CryptContext
from sqlalchemy.orm import Session

from .config import settings
from .database import get_db
from .geo import country_for_plz
from .models import AdminUser, ModerationAction, User
from .moderation import restriction_detail
from .timeutil import utcnow

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/auth/login")
admin_oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/admin/auth/login", auto_error=False)

#: HttpOnly-Cookie des Admin-Tools - siehe get_current_admin.
ADMIN_COOKIE = "flexr_admin"
#: Pflicht-Header fuer schreibende Admin-Anfragen per Cookie (CSRF-Schutz).
ADMIN_CSRF_HEADER = "X-Flexr-Admin"


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(plain, hashed)


def generate_totp_secret() -> str:
    return pyotp.random_base32()


def build_totp_qr_setup(secret: str, account_name: str) -> tuple[str, str]:
    """Gibt (otpauth_url, base64-PNG) für die Einrichtung in einer Authenticator-App zurück."""
    otpauth_url = pyotp.TOTP(secret).provisioning_uri(name=account_name, issuer_name="FLEXR Admin")
    img = qrcode.make(otpauth_url)
    buf = BytesIO()
    img.save(buf, format="PNG")
    return otpauth_url, base64.b64encode(buf.getvalue()).decode("ascii")


def verify_totp_code(secret: str, code: str) -> bool:
    return pyotp.TOTP(secret).verify(code, valid_window=1)


def create_access_token(user_id: str) -> str:
    now = utcnow()
    expire = now + timedelta(minutes=settings.access_token_expire_minutes)
    # iat: Nach einem Passwortwechsel gelten nur noch Token, die danach
    # ausgestellt wurden (siehe token_predates_password_change).
    # "iat" selbst zaehlt nur ganze Sekunden - ein Token aus derselben Sekunde
    # wie der Passwortwechsel ueberlebte ihn sonst. Daneben deshalb genau.
    payload = {
        "sub": user_id, "exp": expire, "iat": now, "scope": "user",
        "iat_us": _epoch_us(now),
    }
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def token_predates_password_change(payload: dict, user: User) -> bool:
    """Wurde dieser Token vor dem letzten Passwortwechsel ausgestellt?

    Token ohne iat stammen aus der Zeit vor dieser Pruefung. Hat das Konto
    seitdem das Passwort gewechselt, sind sie per Definition aelter.
    """
    if user.password_changed_at is None:
        return False
    iat_us = payload.get("iat_us")
    if not isinstance(iat_us, int):
        return True
    return iat_us < _epoch_us(user.password_changed_at)


def _epoch_us(naive_utc: datetime) -> int:
    """Mikrosekunden seit 1970 fuer ein naives UTC-datetime (nicht .timestamp():
    das naehme ein naives Datum als Ortszeit)."""
    delta = naive_utc - datetime(1970, 1, 1)
    return (delta.days * 86400 + delta.seconds) * 1_000_000 + delta.microseconds


def user_id_from_token(token: str) -> Optional[str]:
    """Konto-ID aus einem gueltigen Nutzer-Token, sonst None.

    Nur zum Zuordnen (rate_limit.konto_schluessel), nicht zum Anmelden: Ob das
    Konto noch existiert oder gesperrt ist, prueft get_current_user.
    """
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError:
        return None
    return payload.get("sub") if payload.get("scope") == "user" else None


def get_current_user(
    request: Request,
    token: str = Depends(oauth2_scheme),
    db: Session = Depends(get_db),
) -> User:
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Ungültige oder abgelaufene Anmeldung.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        user_id = payload.get("sub")
        if user_id is None or payload.get("scope") != "user":
            raise credentials_error
    except JWTError:
        raise credentials_error

    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        raise credentials_error
    if token_predates_password_change(payload, user):
        raise credentials_error
    if user.deleted_at is not None:
        raise HTTPException(status.HTTP_403_FORBIDDEN, "Dieses Konto wurde gelöscht.")
    if user.is_banned:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            restriction_detail(user, ModerationAction.ban),
        )

    # Online-Anzeige: last_seen_at gedrosselt aktualisieren (max. 1 Schreibzugriff
    # pro Minute), damit nicht jeder Request eine DB-Schreiboperation auslöst.
    #
    # Hintergrundabgleiche der Apps (WorkManager/BGTaskScheduler, erkennbar an
    # X-Flexr-Background: 1) zählen nirgends mit: Sonst stünde jemand alle 15
    # Minuten als "online" da, dessen Telefon in der Tasche steckt.
    now = utcnow()
    dirty = False
    if request.headers.get("X-Flexr-Background") == "1":
        return user
    if user.last_seen_at is None or now - user.last_seen_at > timedelta(seconds=60):
        user.last_seen_at = now
        _record_daily_access(db, user)
        dirty = True

    # last_active_at: Grundlage der Inaktivitäts-Erinnerung und der Frage, was
    # im Abholfach noch neu ist (notifications.pending_for).
    if user.last_active_at is None or now - user.last_active_at > timedelta(seconds=60):
        user.last_active_at = now
        dirty = True

    # Ein Commit fuer beide Aktualisierungen zusammen statt bis zu zwei pro
    # Request (beide Bedingungen greifen typischerweise gemeinsam, naemlich
    # sobald jemand nach einer Pause die App wieder oeffnet) - bei der
    # Anfragemenge, die durch diese Dependency laeuft, ein spuerbarer
    # Unterschied.
    if dirty:
        db.commit()

    return user


def optional_current_user(
    request: Request, db: Session = Depends(get_db)
) -> Optional[User]:
    """Nutzer, falls ein gültiger Token mitkommt - sonst None.

    Gebraucht für Vorgänge, die jedem offenstehen müssen, aber besser werden,
    wenn sie sich einem Konto zuordnen lassen: die Rücktrittsfunktion nach
    § 13a FAGG und das Meldeverfahren nach Art. 16 DSA. Beide dürfen an einer
    fehlenden Anmeldung nicht scheitern - wer sein Konto gelöscht hat oder gar
    keines besitzt, muss trotzdem erklären bzw. melden können.

    Anders als get_current_user wirft diese Funktion nie: Ein kaputter Token
    ist hier gleichbedeutend mit "nicht angemeldet".

    Gesperrte und gelöschte Konten werden **zugeordnet**, nicht anonymisiert.
    Das ist Absicht: An der Zuordnung hängt der automatische Stopp eines
    laufenden Stripe-Abos (routers/withdrawal.py). Würde ein gesperrtes Konto
    hier als anonym gelten, liefe sein Abo nach dem Rücktritt weiter, bis
    jemand es von Hand beendet - das Gegenteil dessen, was § 13a FAGG will.
    Erklären und melden kann in beiden Fällen jeder.
    """
    header = request.headers.get("Authorization", "")
    scheme, _, token = header.partition(" ")
    if scheme.lower() != "bearer" or not token:
        return None
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
    except JWTError:
        return None
    if payload.get("scope") != "user":
        return None
    user_id = payload.get("sub")
    if not user_id:
        return None
    user = db.query(User).filter(User.id == user_id).first()
    if user is None:
        return None
    # Dieselbe Sperre wie in get_current_user: Ein Token von vor dem letzten
    # Passwortwechsel gilt nicht mehr. Hier haengt mehr daran als eine
    # Zuordnung - der Ruecktritt beendet ein laufendes Stripe-Abo sofort
    # (routers/withdrawal.py). Ohne diese Zeile koennte genau der Token, den
    # der Passwortwechsel entwerten sollte, das Abo des Kontos kuendigen.
    #
    # Als "nicht angemeldet" zu gelten ist hier der sichere Ausgang und kein
    # Rechteverlust: Die Erklaerung bzw. Meldung geht weiterhin durch, nur
    # ohne Zuordnung - und der Kontoinhaber selbst kann sie angemeldet
    # jederzeit erneut abgeben.
    if token_predates_password_change(payload, user):
        return None
    return user


def _country_for_user(user: User) -> str:
    """Grober Ländercode für die Statistik, abgeleitet aus der Pflicht-PLZ
    (4 Ziffern = AT, 5 = DE). Eine Geräteposition wird nicht erhoben, keine
    IP-Speicherung."""
    return country_for_plz(user.plz) or "AT"


def _record_daily_access(db: Session, user: User) -> None:
    """Tageszugriff eintragen - hoechstens eine Zeile je Nutzer, Tag und Land.

    Atomar per ``INSERT ... ON CONFLICT DO NOTHING``. Vorher stand hier
    "erst nachsehen, dann einfuegen": Die Web-App holt beim Start /me und
    /billing/status parallel, beide sahen keine Zeile, beide fuegten ein, und
    die zweite Anfrage endete an uq_daily_access mit HTTP 500 (in Produktion
    zehnmal in den zwei Wochen bis 14.10.2026, jeweils beim ersten Aufruf des
    Tages).
    """
    from datetime import date

    from sqlalchemy.dialects import postgresql, sqlite

    from .models import DailyAccess

    werte = {"user_id": user.id, "day": date.today(), "country": _country_for_user(user)}
    dialekt = db.get_bind().dialect.name
    if dialekt == "postgresql":
        insert = postgresql.insert
    elif dialekt == "sqlite":
        insert = sqlite.insert
    else:  # pragma: no cover - es gibt nur diese beiden
        if not db.query(DailyAccess.id).filter_by(**werte).first():
            db.add(DailyAccess(**werte))
        return
    db.execute(
        insert(DailyAccess)
        .values(**werte)
        .on_conflict_do_nothing(index_elements=["user_id", "day", "country"])
    )


def require_activated_account(user: User = Depends(get_current_user)) -> User:
    """Sperrt alle Dating-Funktionen, solange die Alters- und Identitätsprüfung
    nicht bestanden ist.

    Betrifft Deck, Swipes, Matches und Chat. Profil, Fotos, Verifizierung und
    Abo-Status bleiben erreichbar - sonst käme der Nutzer nicht durch die
    Prüfung und nicht an seine Kontolöschung.

    Das Fehlerdetail ist ein Objekt mit ``code``, damit die Clients gezielt auf
    den Verifizierungsbildschirm leiten können, statt einen Text zu vergleichen.
    """
    if not user.is_account_activated:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail={
                "code": "verification_required",
                "message": (
                    "Dein Konto ist noch nicht freigeschaltet. Schließe zuerst die "
                    "Alters- und Identitätsprüfung ab."
                ),
            },
        )
    return user


def require_active_membership(user: User = Depends(require_activated_account)) -> User:
    """Fruehere Bezahlwand - heute nur noch die Freischaltungspruefung.

    Bis zum 10.09.2026 warf diese Abhaengigkeit 402, sobald der Probemonat
    abgelaufen war und kein Abo lief. Die Plattform ist seither **dauerhaft
    kostenlos**: Es gibt keinen Zustand mehr, in dem ein freigeschaltetes Konto
    die App nicht benutzen darf, und deshalb auch kein 402 mehr.

    Der Name bleibt als Abhaengigkeit erhalten, damit die Routen, die "nur fuer
    fertig geprueffte Konten" bedeuten, nicht alle angefasst werden mussten -
    und weil er die Absicht weiter richtig beschreibt. Was Premium
    *zusaetzlich* erlaubt, steht in ``premium.py`` und wird dort pro Aktion
    geprueft, nicht pauschal an der Tuer.
    """
    return user


def create_admin_access_token(admin_id: str) -> str:
    expire = utcnow() + timedelta(minutes=settings.admin_access_token_expire_minutes)
    payload = {"sub": admin_id, "exp": expire, "scope": "admin"}
    return jwt.encode(payload, settings.jwt_secret, algorithm=settings.jwt_algorithm)


def get_current_admin(
    request: Request,
    token: Optional[str] = Depends(admin_oauth2_scheme),
    db: Session = Depends(get_db),
) -> AdminUser:
    """Angemeldeter Admin - per Bearer-Token (Skripte, Tests) oder per
    HttpOnly-Cookie (Admin-Tool im Browser).

    Das Cookie ist der Weg des Browsers: Ein Token im localStorage liesse sich
    von jedem eingeschleusten Skript auslesen, und dieses Token oeffnet
    Ausweisaufnahmen und personenbezogene Daten. Gegen untergeschobene
    Anfragen (CSRF) schuetzen SameSite=Strict und zusaetzlich ein Pflicht-
    Header bei allem, was schreibt - den kann eine fremde Seite ohne
    CORS-Freigabe nicht setzen.
    """
    credentials_error = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Ungültige oder abgelaufene Anmeldung.",
        headers={"WWW-Authenticate": "Bearer"},
    )
    if not token:
        token = request.cookies.get(ADMIN_COOKIE)
        if not token:
            raise credentials_error
        if request.method not in ("GET", "HEAD", "OPTIONS") and \
                request.headers.get(ADMIN_CSRF_HEADER) != "1":
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Anfrage ohne Admin-Kennung abgelehnt.")
    try:
        payload = jwt.decode(token, settings.jwt_secret, algorithms=[settings.jwt_algorithm])
        admin_id = payload.get("sub")
        if admin_id is None or payload.get("scope") != "admin":
            raise credentials_error
    except JWTError:
        raise credentials_error

    admin = db.query(AdminUser).filter(AdminUser.id == admin_id).first()
    if admin is None:
        raise credentials_error
    return admin
