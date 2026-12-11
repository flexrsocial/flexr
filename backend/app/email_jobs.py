"""Taegliche transaktionale E-Mails, fuer die Stripe kein Ereignis erzeugt."""

from datetime import datetime, timedelta, timezone

from sqlalchemy import func
from sqlalchemy.orm import Session

from . import consents, mailer, notifications, promo
from . import verification_deadline as frist
from .database import SessionLocal
from .email_notifications import send_once, sent_at
from .models import MIN_PHOTOS, Block, Report, Swipe, User, VerificationStatus
from .verification_service import (
    ORPHAN_RETENTION_DAYS,
    account_visible_condition,
    decision_is_binding,
    latest_request,
    next_step_for,
)

# Ab wie vielen wartenden Profilen im Suchradius benachrichtigt wird.
QUEUE_THRESHOLD = 3

# Nach wie vielen Tagen ohne Vordergrund-Nutzung die Erinnerung fällig wird.
INACTIVITY_DAYS = 7

# Bis wann sie nachgeholt wird, falls der Job ein paar Tage ausfällt. Wer
# länger weg ist, bekommt keine mehr - die eine ist dann längst verschickt.
INACTIVITY_LAST_DAY = 14

# Wochentag (Montag = 0), an dem die "offene Likes"-Mail läuft - einmal
# wöchentlich statt bei jedem täglichen Joblauf.
PENDING_LIKES_WEEKDAY = 0

# Erinnerung an eine angefangene Prüfung: fällig, wenn so lange nichts mehr
# passiert ist. Der Job läuft einmal am Tag um 9 Uhr (deploy/
# flexr-email-jobs.timer) - mit glatten 24 Stunden bekäme, wer um 10 Uhr
# hängen bleibt, die Erinnerung erst nach 47 Stunden. 20 Stunden heißt: am
# nächsten Morgen, sofern es bis etwa 13 Uhr war.
VERIFICATION_REMINDER_AFTER = timedelta(hours=20)

# Zweite Erinnerung beim Ausweis: fünf Tage nach der ersten. Etwas darunter,
# weil der Tagesjob nicht sekundengenau läuft - mit glatten fünf Tagen fiele
# sie um ein paar Sekunden durchs Raster und käme erst einen Tag später.
ID_SECOND_REMINDER_AFTER = timedelta(days=4, hours=20)

# Danach nicht mehr: Nach dieser Frist räumt cleanup.py die verwaisten
# Prüfaufnahmen weg, und wer zwei Wochen nicht weitergemacht hat, wird durch
# eine weitere Mail nicht zurückgewonnen.
VERIFICATION_REMINDER_LAST_DAY = ORPHAN_RETENTION_DAYS

# Folge "Fotos da, Prüfung nie begonnen" (seit 11.12.2026): Hier brechen die
# meisten Registrierungen ab - am 11.12.2026 zehn von 32 Konten. Drei Mails:
# Mail 1 am nächsten Morgen (VERIFICATION_REMINDER_AFTER), Mail 2 zwei Tage
# nach Mail 1 (Tag 3), Mail 3 eine Woche nach Mail 2 (Tag 10). So fällt keine
# auf die Tage der Löschwarnungen (Tag 7, 14, 21, 28 - run_deletion_warnings),
# und es kommen nie zwei Mails an zwei Tagen hintereinander. Die Abstände
# liegen etwas unter vollen Tagen, weil der Tagesjob nicht sekundengenau läuft
# (wie ID_SECOND_REMINDER_AFTER).
NUDGE_GAP_BEFORE: dict[int, timedelta] = {
    2: timedelta(days=1, hours=20),
    3: timedelta(days=6, hours=20),
}
NUDGE_KINDS = {1: "verification_reminder", 2: "verification_nudge_2", 3: "verification_nudge_3"}


def _utc_naive(value: datetime) -> datetime:
    return value.astimezone(timezone.utc).replace(tzinfo=None)


def run_due_email_jobs(db: Session, now: datetime | None = None) -> dict[str, int]:
    """Versendet Faelliges und gibt nur aggregierte Zaehler zurueck."""
    current = now or datetime.now(timezone.utc).replace(tzinfo=None)

    # Die beiden Probemonats-Mails ("laeuft in 3 Tagen ab" / "ist abgelaufen")
    # sind am 10.09.2026 ersatzlos entfallen: Es gibt keinen Probemonat mehr,
    # weil die Plattform dauerhaft kostenlos ist. Eine Mail ueber das Ende
    # eines Zeitraums, nach dem sich nichts aendert, waere blanke Verunsicherung
    # - und die Zaehler dazu haetten nie wieder etwas gezaehlt.
    #
    # Die Zaehler bleiben mit 0 in der Antwort stehen, damit der Aufrufer
    # (scripts/, Admin-Ansicht) unveraendert weiterlaeuft.
    result: dict[str, int] = {"trial_ending_sent": 0, "trial_ended_sent": 0, "failed": 0}
    result.update(run_activity_notifications(db, current))
    warned: set[str] = set()
    result.update(run_deletion_warnings(db, current, warned))
    result.update(run_verification_reminders(db, current, skip=warned))
    result.update(run_promo_ending_mails(db, current))
    return result


# Hinweis vor dem Ende des geschenkten Premiums (app/promo.py): so viele Tage
# vorher, damit niemand von den wiederkehrenden Grenzen überrascht wird.
PROMO_ENDING_NOTICE = timedelta(days=7)


def run_promo_ending_mails(db: Session, current: datetime) -> dict[str, int]:
    """Eine Mail je Konto, eine Woche bevor das geschenkte Premium endet.

    Nicht an Konten, die inzwischen ein Kauf-Abo haben (dann ändert sich für
    sie nichts) oder deren Adresse unbestätigt ist.
    """
    result = {"promo_ending_mailed": 0}
    candidates = (
        db.query(User)
        .filter(
            User.deleted_at.is_(None),
            User.is_banned.is_(False),
            User.email_verified_at.isnot(None),
            User.promo_premium_until.isnot(None),
            User.promo_premium_until > current,
            User.promo_premium_until <= current + PROMO_ENDING_NOTICE,
        )
        .all()
    )
    for user in candidates:
        if user.is_subscribed or user.has_store_premium:
            continue
        key = f"promo_ende:{user.id}:{user.promo_premium_until.isoformat()}"
        if sent_at(db, key) is not None:
            continue
        ende = user.promo_premium_until.date()

        def senden(user=user, ende=ende) -> bool:
            return mailer.send_promo_ending(user.email, user.name, ende, user.language)

        if send_once(db, key, "promo_premium_ending", senden) and sent_at(db, key):
            result["promo_ending_mailed"] += 1
    return result


def run_deletion_warnings(
    db: Session, current: datetime, warned: set[str] | None = None
) -> dict[str, int]:
    """Wöchentliche Mail mit dem Löschdatum an Konten ohne eingereichten Ausweis.

    Regel und Fristbeginn: verification_deadline. Eine Mail je Woche der
    Frist (Schlüssel: Konto, Fristbeginn, Wochennummer) - fällt der Job ein
    paar Tage aus, geht nur die aktuelle Woche raus, nicht alle verpassten.

    Nur an bestätigte Adressen (wie notifications.is_reachable): Bei einer
    unbestätigten könnte ein Tippfehler die Mail zu einer fremden Person
    schicken. Gelöscht werden solche Konten trotzdem.

    ``warned`` sammelt die IDs der heute Angeschriebenen, damit
    run_verification_reminders ihnen nicht am selben Morgen eine zweite Mail
    schickt.
    """
    result = {"deletion_warned": 0}
    candidates = frist.subject_accounts(db).filter(User.email_verified_at.isnot(None)).all()
    for user in candidates:
        if not frist.required_since_registration(user):
            continue  # Prüfung nachträglich verlangt - fällt nicht unter die Frist
        start = frist.deadline_start(db, user)
        number = frist.warning_number(start, current)
        if number is None:
            continue
        key = f"loeschfrist:{user.id}:{start.isoformat()}:{number}"
        if sent_at(db, key) is not None:
            continue
        datum = frist.deletion_date(start)

        def senden(user=user, datum=datum) -> bool:
            return mailer.send_deletion_warning(user.email, user.name, datum, user.language)

        if send_once(db, key, "verification_deletion_warning", senden) and sent_at(db, key):
            result["deletion_warned"] += 1
            if warned is not None:
                warned.add(user.id)
    return result


def run_activity_notifications(db: Session, current: datetime) -> dict[str, int]:
    """Wartende Profile, Inaktivität und offene Likes - E-Mail und App.

    Wartende Profile und Inaktivität kommen einmal je Abwesenheit: Der
    Schlüssel ist der letzte Besuch, er ändert sich erst, wenn jemand
    zurückkommt. Offene Likes hängen an einem Wochenschlüssel, siehe
    PENDING_LIKES_WEEKDAY unten.
    """
    # Wiener Kalenderwoche als Sperrschlüssel der Like-Nachricht, damit die
    # UTC-Grenze keine Woche doppelt zählt.
    local_date = current.replace(tzinfo=timezone.utc).astimezone(mailer.VIENNA).date()
    iso_year, iso_week, _ = local_date.isocalendar()
    week_key = f"{iso_year}-W{iso_week:02d}"
    result = {"queue_notified": 0, "inactivity_notified": 0, "pending_likes_notified": 0}

    candidates = (
        db.query(User)
        .filter(
            User.deleted_at.is_(None),
            User.is_banned.is_(False),
            User.email_verified_at.isnot(None),
            # Noch nicht freigeschaltete Konten haben weder Deck noch Likes,
            # und "Lange nicht gesehen, neue Profile warten" führte sie nur
            # auf den Prüfbildschirm. Sie bekommen stattdessen die Erinnerung
            # an den fehlenden Schritt (run_verification_reminders).
            account_visible_condition(),
        )
        .all()
    )

    inactive_before = current - timedelta(days=INACTIVITY_DAYS)

    for user in candidates:
        # Wer gerade ohnehin in der App ist, braucht keine Erinnerung. Die
        # Inaktivitätsmail zuerst prüfen: sie schließt Deck- und Like-Nachricht
        # aus, sonst bekäme ein Rückkehrer mehrere Nachrichten am selben Tag.
        reference = user.last_active_at or user.created_at
        if reference is not None and reference <= inactive_before:
            # Eine Erinnerung je Abwesenheit, nicht eine pro Tag. Bis zum
            # 14.10.2026 hing sie am Tagesschlüssel - wer weg blieb, bekam ab
            # dem siebten Tag jeden Morgen dieselbe Mail samt Push, in der
            # Produktion täglich rund ein Dutzend Konten, eines 30 Tage lang.
            if reference > current - timedelta(days=INACTIVITY_LAST_DAY):
                days = max(INACTIVITY_DAYS, (current - reference).days)
                notifications.notify_inactivity(db, user, days, reference.isoformat())
                result["inactivity_notified"] += 1
            continue

        if reference is not None and (
            notifications.wants_email(user, notifications.NotificationTopic.queue_waiting)
            or notifications.wants_push(user, notifications.NotificationTopic.queue_waiting)
        ):
            # "Neu" heißt: freigeschaltet seit dem letzten Besuch. Bis zum
            # 14.10.2026 zählte jedes noch nicht beswipte Profil, unter
            # Tagesschlüssel - wer drei Profile liegen ließ, las jeden Morgen
            # "3 neue Profile", in der Produktion ein Konto 26 Tage am Stück.
            waiting = _new_waiting_count(db, user, reference)
            if waiting >= QUEUE_THRESHOLD:
                notifications.notify_queue_waiting(db, user, waiting, reference.isoformat())
                result["queue_notified"] += 1

        # Nur einmal pro Woche prüfen, nicht bei jedem täglichen Joblauf -
        # der Wochenschlüssel wäre zwar ohnehin idempotent, aber ohne die
        # Tagesbedingung würde trotzdem jeden Tag umsonst gezählt.
        if local_date.weekday() == PENDING_LIKES_WEEKDAY and (
            notifications.wants_email(user, notifications.NotificationTopic.pending_likes)
            or notifications.wants_push(user, notifications.NotificationTopic.pending_likes)
        ):
            pending = _pending_likes_count(db, user)
            if pending >= 1:
                notifications.notify_pending_likes(db, user, pending, week_key)
                result["pending_likes_notified"] += 1

    return result


def run_verification_reminders(
    db: Session, current: datetime, skip: set[str] | None = None
) -> dict[str, int]:
    """Erinnert an eine angefangene Alters- und Identitätsprüfung.

    Anlass (31.10.2026): Zwei neue Konten hatten Profilfotos und Selfie, aber
    nie einen Ausweis hochgeladen - und nichts holte sie zurück, denn alle
    übrigen Mails setzen ein freigeschaltetes Konto voraus.

    Eine Erinnerung je Schritt: Der Schlüssel enthält Vorgang, Status und den
    fehlenden Schritt. Wer danach weiterkommt (Selfie gemacht, Fotos ergänzt,
    Neu-Upload angefordert), steht vor einem neuen Schritt und wird dort noch
    einmal erinnert.

    Nur beim Ausweis kommt fünf Tage später eine zweite Mail, die erklärt,
    wozu wir ihn brauchen. Anlass (06.11.2026): Die drei Konten, denen der
    Ausweis fehlte, hatten die erste Erinnerung bekommen und nichts getan -
    sie blieben ohne weitere Nachricht liegen. Mehr als diese zwei Mails gibt
    es je Schritt nicht.

    Bewusst nur per E-Mail: Eine App-Benachrichtigung bräuchte einen neuen
    Anlass im Postgres-Enum (models.NotificationTopic), und die Web-App am
    iPhone - dort hingen beide Konten - ist ohne Installation auf dem
    Home-Bildschirm per Push gar nicht erreichbar.
    """
    result = {"verification_reminded": 0}
    candidates = (
        db.query(User)
        .filter(
            User.deleted_at.is_(None),
            User.is_banned.is_(False),
            # Ohne bestätigte Adresse geht keine Mail raus (wie
            # notifications.is_reachable) - dafür gibt es den Aktivierungslink.
            User.email_verified_at.isnot(None),
            User.verification_required.is_(True),
            User.activated_at.is_(None),
        )
        .all()
    )
    due_before = current - VERIFICATION_REMINDER_AFTER
    too_old = current - timedelta(days=VERIFICATION_REMINDER_LAST_DAY)

    for user in candidates:
        if skip and user.id in skip:
            continue  # hat heute schon die Mail mit dem Löschdatum bekommen
        reference = user.last_active_at or user.created_at
        if reference is None or reference > due_before or reference <= too_old:
            continue

        req = latest_request(db, user.id)
        if req is not None and req.status == VerificationStatus.submitted:
            continue  # liegt beim Prüfer, der Nutzer hat nichts mehr zu tun
        step_req = req
        if req is not None and req.status in (
            VerificationStatus.approved, VerificationStatus.rejected
        ):
            if decision_is_binding(user, req):
                continue  # abgeschlossen - eine Ablehnung lässt sich nicht wiederholen
            step_req = None  # Prüfung neu angefordert: beginnt beim Selfie
        step = next_step_for(step_req)
        if step not in ("selfie", "document"):
            continue
        missing = max(0, MIN_PHOTOS - len(user.valid_photos))

        key = ":".join([
            "verify_reminder", user.id,
            step_req.id if step_req else "-",
            step_req.status.value if step_req else "none",
            step, "photos" if missing else "ok",
        ])
        if (
            step == "selfie"
            and step_req is req
            and (req is None or req.status == VerificationStatus.in_progress)
            and user.valid_photos
            and frist.required_since_registration(user)
        ):
            if _send_nudge(db, user, current, missing, alter_schluessel=key):
                result["verification_reminded"] += 1
            continue

        versendet = []
        erste_mail = sent_at(db, key)
        if erste_mail is not None and (
            step != "document" or erste_mail > current - ID_SECOND_REMINDER_AFTER
        ):
            continue

        def senden(user=user, step=step, missing=missing, zweite=erste_mail is not None) -> bool:
            if zweite:
                ok = mailer.send_id_second_reminder(
                    user.email, user.name, missing, user.language
                )
            else:
                ok = mailer.send_verification_reminder(
                    user.email, user.name, step, missing, user.language
                )
            if ok:
                versendet.append(True)
            return ok

        # Scheitert der Versand, gibt send_once die Reservierung wieder frei -
        # der nächste Tageslauf versucht es erneut.
        if erste_mail is None:
            send_once(db, key, "verification_reminder", senden)
        else:
            send_once(db, f"{key}:zweite", "verification_reminder_2", senden)
        if versendet:
            result["verification_reminded"] += 1

    return result


def _send_nudge(
    db: Session, user: User, current: datetime, missing: int, alter_schluessel: str
) -> bool:
    """Die nächste fällige Mail der Folge "Fotos da, Prüfung nie begonnen".

    Höchstens eine je Lauf. Die Schlüssel hängen nur am Konto, nicht am
    Vorgang: Wer zwischendurch die Prüfung öffnet, ohne das Selfie zu machen
    (Vorgang in_progress), bekommt die Folge nicht von vorn. Mail 1 gilt auch
    als verschickt, wenn vor dem 11.12.2026 die alte einzelne Erinnerung
    (``alter_schluessel``) rausging.
    """
    keys = {n: f"verify_nudge:{user.id}:{n}" for n in (1, 2, 3)}
    gesendet = {n: sent_at(db, keys[n]) for n in (1, 2, 3)}
    if gesendet[1] is None:
        gesendet[1] = sent_at(db, alter_schluessel)
    faellig = next((n for n in (1, 2, 3) if gesendet[n] is None), None)
    if faellig is None:
        return False
    if faellig > 1 and gesendet[faellig - 1] > current - NUDGE_GAP_BEFORE[faellig]:
        return False

    loeschdatum = None
    if faellig == 3:
        loeschdatum = frist.deletion_date(frist.deadline_start(db, user))

    versendet = []
    promo_laeuft = promo.active(db)

    def senden() -> bool:
        ok = mailer.send_verification_nudge(
            user.email, user.name, faellig, missing, user.language,
            gym=user.gym, deletion_date=loeschdatum, promo=promo_laeuft,
        )
        if ok:
            versendet.append(True)
        return ok

    send_once(db, keys[faellig], NUDGE_KINDS[faellig], senden)
    return bool(versendet)


def _new_waiting_count(db: Session, user: User, since: datetime) -> int:
    """Wie viele Profile im Deck dieses Nutzers seit ``since`` dazukamen.

    Nutzt bewusst dieselbe Funktion wie der Swipe-Endpunkt, damit gemeldete und
    tatsächlich sichtbare Profile nicht auseinanderlaufen. Dazugekommen ist ein
    Profil mit seiner Freischaltung (Altkonten ohne Prüfung: Registrierung).
    """
    from .routers.swipes import deck_profiles

    # Frueher stand hier eine Mitgliedschaftspruefung: Ohne aktives Abo lieferte
    # /deck nichts, und eine Mail ueber wartende Profile waere eine Einladung in
    # die Bezahlwand gewesen. Die Bezahlwand gibt es nicht mehr - jedes
    # freigeschaltete Konto sieht sein Deck.
    ids = [p.id for p in deck_profiles(db, user)]
    if not ids:
        return 0
    return (
        db.query(func.count(User.id))
        .filter(User.id.in_(ids), func.coalesce(User.activated_at, User.created_at) > since)
        .scalar()
        or 0
    )


def _pending_likes_count(db: Session, user: User) -> int:
    """Wie viele Mitglieder diesen Nutzer geliked haben, ohne dass er/sie schon
    reagiert hat (weder zurückgeliked noch gepasst).

    Ein Like, das bereits zu einem Match geführt hat, taucht hier nicht auf:
    dann hat der Nutzer selbst schon "like" geswiped, und genau das schließt
    die Zeile über den Anti-Join unten aus. Ein bereits gepasstes Profil
    ebenfalls nicht - das ist eine bereits getroffene Entscheidung, keine
    offene.
    """
    from .routers.swipes import genug_fotos_condition

    swiped_ids = db.query(Swipe.to_user_id).filter(Swipe.from_user_id == user.id)
    # Gesperrte in beide Richtungen: Die Mail darf nichts versprechen, was die
    # App danach nicht zeigt - GET /api/swipes/incoming filtert sie heraus.
    # Ohne diese Bedingung stand in der Mail "1 Person wartet auf dich",
    # während die Liste in der App leer blieb.
    blocked_ids = db.query(Block.blocked_id).filter(Block.blocker_id == user.id)
    blocker_ids = db.query(Block.blocker_id).filter(Block.blocked_id == user.id)
    # Seit 22.10.2026 laesst GET /api/swipes/incoming auch Gemeldete weg
    # (swipes.gemeldete_ids) - die Mail zaehlte sie bis dahin weiter mit.
    reported_ids = db.query(Report.reported_id).filter(Report.reporter_id == user.id)
    return (
        db.query(Swipe)
        .join(User, User.id == Swipe.from_user_id)
        .filter(
            Swipe.to_user_id == user.id,
            Swipe.action == "like",
            # Wie GET /api/swipes/incoming: kein Like einer Person, mit der
            # man das Match aufgeloest hat.
            Swipe.hidden_in_incoming.is_(False),
            ~Swipe.from_user_id.in_(swiped_ids),
            ~Swipe.from_user_id.in_(blocked_ids),
            ~Swipe.from_user_id.in_(blocker_ids),
            ~Swipe.from_user_id.in_(reported_ids),
            User.deleted_at.is_(None),
            User.is_banned.is_(False),
            account_visible_condition(),
            consents.sensitive_data_consent_condition(),
            # Wie GET /api/swipes/incoming: nur wer genug freigegebene Fotos hat.
            genug_fotos_condition(),
            # Und kein Like des Prüfkontos (models.User).
            User.hidden_from_others.is_(False),
        )
        .count()
    )


def main() -> None:
    from . import push

    db = SessionLocal()
    try:
        result = run_due_email_jobs(db)
    finally:
        db.close()
    # Web-Pushes laufen in Daemon-Threads (push.send_web) - ohne dieses Warten
    # endete der Prozess mitten in den letzten Zustellungen.
    result["web_push_unfinished"] = push.wait_for_web_pushes()
    print(result, flush=True)
    if result["failed"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
