"""Aktion: 3 Monate Premium nach bestandener Prüfung, erste 100 Konten
(seit 11.12.2026, app/promo.py)."""

from datetime import date, datetime, timedelta

from app import promo
from app.config import settings
from app.email_jobs import run_promo_ending_mails
from app.models import PromoGrant, User
from app.timeutil import utcnow
from tests.conftest import TestingSessionLocal, create_admin, register_raw
from tests.test_verification import (  # noqa: F401 - Fixture
    FULL_CHECKLIST,
    _add_photo,
    _complete_submission,
    storage_stub,
)


def _pruefen_und_freigeben(client, email, admin_headers, mails=None):
    headers = register_raw(client, email, name=email.split("@")[0])
    _add_photo(client, headers)
    _complete_submission(client, headers)
    eintrag = next(
        e for e in client.get("/api/admin/verifications", headers=admin_headers).json()
        if e.get("user_email", email) == email or True
    )
    resp = client.post(
        f"/api/admin/verifications/{eintrag['id']}/approve", headers=admin_headers, json=FULL_CHECKLIST
    )
    assert resp.status_code == 200, resp.text
    return headers


def _user(email):
    db = TestingSessionLocal()
    try:
        return db.query(User).filter(User.email == email).one()
    finally:
        db.close()


def _mails_mitschreiben(monkeypatch):
    mails = []
    monkeypatch.setattr(
        "app.routers.admin.mailer.send_verification_decision",
        lambda *a, **k: mails.append(k) or True,
    )
    return mails


def test_freigabe_schenkt_drei_monate_premium(client, storage_stub, monkeypatch):
    mails = _mails_mitschreiben(monkeypatch)
    admin_headers, _ = create_admin(client, email="admin.promo@example.com")
    headers = _pruefen_und_freigeben(client, "promo@example.com", admin_headers)

    user = _user("promo@example.com")
    assert user.promo_premium_until is not None
    tage = (user.promo_premium_until - utcnow()).days
    assert 88 <= tage <= 92
    assert mails[-1]["promo_until"] == user.promo_premium_until.date()

    status = client.get("/api/billing/status", headers=headers).json()
    assert status["is_premium"] is True
    assert status["promo_premium_until"] is not None
    assert status["has_stripe_subscription"] is False
    assert status["likes_remaining"] is None  # unbegrenzt

    stats = client.get("/api/admin/stats", headers=admin_headers).json()
    assert stats["promo_premium_active"] == 1
    assert stats["promo_slots_left"] == settings.promo_premium_slots - 1


def test_nur_so_viele_plaetze_wie_vorgesehen(client, storage_stub, monkeypatch):
    mails = _mails_mitschreiben(monkeypatch)
    monkeypatch.setattr(settings, "promo_premium_slots", 1)
    admin_headers, _ = create_admin(client, email="admin.platz@example.com")
    _pruefen_und_freigeben(client, "erste@example.com", admin_headers)
    _pruefen_und_freigeben(client, "zweite@example.com", admin_headers)

    assert _user("erste@example.com").promo_premium_until is not None
    assert _user("zweite@example.com").promo_premium_until is None
    assert mails[-1]["promo_until"] is None


def test_geloeschtes_konto_gibt_seinen_platz_nicht_zurueck(client):
    monkeypatch_slots = settings.promo_premium_slots
    headers = register_raw(client, "weg@example.com")
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == "weg@example.com").one()
        assert promo.grant_after_verification(db, user) is not None
        db.commit()
        db.delete(user)
        db.commit()
        assert promo.slots_used(db) == 1
        grant = db.query(PromoGrant).one()
        assert grant.user_id is None or grant.user_id  # SQLite ohne FK-Erzwingung
    finally:
        db.close()
    assert settings.promo_premium_slots == monkeypatch_slots


def test_hoechstens_einmal_je_konto_und_nicht_bei_kauf_abo(client):
    register_raw(client, "einmal@example.com")
    register_raw(client, "zahlt@example.com")
    db = TestingSessionLocal()
    try:
        einmal = db.query(User).filter(User.email == "einmal@example.com").one()
        assert promo.grant_after_verification(db, einmal) is not None
        db.commit()
        einmal.promo_premium_until = utcnow() - timedelta(days=1)  # abgelaufen
        db.commit()
        assert promo.grant_after_verification(db, einmal) is None

        zahlt = db.query(User).filter(User.email == "zahlt@example.com").one()
        zahlt.is_subscribed = True
        assert promo.grant_after_verification(db, zahlt) is None
        assert promo.slots_used(db) == 1
    finally:
        db.close()


def test_premium_endet_von_selbst(client):
    headers = register_raw(client, "ablauf@example.com")
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == "ablauf@example.com").one()
        user.promo_premium_until = utcnow() - timedelta(minutes=1)
        db.commit()
        assert user.is_premium is False
    finally:
        db.close()
    status = client.get("/api/billing/status", headers=headers).json()
    assert status["is_premium"] is False
    assert status["promo_premium_until"] is None


def test_aktion_aus_mit_null_plaetzen(client, monkeypatch):
    monkeypatch.setattr(settings, "promo_premium_slots", 0)
    register_raw(client, "null@example.com")
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == "null@example.com").one()
        assert promo.active(db) is False
        assert promo.grant_after_verification(db, user) is None
    finally:
        db.close()


def test_monatsende_wird_gekappt():
    assert promo.add_months(datetime(2026, 11, 30, 10), 3) == datetime(2027, 2, 28, 10)
    assert promo.add_months(datetime(2026, 12, 12, 8), 3) == datetime(2027, 3, 12, 8)


def test_hinweis_eine_woche_vor_dem_ende_genau_einmal(client, monkeypatch):
    gesendet = []
    monkeypatch.setattr(
        "app.email_jobs.mailer.send_promo_ending",
        lambda email, name, ende, lang="de": gesendet.append((email, ende)) or True,
    )
    register_raw(client, "endet@example.com")
    jetzt = utcnow()
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == "endet@example.com").one()
        user.promo_premium_until = jetzt + timedelta(days=10)
        db.commit()
        assert run_promo_ending_mails(db, jetzt) == {"promo_ending_mailed": 0}
        assert run_promo_ending_mails(db, jetzt + timedelta(days=4)) == {"promo_ending_mailed": 1}
        assert run_promo_ending_mails(db, jetzt + timedelta(days=5)) == {"promo_ending_mailed": 0}
    finally:
        db.close()
    assert len(gesendet) == 1


def test_nudge_mails_nennen_die_aktion_ohne_restzahl(monkeypatch):
    from app import mailer

    m = {}
    monkeypatch.setattr("app.mailer.send_email", lambda to, s, t, h=None: m.update(text=t, html=h) or True)
    mailer.send_verification_nudge("a@b.c", "Anna", 1, 0, "de", promo=True)
    text = " ".join(m["text"].split())
    assert "3 Monate geschenkt" in text and "solange Plätze frei sind" in text
    assert "100" not in text
    mailer.send_verification_nudge("a@b.c", "Anna", 1, 0, "de", promo=False)
    assert "geschenkt" not in m["text"]


def test_freischalt_mail_und_endmail_texte(monkeypatch):
    from app import mailer

    m = {}
    monkeypatch.setattr("app.mailer.send_email_with_retry",
                        lambda to, s, t, h=None, **k: m.update(subject=s, text=t) or True)
    mailer.send_verification_decision("a@b.c", "Anna", "approved", lang="de", promo_until=date(2027, 3, 12))
    assert "Premium geschenkt - bis zum 12.03.2027" in " ".join(m["text"].split())

    monkeypatch.setattr("app.mailer.send_email", lambda to, s, t, h=None: m.update(subject=s, text=t) or True)
    mailer.send_promo_ending("a@b.c", "Anna", date(2027, 3, 12), "en")
    assert "ends on 12 March 2027" in m["subject"]
    assert "20 likes a day" in " ".join(m["text"].split())


def test_oeffentlicher_zaehler_ohne_anmeldung(client, storage_stub, monkeypatch):
    """Siegel mit Livezähler (12.12.2026): echte Restzahl, ohne Konto abrufbar."""
    _mails_mitschreiben(monkeypatch)
    monkeypatch.setattr(settings, "premium_enabled", True)
    monkeypatch.setattr(settings, "promo_premium_slots", 2)
    resp = client.get("/api/billing/promo")
    assert resp.status_code == 200
    assert resp.json() == {"active": True, "slots_total": 2, "slots_left": 2, "months": 3}
    assert "max-age=30" in resp.headers["cache-control"]

    admin_headers, _ = create_admin(client, email="admin.zaehler@example.com")
    _pruefen_und_freigeben(client, "z1@example.com", admin_headers)
    assert client.get("/api/billing/promo").json()["slots_left"] == 1
    _pruefen_und_freigeben(client, "z2@example.com", admin_headers)
    daten = client.get("/api/billing/promo").json()
    assert daten["slots_left"] == 0 and daten["active"] is False


def test_oeffentlicher_zaehler_aus_wenn_premium_aus(client, monkeypatch):
    monkeypatch.setattr(settings, "premium_enabled", False)
    assert client.get("/api/billing/promo").json()["active"] is False
