import os
from app.timeutil import utcnow

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("JWT_SECRET", "test-secret-for-pytest")
# Lokale .env-Dateien duerfen die Tests nie mit einem echten oder absichtlich
# ungueltigen SMTP-Relay verbinden. Versandpfade werden gezielt per monkeypatch
# getestet; der Normalfall bleibt rein lokal und dadurch schnell.
os.environ.setdefault("SMTP_HOST", "")
os.environ.setdefault("SMTP_FROM", "")
# Gleiches gilt fuer Stripe: Auf dem Produktionsserver liegt ein echter Key in
# backend/.env. Ohne explizite Testwerte wuerde pytest diesen uebernehmen und
# der Checkout-Test statt des erwarteten lokalen Fehlers einen echten
# Stripe-Aufruf starten. Leere Umgebungswerte haben Vorrang vor der .env und
# halten die gesamte Suite garantiert frei von externen Zahlungsvorgaengen.
os.environ.setdefault("STRIPE_SECRET_KEY", "")
os.environ.setdefault("STRIPE_WEBHOOK_SECRET", "")
os.environ.setdefault("STRIPE_PRICE_ID", "")
# Im Betrieb ist FLEXR Premium noch nicht scharf geschaltet
# (PREMIUM_ENABLED=False, siehe app/config.py) - die Beta laeuft fuer alle
# unbegrenzt. Die Suite laeuft trotzdem im **eingeschalteten** Zustand: Nur so
# werden Preis, Checkout, Webhook und vor allem die Grenzen fuer
# Standardnutzer ueberhaupt geprueft, und genau die werden spaeter scharf
# geschaltet. Der ausgeschaltete Zustand hat eigene Tests (test_premium.py);
# sie legen den Schalter gezielt per monkeypatch um.
os.environ.setdefault("PREMIUM_ENABLED", "true")
# Startboost (voller Umkreis ohne Premium mit Enddatum) fuer die Suite
# abgelaufen: Geprueft werden die Grenzen, die danach wieder von selbst
# greifen - sonst haengt das Ergebnis vom Kalender ab. Der Boost selbst hat
# eigene Tests (test_premium.py), die das Datum gezielt umstellen.
os.environ.setdefault("RADIUS_BOOST_LAST_DAY", "2026-10-12")
# Ebenso der unbefristet freie Umkreis (seit 07.11.2026): aus, damit die
# Grenzen fuer Standardkonten weiter geprueft werden. Eigene Tests in
# test_startradius.py schalten ihn gezielt ein.
os.environ.setdefault("RADIUS_FREE_FOR_ALL", "false")
# Objekt-Storage: Presigned URLs entstehen rein lokal, brauchen aber einen
# Endpunkt. Bis zum 22.09.2026 kam der unbemerkt aus der lokalen backend/.env -
# in einem frischen Klon (CI) scheiterten 44 Tests mit "Invalid endpoint".
# Feste Testwerte statt der .env; kein Test spricht den Storage wirklich an.
# 127.0.0.1:9 (discard) lehnt sofort ab - Aufraeum-Aufrufe, die doch zum
# Storage wollen, scheitern damit in Millisekunden statt nach DNS-Timeouts.
os.environ.setdefault("S3_ENDPOINT_URL", "http://127.0.0.1:9")
os.environ.setdefault("AWS_MAX_ATTEMPTS", "1")
os.environ.setdefault("S3_ACCESS_KEY_ID", "test")
os.environ.setdefault("S3_SECRET_ACCESS_KEY", "test")
os.environ.setdefault("S3_BUCKET_NAME", "test-bucket")
os.environ.setdefault("S3_PRIVATE_BUCKET_NAME", "")
os.environ.setdefault("S3_PUBLIC_BASE_URL", "https://flexr.social/photos")
os.environ.setdefault("S3_REGION", "auto")

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool, StaticPool

from app import database
from app.database import Base, get_db
from app.main import app
from app.rate_limit import limiter

# Normalfall: SQLite im Speicher, schnell und ohne Server. Mit
# TEST_DATABASE_URL laeuft dieselbe Suite gegen PostgreSQL, die Datenbank des
# Betriebs (CI-Job "Backend (PostgreSQL)"): SQLite prueft weder Textlaengen
# noch Fremdschluessel noch Enum-Werte. Alle Tabellen dieser Datenbank werden
# vor jedem Test geleert - deshalb muss "test" im Namen stehen.
POSTGRES_URL = os.environ.get("TEST_DATABASE_URL", "")


def _postgres_engine():
    url = make_url(POSTGRES_URL)
    if "test" not in (url.database or ""):
        raise RuntimeError("TEST_DATABASE_URL braucht eine Datenbank mit 'test' im Namen.")
    # Jeder xdist-Prozess bekommt seine eigene Datenbank.
    name = f"{url.database}_{os.environ.get('PYTEST_XDIST_WORKER', 'einzeln')}"
    verwaltung = create_engine(url, isolation_level="AUTOCOMMIT", poolclass=NullPool)
    with verwaltung.connect() as conn:
        conn.execute(text(f'DROP DATABASE IF EXISTS "{name}" WITH (FORCE)'))
        conn.execute(text(f'CREATE DATABASE "{name}"'))
    neu = create_engine(url.set(database=name), poolclass=NullPool)
    Base.metadata.create_all(bind=neu)
    return neu


def _postgres_leeren():
    """Leeren statt neu anlegen: rund zehnmal schneller. Eine Sitzung, die ein
    Test offen gelassen hat, hielte die Sperre und liesse TRUNCATE haengen."""
    tabellen = ", ".join(f'"{t.name}"' for t in Base.metadata.sorted_tables)
    with engine.begin() as conn:
        conn.execute(text(
            "SELECT pg_terminate_backend(pid) FROM pg_stat_activity "
            "WHERE datname = current_database() AND pid <> pg_backend_pid()"))
        conn.execute(text(f"TRUNCATE {tabellen} RESTART IDENTITY CASCADE"))


engine = _postgres_engine() if POSTGRES_URL else create_engine(
    "sqlite:///:memory:",
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db
limiter.enabled = False

# push.send_async() oeffnet fuer BackgroundTasks bewusst eine eigene Session
# ueber "database.SessionLocal()" (als Modul nachgeschlagen, nicht beim Import
# gebunden - siehe dessen Docstring), gerade damit dieser Austausch hier
# greift. Ohne ihn wuerde ein Hintergrund-Task an die echte (leere)
# sqlite-":memory:"-Verbindung von app.database.engine geraten statt an die
# mit Testdaten befuellte StaticPool-Verbindung oben - je nachdem, in welchem
# Thread Starlette den Task ausfuehrt, sogar nur manchmal.
database.engine = engine
database.SessionLocal = TestingSessionLocal


# Die Umkreissuche geht von der Gym-Adresse aus (app/gym_geo.py), nicht mehr
# vom Wohnort. Die Test-Gyms brauchen deshalb echte PLZ, und Tests, die
# Entfernungen prüfen, variieren das Gym statt der Wohn-PLZ.
GYM_WIEN = "John Harris Fitness — Teststraße 12, 1010 Wien"
GYM_WIEN_2 = "FitInn — Favoritenstraße 100, 1100 Wien"
GYM_GRAZ = "Kraftwerk Gym — Annenstraße 5, 8010 Graz"
# Bestandsgym ohne Adresse: nimmt an der Umkreissuche nicht teil
GYM_OHNE_ADRESSE = "Anderes Studio"


@pytest.fixture(autouse=True)
def endgueltige_loeschung_ohne_r2(monkeypatch):
    """Die Tests haben keinen erreichbaren Storage (S3_ENDPOINT_URL zeigt auf
    Port 9). Die endgültige Kontolöschung bricht seit 09.12.2026 ab, wenn sie
    den Storage nicht nachweislich leeren kann - hier gilt er deshalb als leer
    und jedes Löschen als bestätigt. Wer den echten Weg prüft, setzt die
    beiden Funktionen selbst (test_endgueltige_loeschung_storage.py) oder
    ersetzt sie durch eine Attrappe, die mitschreibt."""
    from app import cleanup

    monkeypatch.setattr(cleanup, "list_object_keys_strict", lambda prefix: [])
    monkeypatch.setattr(cleanup, "_objekte_loeschen_verifiziert", lambda keys: [])


@pytest.fixture(autouse=True)
def reset_database():
    # gym_geo cacht die Studio-Tabelle kurz (siehe app/gym_geo.py) - über
    # Testfälle hinweg im selben Prozess bliebe sonst der Gym-Datensatz einer
    # früheren, längst verworfenen In-Memory-DB gültig, bis die TTL abläuft.
    from app import gym_geo
    gym_geo._gym_cache["rows"] = None

    if POSTGRES_URL:
        _postgres_leeren()
    else:
        Base.metadata.create_all(bind=engine)
    # Gym-Seed: Registrierung validiert gegen die gyms-Tabelle (in Produktion
    # per Migration befüllt, hier minimal für die Testfälle)
    from app.models import Gym, GymStatus

    db = TestingSessionLocal()
    try:
        for name, street, nr, plz, city in [
            ("John Harris Fitness", "Teststraße", "12", "1010", "Wien"),
            ("FitInn", "Favoritenstraße", "100", "1100", "Wien"),
            ("Kraftwerk Gym", "Annenstraße", "5", "8010", "Graz"),
            ("Holmes Place", "Millennium City", "20", "1200", "Wien"),
        ]:
            db.add(Gym(name=name, street=street, house_number=nr, plz=plz,
                       city=city, status=GymStatus.approved))
        # Ohne Adresse - Bestandsnamen, die aus der Auswahlliste und aus der
        # Umkreissuche herausfallen
        for name in ["McFit", "Clever Fit", "Fitness First", "Iron Gym Wien",
                     "USI Wien", "Anderes Studio"]:
            db.add(Gym(name=name, status=GymStatus.approved))
        db.add(Gym(name="Testgym mit Adresse", street="Teststraße",
                   house_number="12", plz="1010", city="Wien",
                   status=GymStatus.approved))
        db.commit()
    finally:
        db.close()
    yield
    if not POSTGRES_URL:
        Base.metadata.drop_all(bind=engine)


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


DEFAULT_USER = {
    "password": "supersecret123",
    "birthdate": "1997-06-15",
    "plz": "1010",
    "city": "Wien",
    "gender": "mann",
    "gym": GYM_WIEN,
    # consent_withdrawal_waiver steht hier bewusst nicht mehr drin: Der Haken
    # ist am 15.08.2026 weggefallen, und der Normalfall der Tests soll das
    # abbilden, was die aktuellen Clients schicken. Dass ältere App-Fassungen
    # das Feld weiter mitsenden dürfen, prüft test_auth.py gesondert.
    "consent_sensitive_data": True,
}


def register_raw(client, email, name="Test User", confirm_email=True, **overrides):
    """Registrierung ohne Freischaltung - das Konto steht danach vor der
    Alters- und Identitätsprüfung und kann noch nicht swipen/chatten.

    Die E-Mail-Adresse gilt dabei als bestätigt: Sie ist seit der Einführung
    des Aktivierungslinks Voraussetzung für den Start der Prüfung, aber für
    alles andere nur Rauschen. Wer den Link selbst prüfen will, setzt
    ``confirm_email=False`` (siehe test_email_verification.py).
    """
    payload = {**DEFAULT_USER, "email": email, "name": name, **overrides}
    resp = client.post("/api/auth/register", json=payload)
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    if confirm_email:
        mark_email_confirmed(client, headers)
    return headers


def mark_email_confirmed(client, headers):
    """Setzt die Adresse direkt in der Test-DB auf bestätigt.

    Der echte Weg führt über den Token aus der Mail; hier zählt nur, dass die
    Vorbedingung erfüllt ist - analog zu activate_user() und add_approved_photo().
    """

    from app.models import User

    user_id = client.get("/api/profiles/me", headers=headers).json()["id"]
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        user.email_verified_at = utcnow()
        db.commit()
    finally:
        db.close()
    return user_id


def activate_user(client, headers):
    """Setzt ein Konto auf "Prüfung bestanden", ohne den ganzen Ablauf zu
    durchlaufen.

    Alle Tests außerhalb von test_verification.py prüfen andere Funktionen und
    brauchen ein nutzbares Konto. Der echte Weg (Selfies -> Ausweis ->
    Admin-Freigabe) verlangt einen Objekt-Storage, den es im Test nicht gibt -
    deshalb wird der Zustand direkt in die Test-DB geschrieben, analog zu
    add_approved_photo().
    """

    from app.models import User

    user_id = client.get("/api/profiles/me", headers=headers).json()["id"]
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).first()
        user.activated_at = utcnow()
        db.commit()
    finally:
        db.close()
    return user_id


def register_user(client, email, name="Test User", **overrides):
    """Registrierung inklusive bestandener Verifizierung - der Normalfall für
    alle Tests, die nicht die Verifizierung selbst prüfen."""
    headers = register_raw(client, email, name=name, **overrides)
    activate_user(client, headers)
    return headers


def add_approved_photo(client, headers, url="https://cdn.example.test/photo.jpg"):
    """Gibt dem Nutzer hinter ``headers`` ein von der Moderation freigegebenes Foto.

    Fuer Deck-Tests braucht es MIN_PHOTOS davon (add_required_photos bzw.
    register_user_with_photo) - get_deck() ueberspringt Profile mit weniger. Der echte Weg (Presign -> S3-Upload -> Admin-Freigabe) funktioniert im
    Test nicht, da kein Objekt-Storage vorhanden ist - deshalb wird die
    Photo-Zeile direkt in die Test-DB geschrieben.
    """
    from app.models import Photo, PhotoStatus

    user_id = client.get("/api/profiles/me", headers=headers).json()["id"]
    db = TestingSessionLocal()
    try:
        position = db.query(Photo).filter(Photo.user_id == user_id).count()
        photo = Photo(user_id=user_id, url=url, position=position, status=PhotoStatus.approved)
        db.add(photo)
        db.commit()
        db.refresh(photo)
        return photo.id
    finally:
        db.close()


def add_required_photos(client, headers, prefix="https://cdn.example.test/pflicht"):
    """Gibt dem Konto so viele freigegebene Fotos, wie MIN_PHOTOS verlangt.

    Vorbedingung fuer alles, was /api/verification/start auslaufen laesst: Der
    Start der Pruefung verlangt die volle Mindestanzahl, nicht nur ein Foto.
    """
    from app.models import MIN_PHOTOS

    return [
        add_approved_photo(client, headers, url=f"{prefix}{i}.jpg")
        for i in range(MIN_PHOTOS)
    ]


def register_user_with_photo(client, email, name="Test User", **overrides):
    """Registrierung + freigegebene Fotos - so, wie ein Profil aussehen muss,
    damit es im Swipe-Deck anderer Nutzer auftaucht. Seit 15.10.2026 sind das
    MIN_PHOTOS freigegebene Fotos (swipes.genug_fotos_condition), vorher
    genuegte eines."""
    headers = register_user(client, email, name=name, **overrides)
    add_required_photos(client, headers)
    return headers


def create_admin(client, email="admin@example.com", password="adminsecret123", name="Admin"):
    """Legt einen AdminUser direkt in der DB an (kein öffentlicher Registrierungs-
    Endpoint vorgesehen) und loggt sich darüber ein."""
    from app.models import AdminUser
    from app.security import hash_password

    db = TestingSessionLocal()
    try:
        admin = AdminUser(email=email, password_hash=hash_password(password), name=name)
        db.add(admin)
        db.commit()
        db.refresh(admin)
        admin_id = admin.id
    finally:
        db.close()

    resp = client.post("/api/admin/auth/login", json={"email": email, "password": password})
    assert resp.status_code == 200, resp.text
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}, admin_id
