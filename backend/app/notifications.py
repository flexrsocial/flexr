"""Zustellung der Aktivitäts-Benachrichtigungen über beide Kanäle.

Vier Anlässe, zwei Kanäle: neues Match, wartende Profile im Suchradius,
Inaktivität und offene Likes ohne Match - jeweils als E-Mail und als
App-Benachrichtigung. Beide Kanäle laufen bewusst durch dieselbe Funktion,
damit ein Anlass nicht auf einem Kanal anders entschieden wird als auf dem
anderen.

Warum der Push-Teil hier und nicht im Client entschieden wird: Zugestellt wird
sofort über FCM/APNs/Web Push (push.send_activity), und was kein Gerät annimmt,
holen die Apps per Hintergrundabgleich ab (siehe models.PushNotification). Läge die Regel im Client, müssten Android und
iOS die Schalterlogik doppelt nachbauen und ein abgeschalteter Kanal wäre erst
nach dem nächsten App-Update wirksam.
"""

from datetime import datetime, timedelta
from hashlib import sha256

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from . import mailer
from .message_texts import t
from .email_notifications import send_once
from .models import NotificationTopic, PushNotification, User
from .timeutil import utcnow

# Welcher Schalter gilt für welchen Anlass. Ein Anlass ohne Eintrag würde
# ungefragt zugestellt - deshalb steht die Zuordnung an einer Stelle und wird
# unten konsequent nachgeschlagen.
_EMAIL_FLAG = {
    NotificationTopic.new_match: "notify_match_email",
    NotificationTopic.queue_waiting: "notify_queue_email",
    NotificationTopic.inactivity: "notify_inactive_email",
    NotificationTopic.pending_likes: "notify_pending_likes_email",
}
_PUSH_FLAG = {
    NotificationTopic.new_match: "notify_match_push",
    NotificationTopic.queue_waiting: "notify_queue_push",
    NotificationTopic.inactivity: "notify_inactive_push",
    NotificationTopic.pending_likes: "notify_pending_likes_push",
}


def wants_email(user: User, topic: NotificationTopic) -> bool:
    return bool(getattr(user, _EMAIL_FLAG[topic]))


def wants_push(user: User, topic: NotificationTopic) -> bool:
    return bool(getattr(user, _PUSH_FLAG[topic]))


def is_reachable(user: User) -> bool:
    """Konten, die grundsätzlich keine Werbe- oder Aktivitätspost bekommen.

    Gelöschte und gesperrte Konten sowie solche mit unbestätigter Adresse sind
    ausgenommen - dieselbe Bedingung, die auch die Abo-Mails in email_jobs.py
    anlegen.
    """
    return (
        user.deleted_at is None
        and not user.is_banned
        and user.email_verified_at is not None
    )


def queue_push(
    db: Session,
    user: User,
    topic: NotificationTopic,
    title: str,
    body: str,
    dedupe_key: str,
    target: str | None = None,
    push_to_apps: bool = True,
) -> bool:
    """Legt eine App-Benachrichtigung ins Zustellfach.

    Gibt True zurück, wenn dadurch etwas Neues entstanden ist. Ein bereits
    vorhandener dedupe_key ist kein Fehler, sondern der Normalfall bei
    wiederholten Jobläufen - dann passiert schlicht nichts.
    """
    if not is_reachable(user) or not wants_push(user, topic):
        return False

    # Wie bei den E-Mails nur den Hash speichern: der Klarschlüssel enthält die
    # Nutzer-ID und hätte in einer Zustellhistorie nichts verloren.
    stored_key = sha256(dedupe_key.encode("utf-8")).hexdigest()
    if db.query(PushNotification).filter(PushNotification.dedupe_key == stored_key).first():
        return False

    eintrag = PushNotification(
        user_id=user.id,
        topic=topic,
        title=title,
        body=body,
        target=target,
        dedupe_key=stored_key,
    )
    db.add(eintrag)
    try:
        db.commit()
    except IntegrityError:
        # Paralleler Lauf war schneller - derselbe Anlass, nichts zu tun.
        db.rollback()
        return False
    # Sofort zustellen. Das Fach selbst ist nur der Rückfall für Geräte ohne
    # Push (siehe push.send_activity).
    from . import push

    push.send_activity(db, user, eintrag.id, title, body, target, apps=push_to_apps)
    return True


def send_email_once(
    db: Session,
    user: User,
    topic: NotificationTopic,
    dedupe_key: str,
    sender,
) -> bool:
    """E-Mail-Hälfte eines Anlasses - Schalter und Idempotenz in einem Schritt."""
    if not is_reachable(user) or not wants_email(user, topic):
        return False
    return send_once(db, dedupe_key, topic.value, sender)


# --- Die drei Anlässe ------------------------------------------------------

def notify_new_match(
    db: Session, user: User, match_name: str, match_id: str, *, push_to_apps: bool = True
) -> None:
    """Beide Seiten eines frischen Matches benachrichtigen.

    Der Schlüssel hängt an der Match-ID, nicht am Zeitpunkt: ein zweiter Swipe
    auf dasselbe Profil erzeugt kein zweites Match und darf auch keine zweite
    Nachricht auslösen.
    """
    key = f"match:{match_id}:{user.id}"
    queue_push(
        db, user, NotificationTopic.new_match,
        title=t("push.match.title", user.language),
        body=t("push.match.body", user.language, other=match_name),
        dedupe_key=key,
        target="matches",
        push_to_apps=push_to_apps,
    )
    send_email_once(
        db, user, NotificationTopic.new_match, key,
        lambda: mailer.send_new_match(user.email, user.name, match_name, user.language),
    )


def notify_queue_waiting(db: Session, user: User, count: int, period_key: str) -> None:
    """Wartende Profile im Suchradius.

    period_key hält die Nachricht auf höchstens eine pro Zeitraum - ohne ihn
    würde jeder Joblauf erneut zustellen, solange das Deck gefüllt bleibt.
    """
    key = f"queue:{user.id}:{period_key}"
    queue_push(
        db, user, NotificationTopic.queue_waiting,
        title=t("push.queue.title", user.language, count=count),
        body=t("push.queue.body", user.language),
        dedupe_key=key,
        target="swipe",
    )
    send_email_once(
        db, user, NotificationTopic.queue_waiting, key,
        lambda: mailer.send_queue_waiting(user.email, user.name, count, user.language),
    )


def notify_inactivity(db: Session, user: User, days: int, period_key: str) -> None:
    key = f"inactive:{user.id}:{period_key}"
    queue_push(
        db, user, NotificationTopic.inactivity,
        title=t("push.inactive.title", user.language),
        body=t("push.inactive.body", user.language, days=days),
        dedupe_key=key,
        target="swipe",
    )
    send_email_once(
        db, user, NotificationTopic.inactivity, key,
        lambda: mailer.send_inactivity_reminder(user.email, user.name, days, user.language),
    )


def notify_pending_likes(db: Session, user: User, count: int, period_key: str) -> None:
    """Offene Likes ohne Match - höchstens einmal pro Woche.

    period_key ist der ISO-Wochenschlüssel (siehe email_jobs.py): hält die
    Nachricht auf höchstens eine pro Kalenderwoche, unabhängig davon, wie oft
    der tägliche Job in dieser Woche noch läuft.
    """
    key = f"pending_likes:{user.id}:{period_key}"
    body = t(
        "push.likes.body.one" if count == 1 else "push.likes.body.many",
        user.language, count=count,
    )
    queue_push(
        db, user, NotificationTopic.pending_likes,
        title=t("push.likes.title", user.language),
        body=body,
        dedupe_key=key,
        target="swipe",
    )
    send_email_once(
        db, user, NotificationTopic.pending_likes, key,
        lambda: mailer.send_pending_likes(user.email, user.name, count, user.language),
    )


# Älter wird eine App-Benachrichtigung nicht ausgeliefert. Abgeholt wird
# sie im Hintergrund alle 15 Minuten bis wenige Stunden; was eine Woche liegt,
# ist kein Anlass mehr, sondern Altlast.
PENDING_MAX_AGE = timedelta(days=7)


def pending_for(db: Session, user: User, limit: int = 20) -> list[PushNotification]:
    """Was die App jetzt noch anzeigen soll - die jüngsten, aufsteigend.

    Nur, was seit dem letzten Besuch entstanden ist: Wer seither in FLEXR war
    (``last_active_at``, Hintergrundabrufe zählen nicht), hat Match, Deck und
    Likes gesehen. Bis zum 14.10.2026 kamen die ältesten 20 ohne jede
    Altersgrenze - wer nur die Web-App nutzte und dann die Android-App
    installierte oder die Mitteilungs-Berechtigung nachträglich erteilte,
    bekam einen Schwall wochenalter Meldungen, darunter "Du warst 12 Tage
    nicht in FLEXR" mitten in der Nutzung.
    """
    seit = utcnow() - PENDING_MAX_AGE
    if user.last_active_at is not None and user.last_active_at > seit:
        seit = user.last_active_at
    juengste = (
        db.query(PushNotification)
        .filter(
            PushNotification.user_id == user.id,
            PushNotification.delivered_at.is_(None),
            PushNotification.created_at > seit,
        )
        .order_by(PushNotification.created_at.desc())
        .limit(limit)
        .all()
    )
    return list(reversed(juengste))


def mark_delivered(db: Session, user_id: str, ids: list[str]) -> int:
    if not ids:
        return 0
    now = utcnow()
    changed = (
        db.query(PushNotification)
        .filter(
            PushNotification.user_id == user_id,
            PushNotification.id.in_(ids),
            PushNotification.delivered_at.is_(None),
        )
        .update({PushNotification.delivered_at: now}, synchronize_session=False)
    )
    db.commit()
    return changed
