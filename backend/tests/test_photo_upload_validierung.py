"""Was als Profilfoto registriert wird, muss auch wirklich ein Bild sein.

Der Upload laeuft als Presigned PUT direkt in den Objekt-Storage, am Backend
vorbei. Der Client bestimmt dabei den Content-Type mit - aber nur den
*behaupteten*: Die Signatur bindet die Zeichenkette ``image/jpeg``, nicht den
Inhalt. Ohne eine Pruefung nach dem Upload liegt unter dieser Zeichenkette
beliebiger Inhalt in beliebiger Groesse.

``POST /api/profiles/me/photos`` sieht sich das Objekt deshalb an, bevor es
den Datensatz anlegt (``_foto_ist_brauchbar``).

Die uebrige Foto-Suite laeuft gegen einen unerreichbaren Storage
(``testendpunkt.invalid``, siehe backend/.env). Dort faellt die Pruefung
absichtlich durchlaessig aus - andernfalls koennte eine Stoerung beim Storage
den Upload komplett blockieren. Genau deshalb braucht es diese Tests: Sie
setzen die Storage-Antwort selbst und pruefen damit den Pfad, den die anderen
Tests nie erreichen.
"""

import pytest

from tests.conftest import register_user


def _presign(client, headers):
    return client.post(
        "/api/profiles/me/photos/presign",
        headers=headers,
        json={"content_type": "image/jpeg"},
    ).json()


def _register(client, headers, object_key):
    return client.post(
        "/api/profiles/me/photos", headers=headers, json={"object_key": object_key}
    )


def test_zu_grosses_objekt_wird_abgewiesen(client, monkeypatch):
    """Acht Megabyte sind die Grenze; darueber gibt es kein Profilfoto."""
    from app import storage

    monkeypatch.setattr(
        "app.routers.profiles.inspect_uploaded_photo",
        lambda key: {"ok": False, "size": storage.MAX_PHOTO_BYTES + 1, "detected": None},
    )

    headers = register_user(client, "zugross@example.com")
    presign = _presign(client, headers)
    resp = _register(client, headers, presign["object_key"])

    assert resp.status_code == 400
    assert "zu groß" in resp.json()["detail"]
    assert client.get("/api/profiles/me", headers=headers).json()["photos"] == []


def test_kein_bild_wird_abgewiesen(client, monkeypatch):
    """Ein PUT mit Content-Type image/jpeg, in dem gar kein Bild steckt.

    Der Dateianfang wird tatsaechlich gelesen; ``detected`` bleibt dann leer.
    """
    monkeypatch.setattr(
        "app.routers.profiles.inspect_uploaded_photo",
        lambda key: {"ok": False, "size": 1234, "detected": None},
    )

    headers = register_user(client, "keinbild@example.com")
    presign = _presign(client, headers)
    resp = _register(client, headers, presign["object_key"])

    assert resp.status_code == 400
    assert client.get("/api/profiles/me", headers=headers).json()["photos"] == []


def test_abgewiesene_datei_wird_geloescht(client, monkeypatch):
    """Sonst laege sie ohne Foto unter einer oeffentlichen Adresse (bis 14.10.2026)."""
    from app import cleanup

    geloescht = []
    monkeypatch.setattr(cleanup, "delete_storage_objects", geloescht.extend)
    monkeypatch.setattr(
        "app.routers.profiles.inspect_uploaded_photo",
        lambda key: {"ok": False, "size": 1234, "detected": None},
    )
    headers = register_user(client, "weggeraeumt@example.com")
    presign = _presign(client, headers)
    assert _register(client, headers, presign["object_key"]).status_code == 400
    assert geloescht == [presign["object_key"]]


def test_echtes_bild_kommt_durch(client, monkeypatch):
    monkeypatch.setattr(
        "app.routers.profiles.inspect_uploaded_photo",
        lambda key: {"ok": True, "size": 240_000, "detected": "image/jpeg"},
    )

    headers = register_user(client, "echtesbild@example.com")
    presign = _presign(client, headers)
    resp = _register(client, headers, presign["object_key"])

    assert resp.status_code == 200
    assert len(resp.json()["photos"]) == 1


def test_auch_das_thumbnail_wird_geprueft(client, monkeypatch):
    """Sonst waere der zweite Schluessel das offene Scheunentor."""
    geprueft: list[str] = []

    def urteil(key):
        geprueft.append(key)
        # Vollbild in Ordnung, Thumbnail nicht.
        ok = not key.endswith("-thumb.jpg")
        return {"ok": ok, "size": 1000, "detected": "image/jpeg" if ok else None}

    monkeypatch.setattr("app.routers.profiles.inspect_uploaded_photo", urteil)

    headers = register_user(client, "thumb@example.com")
    user = client.get("/api/profiles/me", headers=headers).json()
    presign = _presign(client, headers)
    resp = client.post(
        "/api/profiles/me/photos",
        headers=headers,
        json={
            "object_key": presign["object_key"],
            "thumb_object_key": f"users/{user['id']}/abc-thumb.jpg",
        },
    )

    assert resp.status_code == 400
    assert len(geprueft) == 2, "Das Thumbnail wurde nicht geprueft"


def test_stoerung_beim_storage_blockiert_den_upload_nicht(client, monkeypatch):
    """Bewusste Entscheidung, hier festgehalten.

    Wenn die Pruefung selbst scheitert - Zeitfehler, Storage gestoert - wird
    durchgelassen und geloggt. Ein Fehler an dieser Stelle wuerde sonst die
    Kernfunktion der App abschalten, und genau das war am 15.08.2026 schon
    einmal der Fall (CSP-Blockade des Uploads).
    """
    def kaputt(key):
        raise RuntimeError("Storage nicht erreichbar")

    monkeypatch.setattr("app.routers.profiles.inspect_uploaded_photo", kaputt)

    headers = register_user(client, "storagestoerung@example.com")
    presign = _presign(client, headers)
    resp = _register(client, headers, presign["object_key"])

    assert resp.status_code == 200
    assert len(resp.json()["photos"]) == 1


@pytest.mark.parametrize(
    "anfang,erwartet",
    [
        (b"\xff\xd8\xff\xe0" + b"\x00" * 12, "image/jpeg"),
        (b"\x89PNG\r\n\x1a\n" + b"\x00" * 8, "image/png"),
        (b"RIFF\x00\x00\x00\x00WEBP", "image/webp"),
        (b"GIF89a" + b"\x00" * 10, None),          # nicht unterstuetzt
        (b"%PDF-1.7" + b"\x00" * 8, None),         # kein Bild
        (b"<?php echo 1; ?>", None),               # ausfuehrbarer Inhalt
    ],
)
def test_dateianfang_entscheidet_nicht_die_endung(anfang, erwartet):
    """Die Endung wird aus dem Content-Type abgeleitet und sagt nichts ueber
    den Inhalt. Massgeblich sind die Magic Bytes."""
    from app.storage import _sniff_image_type

    assert _sniff_image_type(anfang) == erwartet


@pytest.mark.parametrize(
    "suffix",
    [
        "../{other}/{leaf}",          # Browser loest .. auf -> fremdes Foto
        "verify/{leaf}",              # Selfie ist kein Profilfoto
        "sub/{leaf}",
        "{leaf}.exe",
        "x%2F..%2F{leaf}",
    ],
)
def test_manipulierte_objektschluessel_werden_abgewiesen(client, suffix):
    """Eine reine Praefixpruefung liess ``users/<ich>/../<andere>/x.jpg`` durch."""
    headers = register_user(client, "schluessel@example.com")
    other = register_user(client, "opfer-schluessel@example.com")
    me = client.get("/api/profiles/me", headers=headers).json()["id"]
    other_id = client.get("/api/profiles/me", headers=other).json()["id"]
    leaf = "0b7c1f7e-2c7e-4a58-9b43-7d7f8e2b1a11.jpg"
    key = f"users/{me}/" + suffix.format(other=other_id, leaf=leaf)

    resp = _register(client, headers, key)
    assert resp.status_code == 400
    resp = client.post(
        "/api/profiles/me/photos",
        headers=headers,
        json={"object_key": _presign(client, headers)["object_key"], "thumb_object_key": key},
    )
    assert resp.status_code == 400


def test_nicht_hochgeladenes_objekt_wird_abgewiesen(client, monkeypatch):
    """Meldet der Storage 'gibt es nicht', entsteht kein kaputtes Foto."""
    from botocore.exceptions import ClientError

    def fehlt(key):
        raise ClientError({"Error": {"Code": "404", "Message": "Not Found"}}, "HeadObject")

    monkeypatch.setattr("app.routers.profiles.inspect_uploaded_photo", fehlt)
    headers = register_user(client, "fehlt@example.com")
    resp = _register(client, headers, _presign(client, headers)["object_key"])
    assert resp.status_code == 400


def test_dasselbe_objekt_nicht_zweimal(client, monkeypatch):
    monkeypatch.setattr(
        "app.routers.profiles.inspect_uploaded_photo",
        lambda key: {"ok": True, "size": 240_000, "detected": "image/jpeg"},
    )
    headers = register_user(client, "doppelt-foto@example.com")
    key = _presign(client, headers)["object_key"]
    assert _register(client, headers, key).status_code == 200
    assert _register(client, headers, key).status_code == 400


def test_gestoerte_pruefung_wird_der_moderation_gemeldet(client, monkeypatch):
    """Durchgelassen heisst nicht stillschweigend durchgelassen.

    Die Durchlaessigkeit bei Storage-Stoerungen bleibt (siehe den Test
    darueber) - ein Ausfall darf den Upload nicht blockieren. Das Foto wartet
    ohnehin als ``pending`` in der Moderation; dort muss aber ankommen, dass
    die automatische Pruefung gar nicht stattgefunden hat. Sonst sieht ein
    ungeprueft angenommenes Foto genauso aus wie ein bestandenes.
    """
    def kaputt(key):
        raise RuntimeError("Storage nicht erreichbar")

    meldungen = []
    monkeypatch.setattr("app.routers.profiles.inspect_uploaded_photo", kaputt)
    monkeypatch.setattr(
        "app.telegram.notify_admin_task", lambda text: meldungen.append(text)
    )

    headers = register_user(client, "pruefung-gestoert@example.com")
    presign = _presign(client, headers)
    resp = _register(client, headers, presign["object_key"])

    assert resp.status_code == 200
    assert len(resp.json()["photos"]) == 1, "Der Upload muss trotzdem durchgehen"
    assert meldungen, "Die Moderation wird ueber jedes neue Foto benachrichtigt"
    assert "ungeprueft" in meldungen[-1], meldungen[-1]


def test_bestandene_pruefung_meldet_keinen_warnhinweis(client, monkeypatch):
    """Gegenprobe: Der Hinweis darf nur im Stoerfall stehen."""
    meldungen = []
    monkeypatch.setattr(
        "app.routers.profiles.inspect_uploaded_photo",
        lambda key: {"ok": True, "size": 1234, "detected": "image/jpeg"},
    )
    monkeypatch.setattr(
        "app.telegram.notify_admin_task", lambda text: meldungen.append(text)
    )

    headers = register_user(client, "pruefung-ok@example.com")
    presign = _presign(client, headers)
    resp = _register(client, headers, presign["object_key"])

    assert resp.status_code == 200
    assert meldungen
    assert "ungeprueft" not in meldungen[-1], meldungen[-1]
