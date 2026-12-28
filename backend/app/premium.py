"""FLEXR Premium - Grenzen fuer Standardnutzer und ihre Durchsetzung.

Das Geschaeftsmodell seit dem 10.09.2026: **Die Plattform ist dauerhaft
kostenlos.** Registrieren, Profile sehen, liken, matchen, schreiben - all das
kostet nie etwas. Es gibt keine Bezahlwand und keinen Probemonat mehr; ein
Konto wird nie mangels Zahlung ausgesperrt.

Wer mehr will, schliesst FLEXR Premium ab (10 EUR/Monat, jederzeit kuendbar).
Standardnutzer stossen dafuer an drei Grenzen (Zahlen in ``config.py``):

* ``free_daily_likes``  - Likes je rollierendem 24-Stunden-Fenster
* ``free_open_chats``   - gleichzeitig laufende Unterhaltungen
* ``free_max_radius_km``- Suchumkreis (bis 31.12.2026 ausgesetzt, siehe
  ``radius_boost_active``: Startboost fuer die Plattform)

Dazu drei Funktionen, die es nur mit Premium gibt: eingehende Likes sehen, den
letzten Swipe zuruecknehmen und das Premium-Abzeichen im Profil.

**Alle Grenzen haengen an ``settings.premium_enabled``.** Solange der Schalter
aus ist, ist fuer jeden alles unbegrenzt - die Funktionen hier geben dann
durchweg "erlaubt" zurueck. Das ist der einzige Hebel; es gibt bewusst keinen
zweiten Ort, an dem sich das Verhalten unterscheidet.

Seit 17.09.2026 steht der Schalter scharf. Er gilt fuer **jedes Konto
gleichermassen**, unabhaengig davon, ob gerade der Browser oder eine App
anfragt: Die Grenzen haengen am Konto, nicht am Geraet - sonst hebt man sie
auf, indem man sich abwechselnd hier und dort anmeldet. Vom Client haengt nur
ab, ob ihm ein Abschluss angeboten werden darf (``clients.py``) und wie die
Meldung beim Anstossen an eine Grenze formuliert ist.

Warum die Zaehlungen hier stehen und nicht im jeweiligen Router: Die
Oberflaeche muss dieselben Zahlen anzeigen, die der Server durchsetzt
(GET /api/billing/status liefert sie mit). Zwei Zaehlungen an zwei Orten
laufen genau so lange synchron, bis jemand eine davon anfasst.
"""

from datetime import date, datetime, timedelta, timezone
from zoneinfo import ZoneInfo

from fastapi import HTTPException, Request, status
from sqlalchemy import and_, exists, func, or_
from sqlalchemy.orm import Session

from . import clients
from .config import settings
from .models import Block, Match, Message, Swipe, User
from .timeutil import utcnow

# Das Like-Fenster laeuft rollierend ab dem ersten Like, nicht ab Mitternacht.
# Ein Kalendertag waere fuer eine App, die abends nach dem Training benutzt
# wird, die schlechtere Wahl: Der Zaehler springt dann mitten in der Nutzung
# auf null zurueck oder eben gerade nicht, je nach Zeitzone des Servers.
LIKE_WINDOW = timedelta(hours=24)

# Zeitzone des Startboost-Stichtags (siehe radius_boost_active).
_VIENNA = ZoneInfo("Europe/Vienna")


def feature_locked(user: User) -> bool:
    """Ist eine reine Premium-Funktion fuer dieses Konto gesperrt?

    Gemeint sind die drei Funktionen ohne Zaehler - eingehende Likes sehen und
    den letzten Swipe zuruecknehmen (das Abzeichen haengt direkt an
    ``is_premium``). Bei ausgeschaltetem Schalter ist nichts gesperrt: ``User
    .is_premium`` ist dann fuer *jeden* falsch, und wer nur darauf prueft,
    sperrt in der Beta die ganze Nutzerschaft aus - genau das, was der
    Modulkopf ausschliesst.
    """
    return settings.premium_enabled and not user.is_premium


# ---------------------------------------------------------------------------
# Likes
# ---------------------------------------------------------------------------

def likes_used(db: Session, user: User, now: datetime | None = None) -> int:
    """Wie viele Likes dieser Nutzer im laufenden 24-Stunden-Fenster gesetzt hat."""
    current = now or utcnow()
    return (
        db.query(func.count(Swipe.id))
        .filter(
            Swipe.from_user_id == user.id,
            Swipe.action == "like",
            Swipe.created_at >= current - LIKE_WINDOW,
        )
        .scalar()
        or 0
    )


def likes_remaining(db: Session, user: User, now: datetime | None = None) -> int | None:
    """Verbleibende Likes, oder ``None`` fuer "unbegrenzt".

    ``None`` statt einer sehr grossen Zahl, damit die Oberflaeche den
    Unterschied zwischen "noch 999" und "ohne Grenze" nicht raten muss.
    """
    if not settings.premium_enabled or user.is_premium:
        return None
    return max(0, settings.free_daily_likes - likes_used(db, user, now))


def next_like_at(db: Session, user: User, now: datetime | None = None) -> datetime | None:
    """Wann der naechste Like wieder frei wird (aeltester Like im Fenster + 24 h).

    Nur gefuellt, wenn das Kontingent gerade aufgebraucht ist - sonst gibt es
    nichts abzuwarten.
    """
    current = now or utcnow()
    if likes_remaining(db, user, current) != 0:
        return None
    oldest = (
        db.query(func.min(Swipe.created_at))
        .filter(
            Swipe.from_user_id == user.id,
            Swipe.action == "like",
            Swipe.created_at >= current - LIKE_WINDOW,
        )
        .scalar()
    )
    return oldest + LIKE_WINDOW if oldest else None


def ensure_like_allowed(db: Session, user: User, request: Request | None = None) -> None:
    """Wirft 403, wenn das Like-Kontingent aufgebraucht ist.

    Bewusst **403 und nicht 402**: 402 hiess frueher "Probemonat abgelaufen,
    Konto gesperrt" und schickte die Clients auf die Bezahlwand, die es nicht
    mehr gibt. Ein erschoepftes Like-Kontingent ist kein gesperrtes Konto -
    alles andere funktioniert weiter.

    ``request`` dient allein dem Wortlaut: In einer App darf die Meldung nicht
    zum Abschluss auffordern (siehe ``clients.py``), sie nennt dort nur die
    Grenze und wann es weitergeht.
    """
    remaining = likes_remaining(db, user)
    if remaining is None or remaining > 0:
        return
    frei_ab = next_like_at(db, user)
    kern = f"Du hast deine {settings.free_daily_likes} Likes für heute aufgebraucht."
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={
            "code": "like_limit_reached",
            "limit": settings.free_daily_likes,
            "next_like_at": frei_ab.isoformat() if frei_ab else None,
            "message": (
                f"{kern} In ein paar Stunden geht es weiter."
                if clients.is_store_app(request)
                else (
                    f"{kern} Mit FLEXR Premium likest du ohne Grenze - "
                    "sonst geht es in ein paar Stunden weiter."
                )
            ),
        },
    )


# ---------------------------------------------------------------------------
# Offene Unterhaltungen
# ---------------------------------------------------------------------------

def _match_ids_with_own_messages(db: Session, user: User) -> set[str]:
    """Matches, in denen dieser Nutzer schon mindestens einmal geschrieben hat.

    Das ist die Definition von "offene Unterhaltung": Ein Match, das nur
    entstanden ist, zaehlt nicht - erst wer schreibt, belegt einen Platz. Ein
    Standardnutzer sammelt also beliebig viele Matches an und entscheidet
    selbst, mit wem er die drei Plaetze belegt.
    """
    return {
        row.match_id
        for row in db.query(Message.match_id)
        .filter(Message.sender_id == user.id, Message.match_id.isnot(None))
        .distinct()
    }


def open_chats_used(db: Session, user: User) -> int:
    """Wie viele der eigenen Unterhaltungen noch bestehen **und sichtbar sind**.

    Aufgeloeste Matches zaehlen nicht mehr mit: Beim Aufloesen verschwindet der
    Match-Datensatz, der Platz wird also von selbst frei.

    Seit 28.12.2026 zaehlen auch die nicht mehr, die GET /api/matches
    ausblendet: Gegenseite gesperrt, geloescht (30 Tage Karenz) oder in einer
    der beiden Richtungen blockiert. Das Match besteht dort weiter, taucht aber
    in keiner Liste auf - es belegte einen der drei Plaetze, und der Rat "Loese
    ein Match auf" liess sich nicht befolgen.
    """
    eigene = _match_ids_with_own_messages(db, user)
    if not eigene:
        return 0
    return (
        db.query(func.count(Match.id))
        .join(
            User,
            or_(
                and_(Match.user_a_id == user.id, User.id == Match.user_b_id),
                and_(Match.user_b_id == user.id, User.id == Match.user_a_id),
            ),
        )
        .filter(
            Match.id.in_(eigene),
            User.deleted_at.is_(None),
            User.is_banned.is_(False),
            ~exists().where(
                or_(
                    and_(Block.blocker_id == user.id, Block.blocked_id == User.id),
                    and_(Block.blocker_id == User.id, Block.blocked_id == user.id),
                )
            ),
        )
        .scalar()
        or 0
    )


def open_chats_remaining(db: Session, user: User) -> int | None:
    """Freie Chat-Plaetze, oder ``None`` fuer "unbegrenzt"."""
    if not settings.premium_enabled or user.is_premium:
        return None
    return max(0, settings.free_open_chats - open_chats_used(db, user))


def ensure_chat_allowed(
    db: Session, user: User, match_id: str, request: Request | None = None
) -> None:
    """Wirft 403, wenn eine **neue** Unterhaltung keinen Platz mehr haette.

    In einer bereits begonnenen Unterhaltung ist die Nachrichtenzahl nicht
    begrenzt - die Grenze steht am Anfang eines Gespraechs, nicht mittendrin.
    Jemandem beim dreissigsten Satz das Wort abzuschneiden waere die
    unfreundlichere Variante derselben Grenze.

    Zu ``request`` siehe ``ensure_like_allowed()``.
    """
    if not settings.premium_enabled or user.is_premium:
        return
    if match_id in _match_ids_with_own_messages(db, user):
        return  # laeuft schon, belegt seinen Platz bereits
    # Dieselbe Zaehlung, die auch die Oberflaeche anzeigt (open_chats_remaining).
    if open_chats_used(db, user) < settings.free_open_chats:
        return
    raise HTTPException(
        status_code=status.HTTP_403_FORBIDDEN,
        detail={
            "code": "chat_limit_reached",
            "limit": settings.free_open_chats,
            "message": (
                (
                    f"Du hast {settings.free_open_chats} Unterhaltungen offen - "
                    "mehr gehen gleichzeitig nicht. Löse ein Match auf, dann "
                    "wird ein Platz frei."
                )
                if clients.is_store_app(request)
                else (
                    f"Du hast {settings.free_open_chats} Unterhaltungen offen - "
                    "mehr gehen ohne FLEXR Premium nicht gleichzeitig. Löse ein "
                    "Match auf oder hol dir Premium für unbegrenzt viele Chats."
                )
            ),
        },
    )


# ---------------------------------------------------------------------------
# Suchumkreis
# ---------------------------------------------------------------------------

def radius_boost_active(now: datetime | None = None) -> bool:
    """Laeuft gerade der Startboost (voller Umkreis auch ohne Premium)?

    Der Stichtag ist ein Kalendertag in Europe/Vienna, nicht in UTC: Sonst
    endete der Boost in der Silvesternacht schon um 01:00 Ortszeit statt um
    Mitternacht. ``now`` ist naives UTC wie ueberall (timeutil.utcnow).
    """
    if settings.radius_free_for_all:
        return True
    current = (now or utcnow()).replace(tzinfo=timezone.utc)
    return current.astimezone(_VIENNA).date() <= settings.radius_boost_last_day


def radius_boost_last_day(user: User, now: datetime | None = None) -> date | None:
    """Letzter Boost-Tag - nur fuer Konten, denen der Boost etwas bringt.

    ``None`` fuer Premium-Konten, bei ausgeschaltetem Schalter und nach dem
    Stichtag: Dann gibt es keinen Hinweis zu zeigen. Die Oberflaeche zeigt den
    Hinweis genau dann, wenn hier ein Datum steht.
    """
    if settings.radius_free_for_all:
        return None  # unbefristet - es gibt kein Datum zu nennen (radius_free_for_all)
    if settings.premium_enabled and not user.is_premium and radius_boost_active(now):
        return settings.radius_boost_last_day
    return None


def radius_free_for_all(user: User) -> bool:
    """Ist der volle Umkreis gerade unbefristet für alle frei - und bringt das
    diesem Konto etwas (kein Premium, Premium-Schalter an)?"""
    return bool(settings.radius_free_for_all and settings.premium_enabled and not user.is_premium)


def max_radius_km(user: User, now: datetime | None = None) -> int:
    """Groesster Umkreis, den dieses Konto einstellen darf.

    Waehrend des Startboosts (``settings.radius_boost_last_day``) fuer jedes
    Konto der volle Regler. Danach wieder ``free_max_radius_km`` - auch fuer
    Konten, die im Boost mehr gespeichert haben: Die Suche kappt bei jedem
    Aufruf (swipes.py), das Speichern ebenfalls (profiles.py). Genau so lief
    schon das Scharfschalten von Premium am 17.09.2026.
    """
    from .schemas import MAX_SEARCH_RADIUS_KM

    if not settings.premium_enabled or user.is_premium or radius_boost_active(now):
        return MAX_SEARCH_RADIUS_KM
    return settings.free_max_radius_km


def clamp_radius(user: User, radius_km: int) -> int:
    """Kappt einen Umkreiswunsch auf das Erlaubte.

    Bewusst kappen statt ablehnen: Wer Premium kuendigt, hat unter Umstaenden
    1100 km eingestellt. Ein Fehler bei jedem spaeteren Speichern des Profils
    waere eine Sackgasse - stillschweigend auf 50 km zurueckzugehen ist das,
    was der Nutzer ohnehin tun muesste. Beim aktiven Verstellen faengt die
    Oberflaeche den Fall vorher ab und erklaert ihn.
    """
    return min(radius_km, max_radius_km(user))
