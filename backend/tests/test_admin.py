from tests.conftest import TestingSessionLocal, create_admin, register_user


def test_admin_login_wrong_password(client):
    create_admin(client, email="wrongpw@example.com")
    resp = client.post(
        "/api/admin/auth/login",
        json={"email": "wrongpw@example.com", "password": "falsch"},
    )
    assert resp.status_code == 401


def test_admin_login_locks_after_repeated_failures(client):
    # Kontobezogene Sperre zusaetzlich zur IP-Rate-Limitierung - schuetzt
    # auch gegen einen Angreifer, der von vielen verschiedenen IPs aus
    # probiert.
    email = "lockout@example.com"
    create_admin(client, email=email, password="richtigesPasswort123")

    for _ in range(5):
        resp = client.post(
            "/api/admin/auth/login",
            json={"email": email, "password": "falsch"},
        )
        assert resp.status_code == 401

    # Sechster Versuch, diesmal mit dem richtigen Passwort - das Konto ist
    # trotzdem gesperrt, weil der Schwellenwert schon erreicht wurde.
    resp = client.post(
        "/api/admin/auth/login",
        json={"email": email, "password": "richtigesPasswort123"},
    )
    assert resp.status_code == 401
    assert "gesperrt" in resp.json()["detail"]


def test_admin_login_resets_failed_attempts_on_success(client):
    email = "resetlock@example.com"
    create_admin(client, email=email, password="richtigesPasswort123")

    for _ in range(3):
        resp = client.post(
            "/api/admin/auth/login",
            json={"email": email, "password": "falsch"},
        )
        assert resp.status_code == 401

    # Unter dem Schwellenwert, richtiges Passwort schaltet frei und setzt
    # den Zaehler zurueck.
    resp = client.post(
        "/api/admin/auth/login",
        json={"email": email, "password": "richtigesPasswort123"},
    )
    assert resp.status_code == 200

    from app.models import AdminUser
    from tests.conftest import TestingSessionLocal

    db = TestingSessionLocal()
    try:
        admin = db.query(AdminUser).filter(AdminUser.email == email).first()
        assert admin.failed_login_attempts == 0
        assert admin.locked_until is None
    finally:
        db.close()


def test_regular_user_token_cannot_access_admin_endpoints(client):
    user_headers = register_user(client, "notadmin@example.com")
    resp = client.get("/api/admin/users", headers=user_headers)
    assert resp.status_code == 401


def test_admin_token_cannot_access_user_endpoints(client):
    admin_headers, _ = create_admin(client, email="adminonly@example.com")
    resp = client.get("/api/profiles/me", headers=admin_headers)
    assert resp.status_code == 401


def test_admin_list_and_detail_users(client):
    admin_headers, _ = create_admin(client, email="admin2@example.com")
    register_user(client, "listed@example.com", name="Listed User")

    listing = client.get("/api/admin/users", headers=admin_headers)
    assert listing.status_code == 200
    users = listing.json()
    assert any(u["email"] == "listed@example.com" for u in users)

    user_id = next(u["id"] for u in users if u["email"] == "listed@example.com")
    detail = client.get(f"/api/admin/users/{user_id}", headers=admin_headers)
    assert detail.status_code == 200
    assert detail.json()["name"] == "Listed User"


def test_admin_search_users(client):
    admin_headers, _ = create_admin(client, email="admin3@example.com")
    register_user(client, "findme@example.com", name="Findable")
    register_user(client, "other@example.com", name="Other")

    resp = client.get("/api/admin/users", headers=admin_headers, params={"q": "findable"})
    assert resp.status_code == 200
    results = resp.json()
    assert len(results) == 1
    assert results[0]["email"] == "findme@example.com"


def test_admin_ban_blocks_login_and_unban_restores(client, monkeypatch):
    mails = []
    monkeypatch.setattr(
        "app.routers.admin.mailer.send_moderation_decision",
        lambda *args, **kwargs: mails.append((args, kwargs)) or True,
    )
    admin_headers, _ = create_admin(client, email="admin4@example.com")
    register_user(client, "tobeban@example.com")

    users = client.get("/api/admin/users", headers=admin_headers).json()
    user_id = next(u["id"] for u in users if u["email"] == "tobeban@example.com")

    ban_resp = client.post(
        f"/api/admin/users/{user_id}/ban",
        headers=admin_headers,
        json={"reason": "Fake-Profil mit fremden Fotos"},
    )
    assert ban_resp.status_code == 200
    assert ban_resp.json()["is_banned"] is True

    login_resp = client.post(
        "/api/auth/login",
        json={"email": "tobeban@example.com", "password": "supersecret123"},
    )
    assert login_resp.status_code == 403
    # Art. 17 DSA: Begruendung und Widerspruchsweg stehen im Fehler-Detail
    detail = login_resp.json()["detail"]
    assert detail["moderation_reason"] == "Fake-Profil mit fremden Fotos"
    assert "widersprechen" in detail["appeal_hint"]

    unban_resp = client.post(f"/api/admin/users/{user_id}/unban", headers=admin_headers)
    assert unban_resp.status_code == 200
    assert unban_resp.json()["is_banned"] is False
    assert len(mails) == 2
    assert "gesperrt" in mails[0][0][2]
    assert mails[1][1]["appeal"] is False

    login_resp2 = client.post(
        "/api/auth/login",
        json={"email": "tobeban@example.com", "password": "supersecret123"},
    )
    assert login_resp2.status_code == 200


def test_admin_delete_user_cascades(client):
    admin_headers, _ = create_admin(client, email="admin5@example.com")
    headers_a = register_user(
        client, "cascade.a@example.com", name="A", gender="mann"
    )
    headers_b = register_user(
        client, "cascade.b@example.com", name="B", gender="frau"
    )
    user_a = client.get("/api/profiles/me", headers=headers_a).json()
    user_b = client.get("/api/profiles/me", headers=headers_b).json()

    # Swipe, Match, Report und Block erzeugen, damit wir Cascade-Delete testen
    client.post("/api/swipes", headers=headers_a, json={"to_user_id": user_b["id"], "action": "like"})
    client.post("/api/swipes", headers=headers_b, json={"to_user_id": user_a["id"], "action": "like"})
    client.post(
        "/api/reports",
        headers=headers_a,
        json={"reported_user_id": user_b["id"], "reason": "Testmeldung"},
    )
    client.post("/api/blocks", headers=headers_a, json={"user_id": user_b["id"]})

    delete_resp = client.delete(f"/api/admin/users/{user_b['id']}", headers=admin_headers)
    assert delete_resp.status_code == 200
    assert delete_resp.json()["deleted"] is True

    detail_resp = client.get(f"/api/admin/users/{user_b['id']}", headers=admin_headers)
    assert detail_resp.status_code == 404


def test_admin_loeschung_beendet_stripe_abo_oder_bricht_ab(client, monkeypatch):
    from app import stripe_client
    from app.models import User

    admin_headers, _ = create_admin(client, email="admin-abo@example.com")
    register_user(client, "abo.admin@example.com")
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == "abo.admin@example.com").one()
        user.is_subscribed, user.stripe_subscription_id = True, "sub_admin_1"
        user_id = user.id
        db.commit()
    finally:
        db.close()

    def kaputt(_):
        raise RuntimeError("Stripe nicht erreichbar")

    monkeypatch.setattr(stripe_client, "cancel_subscription_at_period_end", kaputt)
    resp = client.delete(f"/api/admin/users/{user_id}", headers=admin_headers)
    assert resp.status_code == 502
    assert client.get(f"/api/admin/users/{user_id}", headers=admin_headers).status_code == 200

    gekuendigt = []
    monkeypatch.setattr(stripe_client, "cancel_subscription_at_period_end", gekuendigt.append)
    assert client.delete(f"/api/admin/users/{user_id}", headers=admin_headers).status_code == 200
    assert gekuendigt == ["sub_admin_1"]


def test_photo_starts_pending_and_hidden_from_deck(client):
    """Frisch hochgeladene Fotos sind pending und damit unsichtbar für andere.
    Ins Deck kommt ein Profil erst mit MIN_PHOTOS freigegebenen Fotos (seit
    15.10.2026, vorher genuegte eines) - und es verschwindet wieder, sobald
    eine Ablehnung es unter diese Zahl drueckt."""
    from app.models import MIN_PHOTOS

    admin_headers, _ = create_admin(client, email="admin6@example.com")
    headers_a = register_user(
        client, "photodeck.a@example.com", name="A", gender="mann"
    )
    headers_b = register_user(
        client, "photodeck.b@example.com", name="B", gender="frau"
    )
    user_b = client.get("/api/profiles/me", headers=headers_b).json()

    for _ in range(MIN_PHOTOS):
        presign = client.post(
            "/api/profiles/me/photos/presign",
            headers=headers_b,
            json={"content_type": "image/jpeg"},
        ).json()
        add_resp = client.post(
            "/api/profiles/me/photos", headers=headers_b, json={"object_key": presign["object_key"]}
        )
        assert add_resp.json()["photos"][-1]["status"] == "pending"

    def b_im_deck():
        deck = client.get("/api/swipes/deck", headers=headers_a).json()
        return next((p for p in deck if p["id"] == user_b["id"]), None)

    assert b_im_deck() is None

    pending = client.get("/api/admin/photos", headers=admin_headers, params={"status": "pending"})
    assert pending.status_code == 200
    fotos_b = [p["id"] for p in pending.json() if p["user_id"] == user_b["id"]]
    assert len(fotos_b) == MIN_PHOTOS

    # Bis auf eines freigeben: noch nicht genug.
    for photo_id in fotos_b[:-1]:
        approve_resp = client.post(f"/api/admin/photos/{photo_id}/approve", headers=admin_headers)
        assert approve_resp.status_code == 200
        assert approve_resp.json()["status"] == "approved"
    assert b_im_deck() is None

    client.post(f"/api/admin/photos/{fotos_b[-1]}/approve", headers=admin_headers)
    kandidat = b_im_deck()
    assert kandidat is not None
    assert len(kandidat["photos"]) == MIN_PHOTOS

    reject_resp = client.post(f"/api/admin/photos/{fotos_b[0]}/reject", headers=admin_headers)
    assert reject_resp.status_code == 200
    assert reject_resp.json()["status"] == "rejected"
    assert b_im_deck() is None


def test_admin_reports_list(client):
    admin_headers, _ = create_admin(client, email="admin7@example.com")
    headers_a = register_user(
        client, "reportlist.a@example.com", name="A", gender="mann"
    )
    headers_b = register_user(
        client, "reportlist.b@example.com", name="B", gender="frau"
    )
    user_b = client.get("/api/profiles/me", headers=headers_b).json()
    client.post(
        "/api/reports",
        headers=headers_a,
        json={"reported_user_id": user_b["id"], "reason": "Beispielgrund"},
    )

    resp = client.get("/api/admin/reports", headers=admin_headers)
    assert resp.status_code == 200
    reports = resp.json()
    assert any(r["reported_id"] == user_b["id"] and r["reason"] == "Beispielgrund" for r in reports)


def test_admin_dismiss_report(client):
    admin_headers, _ = create_admin(client, email="admin.dismiss@example.com")
    headers_a = register_user(client, "dismiss.a@example.com", name="A", gender="mann")
    headers_b = register_user(client, "dismiss.b@example.com", name="B", gender="frau")
    user_b = client.get("/api/profiles/me", headers=headers_b).json()
    client.post(
        "/api/reports",
        headers=headers_a,
        json={"reported_user_id": user_b["id"], "reason": "Nichts dran"},
    )

    reports = client.get("/api/admin/reports", headers=admin_headers).json()
    assert len(reports) == 1
    report_id = reports[0]["id"]
    assert client.get("/api/admin/stats", headers=admin_headers).json()["open_reports"] == 1

    resp = client.post(
        f"/api/admin/reports/{report_id}/decide",
        headers=admin_headers,
        json={"outcome": "no_action", "decision_note": "Geprueft, kein Verstoss."},
    )
    assert resp.status_code == 200

    # Verschwindet aus der offenen Liste und aus dem Stats-Zähler
    assert client.get("/api/admin/reports", headers=admin_headers).json() == []
    assert client.get("/api/admin/stats", headers=admin_headers).json()["open_reports"] == 0


def test_admin_dismiss_unknown_report_404(client):
    admin_headers, _ = create_admin(client, email="admin.dismiss404@example.com")
    resp = client.post(
        "/api/admin/reports/gibt-es-nicht/decide",
        headers=admin_headers,
        json={"outcome": "no_action", "decision_note": "Existiert nicht."},
    )
    assert resp.status_code == 404


def test_admin_stats(client):
    admin_headers, _ = create_admin(client, email="admin8@example.com")
    register_user(client, "stats.a@example.com")

    resp = client.get("/api/admin/stats", headers=admin_headers)
    assert resp.status_code == 200
    stats = resp.json()
    assert stats["total_users"] >= 1
    assert stats["free_users"] >= 1
    # Neue Aufgaben-/Zugriffsfelder vorhanden
    for key in ("pending_verifications", "flagged_messages", "pending_gyms", "open_notices",
                "active_today", "new_today"):
        assert key in stats


def test_admin_zaehlt_und_filtert_store_abos(client):
    """Ein im Play Store gekauftes Abo ist ein Abo - bis 14.10.2026 zaehlten
    Dashboard und Nutzerfilter nur Stripe und fuehrten es als Gratis."""
    from datetime import timedelta

    from app.models import User
    from app.timeutil import utcnow
    from tests.conftest import TestingSessionLocal

    admin_headers, _ = create_admin(client, email="admin.store@example.com")
    register_user(client, "store.kunde@example.com")
    register_user(client, "store.abgelaufen@example.com")
    register_user(client, "gratis.kunde@example.com")
    db = TestingSessionLocal()
    try:
        db.query(User).filter_by(email="store.kunde@example.com").one().store_premium_until = (
            utcnow() + timedelta(days=20))
        db.query(User).filter_by(email="store.abgelaufen@example.com").one().store_premium_until = (
            utcnow() - timedelta(days=1))
        db.commit()
    finally:
        db.close()

    stats = client.get("/api/admin/stats", headers=admin_headers).json()
    assert stats["active_subscriptions"] == 1
    assert stats["free_users"] == stats["total_users"] - 1

    premium = client.get("/api/admin/users?subscribed=true", headers=admin_headers).json()
    assert [u["email"] for u in premium] == ["store.kunde@example.com"]
    assert premium[0]["has_store_premium"] is True
    gratis = {u["email"] for u in
              client.get("/api/admin/users?subscribed=false", headers=admin_headers).json()}
    assert {"store.abgelaufen@example.com", "gratis.kunde@example.com"} <= gratis
    assert "store.kunde@example.com" not in gratis

    detail = client.get(f"/api/admin/users/{premium[0]['id']}", headers=admin_headers).json()
    assert detail["has_store_premium"] is True
    assert detail["store_premium_until"]


def test_neu_heute_zaehlt_nach_wiener_tag(client, monkeypatch):
    """Registrierung um 23:30 UTC ist in Wien schon der naechste Tag."""
    from datetime import date, datetime

    from app.models import User
    from app.routers import admin as admin_router
    from tests.conftest import TestingSessionLocal

    admin_headers, _ = create_admin(client, email="admin.tag@example.com")
    register_user(client, "spaet@example.com")
    register_user(client, "frueh@example.com")
    db = TestingSessionLocal()
    try:
        # 14.10.2026 23:30 UTC = 15.10. 01:30 Wien; 13.10. 23:30 UTC = 14.10. Wien
        db.query(User).filter_by(email="spaet@example.com").one().created_at = datetime(2026, 10, 14, 23, 30)
        db.query(User).filter_by(email="frueh@example.com").one().created_at = datetime(2026, 10, 13, 21, 30)
        db.commit()
    finally:
        db.close()

    class _Heute(date):
        @classmethod
        def today(cls):
            return date(2026, 10, 15)

    monkeypatch.setattr(admin_router, "date", _Heute)
    assert client.get("/api/admin/stats", headers=admin_headers).json()["new_today"] == 1


def test_admin_access_stats(client):
    admin_headers, _ = create_admin(client, email="admin.access@example.com")
    # Ein Nutzer greift zu (Profilabruf triggert die Zugriffserfassung)
    headers = register_user(client, "accessuser@example.com")
    client.get("/api/profiles/me", headers=headers)

    resp = client.get("/api/admin/access-stats?days=7", headers=admin_headers)
    assert resp.status_code == 200
    data = resp.json()
    assert len(data["daily"]) == 7
    # Der heutige Tag ist der letzte Eintrag und zählt den aktiven Nutzer
    assert data["daily"][-1]["count"] >= 1
    assert any(c["country"] == "AT" and c["count"] >= 1 for c in data["countries"])


def test_tageszugriff_doppelt_eingetragen_bleibt_eine_zeile(client):
    """Parallele erste Anfragen eines Tages (Web-App: /me und /billing/status
    gleichzeitig) endeten bis 14.10.2026 an uq_daily_access mit HTTP 500.
    Das Eintragen ist jetzt ein INSERT ... ON CONFLICT DO NOTHING."""
    from app.models import DailyAccess, User
    from app.security import _record_daily_access
    from tests.conftest import TestingSessionLocal

    headers = register_user(client, "doppelt@example.com")
    client.get("/api/profiles/me", headers=headers)  # erster Eintrag
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter_by(email="doppelt@example.com").one()
        _record_daily_access(db, user)
        _record_daily_access(db, user)
        db.commit()
        assert db.query(DailyAccess).filter_by(user_id=user.id).count() == 1
    finally:
        db.close()


def test_admin_kachel_und_filter_pruefung_nie_begonnen(client):
    """Seit 11.12.2026: wie viele Konten registriert sind, aber nie ein Selfie
    eingereicht haben - und welche."""
    import json

    from app.models import User, VerificationRequest, VerificationStatus
    from tests.conftest import register_raw

    admin_headers, _ = create_admin(client, email="admin.nie@example.com")
    register_user(client, "frei@example.com")               # freigeschaltet
    register_raw(client, "nie@example.com", name="Nie")       # kein Vorgang
    register_raw(client, "offen@example.com", name="Offen")   # nur in_progress
    register_raw(client, "selfie@example.com", name="Selfie")  # Selfie da
    db = TestingSessionLocal()
    try:
        ids = {u.email: u.id for u in db.query(User)}
        for email, status in (("offen@example.com", VerificationStatus.in_progress),
                              ("selfie@example.com", VerificationStatus.id_required)):
            db.add(VerificationRequest(user_id=ids[email], status=status,
                                       prompts=json.dumps(["x"])))
        db.commit()
    finally:
        db.close()

    stats = client.get("/api/admin/stats", headers=admin_headers).json()
    assert stats["verification_not_started"] == 2

    names = {u["name"] for u in client.get(
        "/api/admin/users?verification_not_started=true", headers=admin_headers).json()}
    assert names == {"Nie", "Offen"}
    rest = {u["email"] for u in client.get(
        "/api/admin/users?verification_not_started=false", headers=admin_headers).json()}
    assert "selfie@example.com" in rest and "nie@example.com" not in rest


def test_admin_delete_all_rejected_photos(client):
    """Knopf „Alle löschen“ im Tab „Abgelehnt“: nur abgelehnte Fotos gehen,
    ausstehende bleiben."""
    admin_headers, _ = create_admin(client, email="admin-bulk@example.com")
    headers = register_user(client, "bulkreject@example.com", name="Bulk", gender="frau")
    for _ in range(3):
        presign = client.post(
            "/api/profiles/me/photos/presign", headers=headers, json={"content_type": "image/jpeg"}
        ).json()
        client.post("/api/profiles/me/photos", headers=headers, json={"object_key": presign["object_key"]})
    me = client.get("/api/profiles/me", headers=headers).json()
    ids = [p["id"] for p in me["photos"]]
    for photo_id in ids[:2]:
        assert client.post(f"/api/admin/photos/{photo_id}/reject", headers=admin_headers).status_code == 200

    resp = client.delete("/api/admin/photos/rejected", headers=admin_headers)
    assert resp.status_code == 200
    assert resp.json()["deleted"] == 2

    rejected = client.get("/api/admin/photos", headers=admin_headers, params={"status": "rejected"}).json()
    assert rejected == []
    pending = client.get("/api/admin/photos", headers=admin_headers, params={"status": "pending"}).json()
    assert [p["id"] for p in pending] == [ids[2]]

    # Ohne Admin-Login kein Zugriff.
    assert client.delete("/api/admin/photos/rejected", headers=headers).status_code in (401, 403)
