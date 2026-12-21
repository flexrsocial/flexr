"""Echte Push-Zustellung: Token-Verwaltung und Versand.

Der Anlass war eine Meldung aus der Benutzung: Eine Chatnachricht kam auf dem
Android-Geraet nicht an, als sie geschrieben wurde, sondern erst eine Stunde
spaeter - im selben Moment, in dem die App von Hand gestartet wurde. Ursache
war kein Fehler, sondern die Decke des damaligen Entwurfs: Die Apps holten ihre
Benachrichtigungen selbst ab, fruehestens alle 15 Minuten, im Doze-Modus
seltener.

Geprueft wird hier deshalb vor allem, dass der neue Weg **niemandem im Weg
steht**: Ohne Zugangsdaten passiert nichts, und eine Nachricht muss trotzdem
ankommen.
"""

import pytest

from app import notifications, push
from app.config import settings
from app.models import NotificationTopic, PushNotification, PushToken, User
from tests.conftest import TestingSessionLocal, register_user, register_user_with_photo


def _user(db, email):
    return db.query(User).filter(User.email == email).one()


# ---------------------------------------------------------------------------
# Token-Verwaltung
# ---------------------------------------------------------------------------

def test_token_anmelden_und_abmelden(client):
    headers = register_user(client, "push1@example.com")

    resp = client.post(
        "/api/notifications/token",
        json={"platform": "android", "token": "geraetetoken-aaa"},
        headers=headers,
    )
    assert resp.status_code == 200

    db = TestingSessionLocal()
    try:
        assert db.query(PushToken).filter(PushToken.token == "geraetetoken-aaa").count() == 1
    finally:
        db.close()

    resp = client.request(
        "DELETE",
        "/api/notifications/token",
        json={"platform": "android", "token": "geraetetoken-aaa"},
        headers=headers,
    )
    assert resp.status_code == 200

    db = TestingSessionLocal()
    try:
        assert db.query(PushToken).filter(PushToken.token == "geraetetoken-aaa").count() == 0
    finally:
        db.close()


def test_derselbe_token_zweimal_anmelden_bleibt_eine_zeile(client):
    """Die Apps melden bei jedem Start erneut an - das ist der Normalfall."""
    headers = register_user(client, "push2@example.com")
    for _ in range(3):
        client.post(
            "/api/notifications/token",
            json={"platform": "android", "token": "gleicher-token"},
            headers=headers,
        )

    db = TestingSessionLocal()
    try:
        assert db.query(PushToken).count() == 1
    finally:
        db.close()


def test_parallele_anmeldung_desselben_tokens_kein_serverfehler(client, monkeypatch):
    """Zwei gleichzeitige Anmeldungen desselben Tokens: Beide sahen keine
    Zeile, beide fuegten ein, die zweite endete bis 14.10.2026 an
    uq_push_token mit HTTP 500 (achtmal in 30 Tagen). Simuliert, indem die
    Nachschau die bereits angelegte Zeile einmal "verpasst"."""
    from sqlalchemy.orm import Query

    register_user(client, "push.alt@example.com")
    register_user(client, "push.neu@example.com")
    db = TestingSessionLocal()
    try:
        push.register(db, _user(db, "push.alt@example.com"), "android", "parallel-token")
        echt = Query.first
        verpasst = {"schon": False}

        def erste_nachschau_leer(self):
            if not verpasst["schon"]:
                verpasst["schon"] = True
                return None
            return echt(self)

        monkeypatch.setattr(Query, "first", erste_nachschau_leer)
        neu = _user(db, "push.neu@example.com")
        eintrag = push.register(db, neu, "android", "parallel-token")
        monkeypatch.setattr(Query, "first", echt)

        assert db.query(PushToken).count() == 1
        assert eintrag.user_id == neu.id
    finally:
        db.close()


def test_token_wandert_zum_neuen_konto(client):
    """Ein Geraet, zwei Konten nacheinander.

    Bliebe der Token beim alten Konto, bekaeme der Vorbesitzer die
    Benachrichtigungen des neuen Nutzers auf sein Geraet.
    """
    erst = register_user(client, "geraet-alt@example.com")
    zweit = register_user(client, "geraet-neu@example.com")

    client.post(
        "/api/notifications/token",
        json={"platform": "android", "token": "wanderer-token-lang"},
        headers=erst,
    )
    client.post(
        "/api/notifications/token",
        json={"platform": "android", "token": "wanderer-token-lang"},
        headers=zweit,
    )

    db = TestingSessionLocal()
    try:
        zeilen = db.query(PushToken).filter(PushToken.token == "wanderer-token-lang").all()
        assert len(zeilen) == 1, "der Kauf darf sich nicht vervielfaeltigen"
        assert zeilen[0].user_id == _user(db, "geraet-neu@example.com").id
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Versand
# ---------------------------------------------------------------------------

def test_ohne_zugangsdaten_passiert_nichts(client, monkeypatch):
    """Und vor allem: es kracht nicht."""
    monkeypatch.setattr(settings, "fcm_service_account_file", "")
    monkeypatch.setattr(settings, "fcm_project_id", "")
    register_user(client, "ohnefcm@example.com")

    db = TestingSessionLocal()
    try:
        assert push.send(db, _user(db, "ohnefcm@example.com"), "Titel", "Text") == 0
    finally:
        db.close()


def test_nachricht_kommt_auch_ohne_push_an(client, monkeypatch):
    """Der wichtigste Test dieser Datei.

    Push ist eine Zugabe. Waere der Versand am Senden beteiligt, koennte ein
    Ausfall bei Google das Schreiben einer Nachricht verhindern - ein
    ungleich schlimmerer Fehler als der, der hier behoben wurde.
    """
    monkeypatch.setattr(settings, "premium_enabled", False)

    def _kracht(*args, **kwargs):
        raise RuntimeError("Google ist weg")

    monkeypatch.setattr(push, "send", _kracht)

    a = register_user_with_photo(client, "senderin@example.com")
    b_headers = register_user_with_photo(client, "empfaenger@example.com", gender="frau")
    b_id = client.get("/api/profiles/me", headers=b_headers).json()["id"]
    a_id = client.get("/api/profiles/me", headers=a).json()["id"]

    client.post("/api/swipes", json={"to_user_id": b_id, "action": "like"}, headers=a)
    treffer = client.post(
        "/api/swipes", json={"to_user_id": a_id, "action": "like"}, headers=b_headers
    )
    assert treffer.json()["matched"] is True

    match_id = client.get("/api/matches", headers=a).json()[0]["match_id"]
    resp = client.post(
        f"/api/matches/{match_id}/messages",
        json={"content": "Trainierst du heute?"},
        headers=a,
    )
    # Der Push kracht - die Nachricht steht trotzdem.
    assert resp.status_code == 201, resp.text
    assert resp.json()["content"] == "Trainierst du heute?"


def test_zugestellt_wird_der_zensierte_text(client, monkeypatch):
    """Was auf dem Sperrbildschirm steht, darf nicht mehr verraten als die App."""
    monkeypatch.setattr(settings, "premium_enabled", False)

    gesendet = {}

    def _merken(db, user, title, body, target=None, tag=None):
        gesendet["titel"] = title
        gesendet["text"] = body
        gesendet["ziel"] = target
        gesendet["tag"] = tag
        return 1

    monkeypatch.setattr(push, "send", _merken)

    a = register_user_with_photo(client, "linksender@example.com")
    b_headers = register_user_with_photo(client, "linkempf@example.com", gender="frau")
    b_id = client.get("/api/profiles/me", headers=b_headers).json()["id"]
    a_id = client.get("/api/profiles/me", headers=a).json()["id"]
    client.post("/api/swipes", json={"to_user_id": b_id, "action": "like"}, headers=a)
    client.post("/api/swipes", json={"to_user_id": a_id, "action": "like"}, headers=b_headers)
    match_id = client.get("/api/matches", headers=a).json()[0]["match_id"]

    client.post(
        f"/api/matches/{match_id}/messages",
        json={"content": "Schreib mir auf whatsapp.com/12345"},
        headers=a,
    )

    assert gesendet["ziel"] == "chats"
    assert gesendet["tag"] == f"chat:{match_id}"
    assert "whatsapp.com/12345" not in gesendet["text"], "zensiert, nicht im Original"


def test_langer_text_wird_gekuerzt(client, monkeypatch):
    monkeypatch.setattr(settings, "premium_enabled", False)
    gesendet = {}
    monkeypatch.setattr(
        push, "send",
        lambda db, user, title, body, target=None, tag=None: gesendet.update(text=body) or 1,
    )

    a = register_user_with_photo(client, "vielschreiber@example.com")
    b_headers = register_user_with_photo(client, "vielleser@example.com", gender="frau")
    b_id = client.get("/api/profiles/me", headers=b_headers).json()["id"]
    a_id = client.get("/api/profiles/me", headers=a).json()["id"]
    client.post("/api/swipes", json={"to_user_id": b_id, "action": "like"}, headers=a)
    client.post("/api/swipes", json={"to_user_id": a_id, "action": "like"}, headers=b_headers)
    match_id = client.get("/api/matches", headers=a).json()[0]["match_id"]

    from app.routers.messages import NOTIFICATION_PREVIEW_CHARS

    client.post(
        f"/api/matches/{match_id}/messages",
        json={"content": "A" * 400},
        headers=a,
    )
    assert len(gesendet["text"]) <= NOTIFICATION_PREVIEW_CHARS
    assert gesendet["text"].endswith("…")


# ---------------------------------------------------------------------------
# Zwei Kanaele, eine Frage
# ---------------------------------------------------------------------------

def test_android_und_ios_gehen_verschiedene_wege(client, monkeypatch):
    """Android ueber FCM, iOS direkt an APNs - fuer den Aufrufer ist es eines.

    Der Aufrufer weiss nicht, auf welchem Geraet jemand gerade liest, und soll
    es auch nicht wissen muessen.
    """
    headers = register_user(client, "zweigeraete@example.com")
    for plattform, token in (("android", "android-token-lang"), ("ios", "ios-token-lang-xyz")):
        client.post(
            "/api/notifications/token",
            json={"platform": plattform, "token": token},
            headers=headers,
        )

    gerufen = {"fcm": [], "apns": []}
    monkeypatch.setattr(
        push, "_send_fcm",
        lambda db, e, t_, b, z, **_: gerufen["fcm"].extend(x.token for x in e) or len(e),
    )
    monkeypatch.setattr(
        push, "_send_apns",
        lambda db, e, t_, b, z: gerufen["apns"].extend(x.token for x in e) or len(e),
    )

    db = TestingSessionLocal()
    try:
        anzahl = push.send(db, _user(db, "zweigeraete@example.com"), "Titel", "Text")
    finally:
        db.close()

    assert anzahl == 2
    assert gerufen["fcm"] == ["android-token-lang"]
    assert gerufen["apns"] == ["ios-token-lang-xyz"]


def test_ohne_apns_schluessel_passiert_nichts(client, monkeypatch):
    monkeypatch.setattr(settings, "apns_key_file", "")
    headers = register_user(client, "nurios@example.com")
    client.post(
        "/api/notifications/token",
        json={"platform": "ios", "token": "ios-ohne-schluessel"},
        headers=headers,
    )

    db = TestingSessionLocal()
    try:
        assert push.send(db, _user(db, "nurios@example.com"), "Titel", "Text") == 0
    finally:
        db.close()


def test_apns_schluessel_wird_zu_einem_jwt(monkeypatch, tmp_path):
    """Der ES256-Teil - Apple nimmt nichts anderes an.

    Geprueft wird die Form (drei Teile, kid und alg im Kopf, iss in den
    Angaben) und dass der Token zwischengespeichert wird: Apple laesst ihn
    hoechstens alle 20 Minuten neu erzeugen.
    """
    import base64
    import json as js

    from cryptography.hazmat.primitives import serialization
    from cryptography.hazmat.primitives.asymmetric import ec

    schluessel = ec.generate_private_key(ec.SECP256R1())
    datei = tmp_path / "apns.p8"
    datei.write_bytes(
        schluessel.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.PKCS8,
            encryption_algorithm=serialization.NoEncryption(),
        )
    )
    monkeypatch.setattr(settings, "apns_key_file", str(datei))
    monkeypatch.setattr(settings, "apns_key_id", "ABC123DEFG")
    monkeypatch.setattr(settings, "apns_team_id", "TEAM123456")
    monkeypatch.setattr(push, "_apns_jwt", {"wert": None, "erzeugt": 0.0})

    jwt = push._apns_jwt_token()
    kopf_b64, angaben_b64, signatur_b64 = jwt.split(".")

    def _lies(teil):
        return js.loads(base64.urlsafe_b64decode(teil + "=" * (-len(teil) % 4)))

    assert _lies(kopf_b64) == {"alg": "ES256", "kid": "ABC123DEFG"}
    assert _lies(angaben_b64)["iss"] == "TEAM123456"
    # r||s, nicht DER.
    assert len(base64.urlsafe_b64decode(signatur_b64 + "=" * (-len(signatur_b64) % 4))) == 64
    # Zweiter Aufruf liefert denselben Token, statt einen neuen zu erzeugen.
    assert push._apns_jwt_token() == jwt


# ---------------------------------------------------------------------------
# Nur wertlose Tokens loeschen
# ---------------------------------------------------------------------------

class _Antwort:
    def __init__(self, status_code, daten):
        import json

        self.status_code = status_code
        self._daten = daten
        self.text = json.dumps(daten)

    def json(self):
        return self._daten


def _fcm_fehler(status, code, message=""):
    return _Antwort(status, {"error": {"message": message, "details": [{"errorCode": code}]}})


@pytest.mark.parametrize("antwort, bleibt", [
    (_fcm_fehler(404, "UNREGISTERED"), False),
    (_fcm_fehler(403, "SENDER_ID_MISMATCH"), False),
    (_fcm_fehler(400, "INVALID_ARGUMENT",
                 "The registration token is not a valid FCM registration token"), False),
    # Unser Fehler, nicht der des Geraets:
    (_fcm_fehler(400, "INVALID_ARGUMENT", "Invalid value at 'message.android'"), True),
    (_Antwort(403, {"error": {"status": "PERMISSION_DENIED", "message": "Permission denied"}}), True),
    (_Antwort(404, {"error": {"status": "NOT_FOUND", "message": "project not found"}}), True),
])
def test_fcm_loescht_nur_wertlose_tokens(client, monkeypatch, antwort, bleibt):
    register_user(client, "fcmweg@example.com")
    monkeypatch.setattr(settings, "fcm_service_account_file", "da.json")
    monkeypatch.setattr(settings, "fcm_project_id", "projekt")
    monkeypatch.setattr(push, "_access_token", lambda: "zugriff")
    monkeypatch.setattr(push.requests, "post", lambda *a, **kw: antwort)
    db = TestingSessionLocal()
    try:
        user = _user(db, "fcmweg@example.com")
        push.register(db, user, "android", "fcm-token-lang")
        assert push.send(db, user, "Titel", "Text") == 0
        assert db.query(PushToken).count() == (1 if bleibt else 0)
    finally:
        db.close()


@pytest.mark.parametrize("status, grund, wertlos", [
    (410, "Unregistered", True),
    (400, "BadDeviceToken", True),
    (400, "DeviceTokenNotForTopic", True),
    (400, "BadTopic", False),
    # 403 heisst bei Apple: unser Schluessel. Loeschte bis 21.12.2026 alle iPhones.
    (403, "InvalidProviderToken", False),
    (403, "ExpiredProviderToken", False),
])
def test_apns_loescht_nur_wertlose_tokens(status, grund, wertlos):
    assert push._apns_token_wertlos(_Antwort(status, {"reason": grund})) is wertlos


# ---------------------------------------------------------------------------
# Match, wartende Profile, Erinnerungen
# ---------------------------------------------------------------------------

def _match_mit_fcm(client, monkeypatch, status=200):
    """B wartet (Android-Geraet), A loest das Match aus (ebenfalls Android)."""
    gesendet = []

    def _post(url, headers=None, json=None, timeout=None):
        gesendet.append(json["message"])
        return _Antwort(status, {})

    monkeypatch.setattr(settings, "premium_enabled", False)
    monkeypatch.setattr(settings, "fcm_service_account_file", "da.json")
    monkeypatch.setattr(settings, "fcm_project_id", "projekt")
    monkeypatch.setattr(push, "_access_token", lambda: "zugriff")
    monkeypatch.setattr(push.requests, "post", _post)
    monkeypatch.setattr("app.notifications.mailer.send_new_match", lambda *a, **kw: True)

    a = register_user_with_photo(client, "match-a@example.com", name="A")
    b = register_user_with_photo(client, "match-b@example.com", name="B", gender="frau")
    ids = {}
    for name, headers in (("a", a), ("b", b)):
        ids[name] = client.get("/api/profiles/me", headers=headers).json()["id"]
        client.post(
            "/api/notifications/token",
            json={"platform": "android", "token": f"geraet-von-{name}"},
            headers=headers,
        )
    client.post("/api/swipes", json={"to_user_id": ids["a"], "action": "like"}, headers=b)
    client.post("/api/swipes", json={"to_user_id": ids["b"], "action": "like"}, headers=a)
    assert push.wait_for_pushes(timeout=5) == 0
    return gesendet, ids, a, b


def test_match_geht_sofort_an_die_wartende_seite(client, monkeypatch):
    """Bis 21.12.2026 lag es nur im Abholfach - und kam dort nie an."""
    gesendet, ids, _, b = _match_mit_fcm(client, monkeypatch)

    # Nur B: A sieht das Match gerade in der App.
    assert [m["token"] for m in gesendet] == ["geraet-von-b"]
    assert gesendet[0]["data"]["target"] == "matches"
    assert gesendet[0]["android"]["priority"] == "high"
    assert gesendet[0]["android"]["notification"]["channel_id"] == push.CHANNEL_ACTIVITY

    db = TestingSessionLocal()
    try:
        zugestellt = {
            n.user_id: n.delivered_at is not None for n in db.query(PushNotification)
        }
    finally:
        db.close()
    assert zugestellt == {ids["a"]: False, ids["b"]: True}


def test_nicht_zugestelltes_match_bleibt_im_abholfach(client, monkeypatch):
    gesendet, ids, _, b = _match_mit_fcm(client, monkeypatch, status=503)
    assert len(gesendet) == 1
    db = TestingSessionLocal()
    try:
        eintrag = db.query(PushNotification).filter_by(user_id=ids["b"]).one()
        assert eintrag.delivered_at is None
    finally:
        db.close()


def test_abgeschalteter_schalter_gilt_auch_fuer_den_direkten_push(client, monkeypatch):
    monkeypatch.setattr(push, "send_activity", lambda *a, **kw: pytest.fail("abgeschaltet"))
    register_user(client, "stumm@example.com")
    db = TestingSessionLocal()
    try:
        user = _user(db, "stumm@example.com")
        user.notify_match_push = False
        db.commit()
        assert notifications.queue_push(
            db, user, NotificationTopic.new_match, "T", "B", dedupe_key="stumm-1"
        ) is False
    finally:
        db.close()


def test_hintergrundabgleich_macht_niemanden_online(client):
    headers = register_user(client, "tasche@example.com")
    db = TestingSessionLocal()
    try:
        user = _user(db, "tasche@example.com")
        user.last_seen_at = user.last_active_at = None
        db.commit()
        client.get("/api/profiles/me", headers={**headers, "X-Flexr-Background": "1"})
        db.refresh(user)
        assert user.last_seen_at is None and user.last_active_at is None
        client.get("/api/profiles/me", headers=headers)
        db.refresh(user)
        assert user.last_seen_at is not None and user.last_active_at is not None
    finally:
        db.close()
