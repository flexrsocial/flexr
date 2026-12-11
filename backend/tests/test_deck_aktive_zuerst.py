"""Deck: kürzlich Aktive zuerst, lange Inaktive ans Ende (seit 11.12.2026).

Anlass: Das meistgelikte Profil der Produktion war seit drei Monaten nicht
mehr aktiv - die Likes liefen ins Leere.
"""

from datetime import timedelta

from app.models import User
from app.routers import swipes
from app.timeutil import utcnow
from tests.conftest import GYM_GRAZ, GYM_WIEN, GYM_WIEN_2, TestingSessionLocal, register_user, register_user_with_photo


def _zuletzt_aktiv(email, vor):
    db = TestingSessionLocal()
    try:
        db.query(User).filter(User.email == email).one().last_active_at = utcnow() - vor
        db.commit()
    finally:
        db.close()


def _deck(client, headers):
    return [p["name"] for p in client.get("/api/swipes/deck", headers=headers).json()]


def test_im_selben_studio_zuletzt_aktive_zuerst(client):
    ich = register_user(client, "ich@example.com", gender="mann", gym=GYM_WIEN)
    for name, tage in (("Gestern", 1), ("Heute", 0), ("Letztewoche", 7)):
        register_user_with_photo(client, f"{name.lower()}@example.com", name=name, gender="frau", gym=GYM_WIEN_2)
        _zuletzt_aktiv(f"{name.lower()}@example.com", timedelta(days=tage, hours=1))
    assert _deck(client, ich) == ["Heute", "Gestern", "Letztewoche"]


def test_lange_inaktive_kommen_ans_ende_auch_hinter_weitere_studios(client, monkeypatch):
    from tests.test_location import _mit_premium

    ich = register_user(client, "ich2@example.com", gender="mann", gym=GYM_WIEN)
    _mit_premium(client, ich)
    assert client.patch("/api/profiles/me", headers=ich, json={"search_radius_km": 250}).status_code == 200
    register_user_with_photo(client, "ruhend@example.com", name="Ruhend", gender="frau", gym=GYM_WIEN_2)
    _zuletzt_aktiv("ruhend@example.com", timedelta(days=90))
    register_user_with_photo(client, "graz@example.com", name="Grazerin", gender="frau", gym=GYM_GRAZ)
    _zuletzt_aktiv("graz@example.com", timedelta(days=2))

    assert _deck(client, ich) == ["Grazerin", "Ruhend"]


def test_inaktive_bleiben_sichtbar_wenn_sonst_niemand_da_ist(client):
    ich = register_user(client, "ich3@example.com", gender="mann", gym=GYM_WIEN)
    register_user_with_photo(client, "allein@example.com", name="Allein", gender="frau", gym=GYM_WIEN_2)
    _zuletzt_aktiv("allein@example.com", timedelta(days=200))
    assert _deck(client, ich) == ["Allein"]


def test_volles_deck_verdraengt_die_inaktiven(client, monkeypatch):
    monkeypatch.setattr(swipes, "DECK_SIZE", 2)
    ich = register_user(client, "ich4@example.com", gender="mann", gym=GYM_WIEN)
    register_user_with_photo(client, "alt@example.com", name="Alt", gender="frau", gym=GYM_WIEN)
    _zuletzt_aktiv("alt@example.com", timedelta(days=61))
    for name in ("Aktiv1", "Aktiv2"):
        register_user_with_photo(client, f"{name.lower()}@example.com", name=name, gender="frau", gym=GYM_WIEN_2)
        _zuletzt_aktiv(f"{name.lower()}@example.com", timedelta(days=3))
    db = TestingSessionLocal()
    try:
        me = db.query(User).filter(User.email == "ich4@example.com").one()
        deck = swipes.deck_profiles(db, me, limit=2)
    finally:
        db.close()
    assert sorted(p.name for p in deck) == ["Aktiv1", "Aktiv2"]
