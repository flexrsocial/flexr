import json
import logging
import re
from datetime import date, timedelta

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request, status
from sqlalchemy import func
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from .. import api_i18n, consents, premium
from ..age import UNDERAGE_MESSAGE, age_on, is_adult
from ..database import get_db
from ..email_verification import TOKEN_TTL_HOURS, build_link, issue
from ..geo import city_for_plz
from .. import password_reset, restore_keys
from ..mailer import send_password_reset, send_verification_email
from ..message_texts import format_date
from ..models import ConsentType, ModerationAction, UnderageSignupAttempt, User, UserDevice
from ..moderation import restriction_detail
from ..rate_limit import limiter
from ..retention import ACCOUNT_GRACE_PERIOD_DAYS
from ..safety_checks import check_public_text, is_disposable_email
from ..schemas import (
    OkResponse,
    PasswordForgotRequest,
    PasswordResetRequest,
    AgeCheckRequest,
    AgeCheckResponse,
    HandoffRedeemRequest,
    LoginRequest,
    RegisterRequest,
    RestoreKeyDeleteRequest,
    RestoreKeyLoginRequest,
    RestoreKeyOptionsResponse,
    RestoreKeyRegisterRequest,
    RestoreKeyRegisterResponse,
    TokenResponse,
)
from ..security import create_access_token, get_current_user, hash_password, verify_password
from ..timeutil import utcnow

router = APIRouter(prefix="/api/auth", tags=["auth"])

logger = logging.getLogger(__name__)

_DEVICE_ID_RE = re.compile(r"^[A-Za-z0-9-]{8,64}$")

# Altersfilter gegen systematisches Durchprobieren.
#
# Ein einzelner Tippfehler soll sofort korrigierbar bleiben - deshalb greift die
# Sperre erst ab dem zweiten abgeschickten Registrierungsversuch mit einem
# Geburtsdatum unter 18 innerhalb des Zeitfensters. Wer die Grenze auslotet,
# braucht dagegen mehrere Anläufe und läuft in die Sperre. Der eigentliche
# Schutz bleibt die manuelle Prüfung des Lichtbildausweises vor der
# Freischaltung: ein nachträglich "korrigiertes" Geburtsdatum fällt dort beim
# Abgleich mit dem Ausweis auf.
#
# Gezählt wird ausschließlich das tatsächliche Abschicken von /register. Die
# Vorabprüfung im Formular zählt bewusst NICHT mit: Ein Datumsfeld liefert schon
# während der Eingabe vollständige Zwischenwerte (etwa nach Tag und Monat, bevor
# das Jahr korrigiert ist), und daraus dürfen keine Versuche werden.
UNDERAGE_ATTEMPT_WINDOW = timedelta(hours=24)
UNDERAGE_ATTEMPT_LIMIT = 2

# Mehrfaches Abschicken derselben Eingabe (Doppelklick, Wiederholung nach einem
# Netzfehler) darf nicht als zwei Versuche zählen.
UNDERAGE_ATTEMPT_DEDUP = timedelta(seconds=60)

UNDERAGE_BLOCKED_MESSAGE = (
    "Die Registrierung ist von diesem Gerät derzeit nicht möglich. "
    "Bitte versuche es später erneut oder wende dich an flexr.social@proton.me."
)


def _underage_attempts(db: Session, device_id: str) -> int:
    since = utcnow() - UNDERAGE_ATTEMPT_WINDOW
    return (
        db.query(func.count(UnderageSignupAttempt.id))
        .filter(
            UnderageSignupAttempt.device_id == device_id,
            UnderageSignupAttempt.created_at >= since,
        )
        .scalar()
        or 0
    )


def _is_signup_blocked(db: Session, device_id: str | None) -> bool:
    if not device_id:
        return False
    return _underage_attempts(db, device_id) >= UNDERAGE_ATTEMPT_LIMIT


def _record_underage_attempt(db: Session, device_id: str | None) -> None:
    """Hält nur fest, DASS ein Versuch stattfand - ohne Name, E-Mail oder
    Geburtsdatum. Ohne Geräte-ID gibt es nichts zu zählen."""
    if not device_id:
        return
    recent = (
        db.query(UnderageSignupAttempt.id)
        .filter(
            UnderageSignupAttempt.device_id == device_id,
            UnderageSignupAttempt.created_at >= utcnow() - UNDERAGE_ATTEMPT_DEDUP,
        )
        .first()
    )
    if recent:
        return  # dieselbe Eingabe erneut abgeschickt, kein zweiter Versuch
    db.add(UnderageSignupAttempt(device_id=device_id))
    db.commit()


def _reject_underage(db: Session, device_id: str | None) -> None:
    _record_underage_attempt(db, device_id)
    raise HTTPException(
        status.HTTP_403_FORBIDDEN,
        {"code": "underage", "message": UNDERAGE_MESSAGE},
    )


def _device_id_from(request: Request) -> str | None:
    device_id = request.headers.get("X-Device-Id", "").strip()
    return device_id if _DEVICE_ID_RE.match(device_id) else None


# Mit dem Weg hinaus: Am 02.10.2026 tippte jemand binnen einer Minute 15-mal
# auf "Registrieren", bis die Drosselung griff - "E-Mail bereits registriert."
# sagte nicht, was stattdessen zu tun ist.
EMAIL_VERGEBEN = (
    "Mit dieser E-Mail-Adresse gibt es schon ein Konto. Melde dich an – "
    "falls du das Passwort nicht mehr weißt, über „Passwort vergessen?“."
)


def record_device(db: Session, user_id: str, request: Request) -> None:
    """Geräteprüfung: Gerät bei Registrierung/Login erfassen bzw. aktualisieren."""
    device_id = _device_id_from(request)
    if not device_id:
        return
    entry = (
        db.query(UserDevice)
        .filter(UserDevice.user_id == user_id, UserDevice.device_id == device_id)
        .first()
    )
    if entry:
        entry.last_seen = utcnow()
        entry.user_agent = request.headers.get("User-Agent", "")[:300]
    else:
        db.add(
            UserDevice(
                user_id=user_id,
                device_id=device_id,
                user_agent=request.headers.get("User-Agent", "")[:300],
            )
        )
    try:
        db.commit()
    except IntegrityError:
        # uq_user_device: eine parallele Anmeldung vom selben Geraet hat die
        # Zeile eben angelegt - dasselbe Ergebnis, kein Fehler fuer den Login.
        db.rollback()


@router.post("/age-check", response_model=AgeCheckResponse)
@limiter.limit("20/minute")
def age_check(request: Request, payload: AgeCheckRequest, db: Session = Depends(get_db)):
    """Altersprüfung für das Registrierungsformular.

    Rechnet serverseitig - der Client kann das Ergebnis nur anzeigen, nicht
    bestimmen. Verbindlich bleibt dieselbe Prüfung in /register; dieser
    Endpunkt existiert, damit unter 18 gar kein Formular weiterläuft und keine
    Kamera geöffnet wird.

    Bewusst ohne Nebenwirkung: Hier wird kein Versuch gezählt (siehe
    UNDERAGE_ATTEMPT_WINDOW). Das Feld meldet schon während der Eingabe
    vollständige Zwischenwerte, die keine Registrierungsversuche sind.
    """
    device_id = _device_id_from(request)
    if _is_signup_blocked(db, device_id):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            {"code": "signup_blocked", "message": UNDERAGE_BLOCKED_MESSAGE},
        )

    if payload.birthdate > date.today():
        raise HTTPException(400, "Bitte ein gültiges Geburtsdatum angeben.")

    age = age_on(payload.birthdate)
    if age < 18:
        return AgeCheckResponse(
            eligible=False, age=age,
            message=api_i18n.translate(UNDERAGE_MESSAGE, api_i18n.request_language(request)),
        )
    if age > 99:
        return AgeCheckResponse(
            eligible=False, age=age,
            message=api_i18n.translate(
                "Bitte ein gültiges Geburtsdatum angeben.", api_i18n.request_language(request)
            ),
        )
    return AgeCheckResponse(eligible=True, age=age)


@router.post("/register", response_model=TokenResponse)
@limiter.limit("5/minute")
def register(
    request: Request,
    payload: RegisterRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    from .gyms import gym_exists_for_profile

    # Altersgrenze zuerst: Sie entscheidet, ob überhaupt ein Konto entsteht.
    # Maßgeblich ist ausschließlich diese serverseitige Berechnung - ein
    # manipuliertes Frontend ändert daran nichts.
    device_id = _device_id_from(request)
    if _is_signup_blocked(db, device_id):
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            {"code": "signup_blocked", "message": UNDERAGE_BLOCKED_MESSAGE},
        )
    if not is_adult(payload.birthdate):
        _reject_underage(db, device_id)

    if not gym_exists_for_profile(db, payload.gym):
        raise HTTPException(400, "Unbekanntes Gym. Bitte aus der Liste wählen oder vorschlagen.")

    # Automatische Sicherheitsprüfung: Wegwerf-Adressen und unzulässige Bios
    if is_disposable_email(payload.email):
        raise HTTPException(400, "Wegwerf-E-Mail-Adressen sind nicht erlaubt.")
    bio_problem = check_public_text(payload.bio)
    if bio_problem:
        raise HTTPException(400, bio_problem)

    # Geräteprüfung (Ban-Evasion): Neuregistrierung von Geräten, die zu einem
    # gesperrten Konto gehören, wird blockiert.
    if device_id:
        banned_on_device = (
            db.query(UserDevice)
            .join(User, UserDevice.user_id == User.id)
            .filter(UserDevice.device_id == device_id, User.is_banned.is_(True))
            .first()
        )
        if banned_on_device:
            raise HTTPException(
                status.HTTP_403_FORBIDDEN,
                "Registrierung von diesem Gerät nicht möglich.",
            )

    existing = db.query(User).filter(func.lower(User.email) == payload.email).first()
    if existing:
        raise HTTPException(status.HTTP_409_CONFLICT, EMAIL_VERGEBEN)

    # Kein eigenes "Interessiert an"-Feld mehr - die Plattform matcht aktuell
    # ausschließlich gegengeschlechtlich (Produktentscheidung).
    interest = "frau" if payload.gender == "mann" else "mann"

    consent_timestamp = utcnow()
    user = User(
        email=payload.email,
        password_hash=hash_password(payload.password),
        name=payload.name,
        birthdate=payload.birthdate,
        plz=payload.plz,
        # Der Ort ist aus der PLZ ableitbar - maßgeblich ist der amtliche Name
        # aus dem Backend-Datensatz, nicht der vom Client geschickte Wert.
        city=city_for_plz(payload.plz) or payload.city,
        gender=payload.gender,
        interest=interest,
        gym=payload.gym,
        bio=payload.bio,
        sensitive_data_consent_at=consent_timestamp,
        # withdrawal_waiver_consent_at wird bewusst NICHT mehr gesetzt: Bei der
        # Registrierung entsteht kein entgeltlicher Vertrag (kein Zahlungsmittel,
        # keine automatische Umwandlung des Probemonats), also gibt es auch kein
        # Rücktrittsrecht, auf das verzichtet werden könnte. Siehe models.User.
        # Neue Konten durchlaufen die Alters- und Identitätsprüfung, bevor sie
        # nutzbar werden. trial_ends_at wird bei der Freischaltung neu gesetzt
        # (verification_service.activate_account), damit die Prüfzeit nicht vom
        # Probemonat abgeht.
        verification_required=True,
        verification_required_at=consent_timestamp,
        activated_at=None,
        # Sprache des Clients. Aeltere App-Fassungen schicken das Feld nicht -
        # dann bleibt es bei der Ausgangssprache (models.User.language).
        language=payload.language or "de",
    )
    # Startwert des Suchradius: das Groesste, was das Konto gerade einstellen
    # darf (Wunsch des Betreibers, 14.10.2026) - solange der Umkreis fuer alle
    # frei ist (radius_free_for_all) also der volle Regler, sonst fuer
    # Standardkonten free_max_radius_km. Vorher
    # stand jedes neue Konto auf dem Spalten-Default von 20 km und sah in
    # einer duenn besetzten Gegend ein fast leeres Deck. Faellt die Grenze
    # spaeter, kappt die Suche ohnehin bei jedem Aufruf (premium.clamp_radius).
    user.search_radius_km = premium.max_radius_km(user)
    db.add(user)
    try:
        db.commit()
    except IntegrityError:
        # Dieselbe Registrierung lief parallel (doppelt getippt, Wiederholung
        # nach Funkloch) und war zwischen Pruefung und Speichern schneller.
        # Bis zum 28.12.2026 endete das mit HTTP 500.
        db.rollback()
        raise HTTPException(status.HTTP_409_CONFLICT, EMAIL_VERGEBEN)
    db.refresh(user)

    # Versionierter Nachweis: welche Fassung der Nutzer akzeptiert bzw. worin er
    # eingewilligt hat. Der Zeitstempel am Nutzer bleibt zusätzlich bestehen.
    # Die AGB-Annahme steht bewusst als eigener Eintrag daneben - sie ist
    # Vertragsschluss, keine datenschutzrechtliche Einwilligung.
    consents.grant(db, user, ConsentType.sensitive_data, at=consent_timestamp, commit=False)
    consents.grant(db, user, ConsentType.terms, at=consent_timestamp, commit=False)
    db.commit()

    record_device(db, user.id, request)

    # Bestätigungsmail mit dem Aktivierungslink - zugleich die Begrüßung und
    # die Aufforderung zur Verifizierung. Nach der Antwort, nicht davor: Ein
    # hängender oder kaputter Mailserver darf die Registrierung weder verzögern
    # noch scheitern lassen (siehe app/mailer.py).
    # Der Token entsteht synchron: Er ist eine Datenbankänderung und muss
    # feststehen, bevor die Sitzung endet - FastAPI schließt Dependencies mit
    # yield vor den BackgroundTasks. Nur der Versand wandert nach hinten.
    verification_token = issue(db, user)
    background_tasks.add_task(
        send_verification_email,
        user.email,
        user.name,
        build_link(verification_token),
        TOKEN_TTL_HOURS,
        user.language,
    )

    token = create_access_token(user.id)
    return TokenResponse(access_token=token)


# ---------- Bremse gegen Passwort-Raten ----------
#
# Die IP-Grenze (10/Minute) haelt einen Angreifer mit vielen Adressen nicht
# auf. Deshalb zaehlt jedes Konto seine Fehlversuche selbst. Bewusst maessig
# streng: Eine harte Sperre waere ihrerseits ein Werkzeug, um fremde Konten
# auszusperren. 15 Minuten nach dem zehnten Fehlversuch, und "Passwort
# vergessen" hebt die Sperre sofort auf (password_reset.set_new_password).
LOGIN_LOCKOUT_THRESHOLD = 10
LOGIN_LOCKOUT_DURATION = timedelta(minutes=15)

# Vergleichshash fuer unbekannte Adressen: Ohne ihn antwortete der Login bei
# einer unbekannten Adresse messbar schneller (kein bcrypt) - daran liesse
# sich ablesen, wer ein Konto hat.
_DUMMY_HASH = hash_password("flexr-kein-konto-vorhanden")


def _check_credentials(db: Session, payload: LoginRequest) -> User:
    """Gemeinsame Pruefung fuer Login und Reaktivierung."""
    user = db.query(User).filter(func.lower(User.email) == payload.email).first()
    if (
        user is not None
        and user.deleted_at is not None
        and user.deleted_at + timedelta(days=ACCOUNT_GRACE_PERIOD_DAYS) <= utcnow()
    ):
        # Karenz abgelaufen, der stuendliche Loeschlauf (cleanup.run_all) war
        # nur noch nicht da: Das Konto gilt schon als nicht mehr vorhanden.
        # Ohne diese Zeile liesse es sich in dieser Stunde noch reaktivieren.
        user = None
    if user is None:
        verify_password(payload.password, _DUMMY_HASH)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "E-Mail oder Passwort falsch.")

    jetzt = utcnow()
    if user.login_locked_until and user.login_locked_until > jetzt:
        # Gesperrt - aber nach aussen dieselbe Antwort wie bei falschen
        # Zugangsdaten (Status, Text, bcrypt-Laufzeit). Ein eigenes 429 gab es
        # nur fuer existierende Konten und verriet damit, wer eins hat.
        # Die Sperre selbst wirkt weiter: auch das richtige Passwort kommt
        # bis login_locked_until nicht durch, "Passwort vergessen" hebt sie auf.
        verify_password(payload.password, _DUMMY_HASH)
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "E-Mail oder Passwort falsch.")

    if not verify_password(payload.password, user.password_hash):
        user.failed_login_attempts = (user.failed_login_attempts or 0) + 1
        if user.failed_login_attempts >= LOGIN_LOCKOUT_THRESHOLD:
            user.login_locked_until = jetzt + LOGIN_LOCKOUT_DURATION
            user.failed_login_attempts = 0
            logger.warning("Login fuer Konto %s nach Fehlversuchen gesperrt", user.id)
        db.commit()
        raise HTTPException(status.HTTP_401_UNAUTHORIZED, "E-Mail oder Passwort falsch.")

    if user.failed_login_attempts or user.login_locked_until:
        user.failed_login_attempts = 0
        user.login_locked_until = None
        db.commit()
    return user


@router.post("/login", response_model=TokenResponse)
@limiter.limit("10/minute")
def login(request: Request, payload: LoginRequest, db: Session = Depends(get_db)):
    # Bis zum 14.10.2026 stiess jeder Login hier die Loeschfristen an (Konten,
    # Ausweisaufnahmen, Meldungs-Beweise) - samt Storage- und Stripe-Aufrufen
    # mitten in der Anmeldung. Das erledigt seither allein der stuendliche
    # Timer (cleanup.run_all); die abgelaufene Karenz prueft _check_credentials.
    user = _check_credentials(db, payload)
    if user.deleted_at is not None:
        # _check_credentials laesst nur Konten mit laufender Karenz durch.
        # Strukturiertes Detail mit code, damit der Client statt eines
        # Sackgassen-Logins die Reaktivierung anbieten kann
        # (POST /api/auth/reactivate).
        deadline = user.deleted_at + timedelta(days=ACCOUNT_GRACE_PERIOD_DAYS)
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            {
                "code": "account_deleted",
                "message": (
                    "Dieses Konto wurde gelöscht. Bis zum "
                    f"{format_date(deadline)} kannst du es noch reaktivieren."
                ),
                "reactivate_until": deadline.isoformat(),
            },
        )
    if user.is_banned:
        # Art. 17 DSA: Der Gesperrte erfährt den Grund und den Widerspruchsweg.
        # Beim Ban ist der Login der einzige Kanal - ein Token bekommt er nicht.
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            restriction_detail(user, ModerationAction.ban),
        )

    record_device(db, user.id, request)

    token = create_access_token(user.id)
    return TokenResponse(access_token=token)


@router.post("/reactivate", response_model=TokenResponse)
@limiter.limit("10/minute")
def reactivate(request: Request, payload: LoginRequest, db: Session = Depends(get_db)):
    """Macht eine Selbstlöschung innerhalb der 30-Tage-Karenzzeit rückgängig.

    Nimmt bewusst dieselben Zugangsdaten wie /login entgegen: Wer E-Mail und
    aktuelles Passwort kennt, darf die eigene Löschung widerrufen - dieselbe
    Vertrauensbasis wie ein normaler Login. Nach Ablauf der Karenzzeit gilt das
    Konto als nicht mehr vorhanden (_check_credentials, auch wenn der
    stuendliche Loeschlauf es noch nicht entfernt hat), dann verhält sich
    dieser Endpunkt wie ein Login mit falschen Daten.
    """
    user = _check_credentials(db, payload)
    if user.deleted_at is None:
        raise HTTPException(status.HTTP_400_BAD_REQUEST, "Dieses Konto ist nicht gelöscht.")

    user.deleted_at = None
    db.commit()

    record_device(db, user.id, request)

    token = create_access_token(user.id)
    return TokenResponse(access_token=token)


# ---------- Passwort vergessen ----------


@router.post("/password/forgot", response_model=OkResponse)
@limiter.limit("5/hour")
def forgot_password(
    request: Request,
    payload: PasswordForgotRequest,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
):
    """Zuruecksetz-Link anfordern.

    Antwortet immer gleich - ob es zu der Adresse ein Konto gibt, verraet
    dieser Endpunkt nicht, sonst liesse sich damit pruefen, wer bei einer
    Dating-App angemeldet ist.
    """
    user = db.query(User).filter(func.lower(User.email) == payload.email).first()
    if (
        user is not None
        and user.deleted_at is None
        and not user.is_banned
        # Kurz nach der letzten Mail keine weitere - die Antwort bleibt gleich,
        # der offene Link aus der ersten Mail gilt ja noch.
        and not password_reset.recently_issued(db, user)
    ):
        token = password_reset.issue(db, user)
        background_tasks.add_task(
            send_password_reset,
            user.email,
            user.name,
            password_reset.build_link(token),
            password_reset.TOKEN_TTL_MINUTES,
            payload.language or user.language,
        )
    return OkResponse()


@router.post("/handoff", response_model=TokenResponse)
@limiter.limit("10/minute")
def redeem_handoff(
    request: Request,
    payload: HandoffRedeemRequest,
    db: Session = Depends(get_db),
):
    """Einmal-Link aus dem QR-Code einloesen: meldet das Handy an, damit die
    Pruefung dort mit dem Selfie weitergeht (geraetewechsel.py)."""
    from .. import geraetewechsel

    try:
        user = geraetewechsel.redeem(db, payload.token)
    except geraetewechsel.HandoffError as err:
        raise HTTPException(400, str(err))
    record_device(db, user.id, request)
    return TokenResponse(access_token=create_access_token(user.id))


@router.post("/password/reset", response_model=TokenResponse)
@limiter.limit("10/hour")
def reset_password(
    request: Request,
    payload: PasswordResetRequest,
    db: Session = Depends(get_db),
):
    """Token aus dem Link einloesen und direkt anmelden."""
    try:
        user = password_reset.redeem(db, payload.token, payload.new_password)
    except password_reset.ResetError as err:
        raise HTTPException(400, str(err))
    record_device(db, user.id, request)
    return TokenResponse(access_token=create_access_token(user.id))


# ---------- Restore Key: Anmeldung nach dem Geraetewechsel (Android) ----------
#
# Ablauf und Pruefung: siehe app/restore_keys.py. Fehlschlaege beantwortet
# der Login immer gleich (401) - die App faellt dann still auf die
# Anmeldemaske zurueck, und ein Angreifer erfaehrt nicht, woran es lag.

RESTORE_LOGIN_FAILED = "Automatische Anmeldung nicht möglich. Bitte melde dich an."


def _restore_failed() -> HTTPException:
    return HTTPException(
        status.HTTP_401_UNAUTHORIZED,
        {"code": "restore_key_invalid", "message": RESTORE_LOGIN_FAILED},
    )


@router.post("/restore-key/options", response_model=RestoreKeyOptionsResponse)
@limiter.limit("20/hour")
def restore_key_options(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Erstellungsoptionen fuer CreateRestoreCredentialRequest."""
    options = restore_keys.registration_options(db, current_user)
    return RestoreKeyOptionsResponse(request_json=json.dumps(options))


@router.post("/restore-key", response_model=RestoreKeyRegisterResponse)
@limiter.limit("20/hour")
def restore_key_register(
    request: Request,
    payload: RestoreKeyRegisterRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Registrierungsantwort des Credential Managers pruefen und den
    oeffentlichen Schluessel am Konto speichern."""
    try:
        entry = restore_keys.register(
            db, current_user, payload.registration_response_json, _device_id_from(request)
        )
    except restore_keys.RestoreKeyError as err:
        db.rollback()
        # WARNING statt INFO: Hier fragt ein angemeldetes Konto aus der
        # eigenen App - eine Ablehnung ist ein Fehler bei uns, kein Angriff.
        # Auf INFO landete der Grund nicht im Journal; bis 11.12.2026 scheiterte
        # so jede Anlage in der Produktion (0 gespeicherte Schluessel), ohne
        # dass zu sehen war, woran.
        logger.warning("Restore Key fuer Konto %s abgelehnt: %s", current_user.id, err)
        raise HTTPException(400, "Wiederherstellungsschlüssel ungültig.")
    return RestoreKeyRegisterResponse(credential_id=entry.credential_id)


@router.post("/restore-key/delete", response_model=OkResponse)
@limiter.limit("20/hour")
def restore_key_delete(
    request: Request,
    payload: RestoreKeyDeleteRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Beim Abmelden: Schluessel dieses Geraets verwerfen (Credential-ID aus
    der App oder Geraete-ID aus dem Header)."""
    restore_keys.delete_for_device(
        db, current_user, _device_id_from(request), payload.credential_id
    )
    return OkResponse()


@router.post("/restore-key/login/options", response_model=RestoreKeyOptionsResponse)
@limiter.limit("10/minute")
def restore_key_login_options(request: Request, db: Session = Depends(get_db)):
    """Challenge fuer GetRestoreCredentialOption - ohne Anmeldung, denn das
    neue Geraet weiss noch nicht, zu welchem Konto es gehoert."""
    options = restore_keys.authentication_options(db)
    return RestoreKeyOptionsResponse(request_json=json.dumps(options))


@router.post("/restore-key/login", response_model=TokenResponse)
@limiter.limit("10/minute")
def restore_key_login(
    request: Request,
    payload: RestoreKeyLoginRequest,
    db: Session = Depends(get_db),
):
    """Signierte Challenge gegen ein Zugriffstoken tauschen.

    Dieselben Kontoregeln wie /login: geloeschte Konten kommen nicht hinein
    (auch nicht waehrend der Karenz - reaktivieren geht nur mit Passwort),
    gesperrte erfahren Grund und Widerspruchsweg, und ein Schluessel von vor
    dem letzten Passwortwechsel gilt nicht mehr.
    """
    try:
        user, entry = restore_keys.authenticate(db, payload.authentication_response_json)
    except restore_keys.RestoreKeyError as err:
        db.rollback()
        logger.info("Restore-Key-Anmeldung abgelehnt: %s", err)
        raise _restore_failed()

    if user.deleted_at is not None:
        # Bei der Selbstloeschung werden die Schluessel verworfen; ein Rest
        # (etwa aus einer Wettlaufsituation) wird es spaetestens hier.
        restore_keys.delete_all_for_user(db, user)
        raise _restore_failed()
    if user.password_changed_at is not None and entry.created_at < user.password_changed_at:
        db.delete(entry)
        db.commit()
        raise _restore_failed()
    if user.is_banned:
        raise HTTPException(
            status.HTTP_403_FORBIDDEN,
            restriction_detail(user, ModerationAction.ban),
        )

    record_device(db, user.id, request)
    return TokenResponse(access_token=create_access_token(user.id))
