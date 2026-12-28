"""Regressionstests zur Durchsicht vom 28.12.2026.

Wie in test_audit_befunde.py gehört jeder Test zu genau einem Befund und steht
deshalb hier beisammen statt verstreut in den Themendateien.
"""

from datetime import timedelta

import pytest
import requests
from sqlalchemy import event

from app import api_i18n, cleanup, mailer, premium, store_billing, stripe_client
from app.config import settings
from app.models import (
    Block,
    CancellationDeclaration,
    CheckoutConsent,
    Gym,
    GymStatus,
    Match,
    Message,
    StoreProvider,
    StoreSubscription,
    User,
    WithdrawalDeclaration,
)
from app.routers import withdrawal
from app.routers.auth import EMAIL_VERGEBEN
from app.routers.billing import handle_stripe_event
from app.timeutil import utcnow
from tests.conftest import (
    DEFAULT_USER,
    TestingSessionLocal,
    create_admin,
    register_raw,
    register_user,
    register_user_with_photo,
)


@pytest.fixture
def db():
    sitzung = TestingSessionLocal()
    try:
        yield sitzung
    finally:
        sitzung.close()


@pytest.fixture
def parallel():
    """Führt eine Funktion aus, unmittelbar bevor die nächste Sitzung speichert.

    So entsteht genau der Zustand zweier gleichzeitiger Anfragen: Die Prüfung
    "gibt es das schon?" ist durch, die andere Anfrage hat aber inzwischen
    gespeichert. Mit echten Threads wäre das nur manchmal zu treffen.
    """
    angemeldet = []

    def vor_dem_speichern(typ, aktion):
        offen = [aktion]

        def hoerer(sitzung):
            # Vor dem Aufruf abhaken: Die Aktion speichert selbst.
            if offen and any(isinstance(obj, typ) for obj in sitzung.new):
                offen.pop()()

        event.listen(TestingSessionLocal, "before_commit", hoerer)
        angemeldet.append(hoerer)

    yield vor_dem_speichern
    for hoerer in angemeldet:
        event.remove(TestingSessionLocal, "before_commit", hoerer)


def _user_id(client, headers) -> str:
    return client.get("/api/profiles/me", headers=headers).json()["id"]


# ---------------------------------------------------------------------------
# Chat-Plätze
# ---------------------------------------------------------------------------


def _chats(client, db, anzahl):
    """Ein Standardkonto mit ``anzahl`` begonnenen Unterhaltungen."""
    ich = _user_id(client, register_user(client, "ich@example.com"))
    andere = []
    for i in range(anzahl):
        sie = _user_id(client, register_user(client, f"sie{i}@example.com", gender="frau"))
        a, b = sorted([ich, sie])
        match = Match(user_a_id=a, user_b_id=b)
        db.add(match)
        db.flush()
        db.add(Message(match_id=match.id, sender_id=ich, content="Hallo"))
        andere.append(sie)
    db.commit()
    return db.get(User, ich), andere


@pytest.mark.parametrize("fall", ["gesperrt", "geloescht", "ich_blockiere", "sie_blockiert"])
def test_unsichtbarer_chat_belegt_keinen_platz(client, db, fall):
    """Ein Match, das die Liste nicht zeigt, lässt sich nicht auflösen - es
    darf dann auch keinen der drei Plätze belegen."""
    ich, andere = _chats(client, db, settings.free_open_chats)
    assert premium.open_chats_remaining(db, ich) == 0
    with pytest.raises(Exception) as fehler:
        premium.ensure_chat_allowed(db, ich, "neues-match")
    assert fehler.value.detail["code"] == "chat_limit_reached"

    sie = db.get(User, andere[0])
    if fall == "gesperrt":
        sie.is_banned = True
    elif fall == "geloescht":
        sie.deleted_at = utcnow()
    elif fall == "ich_blockiere":
        db.add(Block(blocker_id=ich.id, blocked_id=sie.id))
    else:
        db.add(Block(blocker_id=sie.id, blocked_id=ich.id))
    db.commit()

    assert premium.open_chats_remaining(db, ich) == 1
    premium.ensure_chat_allowed(db, ich, "neues-match")


# ---------------------------------------------------------------------------
# Kauf
# ---------------------------------------------------------------------------


def test_kein_web_abschluss_bei_laufendem_store_abo(client, db):
    headers = register_user(client, "doppelt@example.com")
    user = db.query(User).filter(User.email == "doppelt@example.com").one()
    user.store_premium_until = utcnow() + timedelta(days=10)
    db.commit()

    antwort = client.post(
        "/api/billing/checkout",
        json={"immediate_start": True, "withdrawal_ack": True},
        headers=headers,
    )
    assert antwort.status_code == 409, antwort.text
    assert db.query(CheckoutConsent).count() == 0


def _abschluss(user_id, zeit, sub="sub_alt"):
    return {
        "id": "evt_abschluss", "type": "checkout.session.completed", "created": zeit,
        "data": {"object": {"client_reference_id": user_id, "customer": "cus_1", "subscription": sub}},
    }


def test_wiederholter_checkout_webhook_belebt_beendetes_abo_nicht(client, db):
    user_id = _user_id(client, register_user(client, "wieder@example.com"))
    handle_stripe_event(_abschluss(user_id, 1_800_000_000), db)
    assert db.get(User, user_id).is_subscribed is True

    handle_stripe_event({
        "id": "evt_ende", "type": "customer.subscription.deleted", "created": 1_800_000_500,
        "data": {"object": {"id": "sub_alt", "customer": "cus_1", "status": "canceled"}},
    }, db)
    assert db.get(User, user_id).is_subscribed is False

    # Stripe stellt den Abschluss noch einmal zu.
    handle_stripe_event(_abschluss(user_id, 1_800_000_000), db)
    assert db.get(User, user_id).is_subscribed is False

    # Ein echtes neues Abo danach wirkt weiterhin.
    handle_stripe_event(_abschluss(user_id, 1_800_001_000, sub="sub_neu"), db)
    user = db.get(User, user_id)
    assert (user.is_subscribed, user.stripe_subscription_id) == (True, "sub_neu")


def test_wiederholter_checkout_verknuepft_keine_zweite_erklaerung(client, db):
    user_id = _user_id(client, register_user(client, "nachweis@example.com"))
    for tage in (2, 0):  # die ältere stammt aus einem abgebrochenen Checkout
        db.add(CheckoutConsent(
            user_id=user_id, immediate_start_version="1", withdrawal_ack_version="1",
            created_at=utcnow() - timedelta(days=tage),
        ))
    db.commit()
    for _ in range(2):
        handle_stripe_event(_abschluss(user_id, 1_800_000_000), db)
    verknuepft = db.query(CheckoutConsent).filter(CheckoutConsent.stripe_subscription_id == "sub_alt")
    assert verknuepft.count() == 1


def _beleg(kennung, tage, provider=StoreProvider.google):
    return {
        "provider": provider, "external_id": kennung, "product_id": "p",
        "expires_at": utcnow() + timedelta(days=tage) if tage is not None else None,
        "status": "active", "auto_renewing": True, "environment": "Production",
    }


def test_ablauf_des_alten_store_abos_beendet_das_neue_nicht(client, db):
    register_user(client, "zweistores@example.com")
    user = db.query(User).filter(User.email == "zweistores@example.com").one()
    store_billing.apply_subscription(db, user, _beleg("alt", 1, StoreProvider.apple))
    store_billing.apply_subscription(db, user, _beleg("neu", 30))
    store_billing.apply_subscription(db, None, _beleg("alt", None, StoreProvider.apple))
    db.refresh(user)
    assert user.has_store_premium is True
    # Endet auch das zweite, ist Premium weg.
    store_billing.apply_subscription(db, None, _beleg("neu", None))
    db.refresh(user)
    assert user.has_store_premium is False


def test_gleichzeitig_eingereichter_store_kauf(client, db):
    user_id = _user_id(client, register_user(client, "gleichzeitig@example.com"))

    def andere_anfrage():
        zweite = TestingSessionLocal()
        try:
            store_billing.apply_subscription(zweite, zweite.get(User, user_id), _beleg("GPA.1", 30))
        finally:
            zweite.close()

    # apply_subscription schreibt schon vor dem commit (flush) - deshalb hier
    # am Nachschlagen des Laufzeitendes einhaken statt am commit.
    original = store_billing._store_premium_bis
    offen = [andere_anfrage]

    def mit_konkurrenz(sitzung, konto_id):
        if offen:
            offen.pop()()
        return original(sitzung, konto_id)

    store_billing._store_premium_bis = mit_konkurrenz
    try:
        store_billing.apply_subscription(db, db.get(User, user_id), _beleg("GPA.1", 30))
    finally:
        store_billing._store_premium_bis = original
    assert db.query(StoreSubscription).count() == 1
    assert db.get(User, user_id).has_store_premium is True


@pytest.mark.parametrize("stoerung", [500, 429, "netz"])
def test_google_stoerung_wird_nicht_quittiert(client, monkeypatch, stoerung):
    """Pub/Sub wiederholt nur, was nicht mit 2xx beantwortet wurde."""
    import base64
    import json

    class Antwort:
        status_code = stoerung

    def abruf(*_a, **_k):
        if stoerung == "netz":
            raise requests.ConnectionError("weg")
        return Antwort()

    monkeypatch.setattr(settings, "google_notifications_token", "geheim")
    monkeypatch.setattr(store_billing, "google_configured", lambda: True)
    monkeypatch.setattr(store_billing, "_google_access_token", lambda: "t")
    monkeypatch.setattr(store_billing.requests, "get", abruf)
    daten = base64.b64encode(json.dumps(
        {"subscriptionNotification": {"purchaseToken": "token-abcdefghij"}}
    ).encode()).decode()
    rumpf = {"message": {"data": daten}}
    assert client.post("/api/billing/google/notifications/geheim", json=rumpf).status_code == 503

    headers = register_user(client, "play@example.com")
    antwort = client.post(
        "/api/billing/google/purchase", json={"purchase_token": "token-abcdefghij"}, headers=headers
    )
    assert antwort.status_code == 503
    assert "nicht verloren" in antwort.json()["detail"]


# ---------------------------------------------------------------------------
# Gleichzeitige Anfragen (Doppeltipp, Wiederholung nach Funkloch)
# ---------------------------------------------------------------------------


def test_doppelte_registrierung_gibt_409(client, db, parallel):
    parallel(User, lambda: register_raw(client, "zwei@example.com"))
    antwort = client.post(
        "/api/auth/register", json={**DEFAULT_USER, "email": "zwei@example.com", "name": "Zwei"}
    )
    assert antwort.status_code == 409, antwort.text
    assert antwort.json()["detail"] == EMAIL_VERGEBEN
    assert api_i18n.has_translation(EMAIL_VERGEBEN)
    assert db.query(User).filter(User.email == "zwei@example.com").count() == 1


def test_doppelte_blockierung_ist_kein_fehler(client, db, parallel):
    a = register_user(client, "a@example.com")
    b_id = _user_id(client, register_user(client, "b@example.com"))
    rumpf = {"user_id": b_id}
    parallel(Block, lambda: client.post("/api/blocks", json=rumpf, headers=a))
    assert client.post("/api/blocks", json=rumpf, headers=a).status_code == 201
    assert db.query(Block).count() == 1


@pytest.mark.parametrize("pfad, modell", [
    ("/api/withdrawal", WithdrawalDeclaration),
    ("/api/cancellation", CancellationDeclaration),
])
def test_gleichzeitige_erklaerung_wird_nur_einmal_gespeichert(client, db, parallel, pfad, modell):
    rumpf = {"name": "Erika", "email": "erika@example.com", "confirmed": True,
             "request_id": "11111111-2222-3333-4444-555555555555"}
    erste = {}
    parallel(modell, lambda: erste.update(client.post(pfad, json=rumpf).json()))
    zweite = client.post(pfad, json=rumpf)
    assert zweite.status_code == 201, zweite.text
    assert zweite.json()["reference"] == erste["reference"]
    assert db.query(modell).count() == 1


@pytest.mark.parametrize("pfad, modell", [
    ("/api/withdrawal", WithdrawalDeclaration),
    ("/api/cancellation", CancellationDeclaration),
])
def test_fremde_request_id_kippt_die_erklaerung_nicht(client, db, parallel, pfad, modell):
    rumpf = {"name": "Erika", "email": "erika@example.com", "confirmed": True,
             "request_id": "11111111-2222-3333-4444-555555555555"}
    fremd = {**rumpf, "name": "Max", "email": "max@example.com"}
    parallel(modell, lambda: client.post(pfad, json=fremd))
    antwort = client.post(pfad, json=rumpf)
    assert antwort.status_code == 201, antwort.text
    assert "Max" not in antwort.json()["declaration_text"]
    assert db.query(modell).count() == 2


def test_ruecktritt_mit_fremder_id_beendet_premium_trotzdem(client, db, parallel, monkeypatch):
    """Der zweite Speicherversuch darf das abgeschaltete Abo nicht vergessen."""
    monkeypatch.setattr(withdrawal, "cancel_subscription_immediately", lambda sub: None)
    headers = register_user(client, "weg@example.com")
    user = db.query(User).filter(User.email == "weg@example.com").one()
    user.is_subscribed, user.stripe_subscription_id = True, "sub_weg"
    db.commit()
    rumpf = {"name": "Erika", "email": "weg@example.com", "confirmed": True,
             "request_id": "11111111-2222-3333-4444-555555555555"}
    parallel(WithdrawalDeclaration, lambda: client.post(
        "/api/withdrawal", json={**rumpf, "email": "max@example.com"}))
    assert client.post("/api/withdrawal", json=rumpf, headers=headers).status_code == 201
    db.refresh(user)
    assert user.is_subscribed is False


# ---------------------------------------------------------------------------
# Datenschutz
# ---------------------------------------------------------------------------


def test_kuendigung_ohne_anmeldung_verraet_kein_abo(client, db, monkeypatch):
    """Sonst liest jeder, der eine fremde Adresse einträgt, an der Antwort ab,
    ob diese Person bei FLEXR ist."""
    monkeypatch.setattr(
        stripe_client, "cancel_subscription_at_period_end", lambda sub: utcnow() + timedelta(days=9)
    )
    headers = register_user(client, "opfer@example.com")
    user = db.query(User).filter(User.email == "opfer@example.com").one()
    user.is_subscribed, user.stripe_subscription_id = True, "sub_opfer"
    db.commit()

    rumpf = {"name": "Neugierig", "confirmed": True}
    mit_konto = client.post("/api/cancellation", json={**rumpf, "email": "opfer@example.com"}).json()
    ohne_konto = client.post("/api/cancellation", json={**rumpf, "email": "niemand@example.com"}).json()
    assert mit_konto["effective_at"] is None
    for feld in ("confirmation_sent", "status", "effective_at"):
        assert mit_konto[feld] == ohne_konto[feld]
    # Das Datum steht trotzdem in den Akten (und damit in der Bestätigungsmail).
    assert db.query(CancellationDeclaration).filter(
        CancellationDeclaration.effective_at.isnot(None)).count() == 1

    # Wer angemeldet ist, sieht das eigene Vertragsende.
    eigene = client.post(
        "/api/cancellation", json={**rumpf, "email": "opfer@example.com"}, headers=headers
    ).json()
    assert eigene["effective_at"] is not None


# ---------------------------------------------------------------------------
# Profil
# ---------------------------------------------------------------------------


@pytest.mark.parametrize("rumpf", [
    {"language": None}, {"search_radius_km": None}, {"plz": None, "city": None}, {"gym": None},
])
def test_null_im_profil_aendert_nichts(client, rumpf):
    headers = register_user(client, "null@example.com")
    vorher = client.get("/api/profiles/me", headers=headers).json()
    antwort = client.patch("/api/profiles/me", json=rumpf, headers=headers)
    assert antwort.status_code == 200, antwort.text
    for feld in ("plz", "city", "gym", "search_radius_km"):
        assert antwort.json()[feld] == vorher[feld]


def test_bio_laesst_sich_weiter_mit_null_entfernen(client):
    headers = register_user(client, "bio@example.com", bio="Beintag ist heilig")
    antwort = client.patch("/api/profiles/me", json={"bio": None}, headers=headers)
    assert antwort.status_code == 200
    assert antwort.json()["bio"] is None


# ---------------------------------------------------------------------------
# Kontosperre beendet das Web-Abo
# ---------------------------------------------------------------------------


def _abo_konto(client, db, email):
    register_user(client, email)
    user = db.query(User).filter(User.email == email).one()
    user.is_subscribed, user.stripe_subscription_id = True, "sub_sperre"
    user.stripe_customer_id = "cus_sperre"
    db.commit()
    return user


def _entscheidungen(monkeypatch):
    mails = []
    monkeypatch.setattr(
        mailer, "send_moderation_decision",
        lambda *a, **k: mails.append(" ".join(z for z in (a[4] if len(a) > 4 else None) or [] if z)),
    )
    return mails


def test_kontosperre_beendet_web_abo_zum_periodenende(client, db, monkeypatch):
    gekuendigt, mails = [], _entscheidungen(monkeypatch)
    monkeypatch.setattr(stripe_client, "cancel_subscription_at_period_end", gekuendigt.append)
    admin, _ = create_admin(client, email="admin-sperre@example.com")
    user = _abo_konto(client, db, "sperre.abo@example.com")

    antwort = client.post(
        f"/api/admin/users/{user.id}/ban", headers=admin, json={"reason": "Wiederholte Belästigung"}
    )
    assert antwort.status_code == 200
    assert antwort.json()["subscription_ending"] is True
    assert gekuendigt == ["sub_sperre"]
    assert "verlängert sich nicht mehr" in mails[0]

    # Entsperren schaltet die Abbuchung nicht von selbst wieder ein.
    assert client.post(f"/api/admin/users/{user.id}/unban", headers=admin).status_code == 200
    assert gekuendigt == ["sub_sperre"]
    assert "Kündigung in FLEXR" in mails[1]


def test_kontosperre_gilt_auch_bei_stripe_stoerung_und_wird_nachgeholt(client, db, monkeypatch):
    def kaputt(_):
        raise RuntimeError("Stripe nicht erreichbar")

    _entscheidungen(monkeypatch)
    monkeypatch.setattr(stripe_client, "cancel_subscription_at_period_end", kaputt)
    admin, _ = create_admin(client, email="admin-sperre2@example.com")
    user = _abo_konto(client, db, "sperre.abo2@example.com")
    antwort = client.post(
        f"/api/admin/users/{user.id}/ban", headers=admin, json={"reason": "Wiederholte Belästigung"}
    )
    assert antwort.json()["is_banned"] is True
    assert antwort.json()["subscription_ending"] is False
    assert cleanup.abos_gesperrter_konten_beenden(db) == 1

    gekuendigt = []
    monkeypatch.setattr(stripe_client, "cancel_subscription_at_period_end", gekuendigt.append)
    assert cleanup.abos_gesperrter_konten_beenden(db) == 0
    assert gekuendigt == ["sub_sperre"]


def test_kontosperre_ohne_abo_ruft_stripe_nicht(client, db, monkeypatch):
    aufrufe, mails = [], _entscheidungen(monkeypatch)
    monkeypatch.setattr(stripe_client, "cancel_subscription_at_period_end", aufrufe.append)
    admin, _ = create_admin(client, email="admin-sperre3@example.com")
    register_user(client, "sperre.ohne@example.com")
    user = db.query(User).filter(User.email == "sperre.ohne@example.com").one()
    antwort = client.post(
        f"/api/admin/users/{user.id}/ban", headers=admin, json={"reason": "Wiederholte Belästigung"}
    )
    assert antwort.json()["subscription_ending"] is None
    assert aufrufe == [] and "Abo" not in mails[0]


@pytest.mark.parametrize("sprache, stelle", [
    ("de", "Kündige es bitte selbst"), ("en", "Please cancel it yourself")])
def test_kontosperre_weist_auf_weiterlaufendes_store_abo_hin(client, db, monkeypatch, sprache, stelle):
    """In der Mail und beim Login. Die Apps zeigen dort nur ``message`` - der
    Hinweis muss deshalb in diesem Satz stehen, nicht nur im ``statement``."""
    mails = _entscheidungen(monkeypatch)
    admin, _ = create_admin(client, email="admin-store@example.com")
    register_user(client, "sperre.store@example.com")
    user = db.query(User).filter(User.email == "sperre.store@example.com").one()
    user.language = sprache
    user.store_premium_until = utcnow() + timedelta(days=10)
    db.commit()
    client.post(f"/api/admin/users/{user.id}/ban", headers=admin,
                json={"reason": "Wiederholte Belästigung"})
    assert mails[0].count(stelle) == 1

    login = {"email": "sperre.store@example.com", "password": DEFAULT_USER["password"]}
    detail = client.post("/api/auth/login", json=login).json()["detail"]
    assert stelle in detail["message"] and stelle in detail["statement"]["subscription"]

    # Abgelaufenes Store-Abo: kein Hinweis mehr.
    user.store_premium_until = utcnow() - timedelta(days=1)
    db.commit()
    detail = client.post("/api/auth/login", json=login).json()["detail"]
    assert stelle not in detail["message"] and "subscription" not in detail["statement"]


@pytest.mark.parametrize("sprache", ["de", "en"])
@pytest.mark.parametrize("gesperrt", [True, False])
def test_abo_mails_versprechen_gesperrten_keinen_zugang(monkeypatch, sprache, gesperrt):
    raus = []
    monkeypatch.setattr(mailer, "send_email", lambda an, betreff, text, html: raus.append(text + html) or True)
    mailer.send_cancellation_scheduled("a@example.com", "A", 1800000000, sprache, gesperrt=gesperrt)
    mailer.send_subscription_ended("a@example.com", "A", sprache, gesperrt=gesperrt)
    weiter = {"de": "kostenlos", "en": "for free"}[sprache]
    assert (weiter in raus[0]) is not gesperrt
    assert ({"de": "jederzeit wieder", "en": "again at any time"}[sprache] in " ".join(raus[1].split())) is not gesperrt


def test_name_ist_einzeilig(client):
    headers = register_user(client, "zeile@example.com", name=" Anna\nBcc:  x ")
    assert client.get("/api/profiles/me", headers=headers).json()["name"] == "Anna Bcc: x"


def test_umbruch_im_betreff_kippt_den_versand_nicht(monkeypatch):
    """Bestandsnamen können noch einen Umbruch enthalten."""
    gesendet = []

    class Server:
        def __init__(self, *_a, **_k): ...
        def __enter__(self): return self
        def __exit__(self, *_a): return False
        def starttls(self, **_k): ...
        def send_message(self, nachricht): gesendet.append(nachricht["Subject"])

    monkeypatch.setattr(settings, "smtp_host", "smtp.test")
    monkeypatch.setattr(settings, "smtp_from", "a@flexr.test")
    monkeypatch.setattr(settings, "smtp_user", "")
    monkeypatch.setattr(mailer.smtplib, "SMTP", Server)
    assert mailer.send_email("b@flexr.test", "Neues Match mit Anna\nBcc: x", "Text") is True
    assert gesendet == ["Neues Match mit Anna Bcc: x"]


def test_plz_nur_mit_lateinischen_ziffern(client):
    assert client.get("/api/geo/plz/١٠١٠").status_code == 422


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------


def test_chat_sperre_ueberschreibt_kontosperre_nicht(client, db):
    admin, _ = create_admin(client)
    user_id = _user_id(client, register_user_with_photo(client, "boese@example.com"))
    client.post(f"/api/admin/users/{user_id}/ban", json={"reason": "Drohungen im Chat"}, headers=admin)
    antwort = client.post(
        f"/api/admin/users/{user_id}/mute", json={"days": 1, "reason": "Beleidigung"}, headers=admin
    )
    assert antwort.status_code == 409
    assert db.get(User, user_id).moderation_reason == "Drohungen im Chat"


def test_umbenennen_einer_filiale_laesst_die_kette_in_ruhe(client, db):
    admin, _ = create_admin(client)
    kette = register_user(client, "kette@example.com", gym="McFit")
    filiale = Gym(name="McFit", street="Hauptstraße", house_number="1", plz="4020", city="Linz",
                  status=GymStatus.pending)
    db.add(filiale)
    db.commit()
    antwort = client.patch(
        f"/api/admin/gyms/{filiale.id}", json={"name": "McFit Linz"}, headers=admin
    )
    assert antwort.status_code == 200, antwort.text
    assert client.get("/api/profiles/me", headers=kette).json()["gym"] == "McFit"


def test_gym_dublette_wird_gegen_die_neue_plz_geprueft(client, db):
    admin, _ = create_admin(client)
    neu = Gym(name="Fitinn", street="Weg", house_number="1", plz="4020", city="Linz",
              status=GymStatus.pending)
    db.add(neu)
    db.commit()
    pfad = f"/api/admin/gyms/{neu.id}"
    assert client.patch(pfad, json={"plz": "1100"}, headers=admin).status_code == 400
    # % ist ein Zeichen im Namen, kein Platzhalter.
    assert client.patch(pfad, json={"name": "100%"}, headers=admin).status_code == 200
