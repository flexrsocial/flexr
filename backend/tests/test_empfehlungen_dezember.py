"""Umgesetzte Empfehlungen aus dem Durchgang vom 28.12.2026."""

import pytest

from app import rate_limit, stripe_client
from app.routers import verification
from app.security import user_id_from_token
from tests.conftest import add_required_photos, register_raw, register_user


@pytest.fixture
def limits():
    rate_limit.limiter.reset()
    rate_limit.limiter.enabled = True
    yield
    rate_limit.limiter.enabled = False
    rate_limit.limiter.reset()


def test_foto_uploads_sind_je_konto_begrenzt(client, limits):
    """Zwei Konten hinter derselben Adresse nehmen sich nichts weg."""
    eins = register_user(client, "limit.eins@example.com")
    zwei = register_user(client, "limit.zwei@example.com")

    def presign(headers):
        return client.post("/api/profiles/me/photos/presign", headers=headers,
                           json={"content_type": "image/jpeg"}).status_code

    assert [presign(eins) for _ in range(60)] == [200] * 60
    assert presign(eins) == 429
    assert presign(zwei) == 200


def test_kaputtes_token_ergibt_keine_konto_id():
    assert user_id_from_token("kein.gueltiges.token") is None
    assert user_id_from_token("") is None


def _selfie_vorgang(client, email):
    headers = register_raw(client, email)
    add_required_photos(client, headers)
    user_id = client.get("/api/profiles/me", headers=headers).json()["id"]
    prompts = client.post("/api/verification/start", headers=headers).json()["prompts"]
    return headers, {"selfies": [
        {"prompt": p, "object_key": f"users/{user_id}/verify/{i}.jpg"}
        for i, p in enumerate(prompts)
    ]}


def test_selfie_ohne_datei_im_storage_wird_abgewiesen(client, monkeypatch):
    def fehlt(key):
        raise RuntimeError("404")

    headers, body = _selfie_vorgang(client, "selfie.fehlt@example.com")
    monkeypatch.setattr(verification.storage, "inspect_uploaded_image", fehlt)
    assert client.post("/api/verification/submit", headers=headers, json=body).status_code == 400
    status = client.get("/api/verification/status", headers=headers).json()
    assert status["next_step"] == "selfie"

    # Nach dem erneuten Hochladen geht es ohne Neustart weiter.
    monkeypatch.setattr(verification.storage, "inspect_uploaded_image",
                        lambda key: {"ok": True, "size": 10, "detected": "image/jpeg"})
    antwort = client.post("/api/verification/submit", headers=headers, json=body)
    assert antwort.json()["next_step"] == "document"


def test_selfie_ohne_bildinhalt_wird_abgewiesen_und_geloescht(client, monkeypatch):
    geloescht = []
    headers, body = _selfie_vorgang(client, "selfie.kaputt@example.com")
    monkeypatch.setattr(verification.storage, "inspect_uploaded_image",
                        lambda key: {"ok": False, "size": 3, "detected": None})
    monkeypatch.setattr(verification.storage, "delete_objects_verified",
                        lambda keys: geloescht.extend(keys) or [])
    assert client.post("/api/verification/submit", headers=headers, json=body).status_code == 400
    assert geloescht == [body["selfies"][0]["object_key"]]


@pytest.mark.parametrize("sprache, erwartet", [("de", "de"), ("en", "en"), ("", "de")])
def test_stripe_seiten_folgen_der_sprache_des_kontos(monkeypatch, sprache, erwartet):
    gesehen = []

    def anlegen(**kwargs):
        gesehen.append(kwargs["locale"])
        return type("Sitzung", (), {"url": "https://stripe.test"})()

    monkeypatch.setattr(stripe_client.stripe.checkout.Session, "create", anlegen)
    monkeypatch.setattr(stripe_client.stripe.billing_portal.Session, "create", anlegen)
    stripe_client.create_checkout_session("a@example.com", "u1", sprache)
    stripe_client.create_portal_session("cus_1", sprache)
    assert gesehen == [erwartet, erwartet]
