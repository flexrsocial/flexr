"""Endgültige Kontolöschung nur, wenn der Storage nachweislich leer ist.

Bis zum 09.12.2026 löschte die endgültige Löschung (Karenzablauf, Konten ohne
Prüfung, Admin) die Storage-Objekte "so gut es geht" und entfernte das Konto
trotzdem. Schlug dabei etwas fehl, blieben Selfies und Ausweisaufnahmen im
privaten Bucket für immer liegen: Der stündliche Verwaisten-Lauf schaut dort
nicht hin, und die Wiederholungs-Markierung (cleanup_pending) verschwand mit
dem Verifizierungsvorgang.
"""

from datetime import timedelta
from unittest.mock import patch

import pytest

from app import cleanup, storage
from app.models import User
from app.timeutil import utcnow
from tests.conftest import TestingSessionLocal, create_admin, register_user

SELFIE = "users/{uid}/verify/s.jpg"
FOTO = "users/{uid}/p.jpg"


class FakeS3:
    """Zwei Buckets, Auflisten/Löschen/Prüfen. ``kaputt``: Schlüssel, deren
    Löschung scheitert. ``listen_kaputt``: Auflisten wirft."""

    def __init__(self, objekte, kaputt=(), listen_kaputt=False):
        self.objekte = set(objekte)  # {(bucket, key)}
        self.kaputt = set(kaputt)
        self.listen_kaputt = listen_kaputt
        self._bucket = None

    def fuer(self, bucket=None):
        self._bucket = bucket or "fotos"
        return self

    def get_paginator(self, _name):
        return self

    def paginate(self, Bucket, Prefix):
        if self.listen_kaputt:
            raise Exception("R2 nicht erreichbar")
        yield {"Contents": [{"Key": k} for b, k in self.objekte if b == Bucket and k.startswith(Prefix)]}

    def delete_object(self, Bucket, Key):
        if Key in self.kaputt:
            raise Exception("500")
        self.objekte.discard((Bucket, Key))

    def head_object(self, Bucket, Key):
        if (Bucket, Key) not in self.objekte:
            raise Exception("404")
        return {}


@pytest.fixture
def buckets(monkeypatch):
    monkeypatch.setattr(storage.settings, "s3_bucket_name", "fotos")
    monkeypatch.setattr(storage.settings, "s3_private_bucket_name", "privat")

    def bauen(objekte, **kw):
        fake = FakeS3(objekte, **kw)
        monkeypatch.setattr(storage, "get_s3_client", fake.fuer)
        # conftest ersetzt beides durch "leer/bestätigt" - hier der echte Weg.
        monkeypatch.setattr(cleanup, "list_object_keys_strict", storage.list_object_keys_strict)
        monkeypatch.setattr(
            cleanup, "_objekte_loeschen_verifiziert", storage.delete_objects_verified
        )
        return fake

    return bauen


def _abgelaufenes_konto(client, email):
    register_user(client, email)
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == email).one()
        user.deleted_at = utcnow() - timedelta(days=31)
        db.commit()
        return user.id
    finally:
        db.close()


def _gibt_es(uid):
    db = TestingSessionLocal()
    try:
        return db.query(User).filter(User.id == uid).first() is not None
    finally:
        db.close()


def test_karenzablauf_raeumt_privaten_bucket_und_loescht_konto(client, buckets):
    uid = _abgelaufenes_konto(client, "storage.ok@example.com")
    fake = buckets({
        ("privat", SELFIE.format(uid=uid)),
        ("fotos", SELFIE.format(uid=uid)),  # Altbestand im Foto-Bucket
        ("fotos", FOTO.format(uid=uid)),
    })
    db = TestingSessionLocal()
    try:
        assert cleanup.purge_deleted_users(db) == 1
        assert cleanup.konten_mit_storage_rest(db) == 0
    finally:
        db.close()
    assert fake.objekte == set()
    assert not _gibt_es(uid)


def test_fehlgeschlagene_loeschung_laesst_konto_stehen(client, buckets):
    uid = _abgelaufenes_konto(client, "storage.kaputt@example.com")
    selfie = SELFIE.format(uid=uid)
    fake = buckets({("privat", selfie), ("fotos", FOTO.format(uid=uid))}, kaputt={selfie})
    db = TestingSessionLocal()
    try:
        assert cleanup.purge_deleted_users(db) == 0
        assert cleanup.konten_mit_storage_rest(db) == 1
    finally:
        db.close()
    assert _gibt_es(uid)  # bleibt als Merkposten stehen

    # Nächster Lauf, R2 wieder gesund: jetzt geht alles weg.
    fake.kaputt.clear()
    db = TestingSessionLocal()
    try:
        assert cleanup.purge_deleted_users(db) == 1
        assert cleanup.konten_mit_storage_rest(db) == 0
    finally:
        db.close()
    assert fake.objekte == set()
    assert not _gibt_es(uid)


def test_nicht_auflistbar_heisst_nicht_leer(client, buckets):
    uid = _abgelaufenes_konto(client, "storage.liste@example.com")
    buckets({("privat", SELFIE.format(uid=uid))}, listen_kaputt=True)
    db = TestingSessionLocal()
    try:
        assert cleanup.purge_deleted_users(db) == 0
    finally:
        db.close()
    assert _gibt_es(uid)


def test_admin_loeschung_bricht_bei_storage_fehler_ab(client, buckets):
    register_user(client, "storage.admin@example.com")
    db = TestingSessionLocal()
    try:
        uid = db.query(User).filter(User.email == "storage.admin@example.com").one().id
    finally:
        db.close()
    selfie = SELFIE.format(uid=uid)
    fake = buckets({("privat", selfie)}, kaputt={selfie})
    admin_headers, _ = create_admin(client, email="admin.storage@example.com")

    resp = client.delete(f"/api/admin/users/{uid}", headers=admin_headers)
    assert resp.status_code == 502
    assert _gibt_es(uid)

    fake.kaputt.clear()
    resp = client.delete(f"/api/admin/users/{uid}", headers=admin_headers)
    assert resp.status_code == 200
    assert not _gibt_es(uid)
    assert fake.objekte == set()


def test_main_meldet_haengende_konten(client, buckets, capsys):
    uid = _abgelaufenes_konto(client, "storage.main@example.com")
    selfie = SELFIE.format(uid=uid)
    buckets({("privat", selfie)}, kaputt={selfie})
    with patch("app.database.SessionLocal", TestingSessionLocal):
        with pytest.raises(SystemExit) as ende:
            cleanup.main()
    assert ende.value.code == 1
    assert "Konten nach Karenzablauf nicht gelöscht" in capsys.readouterr().out
