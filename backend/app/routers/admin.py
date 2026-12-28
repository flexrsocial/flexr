import json
from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request, Response
from sqlalchemy import and_, exists, func, not_, or_
from sqlalchemy.orm import Session

from .. import mailer, promo
from ..database import get_db
from ..geo import city_for_plz
from ..models import (
    relabel_profiles,
    gym_members,
    gym_profile_values,
    AdminUser,
    DailyAccess,
    Gym,
    GymStatus,
    Message,
    ModerationAction,
    Notice,
    MIN_PHOTOS,
    Photo,
    PhotoRejectionReason,
    PhotoStatus,
    Report,
    User,
    UserDevice,
    VerificationRequest,
    VerificationStatus,
)
from ..message_texts import t
from ..moderation import apply_restriction, clear_restriction, statement_of_reasons
from ..rate_limit import limiter
from ..retention import ACCOUNT_GRACE_PERIOD_DAYS
from ..schemas import (
    AdminAccessPoint,
    AdminAccessStats,
    AdminCountryStat,
    AdminFlaggedMessageOut,
    AdminGymOut,
    AdminGymUpdate,
    AdminLoginRequest,
    AdminModerationRequest,
    AdminMuteRequest,
    AdminNoticeDecisionRequest,
    AdminNoticeOut,
    AdminPhotoRejectRequest,
    AdminReportDecisionRequest,
    AdminReportOut,
    AdminStats,
    AdminTokenResponse,
    AdminTotpConfirmRequest,
    AdminTotpDisableRequest,
    AdminTotpSetupResponse,
    AdminTotpStatusResponse,
    AdminUserDetailOut,
    AdminUserListItem,
    AdminVerificationApproveRequest,
    AdminVerificationDecisionOut,
    AdminVerificationOut,
    AdminVerificationRejectRequest,
    AdminVerificationReuploadRequest,
    PhotoModerationOut,
)
from ..config import settings
from ..security import (
    ADMIN_COOKIE,
    build_totp_qr_setup,
    create_admin_access_token,
    generate_totp_secret,
    get_current_admin,
    verify_password,
    verify_totp_code,
)
from ..verification_service import activate_account, purge_uploads, reason_text
from .. import storage
from ..timeutil import utcnow

# Feste Mitteilungen, die dieser Bereich selbst formuliert - sie gehen per
# E-Mail an den Betroffenen und folgen deshalb seiner Profilsprache. Die
# Begruendungen aus statement_of_reasons() kommen aus app/moderation.py, die
# Pruefgruende aus app/verification_service.py.
_AUFGEHOBEN = {
    "ban.measure": {
        "de": "Die Sperre deines FLEXR-Kontos wurde aufgehoben.",
        "en": "The block on your FLEXR account has been lifted.",
    },
    "ban.summary": {
        "de": "Die bisherige Kontobeschränkung ist nicht mehr aktiv.",
        "en": "The previous account restriction is no longer active.",
    },
    "mute.measure": {
        "de": "Deine Chat-Sperre wurde aufgehoben.",
        "en": "Your chat suspension has been lifted.",
    },
    "mute.summary": {
        "de": "Du kannst in FLEXR wieder Nachrichten senden.",
        "en": "You can send messages in FLEXR again.",
    },
}

#: Ergebnis einer Meldeentscheidung im Klartext (Art. 16 Abs. 5 DSA).
_OUTCOME_LABELS = {
    "action_taken": {
        "de": "Es wurden Maßnahmen ergriffen.",
        "en": "Measures were taken.",
    },
    "no_action": {
        "de": "Es wurde kein Verstoß festgestellt.",
        "en": "No breach was found.",
    },
    "forwarded": {
        "de": "Die Meldung wurde an die zuständige Stelle weitergegeben.",
        "en": "The report was passed on to the competent body.",
    },
    "insufficient": {
        "de": "Die Angaben reichen für eine abschließende Prüfung nicht aus.",
        "en": "The information given is not sufficient for a final assessment.",
    },
}


def _text(katalog: dict, schluessel: str, lang: str | None) -> str:
    from ..message_texts import normalise

    return katalog[schluessel][normalise(lang)]


def _outcome_label(outcome: str | None, lang: str | None) -> str:
    from ..message_texts import normalise

    eintrag = _OUTCOME_LABELS.get(outcome or "")
    return eintrag[normalise(lang)] if eintrag else (outcome or "")


router = APIRouter(prefix="/api/admin", tags=["admin"])


# Kontobezogene Sperre - zusaetzlich zur IP-basierten Rate-Limitierung/
# Fail2ban, die einen verteilten Angreifer (viele IPs) nicht bremst.
ADMIN_LOCKOUT_THRESHOLD = 5
ADMIN_LOCKOUT_DURATION = timedelta(minutes=15)


def _register_failed_admin_login(admin: AdminUser, db: Session) -> None:
    admin.failed_login_attempts += 1
    if admin.failed_login_attempts >= ADMIN_LOCKOUT_THRESHOLD:
        admin.locked_until = utcnow() + ADMIN_LOCKOUT_DURATION
        admin.failed_login_attempts = 0
    db.commit()


@router.post("/auth/login", response_model=AdminTokenResponse)
@limiter.limit("10/minute")
def admin_login(
    request: Request,
    payload: AdminLoginRequest,
    response: Response,
    db: Session = Depends(get_db),
):
    admin = db.query(AdminUser).filter(func.lower(AdminUser.email) == payload.email).first()
    if not admin:
        # Gleich lange rechnen wie bei einem echten Konto - sonst verraet die
        # Antwortzeit, welche Adressen Admin-Zugaenge sind.
        from .auth import _DUMMY_HASH

        verify_password(payload.password, _DUMMY_HASH)
        raise HTTPException(401, "E-Mail oder Passwort falsch.")
    if admin.locked_until and admin.locked_until > utcnow():
        raise HTTPException(
            401,
            "Konto wegen zu vieler Fehlversuche vorübergehend gesperrt. "
            "Bitte in ein paar Minuten erneut versuchen.",
        )
    if not verify_password(payload.password, admin.password_hash):
        _register_failed_admin_login(admin, db)
        raise HTTPException(401, "E-Mail oder Passwort falsch.")
    if admin.totp_enabled:
        if not payload.totp_code:
            raise HTTPException(401, "totp_required")
        if not verify_totp_code(admin.totp_secret, payload.totp_code):
            _register_failed_admin_login(admin, db)
            raise HTTPException(401, "totp_invalid")
    if admin.failed_login_attempts or admin.locked_until:
        admin.failed_login_attempts = 0
        admin.locked_until = None
        db.commit()
    token = create_admin_access_token(admin.id)
    _set_admin_cookie(response, token)
    return AdminTokenResponse(access_token=token)


def _set_admin_cookie(response: Response, token: str) -> None:
    """HttpOnly-Cookie fuer das Admin-Tool (siehe security.get_current_admin).

    Pfad /api/admin: Das Cookie geht nur an die Admin-Schnittstelle, nie an die
    restliche API oder die Seiten. Secure ausser bei reinem http (lokal)."""
    response.set_cookie(
        ADMIN_COOKIE,
        token,
        max_age=settings.admin_access_token_expire_minutes * 60,
        httponly=True,
        secure=not settings.frontend_url.startswith("http://"),
        samesite="strict",
        path="/api/admin",
    )


@router.post("/auth/logout")
def admin_logout(response: Response):
    """Cookie loeschen. Braucht keine gueltige Anmeldung - abmelden geht immer."""
    response.delete_cookie(ADMIN_COOKIE, path="/api/admin", samesite="strict",
                           secure=not settings.frontend_url.startswith("http://"), httponly=True)
    return {"ok": True}


@router.get("/auth/totp/status", response_model=AdminTotpStatusResponse)
def totp_status(admin: AdminUser = Depends(get_current_admin)):
    return AdminTotpStatusResponse(totp_enabled=admin.totp_enabled)


@router.post("/auth/totp/setup", response_model=AdminTotpSetupResponse)
@limiter.limit("10/minute")
def totp_setup(
    request: Request,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if admin.totp_enabled:
        raise HTTPException(400, "2FA ist bereits aktiviert.")
    # Ein zweiter Aufruf vor der Bestaetigung (z.B. Seite neu geladen, zweiter
    # Tab) soll nicht stillschweigend das zuvor angezeigte Secret entwerten -
    # solange nichts bestaetigt wurde, bleibt das bestehende, noch offene
    # Secret gueltig und wird nur erneut als QR-Code ausgegeben.
    secret = admin.totp_secret or generate_totp_secret()
    otpauth_url, qr_base64 = build_totp_qr_setup(secret, admin.email)
    admin.totp_secret = secret
    db.commit()
    return AdminTotpSetupResponse(secret=secret, otpauth_url=otpauth_url, qr_code_png_base64=qr_base64)


@router.post("/auth/totp/confirm")
@limiter.limit("10/minute")
def totp_confirm(
    request: Request,
    payload: AdminTotpConfirmRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if admin.totp_enabled:
        raise HTTPException(400, "2FA ist bereits aktiviert.")
    if not admin.totp_secret or not verify_totp_code(admin.totp_secret, payload.totp_code):
        raise HTTPException(401, "Code stimmt nicht überein.")
    admin.totp_enabled = True
    db.commit()
    return {"ok": True}


@router.post("/auth/totp/disable")
@limiter.limit("10/minute")
def totp_disable(
    request: Request,
    payload: AdminTotpDisableRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    if not admin.totp_enabled or not verify_totp_code(admin.totp_secret, payload.totp_code):
        raise HTTPException(401, "Code stimmt nicht überein.")
    admin.totp_enabled = False
    admin.totp_secret = None
    db.commit()
    return {"ok": True}


_VIENNA = ZoneInfo("Europe/Vienna")


def _mit_abo():
    """Konten mit laufendem Premium-Abo, gleich aus welcher Quelle: Stripe
    (``is_subscribed``) oder App Store/Play Store (``store_premium_until`` in
    der Zukunft, wie ``User.has_store_premium``)."""
    return or_(
        User.is_subscribed.is_(True),
        and_(User.store_premium_until.isnot(None), User.store_premium_until > utcnow()),
    )


def _wiener_tagesbeginn_utc(tag: date) -> datetime:
    """00:00 Wiener Zeit an ``tag`` als naives UTC, passend zu den Spalten."""
    return (
        datetime.combine(tag, datetime.min.time(), tzinfo=_VIENNA)
        .astimezone(timezone.utc).replace(tzinfo=None)
    )


def _pruefung_nie_begonnen():
    """SQL: lebendes Konto, muss geprüft werden, ist nicht freigeschaltet und
    hat nie mehr als einen angefangenen Vorgang (in_progress = Anweisung
    gesehen, aber kein Selfie eingereicht)."""
    begonnen = exists().where(
        VerificationRequest.user_id == User.id,
        VerificationRequest.status != VerificationStatus.in_progress,
    )
    return and_(
        User.deleted_at.is_(None),
        User.verification_required.is_(True),
        User.activated_at.is_(None),
        ~begonnen,
    )


@router.get("/stats", response_model=AdminStats)
def get_stats(
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    # Selbstgelöschte Konten (30-Tage-Karenz) zählen in keiner der
    # Bestandskennzahlen mit - new_today nimmt sie schon immer aus, und die
    # Kacheln daneben sollen dieselbe Menge beschreiben. Ohne das stand auf dem
    # Dashboard schon "14 im Probemonat" bei 13 Nutzern gesamt. Sichtbar
    # bleiben sie über deleted_users.
    lebend = User.deleted_at.is_(None)
    total_users = db.query(func.count(User.id)).filter(lebend).scalar()
    deleted_users = db.query(func.count(User.id)).filter(User.deleted_at.isnot(None)).scalar()
    # Abos aus beiden Quellen: Stripe (is_subscribed) und App Store/Play
    # Store (store_premium_until in der Zukunft). Bis 14.10.2026 zaehlte hier
    # nur Stripe - ein in der Android-App gekauftes Abo stand als "ohne
    # Premium" auf dem Dashboard.
    active_subscriptions = (
        db.query(func.count(User.id)).filter(lebend, _mit_abo()).scalar()
    )
    # Frueher "Konten im laufenden Probemonat". Den gibt es seit dem 10.09.2026
    # nicht mehr; die Kennzahl waere sonst eine Zaehlung von nichts. An
    # derselben Stelle steht jetzt die Gegenzahl zu den Abos: alle uebrigen
    # lebenden Konten, also die Standardnutzer.
    free_users = total_users - active_subscriptions
    banned_users = db.query(func.count(User.id)).filter(lebend, User.is_banned.is_(True)).scalar()
    pending_photos = db.query(func.count(Photo.id)).filter(Photo.status == PhotoStatus.pending).scalar()
    open_reports = db.query(func.count(Report.id)).filter(Report.dismissed_at.is_(None)).scalar()
    open_notices = db.query(func.count(Notice.id)).filter(Notice.decided_at.is_(None)).scalar()
    pending_verifications = (
        db.query(func.count(VerificationRequest.id))
        .filter(VerificationRequest.status == VerificationStatus.submitted)
        .scalar()
    )
    # Entschiedene Prüfungen, bei denen das Löschen der Aufnahmen fehlgeschlagen
    # ist - solange das >0 ist, liegen noch sensible Bilder im Storage.
    pending_verification_cleanups = (
        db.query(func.count(VerificationRequest.id))
        .filter(VerificationRequest.cleanup_pending.is_(True))
        .scalar()
    )
    flagged_messages = db.query(func.count(Message.id)).filter(Message.is_flagged.is_(True)).scalar()
    pending_gyms = db.query(func.count(Gym.id)).filter(Gym.status == GymStatus.pending).scalar()
    verification_not_started = (
        db.query(func.count(User.id)).filter(_pruefung_nie_begonnen()).scalar()
    )

    today = date.today()
    active_today = (
        db.query(func.count(func.distinct(DailyAccess.user_id)))
        .filter(DailyAccess.day == today)
        .scalar()
    )
    # created_at ist naives UTC, ``today`` das Wiener Datum (Serverzeit). Ohne
    # Umrechnung fielen Registrierungen zwischen 0 und 1 bzw. 2 Uhr Wiener
    # Zeit auf den Vortag.
    new_today = (
        db.query(func.count(User.id))
        .filter(
            User.created_at >= _wiener_tagesbeginn_utc(today),
            User.created_at < _wiener_tagesbeginn_utc(today + timedelta(days=1)),
            User.deleted_at.is_(None),
        )
        .scalar()
    )
    return AdminStats(
        total_users=total_users,
        deleted_users=deleted_users,
        active_subscriptions=active_subscriptions,
        free_users=free_users,
        banned_users=banned_users,
        pending_photos=pending_photos,
        open_reports=open_reports,
        open_notices=open_notices,
        pending_verifications=pending_verifications,
        pending_verification_cleanups=pending_verification_cleanups,
        flagged_messages=flagged_messages,
        pending_gyms=pending_gyms,
        verification_not_started=verification_not_started,
        promo_premium_active=db.query(func.count(User.id)).filter(
            User.deleted_at.is_(None), User.promo_premium_until > utcnow()
        ).scalar(),
        promo_slots_left=promo.slots_left(db),
        active_today=active_today,
        new_today=new_today,
    )


@router.get("/access-stats", response_model=AdminAccessStats)
def get_access_stats(
    days: int = Query(14, ge=1, le=90),
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Zugriffsstatistik: tagesaktive Nutzer je Tag (letzte `days` Tage) und
    Länderverteilung der heute aktiven Nutzer."""
    today = date.today()
    start = today - timedelta(days=days - 1)

    rows = (
        db.query(DailyAccess.day, func.count(func.distinct(DailyAccess.user_id)))
        .filter(DailyAccess.day >= start)
        .group_by(DailyAccess.day)
        .all()
    )
    counts = {d: c for d, c in rows}
    daily = [
        AdminAccessPoint(
            day=(start + timedelta(days=i)).isoformat(),
            count=counts.get(start + timedelta(days=i), 0),
        )
        for i in range(days)
    ]

    country_rows = (
        db.query(DailyAccess.country, func.count(func.distinct(DailyAccess.user_id)))
        .filter(DailyAccess.day == today)
        .group_by(DailyAccess.country)
        .order_by(func.count(func.distinct(DailyAccess.user_id)).desc())
        .all()
    )
    countries = [AdminCountryStat(country=c or "??", count=n) for c, n in country_rows]

    return AdminAccessStats(daily=daily, countries=countries)


@router.get("/users", response_model=list[AdminUserListItem])
def list_users(
    q: Optional[str] = None,
    banned: Optional[bool] = None,
    subscribed: Optional[bool] = None,
    verification_rejected: Optional[bool] = None,
    verification_not_started: Optional[bool] = None,
    limit: int = Query(50, le=200),
    offset: int = 0,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    # Jüngster Verifizierungsversuch pro Nutzer: nur dieser entscheidet, ob das
    # Konto aktuell als "abgelehnt" markiert wird - ein späterer Neuanlauf
    # (request-reupload, erneute Einreichung) überschreibt die Markierung.
    #
    # Auf `scope_user_ids` eingrenzbar: ohne den Filter `verification_rejected`
    # wird das Ergebnis nur zur Anzeige pro Zeile gebraucht, dann reicht es,
    # die (max. `limit`) tatsächlich zurückgegebenen Nutzer nachzuschlagen statt
    # bei jedem Aufruf - auch bei jedem Tastendruck in der Live-Suche - über
    # die komplette `verification_requests`-Tabelle zu aggregieren.
    def rejected_user_ids_for(scope_user_ids: Optional[list[str]] = None) -> set[str]:
        if scope_user_ids is not None and not scope_user_ids:
            return set()
        latest_per_user_q = db.query(
            VerificationRequest.user_id,
            func.max(VerificationRequest.created_at).label("max_created"),
        )
        if scope_user_ids is not None:
            latest_per_user_q = latest_per_user_q.filter(
                VerificationRequest.user_id.in_(scope_user_ids)
            )
        latest_per_user = latest_per_user_q.group_by(VerificationRequest.user_id).subquery()
        return {
            user_id
            for (user_id,) in db.query(VerificationRequest.user_id)
            .join(
                latest_per_user,
                (VerificationRequest.user_id == latest_per_user.c.user_id)
                & (VerificationRequest.created_at == latest_per_user.c.max_created),
            )
            .filter(VerificationRequest.status == VerificationStatus.rejected)
            .all()
        }

    rejected_user_ids: set[str] = set()
    if verification_rejected is not None:
        rejected_user_ids = rejected_user_ids_for()

    query = db.query(User)
    if q:
        like = f"%{q}%"
        query = query.filter(or_(User.email.ilike(like), User.name.ilike(like)))
    if banned is not None:
        query = query.filter(User.is_banned.is_(banned))
    if subscribed is not None:
        query = query.filter(_mit_abo() if subscribed else not_(_mit_abo()))
    if verification_rejected is not None:
        ids = rejected_user_ids or {""}  # leere IN-Klausel vermeiden
        query = query.filter(User.id.in_(ids) if verification_rejected else User.id.notin_(ids))

    if verification_not_started is not None:
        cond = _pruefung_nie_begonnen()
        query = query.filter(cond if verification_not_started else not_(cond))

    users = query.order_by(User.created_at.desc()).offset(offset).limit(limit).all()
    user_ids = [u.id for u in users]
    if verification_rejected is None:
        # Fuer die Anzeige reicht die eingegrenzte Abfrage ueber die aktuelle
        # Seite - der volle Abgleich oben wurde nur fuers Filtern gebraucht.
        rejected_user_ids = rejected_user_ids_for(user_ids)
    photo_counts = dict(
        db.query(Photo.user_id, func.count(Photo.id))
        .filter(Photo.user_id.in_(user_ids))
        .group_by(Photo.user_id)
        .all()
    ) if user_ids else {}

    return [
        AdminUserListItem(
            id=u.id,
            email=u.email,
            name=u.name,
            age=u.age,
            city=u.city,
            is_subscribed=u.is_subscribed,
            has_store_premium=u.has_store_premium,
            has_promo_premium=u.has_promo_premium,
            is_banned=u.is_banned,
            is_verified=u.is_verified,
            is_active=True,   # Bezahlwand abgeschafft - jedes Konto ist nutzbar
            verification_required=u.verification_required,
            is_account_activated=u.is_account_activated,
            age_verified=u.age_verified,
            created_at=u.created_at,
            photo_count=photo_counts.get(u.id, 0),
            deleted_at=u.deleted_at,
            verification_rejected=u.id in rejected_user_ids,
        )
        for u in users
    ]


@router.get("/users/{user_id}", response_model=AdminUserDetailOut)
def get_user_detail(
    user_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Nutzer nicht gefunden.")

    from ..verification_service import latest_request

    latest = latest_request(db, user.id)
    verification_rejected = latest is not None and latest.status == VerificationStatus.rejected

    # Geräteprüfung: Geräte des Nutzers inkl. weiterer Konten auf demselben Gerät
    devices = db.query(UserDevice).filter(UserDevice.user_id == user.id).all()
    device_infos = []
    for d in devices:
        shared = (
            db.query(User.name)
            .join(UserDevice, UserDevice.user_id == User.id)
            .filter(UserDevice.device_id == d.device_id, User.id != user.id)
            .all()
        )
        device_infos.append(
            {
                "device_id": d.device_id,
                "user_agent": d.user_agent,
                "last_seen": d.last_seen.isoformat() if d.last_seen else None,
                "shared_with": [name for (name,) in shared],
            }
        )

    return AdminUserDetailOut(
        id=user.id,
        email=user.email,
        name=user.name,
        age=user.age,
        plz=user.plz,
        city=user.city,
        gender=user.gender.value,
        interest=user.interest.value,
        gym=user.gym,
        bio=user.bio,
        is_subscribed=user.is_subscribed,
        has_store_premium=user.has_store_premium,
        store_premium_until=user.store_premium_until,
        promo_premium_until=user.promo_premium_until,
        has_promo_premium=user.has_promo_premium,
        is_banned=user.is_banned,
        is_verified=user.is_verified,
        is_active=True,   # Bezahlwand abgeschafft - jedes Konto ist nutzbar
        verification_required=user.verification_required,
        is_account_activated=user.is_account_activated,
        age_verified=user.age_verified,
        age_verified_at=user.age_verified_at,
        verification_method=user.verification_method,
        activated_at=user.activated_at,
        messaging_muted_until=user.messaging_muted_until,
        moderation_action=user.moderation_action,
        moderation_reason=user.moderation_reason,
        moderation_action_at=user.moderation_action_at,
        created_at=user.created_at,
        trial_ends_at=user.trial_ends_at,
        stripe_customer_id=user.stripe_customer_id,
        phone=user.phone,
        phone_verified=user.phone_verified,
        photos=user.photos,
        deleted_at=user.deleted_at,
        purge_at=(
            user.deleted_at + timedelta(days=ACCOUNT_GRACE_PERIOD_DAYS)
            if user.deleted_at is not None else None
        ),
        devices=device_infos,
        verification_rejected=verification_rejected,
    )


@router.post("/users/{user_id}/ban")
def ban_user(
    user_id: str,
    payload: AdminModerationRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Kontosperre. Die Begründung ist Pflicht — der Betroffene bekommt sie
    beim nächsten Login-Versuch zu sehen (Art. 17 DSA)."""
    from ..cleanup import stripe_abo_auslaufen_lassen

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Nutzer nicht gefunden.")
    apply_restriction(user, ModerationAction.ban, payload.reason)
    db.commit()
    # AGB Punkt 17: Das Premium-Abo endet mit der bereits bezahlten Periode.
    # Bis zum 28.12.2026 buchte Stripe trotz Sperre weiter ab. Die Sperre gilt
    # auch, wenn Stripe gerade nicht antwortet - dann holt der stuendliche Lauf
    # das nach (cleanup.abos_gesperrter_konten_beenden).
    hat_web_abo = bool(user.is_subscribed and user.stripe_subscription_id)
    abo_beendet = stripe_abo_auslaufen_lassen(user)
    statement = statement_of_reasons(user, ModerationAction.ban, user.language)
    mailer.send_moderation_decision(
        user.email,
        user.name,
        statement["measure"],
        statement["summary"],
        [
            statement.get("facts"),
            statement.get("source"),
            statement.get("automated_detection"),
            statement.get("legal_basis"),
            statement.get("duration"),
            t("ban.subscription.web", user.language) if hat_web_abo else None,
            t("ban.subscription.store", user.language) if user.has_store_premium else None,
        ],
        lang=user.language,
    )
    return {
        "is_banned": True,
        "moderation_reason": user.moderation_reason,
        # False: Stripe war nicht erreichbar, der stuendliche Lauf versucht es
        # erneut. None: Es gab kein Web-Abo.
        "subscription_ending": abo_beendet if hat_web_abo else None,
    }


@router.post("/users/{user_id}/unban")
def unban_user(
    user_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Nutzer nicht gefunden.")
    clear_restriction(user, ModerationAction.ban)
    db.commit()
    mailer.send_moderation_decision(
        user.email,
        user.name,
        _text(_AUFGEHOBEN, "ban.measure", user.language),
        _text(_AUFGEHOBEN, "ban.summary", user.language),
        # Die Verlaengerung schalten wir nicht von selbst wieder ein: Eine neue
        # Abbuchung braucht die Entscheidung des Nutzers.
        [t("unban.subscription", user.language)]
        if user.is_subscribed and user.stripe_subscription_id else None,
        appeal=False,
        lang=user.language,
    )
    return {"is_banned": False}


@router.post("/users/{user_id}/mute")
def mute_user(
    user_id: str,
    payload: AdminMuteRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Befristete Chat-Sperre ("Abmahnung"): der Nutzer kann sich weiter
    einloggen und Chats lesen, aber bis zum Ablauf keine Nachrichten senden.
    Die Begründung sieht er im Chat (Art. 17 DSA)."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Nutzer nicht gefunden.")
    # Es gibt nur einen Platz fuer die Begruendung. Eine Chat-Sperre auf einem
    # gesperrten Konto ueberschriebe die der Kontosperre - der Betroffene laese
    # beim Login dann den falschen Grund (Art. 17 DSA). Schreiben kann er
    # ohnehin nicht.
    if user.is_banned:
        raise HTTPException(
            409,
            "Dieses Konto ist bereits gesperrt - eine Chat-Sperre hätte keine "
            "Wirkung und würde die Begründung der Kontosperre überschreiben.",
        )
    apply_restriction(
        user,
        ModerationAction.mute,
        payload.reason,
        muted_until=utcnow() + timedelta(days=payload.days, hours=payload.hours),
    )
    db.commit()
    statement = statement_of_reasons(user, ModerationAction.mute, user.language)
    mailer.send_moderation_decision(
        user.email,
        user.name,
        statement["measure"],
        statement["summary"],
        [
            statement.get("facts"),
            statement.get("source"),
            statement.get("automated_detection"),
            statement.get("legal_basis"),
            statement.get("duration"),
        ],
        lang=user.language,
    )
    return {
        "messaging_muted_until": user.messaging_muted_until.isoformat(),
        "moderation_reason": user.moderation_reason,
    }


@router.post("/users/{user_id}/unmute")
def unmute_user(
    user_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Hebt eine befristete Chat-Sperre vorzeitig auf."""
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Nutzer nicht gefunden.")
    clear_restriction(user, ModerationAction.mute)
    db.commit()
    mailer.send_moderation_decision(
        user.email,
        user.name,
        _text(_AUFGEHOBEN, "mute.measure", user.language),
        _text(_AUFGEHOBEN, "mute.summary", user.language),
        appeal=False,
        lang=user.language,
    )
    return {"messaging_muted_until": None}


@router.delete("/users/{user_id}")
def delete_user(
    user_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    from ..cleanup import storage_endgueltig_leeren, stripe_abo_auslaufen_lassen

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Nutzer nicht gefunden.")
    # Ein laufendes Stripe-Abo zuerst beenden - nach dem Loeschen gibt es
    # niemanden mehr, der es kuendigen koennte, und Stripe buchte weiter ab.
    if not stripe_abo_auslaufen_lassen(user):
        raise HTTPException(
            502,
            "Das Stripe-Abo dieses Kontos ließ sich nicht beenden - das Konto "
            "wurde nicht gelöscht. Bitte später erneut versuchen.",
        )
    # Fotos, Verifizierungs-Selfies und Ausweisaufnahmen mitnehmen - sonst
    # bleiben sie als verwaiste Objekte im Storage liegen. Erst wenn das
    # nachweislich geklappt hat, darf das Konto weg: ohne seine Datensätze
    # fände niemand die Aufnahmen wieder.
    if storage_endgueltig_leeren(db, user):
        raise HTTPException(
            502,
            "Fotos oder Prüfaufnahmen dieses Kontos ließen sich nicht löschen - "
            "das Konto wurde nicht gelöscht. Bitte später erneut versuchen.",
        )
    db.delete(user)
    db.commit()
    return {"deleted": True}


@router.get("/photos", response_model=list[PhotoModerationOut])
def list_photos(
    status_filter: Optional[str] = Query("pending", alias="status"),
    limit: int = Query(50, le=200),
    offset: int = 0,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = db.query(Photo, User).join(User, Photo.user_id == User.id)
    if status_filter and status_filter != "all":
        try:
            query = query.filter(Photo.status == PhotoStatus(status_filter))
        except ValueError:
            raise HTTPException(400, "Ungültiger Status-Filter.")
    rows = query.order_by(Photo.id.desc()).offset(offset).limit(limit).all()
    return [
        PhotoModerationOut(
            id=photo.id,
            url=photo.url,
            status=photo.status.value,
            position=photo.position,
            user_id=user.id,
            user_name=user.name,
            user_email=user.email,
        )
        for photo, user in rows
    ]


@router.post("/photos/{photo_id}/approve")
def approve_photo(
    photo_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    photo = db.query(Photo).filter(Photo.id == photo_id).first()
    if not photo:
        raise HTTPException(404, "Foto nicht gefunden.")
    # Die Ablehnung hat die Bilddatei schon gelöscht (reject_photo). Eine
    # nachträgliche Freigabe machte daraus ein "freigegebenes" Foto ohne
    # Datei: kaputtes Bild auf der Swipe-Karte, und es zählte wieder zur
    # Mindestanzahl, obwohl der Nutzer es nie zurückbekommt. Das Admin-Tool
    # bot den Knopf bis zum 14.10.2026 trotzdem an.
    if photo.status == PhotoStatus.rejected:
        raise HTTPException(
            409,
            "Ein abgelehntes Foto lässt sich nicht mehr freigeben - die Bilddatei "
            "wurde bei der Ablehnung gelöscht.",
        )
    photo.status = PhotoStatus.approved
    # Eine frühere Ablehnung mitnehmen: Sonst hinge an einem sichtbaren Foto
    # weiterhin die Begründung, aus der es einmal entfernt wurde ("zeigt nicht
    # die Person dieses Kontos"), und die Akte behauptete das Gegenteil des
    # tatsächlichen Zustands.
    photo.rejection_reason = None
    photo.rejection_note = None
    photo.rejected_at = None
    db.commit()
    return {"status": photo.status.value}


@router.post("/photos/{photo_id}/reject")
def reject_photo(
    photo_id: str,
    payload: AdminPhotoRejectRequest | None = None,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Foto ablehnen - mit Grund.

    Art. 17 DSA: Auch die Ablehnung eines einzelnen Fotos beschränkt einen vom
    Nutzer bereitgestellten Inhalt und braucht deshalb eine Begründung. Vorher
    verschwand das Foto kommentarlos aus dem Profil, und der Nutzer lud es
    ratlos noch einmal hoch.

    ``payload`` ist optional, damit das ausgelieferte Admin-Tool nicht in dem
    Moment kaputtgeht, in dem der Server neu ist. Ohne Grund wird als
    ``unusable`` abgelehnt - der Nutzer bekommt dann wenigstens den
    allgemeinen Hinweis statt gar keinen.
    """
    from ..cleanup import delete_storage_objects, storage_keys_for_photo

    photo = db.query(Photo).filter(Photo.id == photo_id).first()
    if not photo:
        raise HTTPException(404, "Foto nicht gefunden.")
    photo.status = PhotoStatus.rejected
    photo.rejection_reason = (
        payload.reason if payload else PhotoRejectionReason.unusable.value
    )
    photo.rejection_note = payload.note if payload else None
    photo.rejected_at = utcnow()
    # Abgelehnte ans Ende des Rasters: Ein abgelehntes Hauptfoto stand sonst
    # weiter auf Platz 1 - im Profil als leerer Platz mit der Nummer des
    # Hauptfotos, während Karte und Avatar längst das nächste zeigten.
    eigene = (
        db.query(Photo)
        .filter(Photo.user_id == photo.user_id)
        .order_by(Photo.position, Photo.id)
        .all()
    )
    reihenfolge = [p for p in eigene if p.status != PhotoStatus.rejected] + [
        p for p in eigene if p.status == PhotoStatus.rejected
    ]
    for index, eintrag in enumerate(reihenfolge):
        eintrag.position = index
    # Die Bilddatei mitnehmen - wie beim Hard-Delete: Was die Moderation
    # entfernt, darf nicht unter seiner öffentlichen URL abrufbar bleiben.
    # Der Bucket liefert jede einmal vergebene URL sonst dauerhaft weiter aus,
    # und unter den Ablehnungsgründen stehen "sexuell explizite Darstellung",
    # "Gewalt- oder Hassdarstellung" und "zeigt offenkundig eine minderjährige
    # Person". Die Zeile bleibt als Begründungsnachweis (Art. 17 DSA) stehen -
    # dafür braucht es die Aufnahme nicht, nur Grund, Zeitpunkt und Konto.
    delete_storage_objects(storage_keys_for_photo(photo))
    db.commit()
    rejection_labels = {
        PhotoRejectionReason.no_person.value: "Auf dem Bild ist keine Person erkennbar.",
        PhotoRejectionReason.not_account_holder.value: "Das Bild zeigt nicht die Person dieses Kontos.",
        PhotoRejectionReason.multiple_people.value: "Auf dem Bild sind mehrere Personen und die Zuordnung ist unklar.",
        PhotoRejectionReason.nudity.value: "Das Bild enthält sexuell explizite Darstellung.",
        PhotoRejectionReason.violence.value: "Das Bild enthält Gewalt- oder Hassdarstellung.",
        PhotoRejectionReason.minor.value: "Das Bild zeigt offenkundig eine minderjährige Person.",
        PhotoRejectionReason.contact_details.value: "Das Bild enthält Kontaktdaten oder Links.",
        PhotoRejectionReason.third_party_rights.value: "Das Bild enthält fremdes Bildmaterial oder Werbung.",
        PhotoRejectionReason.unusable.value: "Das Bild ist technisch nicht ausreichend nutzbar.",
        PhotoRejectionReason.other.value: "Das Bild entspricht nicht den Profilfoto-Richtlinien.",
    }
    reason = rejection_labels.get(
        photo.rejection_reason, rejection_labels[PhotoRejectionReason.other.value]
    )
    if photo.rejection_note:
        reason = f"{reason} {photo.rejection_note}"
    # Bleiben weniger als MIN_PHOTOS freigegebene Fotos, ist das Profil ab
    # jetzt in keiner Suche - die Mail sagt das ausdruecklich (nur bei freigeschalteten
    # Konten; die anderen sind ohnehin noch nicht sichtbar).
    unsichtbar = photo.user.is_account_activated and sum(
        1 for p in eigene if p.status == PhotoStatus.approved
    ) < MIN_PHOTOS
    mailer.send_photo_rejected(
        photo.user.email, photo.user.name, reason, photo.user.language, hidden=unsichtbar
    )
    return {"status": photo.status.value, "reason": photo.rejection_reason}


# ---------------------------------------------------------------------------
# Meldungen aus dem öffentlichen Verfahren (Art. 16 DSA)
# ---------------------------------------------------------------------------


@router.get("/notices", response_model=list[AdminNoticeOut])
def list_notices(
    open_only: bool = True,
    limit: int = Query(50, le=200),
    offset: int = 0,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Eingegangene Meldungen. Offene zuerst, älteste zuerst - eine Meldung,
    die schon lange liegt, ist dringender als eine frische."""
    query = db.query(Notice)
    if open_only:
        query = query.filter(Notice.decided_at.is_(None))
    rows = (
        query.order_by(Notice.created_at.asc()).offset(offset).limit(limit).all()
    )
    return [
        AdminNoticeOut(
            id=row.id,
            reference=row.reference,
            category=row.category,
            explanation=row.explanation,
            content_reference=row.content_reference,
            reporter_name=row.reporter_name,
            reporter_email=row.reporter_email,
            created_at=row.created_at,
            decided_at=row.decided_at,
            outcome=row.outcome,
        )
        for row in rows
    ]


@router.post("/notices/{notice_id}/decide")
def decide_notice(
    notice_id: str,
    payload: AdminNoticeDecisionRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Entscheidung über eine Meldung samt Begründung (Art. 16 Abs. 5 DSA).

    Die Begründung geht wörtlich an den Melder, sofern er eine Adresse
    hinterlassen hat. Bei den Ausnahmekategorien des Art. 16 Abs. 3 gibt es
    keine Adresse - dann bleibt die Entscheidung als Nachweis in der Datenbank.
    """
    notice = db.query(Notice).filter(Notice.id == notice_id).first()
    if not notice:
        raise HTTPException(404, "Meldung nicht gefunden.")
    if notice.decided_at is not None:
        raise HTTPException(409, "Diese Meldung wurde bereits entschieden.")

    notice.decided_at = utcnow()
    notice.outcome = payload.outcome
    notice.decision_reason = payload.decision_reason
    notice.decision_automated = payload.decision_automated
    db.commit()

    if notice.reporter_email:
        mailer.send_report_decision(
            notice.reporter_email,
            notice.reference,
            _outcome_label(notice.outcome, notice.language),
            notice.decision_reason,
            notice.language,
            name=notice.reporter_name,
        )

    return {
        "decided": True,
        "reference": notice.reference,
        "outcome": notice.outcome,
        # Ehrlich zurückmelden, ob der Melder die Entscheidung überhaupt
        # erfahren kann - sonst hält der Admin die Sache für erledigt.
        "reporter_can_be_informed": bool(notice.reporter_email),
    }


# Muss vor "/photos/{photo_id}" stehen, sonst würde "rejected" als Foto-ID
# gelesen.
@router.delete("/photos/rejected")
def delete_all_rejected_photos(
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Alle abgelehnten Fotos endgültig löschen (Knopf „Alle löschen“ im Tab
    „Abgelehnt“ der Foto-Freigabe).

    Die Bilddateien sind seit der Ablehnung meist schon weg; für Altbestände
    von vor dieser Regel werden sie hier noch einmal mitgenommen (best effort).
    Mit der Zeile verschwindet auch der Begründungsnachweis (Grund, Zeitpunkt).
    """
    from ..cleanup import delete_storage_objects, storage_keys_for_photo

    fotos = db.query(Photo).filter(Photo.status == PhotoStatus.rejected).all()
    keys: list[str] = []
    for foto in fotos:
        keys.extend(storage_keys_for_photo(foto))
        db.delete(foto)
    db.commit()
    delete_storage_objects(keys)
    return {"deleted": len(fotos)}


@router.delete("/photos/{photo_id}")
def delete_photo(
    photo_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    from ..cleanup import delete_storage_objects, storage_keys_for_photo

    photo = db.query(Photo).filter(Photo.id == photo_id).first()
    if not photo:
        raise HTTPException(404, "Foto nicht gefunden.")
    # Die Bilddatei mitnehmen. Gerade hier: Was die Moderation entfernt, soll
    # nicht unter seiner öffentlichen URL abrufbar bleiben.
    delete_storage_objects(storage_keys_for_photo(photo))
    db.delete(photo)
    db.commit()
    return {"deleted": True}


# Ausweisaufnahmen liegen in einem privaten Prefix und bekommen nie eine
# öffentliche URL. Auch die Selfies werden signiert ausgeliefert, damit ein aus
# dem Admin-Tool kopierter Link nach einer Minute wertlos ist
# (storage.create_presigned_view_url).


def _load_verification(db: Session, request_id: str) -> tuple[VerificationRequest, User]:
    req = db.query(VerificationRequest).filter(VerificationRequest.id == request_id).first()
    if not req or req.status != VerificationStatus.submitted:
        raise HTTPException(404, "Verifizierungsanfrage nicht gefunden.")
    user = db.query(User).filter(User.id == req.user_id).first()
    if not user:
        raise HTTPException(404, "Nutzer nicht gefunden.")
    return req, user


@router.get("/verifications", response_model=list[AdminVerificationOut])
def list_verifications(
    limit: int = Query(50, le=200),
    offset: int = 0,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Konsolidierte Prüfansicht: Accountdaten, Profilfotos, Verifizierungs-Selfies
    und die temporären Ausweisaufnahmen eines Vorgangs an einer Stelle."""
    rows = (
        db.query(VerificationRequest, User)
        .join(User, VerificationRequest.user_id == User.id)
        .filter(VerificationRequest.status == VerificationStatus.submitted)
        .order_by(VerificationRequest.created_at.asc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    result = []
    for req, user in rows:
        selfies = json.loads(req.selfies) if req.selfies else []
        documents = json.loads(req.documents) if req.documents else []
        result.append(
            AdminVerificationOut(
                id=req.id,
                user_id=user.id,
                user_name=user.name,
                user_email=user.email,
                user_birthdate=user.birthdate,
                user_age=user.age,
                user_registered_at=user.created_at,
                prompts=json.loads(req.prompts),
                selfie_urls=[
                    {"prompt": s["prompt"], "url": storage.create_presigned_view_url(s["object_key"])}
                    for s in selfies
                ],
                # Abgelehnte nicht: Ihre Datei ist geloescht, sie erschienen
                # als kaputtes Bild. Die Ansicht warnt, wenn weniger als
                # MIN_PHOTOS uebrig bleiben (admin.js).
                profile_photo_urls=[p.url for p in user.valid_photos],
                profile_photos=[
                    {"id": p.id, "url": p.url, "status": p.status.value}
                    for p in user.valid_photos
                ],
                document_type=req.document_type,
                document_urls=[
                    {"side": d["side"], "url": storage.create_presigned_view_url(d["object_key"])}
                    for d in documents
                ],
                created_at=req.created_at,
                submitted_at=req.submitted_at,
            )
        )
    return result


@router.post("/verifications/{request_id}/approve", response_model=AdminVerificationDecisionOut)
def approve_verification(
    request_id: str,
    payload: AdminVerificationApproveRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Freigabe nach vollständig bestätigter Prüfcheckliste.

    Erst hier - und nur hier - entstehen ``age_verified``, der blaue Haken und
    die Freischaltung des Kontos. Die Checkliste wird serverseitig erzwungen
    (siehe AdminVerificationApproveRequest).
    """
    req, user = _load_verification(db, request_id)

    req.status = VerificationStatus.approved
    req.decided_at = utcnow()
    req.reviewed_by = admin.id
    req.review_reason = None

    user.is_verified = True
    user.age_verified = True
    user.age_verified_at = req.decided_at
    user.verification_method = "manual_id"
    erste_freischaltung = user.activated_at is None
    activate_account(user)
    # Aktion "Premium nach bestandener Prüfung" - nur bei der ersten
    # Freischaltung, solange Plätze frei sind (app/promo.py).
    promo_bis = promo.grant_after_verification(db, user) if erste_freischaltung else None
    if payload.approve_pending_photos:
        for foto in user.photos:
            if foto.status == PhotoStatus.pending:
                foto.status = PhotoStatus.approved

    # Temporäre Aufnahmen löschen und das Ergebnis prüfen. Schlägt es fehl,
    # bleibt der Vorgang als aufzuräumen markiert (cleanup_pending) und wird
    # vom Aufräumlauf erneut versucht - er gilt nicht als erledigt.
    deleted = purge_uploads(req)
    db.commit()
    # Fotos werden getrennt moderiert. Ist noch keines freigegeben, sagt die
    # Freischalt-Mail, dass man in der Suche erst danach erscheint.
    mailer.send_verification_decision(
        user.email, user.name, "approved", lang=user.language,
        photos_pending=sum(
            1 for p in user.photos if p.status == PhotoStatus.approved
        ) < MIN_PHOTOS,
        promo_until=promo_bis.date() if promo_bis else None,
    )
    return AdminVerificationDecisionOut(
        status=req.status.value,
        documents_deleted=deleted,
        cleanup_pending=req.cleanup_pending,
    )


@router.post("/verifications/{request_id}/reject", response_model=AdminVerificationDecisionOut)
def reject_verification(
    request_id: str,
    payload: AdminVerificationRejectRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Endgültige Ablehnung: Das Konto wird nicht freigeschaltet, alle
    temporären Aufnahmen werden gelöscht. Ein Neuanlauf ist danach nur über
    "Neue Aufnahme anfordern" möglich."""
    from ..cleanup import delete_storage_objects, storage_keys_for_photo

    req, user = _load_verification(db, request_id)

    req.status = VerificationStatus.rejected
    req.decided_at = utcnow()
    req.reviewed_by = admin.id
    req.review_reason = payload.reason_code

    # Eine abgelehnte Prüfung nimmt weder den blauen Haken noch eine früher
    # bestätigte Altersprüfung zurück - beides entsteht nur bei Freigabe.
    user.is_verified = False

    # Und das Konto ist ab jetzt gesperrt - so, wie es der Docstring sagt.
    # Bei einem neuen Konto ergab sich das bisher von selbst (activated_at war
    # ohnehin nie gesetzt). Ein Bestandskonto dagegen, das sich freiwillig zur
    # Prüfung gestellt hat, blieb nach der Ablehnung voll nutzbar: Es verlor
    # zwar seine Fotos, lud sie aber neu hoch und stand wieder im Deck - auch
    # dann, wenn der Ablehnungsgrund "underage" war.
    user.verification_required = True
    user.activated_at = None

    # Ohne bestandene Prüfung darf kein Profilfoto des Kontos irgendwo
    # abrufbar bleiben - unabhängig vom Freigabestatus (pending/approved/
    # rejected). Sonst hängen Bilder in der Foto-Freigabe oder unter ihrer
    # öffentlichen URL weiter herum, obwohl das Konto nie verifiziert wurde.
    for photo in db.query(Photo).filter(Photo.user_id == user.id).all():
        delete_storage_objects(storage_keys_for_photo(photo))
        db.delete(photo)

    deleted = purge_uploads(req)
    db.commit()
    mailer.send_verification_decision(
        user.email,
        user.name,
        "rejected",
        reason_text(req.review_reason, user.language),
        lang=user.language,
    )
    return AdminVerificationDecisionOut(
        status=req.status.value,
        documents_deleted=deleted,
        cleanup_pending=req.cleanup_pending,
    )


@router.post("/verifications/{request_id}/request-reupload", response_model=AdminVerificationDecisionOut)
def request_verification_reupload(
    request_id: str,
    payload: AdminVerificationReuploadRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Neue Aufnahme anfordern (unleserlich, unvollständig, falsches Bild).

    Der Vorgang bleibt offen, die ersetzten Aufnahmen werden sofort gelöscht.
    Mit ``redo_selfie`` müssen auch die Selfies neu aufgenommen werden - dann
    gibt der Server beim nächsten Start neue Posen aus.
    """
    req, user = _load_verification(db, request_id)

    req.status = VerificationStatus.reupload_required
    req.decided_at = utcnow()
    req.reviewed_by = admin.id
    req.review_reason = payload.reason_code
    req.document_type = None
    req.submitted_at = None

    deleted = purge_uploads(req, selfies=payload.redo_selfie, documents=True)
    db.commit()
    mailer.send_verification_decision(
        user.email,
        user.name,
        "reupload_required",
        reason_text(req.review_reason, user.language),
        redo_selfie=payload.redo_selfie,
        lang=user.language,
    )
    return AdminVerificationDecisionOut(
        status=req.status.value,
        documents_deleted=deleted,
        cleanup_pending=req.cleanup_pending,
    )


@router.post("/users/{user_id}/require-verification")
def require_verification(
    user_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Fordert die Alters- und Identitätsprüfung für ein Bestandskonto nach.

    Die Migration markiert bestehende Konten bewusst nicht automatisch - hier
    lassen sie sich gezielt (einzeln oder gestaffelt) in den neuen Ablauf
    holen. Das Konto ist ab sofort nicht mehr nutzbar, bis die Prüfung
    bestanden ist.
    """
    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(404, "Nutzer nicht gefunden.")
    user.verification_required = True
    user.activated_at = None
    # Merkt den Zeitpunkt der Anforderung: Frühere Entscheidungen (auch eine
    # frühere Ablehnung) blockieren den neuen Durchlauf damit nicht mehr,
    # spätere sehr wohl.
    user.verification_required_at = utcnow()
    # Der blaue Haken hängt an der bestandenen Prüfung - bis zur neuen
    # Entscheidung ist er weg.
    user.is_verified = False
    db.commit()
    mailer.send_verification_required(user.email, user.name, user.language)
    return {
        "verification_required": True,
        "is_account_activated": user.is_account_activated,
    }


@router.get("/gyms", response_model=list[AdminGymOut])
def list_admin_gyms(
    status_filter: str = Query("pending", alias="status"),
    limit: int = Query(100, le=500),
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    query = db.query(Gym)
    if status_filter != "all":
        try:
            query = query.filter(Gym.status == GymStatus(status_filter))
        except ValueError:
            raise HTTPException(400, "Ungültiger Status-Filter.")
    rows = query.order_by(Gym.created_at.desc()).limit(limit).all()
    # Wie viele Konten das Studio gerade im Profil haben - vor einer Ablehnung
    # wichtig: Fuer sie gilt das Gym danach nirgends mehr (leeres Deck, fuer
    # andere unsichtbar, Profil nicht speicherbar), bis sie ein neues waehlen.
    werte = {g.id: gym_profile_values(db, g) for g in rows}
    alle = set().union(*werte.values()) if werte else set()
    pro_wert = dict(
        db.query(User.gym, func.count(User.id))
        .filter(User.gym.in_(alle), User.deleted_at.is_(None))
        .group_by(User.gym)
        .all()
    ) if alle else {}
    return [
        AdminGymOut(
            id=g.id, name=g.name, street=g.street, house_number=g.house_number,
            plz=g.plz, city=g.city, status=g.status.value, created_at=g.created_at,
            member_count=sum(pro_wert.get(w, 0) for w in werte[g.id]),
        )
        for g in rows
    ]


def _gym_decision_mails(db: Session, gym: Gym, approved: bool) -> list[tuple]:
    """Empfaenger der Entscheidungs-Mail, vor dem Commit eingesammelt.

    Bei Ablehnung faellt zugleich die 3-Monats-Sperre fuer den Gym-Wechsel
    weg: Wer sein Gym gerade erst gewechselt hat, muss sonst bis zu drei Monate
    mit einem Gym leben, das nirgends mehr gilt. Der naechste Wechsel setzt
    die Sperre wieder (profiles.py)."""
    empfaenger = []
    for user in gym_members(db, gym):
        if not approved:
            user.gym_changed_at = None
        empfaenger.append((user.email, user.name, gym.name, approved, user.language))
    return empfaenger


@router.post("/gyms/{gym_id}/approve")
def approve_gym(
    gym_id: str,
    background_tasks: BackgroundTasks,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Freigabe; wer das Studio im Profil hat, bekommt eine kurze Bestaetigung
    (seit 07.11.2026). Nur beim Statuswechsel - ein erneuter Klick auf ein
    schon freigegebenes Gym verschickt nichts."""
    gym = db.query(Gym).filter(Gym.id == gym_id).first()
    if not gym:
        raise HTTPException(404, "Gym nicht gefunden.")
    mails = [] if gym.status == GymStatus.approved else _gym_decision_mails(db, gym, True)
    gym.status = GymStatus.approved
    db.commit()
    for args in mails:
        background_tasks.add_task(mailer.send_gym_decision, *args)
    return {"status": gym.status.value, "notified": len(mails)}


@router.patch("/gyms/{gym_id}", response_model=AdminGymOut)
def update_gym(
    gym_id: str,
    payload: AdminGymUpdate,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Korrigiert einzelne Felder eines Gym-Eintrags (z. B. Rechtschreibung),
    bevor er freigegeben wird. Wird der Name geändert, ziehen bestehende
    Profile mit dem alten Namen mit, damit der Vorschlagende sein Gym behält."""
    gym = db.query(Gym).filter(Gym.id == gym_id).first()
    if not gym:
        raise HTTPException(404, "Gym nicht gefunden.")

    # null heisst wie ein fehlendes Feld: nicht aendern.
    data = payload.model_dump(exclude_unset=True, exclude_none=True)
    old_name = gym.name
    old_label = gym.label
    new_plz = data.get("plz", gym.plz)

    if "name" in data:
        new_name = data["name"].strip()
        if not new_name:
            raise HTTPException(400, "Name darf nicht leer sein.")
    else:
        new_name = old_name

    if new_name != old_name or new_plz != gym.plz:
        # Kollision mit einem anderen bereits vorhandenen Eintrag vermeiden.
        # Gegen die neue PLZ, nicht die alte, und ohne ilike: % und _ im Namen
        # waeren dort Platzhalter (wie in routers/gyms.suggest_gym).
        clash = (
            db.query(Gym)
            .filter(
                Gym.id != gym.id,
                func.lower(Gym.name) == new_name.lower(),
                Gym.plz == new_plz,
            )
            .first()
        )
        if clash:
            raise HTTPException(
                400, "Ein Gym mit diesem Namen und dieser PLZ existiert bereits."
            )

    if new_name != old_name:
        # Profile mit dem blossen Namen mitziehen - aber nur, wenn kein anderes
        # Studio so heisst. Sonst verschob die Korrektur einer einzigen Filiale
        # ("McFit") alle Bestandsprofile der Kette auf deren neuen Namen.
        if old_name in gym_profile_values(db, gym):
            db.query(User).filter(User.gym == old_name).update(
                {User.gym: new_name}, synchronize_session=False
            )
        gym.name = new_name

    for field in ("street", "house_number", "city"):
        if field in data:
            setattr(gym, field, (data[field] or "").strip())
    if "plz" in data:
        gym.plz = data["plz"]
    # Ohne Ort sah das Label "Name — Straße 1, 1010" aus - aus der PLZ ergaenzen.
    if not gym.city and gym.plz:
        gym.city = city_for_plz(gym.plz) or ""

    # Profile mit dem vollen Label ziehen mit - bisher nur die mit dem blanken
    # Namen, und Adress-/Ortskorrekturen gar nicht (siehe relabel_profiles).
    relabel_profiles(db, old_label, gym.label)

    db.commit()
    db.refresh(gym)
    return AdminGymOut(
        id=gym.id, name=gym.name, street=gym.street, house_number=gym.house_number,
        plz=gym.plz, city=gym.city, status=gym.status.value, created_at=gym.created_at,
    )


@router.post("/gyms/{gym_id}/reject")
def reject_gym(
    gym_id: str,
    background_tasks: BackgroundTasks,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Ablehnung. Bis 07.11.2026 aenderte sie nur den Status - wer das Studio
    im Profil hatte, sah danach ein leeres Deck, war fuer andere unsichtbar
    und konnte sein Profil nicht mehr speichern, ohne davon zu erfahren. Jetzt
    bekommen diese Konten eine Mail mit der Bitte, ein Gym aus der Liste zu
    waehlen, und die Wechselsperre faellt fuer sie weg."""
    gym = db.query(Gym).filter(Gym.id == gym_id).first()
    if not gym:
        raise HTTPException(404, "Gym nicht gefunden.")
    # Vor dem Statuswechsel einsammeln: gym_profile_values schaut auf andere
    # gueltige Studios gleichen Namens, nicht auf dieses.
    mails = [] if gym.status == GymStatus.rejected else _gym_decision_mails(db, gym, False)
    gym.status = GymStatus.rejected
    db.commit()
    for args in mails:
        background_tasks.add_task(mailer.send_gym_decision, *args)
    return {"status": gym.status.value, "notified": len(mails)}


@router.delete("/gyms/{gym_id}", status_code=204)
def delete_gym(
    gym_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Löscht einen abgelehnten Gym-Eintrag endgültig. Nur für abgelehnte
    Einträge erlaubt - freigegebene/offene können referenziert werden."""
    gym = db.query(Gym).filter(Gym.id == gym_id).first()
    if not gym:
        raise HTTPException(404, "Gym nicht gefunden.")
    if gym.status != GymStatus.rejected:
        raise HTTPException(
            400, "Nur abgelehnte Einträge können gelöscht werden.")
    db.delete(gym)
    db.commit()
    return None


@router.get("/flagged-messages", response_model=list[AdminFlaggedMessageOut])
def list_flagged_messages(
    limit: int = Query(50, le=200),
    offset: int = 0,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    rows = (
        db.query(Message, User.name)
        .join(User, Message.sender_id == User.id)
        .filter(Message.is_flagged.is_(True))
        .order_by(Message.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [
        AdminFlaggedMessageOut(
            id=msg.id,
            sender_id=msg.sender_id,
            sender_name=sender_name,
            content=msg.content,
            display_content=(msg.display_content if msg.display_content is not None
                             else msg.content),
            was_censored=bool(msg.was_censored),
            delivered=True,
            read_at=msg.read_at,
            flag_reason=msg.flag_reason,
            created_at=msg.created_at,
            chat_dissolved=msg.match_id is None,
        )
        for msg, sender_name in rows
    ]


@router.post("/flagged-messages/{message_id}/clear")
def clear_flagged_message(
    message_id: str,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    msg = db.query(Message).filter(Message.id == message_id, Message.is_flagged.is_(True)).first()
    if not msg:
        raise HTTPException(404, "Nachricht nicht gefunden.")
    if msg.match_id is None:
        # Aus einem aufgelösten Match: Sie stand nur noch für diese Prüfung da
        # (routers/matches.unmatch) und gehört zu keinem Chat mehr.
        db.delete(msg)
        db.commit()
        return {"cleared": True, "deleted": True}
    msg.is_flagged = False
    msg.flag_reason = None
    db.commit()
    return {"cleared": True, "deleted": False}


@router.get("/reports", response_model=list[AdminReportOut])
def list_reports(
    limit: int = Query(50, le=200),
    offset: int = 0,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    reporter = User.__table__.alias("reporter")
    reported = User.__table__.alias("reported")
    rows = (
        db.query(Report, reporter.c.name, reported.c.name)
        .join(reporter, Report.reporter_id == reporter.c.id)
        .join(reported, Report.reported_id == reported.c.id)
        .filter(Report.dismissed_at.is_(None))  # abgehakte Meldungen ausblenden
        .order_by(Report.created_at.desc())
        .offset(offset)
        .limit(limit)
        .all()
    )
    return [
        AdminReportOut(
            id=report.id,
            reference=report.reference,
            reporter_id=report.reporter_id,
            reporter_name=reporter_name,
            reported_id=report.reported_id,
            reported_name=reported_name,
            reason=report.reason,
            created_at=report.created_at,
            evidence=json.loads(report.evidence) if report.evidence else [],
        )
        for report, reporter_name, reported_name in rows
    ]


@router.post("/reports/{report_id}/decide")
def decide_report(
    report_id: str,
    payload: AdminReportDecisionRequest,
    admin: AdminUser = Depends(get_current_admin),
    db: Session = Depends(get_db),
):
    """Meldung abschließen. Der Begründungstext geht wörtlich an den Melder
    (Art. 16 Abs. 5 DSA), die Meldung verschwindet aus der offenen Liste und
    bleibt als Nachweis in der Datenbank."""
    report = db.query(Report).filter(Report.id == report_id).first()
    if not report:
        raise HTTPException(404, "Meldung nicht gefunden.")
    if report.dismissed_at is not None:
        raise HTTPException(409, "Diese Meldung wurde bereits entschieden.")
    report.dismissed_at = utcnow()
    report.outcome = payload.outcome
    report.decision_note = payload.decision_note
    db.commit()
    reporter = db.query(User).filter(User.id == report.reporter_id).first()
    if reporter:
        mailer.send_report_decision(
            reporter.email,
            report.reference,
            _outcome_label(report.outcome, reporter.language),
            report.decision_note,
            reporter.language,
            name=reporter.name,
        )
    return {
        "decided": True,
        "reference": report.reference,
        "outcome": report.outcome,
    }
