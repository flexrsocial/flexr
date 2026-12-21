import logging
from datetime import datetime, timedelta

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Request
from sqlalchemy import and_, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from .. import consents, notifications, premium
from ..database import get_db
from ..geo import haversine_km
from ..gym_geo import coords_for_gym, coords_for_gyms, gym_values_within
from ..models import MIN_PHOTOS, Block, ConsentType, Match, Photo, PhotoStatus, Report, Swipe, User
from ..rate_limit import limiter
from ..schemas import IncomingLikesOut, ProfileOut, RewindResult, SwipeRequest, SwipeResult
from ..security import require_active_membership
from ..verification_service import account_visible_condition
from .profiles import to_public_profile
from ..timeutil import utcnow

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/swipes", tags=["swipes"])

# Wie viele Profile ein Deck höchstens enthält.
DECK_SIZE = 50

# Wie viele Studios pro Abfrage zusammengefasst werden. Klein genug, dass bei
# einem dichten Umkreis nicht das halbe Land geladen wird, groß genug, dass es
# im Normalfall bei einer Abfrage bleibt.
GYM_BATCH_SIZE = 40

# Profile, die so lange nicht mehr aktiv waren, rücken ans Ende des Decks
# (seit 11.12.2026). Anlass: Das meistgelikte Profil war seit drei Monaten
# nicht mehr da - die Likes liefen ins Leere. Ganz ausgeblendet werden sie
# nicht: Bei wenigen Profilen im Umkreis wäre das Deck sonst leer.
DECK_RUHEND_NACH = timedelta(days=60)


def matching_erlaubt(db: Session, user: User) -> bool:
    """Darf fuer dieses Konto ueberhaupt noch gematcht werden?

    Die Art.-9-Einwilligung deckt die Verarbeitung von ``gender`` und
    ``interest`` ab - und das Matching besteht aus nichts anderem. Nach einem
    Widerruf darf es deshalb in **beide** Richtungen nicht mehr stattfinden:
    weder erscheint das Konto in fremden Decks (dafuer sorgt
    ``consents.sensitive_data_consent_condition()`` in den Filtern unten) noch
    bekommt es selbst noch Vorschlaege oder kann swipen.

    Nur die zweite Haelfte fehlte bisher, und damit lief der Widerruf ins
    Leere: Das eigene Deck wurde weiter ueber gender/interest zusammengestellt,
    ein Like erzeugte weiter ein Match. Genau das verspricht die Rueckmeldung
    beim Widerruf (routers/profiles.py) nicht.

    Konten ohne Einwilligungszeile gibt es nicht: Migration 9c4e1a7f2b83 hat
    sie fuer den Bestand nachgetragen. "Keine aktive Zeile" heisst also
    tatsaechlich "widerrufen" und nicht "Altkonto".
    """
    return consents.active(db, user.id, ConsentType.sensitive_data) is not None


WIDERRUFEN_HINWEIS = (
    "Du hast die Einwilligung in die Verarbeitung von Geschlecht und "
    "gesuchtem Geschlecht widerrufen - ohne sie können wir niemanden "
    "vorschlagen und kein Match herstellen. Du kannst sie in den "
    "Einstellungen jederzeit wieder erteilen."
)


def genug_fotos_condition():
    """SQLAlchemy-Bedingung: mindestens MIN_PHOTOS freigegebene Fotos.

    Dieselbe Schwelle fuer alles, was ein Profil anderen zeigt - Deck,
    "Wer dich geliket hat" und die Like-Erinnerung (email_jobs). Sonst
    versprach die Mail Likes, die die App nicht zeigt, oder die Liste zeigte
    Profile, die im Deck nie auftauchen."""
    freigegeben = (
        select(func.count(Photo.id))
        .where(Photo.user_id == User.id, Photo.status == PhotoStatus.approved)
        .correlate(User)
        .scalar_subquery()
    )
    return freigegeben >= MIN_PHOTOS


def gemeldete_ids(db: Session, current_user: User) -> set[str]:
    """Wen dieser Nutzer gemeldet hat.

    Wer jemanden meldet, will ihn nicht als naechste Karte wiedersehen - egal,
    wie die Pruefung ausgeht. Bis 22.10.2026 blieb die Karte nach "Melden" in
    allen drei Clients einfach liegen, und nach dem naechsten Laden stand die
    Person wieder im Deck. Blockieren bleibt der Weg, sich auch gegenseitig
    unsichtbar zu machen; das hier wirkt nur fuer den Melder.
    """
    return {
        row.reported_id
        for row in db.query(Report.reported_id).filter(Report.reporter_id == current_user.id)
    }


@router.get("/deck", response_model=list[ProfileOut])
def get_deck(
    current_user: User = Depends(require_active_membership),
    db: Session = Depends(get_db),
):
    return deck_profiles(db, current_user)


def deck_profiles(db: Session, current_user: User, limit: int = DECK_SIZE) -> list[ProfileOut]:
    """Die Profile, die dieser Nutzer als nächstes zu sehen bekäme.

    Als eigene Funktion, weil der Benachrichtigungsjob dieselbe Frage stellt
    ("wie viele warten gerade?"). Eine zweite, vereinfachte Zählung dort würde
    zwangsläufig von dieser hier abweichen, sobald jemand die Filter anfasst -
    und dann Mails über Profile verschicken, die im Deck gar nicht auftauchen.
    """
    if not matching_erlaubt(db, current_user):
        return []

    already_swiped_ids = [
        row.to_user_id
        for row in db.query(Swipe.to_user_id).filter(Swipe.from_user_id == current_user.id)
    ]
    blocked_ids = {
        row.blocked_id
        for row in db.query(Block.blocked_id).filter(Block.blocker_id == current_user.id)
    }
    blocked_by_ids = {
        row.blocker_id
        for row in db.query(Block.blocker_id).filter(Block.blocked_id == current_user.id)
    }
    excluded_ids = (
        set(already_swiped_ids) | blocked_ids | blocked_by_ids | gemeldete_ids(db, current_user)
    )

    # Umkreissuche rund um das eingetragene Gym - nicht um den Wohnort und
    # nicht um die aktuelle Geräteposition. Wer kein Gym mit auflösbarer
    # Adresse hat (Bestandsprofile mit blankem Gym-Namen), nimmt an der Suche
    # nicht teil: weder sieht er ein Deck noch erscheint er in fremden.
    my_coords = coords_for_gym(db, current_user.gym)
    if my_coords is None:
        return []

    # Gekappt, nicht bloss gelesen. ``search_radius_km`` ist der **Wunsch** des
    # Nutzers; wirksam ist er nur bis zur Grenze, die sein Konto hergibt
    # (premium.clamp_radius). Ohne diese Zeile suchten Konten weiter mit einem
    # Wert, den sie eingestellt haben, als es die Grenze noch nicht gab - beim
    # Scharfschalten von Premium am 17.09.2026 standen drei Konten auf 250 km
    # und bekamen damit ohne Abo genau das, wofuer Premium bezahlt wird.
    #
    # Bewusst hier und nicht als einmalige Datenkorrektur: Der gespeicherte
    # Wunsch bleibt erhalten und wird von selbst wieder wirksam, sobald jemand
    # Premium abschliesst. Beim Speichern kappt profiles.py zusaetzlich - das
    # eine ersetzt das andere nicht, weil ein Konto seine Grenze auch ohne
    # Speichern verlieren kann (Abo endet, Schalter kippt).
    radius = premium.clamp_radius(current_user, current_user.search_radius_km or 20)

    base_filters = [
        User.id != current_user.id,
        User.deleted_at.is_(None),
        User.is_banned.is_(False),
        # Nicht freigeschaltete Konten (Prüfung offen oder abgelehnt) sind
        # für andere unsichtbar.
        account_visible_condition(),
        # Widerrufene Art.-9-Einwilligung: gender/interest dürfen dann nicht
        # mehr fürs Matching verwendet werden (siehe consents.py) - das
        # Konto darf also in keinem fremden Deck mehr erscheinen.
        consents.sensitive_data_consent_condition(),
        User.gender == current_user.interest,
        User.interest == current_user.gender,
        genug_fotos_condition(),
        # Das Prüfkonto für Google/Apple taucht in keinem fremden Deck auf -
        # auch nicht über den Liker-Vorrang darunter (models.User).
        User.hidden_from_others.is_(False),
    ]
    if excluded_ids:
        base_filters.append(~User.id.in_(excluded_ids))

    profiles = []
    seen_ids: set[str] = set()

    # Wer mich schon geliked hat, taucht zuerst auf - unabhaengig vom eigenen
    # Suchradius. Sonst koennte ein Premium-Konto (bis 1100 km) jemanden liken,
    # der selbst nur die freien 50 km sieht: Ohne diese Ausnahme faende diese
    # Person ihn nie im eigenen Deck, der Like waere nie erwiderbar. Das
    # entspricht dem Versprechen in incoming.lockedSub - "Ohne Premium tauchen
    # sie ganz normal in deinem Deck auf" gilt bisher nur zufaellig, wenn der
    # Liker ohnehin schon im eigenen Umkreis liegt.
    liker_users = (
        db.query(User)
        .options(selectinload(User.photos))
        .join(Swipe, Swipe.from_user_id == User.id)
        .filter(Swipe.to_user_id == current_user.id, Swipe.action == "like", *base_filters)
        .order_by(Swipe.created_at.desc())
        .all()
    )
    liker_coords = coords_for_gyms(db, {u.gym for u in liker_users if u.gym})
    for u in liker_users:
        profile = to_public_profile(u)
        if len(profile.photos) < MIN_PHOTOS:
            continue
        coords = liker_coords.get(u.gym)
        profile.distance_km = round(haversine_km(*my_coords, *coords)) if coords else None
        profiles.append(profile)
        seen_ids.add(u.id)
        if len(profiles) >= limit:
            return profiles[:limit]

    # Erst die Studios im Umkreis bestimmen, dann die Nutzer dazu holen. Die
    # Entfernung hängt nur am Gym, und die Gym-Tabelle bleibt klein - so wird
    # nie ein naher Treffer abgeschnitten, weil weiter entfernte Konten die
    # Abfrage gefüllt haben.
    nearby_gyms = gym_values_within(db, my_coords, radius)
    if not nearby_gyms:
        return profiles[:limit]
    remaining_filters = [*base_filters, ~User.id.in_(seen_ids)] if seen_ids else base_filters
    ruhend_vor = utcnow() - DECK_RUHEND_NACH
    ruhend: list[ProfileOut] = []

    # Gyms nach Entfernung abarbeiten und abbrechen, sobald das Deck voll ist:
    # Ein Stapel enthält nur Studios, die näher liegen als alle folgenden, die
    # Reihenfolge bleibt also über alle Stapel hinweg korrekt sortiert.
    gyms_by_distance = sorted(nearby_gyms.items(), key=lambda pair: pair[1])
    for start in range(0, len(gyms_by_distance), GYM_BATCH_SIZE):
        batch = [value for value, _ in gyms_by_distance[start:start + GYM_BATCH_SIZE]]
        # selectinload: to_public_profile() liest user.photos für jedes
        # Ergebnis - ohne Eager Loading eine Zusatzabfrage pro Nutzer
        # (N+1) statt einer einzigen IN-Abfrage für den ganzen Batch.
        users = (
            db.query(User)
            .options(selectinload(User.photos))
            .filter(*remaining_filters, User.gym.in_(batch))
            .all()
        )
        # Gleiche Entfernung (dasselbe Studio): zuletzt Aktive zuerst.
        users.sort(key=lambda u: (nearby_gyms[u.gym], -_zuletzt_aktiv(u).timestamp()))
        for u in users:
            profile = to_public_profile(u)
            # Ins Deck erst mit MIN_PHOTOS freigegebenen Fotos (seit 15.10.2026,
            # Entscheidung des Betreibers): Die Mindestzahl gilt damit auch
            # fuer das, was andere zu sehen bekommen. Bis dahin genuegte eines -
            # Profile tauchten mit einem Foto auf, waehrend die uebrigen noch
            # in der Pruefung lagen.
            if len(profile.photos) < MIN_PHOTOS:
                continue
            profile.distance_km = round(nearby_gyms[u.gym])
            if _zuletzt_aktiv(u) < ruhend_vor:
                ruhend.append(profile)  # kommt erst, wenn die Aktiven aus sind
                continue
            profiles.append(profile)
        if len(profiles) >= limit:
            break
    return (profiles + ruhend)[:limit]


def _zuletzt_aktiv(user: User) -> datetime:
    """Letzte Nutzung; ohne Angabe zählt die Registrierung."""
    return user.last_active_at or user.last_seen_at or user.created_at or datetime(2000, 1, 1)


@router.post("", response_model=SwipeResult)
@limiter.limit("60/minute")
def swipe(
    request: Request,
    payload: SwipeRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(require_active_membership),
    db: Session = Depends(get_db),
):
    if payload.to_user_id == current_user.id:
        raise HTTPException(400, "Du kannst nicht mit dir selbst swipen.")

    # Ein vor dem Widerruf geladenes Deck liegt weiter im Browser. Ohne diese
    # Pruefung entstuende daraus noch ein Match - aus genau den Daten, deren
    # Verarbeitung gerade widerrufen wurde.
    if not matching_erlaubt(db, current_user):
        raise HTTPException(403, WIDERRUFEN_HINWEIS)

    target_user = (
        db.query(User)
        .filter(
            User.id == payload.to_user_id,
            User.deleted_at.is_(None),
            User.is_banned.is_(False),
            account_visible_condition(),
            # Dieselben Bedingungen wie im Deck: Wer dort nie auftauchen kann
            # (widerrufene Art.-9-Einwilligung, nicht passendes Geschlecht),
            # darf auch per handgebautem Request kein Like und kein Match
            # bekommen - sonst entstuende ein Match mit einem Konto, dessen
            # Angaben gar nicht mehr zum Matching verwendet werden duerfen.
            consents.sensitive_data_consent_condition(),
            User.gender == current_user.interest,
            User.interest == current_user.gender,
            # Ebenso das Prüfkonto, das in keinem Deck auftaucht.
            User.hidden_from_others.is_(False),
        )
        .first()
    )
    if not target_user:
        raise HTTPException(404, "Nutzer nicht gefunden.")

    # Eine Sperre in beide Richtungen beendet den Kontakt - auch den, der noch
    # gar keiner ist. Das Deck filtert Sperren zwar heraus, aber ein Deck, das
    # vor der Sperre geladen wurde (oder ein wiederholter POST), traegt den
    # Treffer weiter: ohne diese Pruefung entstuende daraus ein Match samt
    # Mail und Benachrichtigung an genau die Person, die gerade gesperrt hat.
    gesperrt = (
        db.query(Block.id)
        .filter(
            or_(
                and_(
                    Block.blocker_id == current_user.id,
                    Block.blocked_id == payload.to_user_id,
                ),
                and_(
                    Block.blocker_id == payload.to_user_id,
                    Block.blocked_id == current_user.id,
                ),
            )
        )
        .first()
    )
    if gesperrt:
        raise HTTPException(404, "Nutzer nicht gefunden.")

    existing_swipe = (
        db.query(Swipe)
        .filter(Swipe.from_user_id == current_user.id, Swipe.to_user_id == payload.to_user_id)
        .first()
    )

    # Das Like-Kontingent des Standardkontos. Zwei Feinheiten, die beide erst
    # nach dem Nachschlagen des vorhandenen Swipes zu treffen sind:
    #
    #   * Ein Pass kostet bewusst nichts. Wer weiterblaettern muss, um an Likes
    #     zu sparen, bekommt ein schlechtes Deck vorgesetzt und wir schlechtere
    #     Daten.
    #   * Wer dieselbe Person erneut liked, zahlt nicht doppelt - es entsteht
    #     ja keine neue Zeile. Wuerde die Grenze schon vorher greifen, bekaeme
    #     ein aufgebrauchtes Konto eine Absage fuer etwas, das gar nichts
    #     kostet (etwa wenn ein aelterer Client denselben Swipe wiederholt).
    neues_like = payload.action == "like" and (
        existing_swipe is None or existing_swipe.action != "like"
    )
    if neues_like:
        premium.ensure_like_allowed(db, current_user, request)

    if existing_swipe:
        existing_swipe.action = payload.action
        # Aus einem Pass wird ein Like: Das ist ein Like von JETZT und gehoert
        # ins laufende 24-Stunden-Fenster. Ohne diese Zeile behielte die Zeile
        # ihr altes Datum und fiele womoeglich sofort aus der Zaehlung heraus.
        if neues_like:
            existing_swipe.created_at = utcnow()
    else:
        db.add(Swipe(from_user_id=current_user.id, to_user_id=payload.to_user_id, action=payload.action))
    try:
        db.commit()
    except IntegrityError:
        # Ein zweiter, praktisch gleichzeitiger Request (Doppel-Tap, Retry
        # nach Timeout) hat dieselbe Zeile schon angelegt - uq_swipe_pair
        # greift. Kein Fehlerfall fuer den Nutzer, sondern derselbe Swipe.
        db.rollback()
        existing_swipe = (
            db.query(Swipe)
            .filter(Swipe.from_user_id == current_user.id, Swipe.to_user_id == payload.to_user_id)
            .first()
        )

    matched = False
    if payload.action == "like":
        reverse_like = (
            db.query(Swipe)
            .filter(
                Swipe.from_user_id == payload.to_user_id,
                Swipe.to_user_id == current_user.id,
                Swipe.action == "like",
            )
            .first()
        )
        if reverse_like:
            a, b = sorted([current_user.id, payload.to_user_id])
            existing_match = (
                db.query(Match)
                .filter(Match.user_a_id == a, Match.user_b_id == b)
                .first()
            )
            if not existing_match:
                new_match = Match(user_a_id=a, user_b_id=b)
                db.add(new_match)
                try:
                    db.commit()
                except IntegrityError:
                    # uq_match_pair: der Gegen-Swipe kam parallel rein und hat
                    # das Match bereits angelegt - fuer diesen Request bleibt
                    # nur noch, es nicht ein zweites Mal zu melden.
                    db.rollback()
                    new_match = None
                if new_match is None:
                    matched = True
                    return SwipeResult(
                        matched=matched,
                        likes_remaining=premium.likes_remaining(db, current_user),
                    )
                # Benachrichtigt wird nach der Antwort, siehe _match_melden.
                background_tasks.add_task(_match_melden, new_match.id, current_user.id)
            matched = True

    return SwipeResult(
        matched=matched,
        likes_remaining=premium.likes_remaining(db, current_user),
    )


def _match_melden(match_id: str, swiper_id: str) -> None:
    """Beide Seiten eines frischen Matches benachrichtigen - nach der Antwort.

    Beide, nicht nur die wartende: für den Swipenden ist das Match genauso
    neu, er sieht es nur zufällig gerade im Vordergrund. Deshalb bekommt er Mail
    und Fach-Eintrag, aber keinen sofortigen App-Push (``swiper_id``): Der käme
    genau über der Match-Einblendung an.

    Als BackgroundTask mit eigener Session, weil dazu zwei Mails gehören. Bis
    zum 14.10.2026 liefen sie mitten im Swipe: gut eine Sekunde Verzögerung
    genau im Match-Moment (Brevo braucht je Mail rund 0,5 s für Verbindung und
    Anmeldung), bei einem hängenden Mailserver bis zu 2 x 15 s - länger, als
    nginx wartet. Die Request-Session ist hier schon geschlossen.

    Wirft nie: Ein toter SMTP-Server darf weder das gespeicherte Match noch die
    Benachrichtigung der anderen Seite verschlucken.
    """
    from .. import database

    db = database.SessionLocal()
    try:
        match = db.query(Match).filter(Match.id == match_id).first()
        if match is None:
            return
        user_a = db.query(User).filter(User.id == match.user_a_id).first()
        user_b = db.query(User).filter(User.id == match.user_b_id).first()
        if user_a is None or user_b is None:
            return
        for recipient, other in ((user_a, user_b), (user_b, user_a)):
            try:
                notifications.notify_new_match(
                    db, recipient, other.name, match_id,
                    push_to_apps=recipient.id != swiper_id,
                )
            except Exception:
                db.rollback()
                logger.exception(
                    "Match-Benachrichtigung fehlgeschlagen (match=%s)", match_id
                )
    finally:
        db.close()


@router.get("/incoming", response_model=IncomingLikesOut)
def incoming_likes(
    current_user: User = Depends(require_active_membership),
    db: Session = Depends(get_db),
):
    """Wer dich geliket hat - eine Premium-Funktion.

    Ohne Premium kommt bewusst **keine** 403, sondern nur die Anzahl ohne die
    Profile: "3 Leute warten auf dich" ist die ehrliche Antwort und zugleich
    der beste Grund, Premium anzusehen. Eine Fehlermeldung waere beides nicht.

    Gezaehlt und geliefert werden nur Likes, auf die noch nicht zurueckgeswipet
    wurde - was schon ein Match ist, steht in der Match-Liste, und ein Pass
    soll nicht als offener Like wieder auftauchen.
    """
    # Auch das sind Profilvorschlaege, und sie beruhen auf denselben Angaben.
    if not matching_erlaubt(db, current_user):
        return IncomingLikesOut(count=0, profiles=[], premium_required=False)

    eigene_swipes = {
        row.to_user_id
        for row in db.query(Swipe.to_user_id).filter(Swipe.from_user_id == current_user.id)
    }
    blockiert = {
        row.blocked_id
        for row in db.query(Block.blocked_id).filter(Block.blocker_id == current_user.id)
    } | {
        row.blocker_id
        for row in db.query(Block.blocker_id).filter(Block.blocked_id == current_user.id)
    }

    likers = (
        db.query(User)
        .options(selectinload(User.photos))
        .join(Swipe, Swipe.from_user_id == User.id)
        .filter(
            Swipe.to_user_id == current_user.id,
            Swipe.action == "like",
            # Likes von Personen, mit denen man das Match aufgeloest hat, sind
            # keine offenen Likes (routers/matches.py:unmatch).
            Swipe.hidden_in_incoming.is_(False),
            User.deleted_at.is_(None),
            User.is_banned.is_(False),
            account_visible_condition(),
            # Dieselbe Bedingung wie im Deck: Wer die Art.-9-Einwilligung
            # widerrufen hat, erscheint in keiner fremden Ansicht mehr.
            consents.sensitive_data_consent_condition(),
            # Und dieselbe Fotoschwelle - vorher gab es hier gar keine, ein
            # Liker ohne freigegebenes Foto erschien mit leerem Bild.
            genug_fotos_condition(),
            # Likes der Prüfer (Prüfkonto, models.User) sind kein Interesse.
            User.hidden_from_others.is_(False),
        )
        .order_by(Swipe.created_at.desc())
        .all()
    )
    gemeldet = gemeldete_ids(db, current_user)
    offen = [
        u for u in likers
        if u.id not in eigene_swipes and u.id not in blockiert and u.id not in gemeldet
    ]

    if premium.feature_locked(current_user):
        return IncomingLikesOut(count=len(offen), profiles=[], premium_required=True)
    # Entfernung Gym zu Gym wie im Deck - bis 22.10.2026 fehlte sie hier, das
    # Profil aus "Wer dich geliked hat" zeigte als einzige Karte keine.
    my_coords = coords_for_gym(db, current_user.gym)
    liker_coords = coords_for_gyms(db, {u.gym for u in offen if u.gym}) if my_coords else {}
    profiles = []
    for u in offen:
        profile = to_public_profile(u)
        coords = liker_coords.get(u.gym)
        profile.distance_km = round(haversine_km(*my_coords, *coords)) if coords else None
        profiles.append(profile)
    return IncomingLikesOut(count=len(offen), profiles=profiles, premium_required=False)


@router.post("/rewind", response_model=RewindResult)
def rewind_last_swipe(
    current_user: User = Depends(require_active_membership),
    db: Session = Depends(get_db),
):
    """Den letzten (noch nicht gematchten) Swipe zuruecknehmen - eine
    Premium-Funktion.

    Der zurueckgenommene Swipe wird geloescht, das Profil taucht dadurch beim
    naechsten Laden wieder im Deck auf (``deck_profiles`` schliesst genau die
    bereits beswipeten aus).

    **Ein Like, aus dem bereits ein Match entstanden ist, laesst sich nicht
    zuruecknehmen.** Sonst verschwaende auf der Gegenseite ein Match wieder,
    das ihr schon angezeigt und womoeglich per Mail gemeldet wurde - das
    Zuruecknehmen ist als Notausgang fuer den eigenen Daumen gedacht, nicht als
    Eingriff in fremde Chatlisten. Wer das Match wirklich los sein will, loest
    es auf; das ist der dafuer vorgesehene Weg. Ein solcher Swipe wird dabei
    uebersprungen, nicht blockierend behandelt: zurueckgenommen wird der
    letzte Swipe **ohne** Match, auch wenn dazwischen einer mit Match liegt.
    """
    if premium.feature_locked(current_user):
        raise HTTPException(
            403,
            {
                "code": "premium_required",
                "message": (
                    "Den letzten Swipe zurücknehmen gibt es mit FLEXR Premium."
                ),
            },
        )

    # Die zuletzt beswipeten zuerst, damit der jüngste unter ihnen zuerst dran
    # ist. Begrenzt auf DECK_SIZE: ein Match irgendwo weiter zurueck als das
    # soll den "Notausgang fuer den eigenen Daumen" nicht beliebig weit in die
    # eigene Historie graben lassen.
    letzte_swipes = (
        db.query(Swipe)
        .filter(Swipe.from_user_id == current_user.id)
        .order_by(Swipe.created_at.desc())
        .limit(DECK_SIZE)
        .all()
    )
    if not letzte_swipes:
        raise HTTPException(404, "Es gibt keinen Swipe zum Zurücknehmen.")

    gematchte_partner_ids = {
        m.user_b_id if m.user_a_id == current_user.id else m.user_a_id
        for m in db.query(Match).filter(
            or_(Match.user_a_id == current_user.id, Match.user_b_id == current_user.id)
        )
    }
    # Ein bereits gematchter Swipe bleibt gesperrt (unten der eigentliche
    # Grund dafuer), darf aber nicht den Weg zu aelteren, noch ungematchten
    # Swipes davor versperren. Ohne dieses Uebergehen haette ein Match
    # irgendwo in der juengeren Vergangenheit denselben 409 bei jedem
    # weiteren Klick wiederholt, weil die gematchte Zeile - da nie geloescht -
    # fuer immer "der letzte Swipe" bliebe: aeltere, an sich zuruecknehmbare
    # Swipes waeren dann auf Dauer unerreichbar.
    letzter = next(
        (s for s in letzte_swipes if s.to_user_id not in gematchte_partner_ids), None
    )
    if letzter is None:
        # Alle in Reichweite sind gematcht (der Normalfall: genau einer,
        # naemlich der letzte selbst).
        raise HTTPException(
            409,
            "Daraus ist schon ein Match geworden - das lässt sich nur auflösen, "
            "nicht zurücknehmen.",
        )

    # Doppelt haelt besser: zwischen der Abfrage von gematchte_partner_ids
    # oben und dem Loeschen unten koennte in seltenen Faellen ein neues Match
    # entstanden sein (die Gegenseite liked in genau diesem Moment zurueck) -
    # diese Pruefung faengt genau dieses schmale Zeitfenster ab.
    a, b = sorted([current_user.id, letzter.to_user_id])
    if db.query(Match).filter(Match.user_a_id == a, Match.user_b_id == b).first():
        raise HTTPException(
            409,
            "Daraus ist schon ein Match geworden - das lässt sich nur auflösen, "
            "nicht zurücknehmen.",
        )

    zurueckgenommen = letzter.to_user_id
    db.delete(letzter)
    db.commit()
    return RewindResult(
        to_user_id=zurueckgenommen,
        likes_remaining=premium.likes_remaining(db, current_user),
    )
