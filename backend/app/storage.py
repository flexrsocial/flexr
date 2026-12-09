import logging
import re
import threading
import uuid

import boto3
from botocore.client import Config as BotoConfig

from .config import settings

logger = logging.getLogger(__name__)

CONTENT_TYPE_EXTENSIONS = {
    "image/jpeg": "jpg",
    "image/png": "png",
    "image/webp": "webp",
}

# Rueckrichtung fuer den Fall, dass nur der Schluessel bekannt ist (Backfill).
# Der Dateiname traegt die Endung, die beim Presign aus dem *behaupteten*
# Content-Type abgeleitet wurde - schwaecher als die Magic Bytes, aber besser
# als gar nichts.
EXTENSION_CONTENT_TYPES = {ext: ct for ct, ext in CONTENT_TYPE_EXTENSIONS.items()}

# Zeitgrenzen fuer jeden Storage-Aufruf. Ohne sie galten die botocore-Vorgaben
# (60 s Verbindungsaufbau, 60 s je Lesevorgang, bis zu fuenf Versuche): Ein
# haengendes R2 hielt eine Anfrage minutenlang fest, nginx brach nach 30 s mit
# 504 ab, und die Anfrage lief unbemerkt weiter. So am 13.10.2026 beim
# Einreichen eines Ausweises - der Client meldete einen Fehler, der zweite
# Versuch scheiterte, waehrend der erste im Hintergrund doch noch durchging.
# Jetzt zwei Versuche zu je hoechstens 5 s Aufbau und 10 s Warten auf Daten.
_S3_CONFIG = BotoConfig(
    signature_version="s3v4",
    connect_timeout=5,
    read_timeout=10,
    retries={"total_max_attempts": 2, "mode": "standard"},
)

# Ein Client je Zugangsdaten, nicht einer je Aufruf. Der Aufbau kostet auf dem
# VPS rund 60 ms und jedes Mal eine neue TLS-Verbindung; ein Foto-Upload
# brauchte davon bis zu sechs. boto3-Clients sind threadsicher, ihr Anlegen
# ueber die Standard-Session dagegen nicht - deshalb unter der Sperre.
_s3_clients: dict[tuple, object] = {}
_s3_clients_lock = threading.Lock()


def get_s3_client(bucket: str | None = None):
    """S3-Client, fuer den privaten Bucket ggf. mit eigenem Schluesselpaar.

    Der Pruefaufnahmen-Bucket kann einen eigenen R2-Token haben, der nur ihn
    erreicht (S3_PRIVATE_ACCESS_KEY_ID/_SECRET_ACCESS_KEY) - dann kann ein
    abgeflossener Foto-Token keine Ausweisaufnahmen lesen und umgekehrt.
    Ohne eigene Schluessel gilt fuer beide Buckets derselbe Token.
    """
    key_id, secret = settings.s3_access_key_id, settings.s3_secret_access_key
    if (
        bucket
        and bucket == settings.s3_private_bucket_name
        and settings.s3_private_access_key_id
        and settings.s3_private_secret_access_key
    ):
        key_id, secret = settings.s3_private_access_key_id, settings.s3_private_secret_access_key
    schluessel = (settings.s3_endpoint_url, settings.s3_region, key_id, secret)
    with _s3_clients_lock:
        client = _s3_clients.get(schluessel)
        if client is None:
            client = boto3.client(
                "s3",
                endpoint_url=settings.s3_endpoint_url,
                aws_access_key_id=key_id,
                aws_secret_access_key=secret,
                region_name=settings.s3_region,
                config=_S3_CONFIG,
            )
            _s3_clients[schluessel] = client
    return client


# ---------- Welcher Bucket? ----------
#
# Profilfotos muessen oeffentlich abrufbar sein, Verifizierungs-Selfies und
# Ausweisaufnahmen auf keinen Fall. Bis zum 22.09.2026 lagen beide im selben
# Bucket - und der ist ueber seine r2.dev-Adresse als Ganzes oeffentlich, egal
# welcher Prefix. Mit S3_PRIVATE_BUCKET_NAME wandern neue Pruefaufnahmen in
# einen eigenen Bucket ohne oeffentlichen Zugang.
#
# Uebergang: Aufnahmen, die vor der Umstellung hochgeladen wurden, liegen noch
# im Foto-Bucket. Lesen faellt deshalb dorthin zurueck, Loeschen raeumt beide
# Buckets. Nach spaetestens ORPHAN_RETENTION_DAYS sind die Altbestaende weg.


def verification_bucket() -> str:
    return settings.s3_private_bucket_name or settings.s3_bucket_name


def is_verification_key(object_key: str) -> bool:
    return object_key.startswith(VERIFICATION_DOCUMENT_PREFIX) or "/verify/" in object_key


def _legacy_verification_bucket() -> str | None:
    """Der Foto-Bucket, falls Pruefaufnahmen dort noch aus der Zeit vor dem
    privaten Bucket liegen koennen - sonst None."""
    if settings.s3_private_bucket_name and settings.s3_private_bucket_name != settings.s3_bucket_name:
        return settings.s3_bucket_name
    return None


def _buckets_for(object_key: str) -> list[str]:
    """Alle Buckets, in denen dieser Schluessel liegen kann - der massgebliche zuerst."""
    if not is_verification_key(object_key):
        return [settings.s3_bucket_name]
    buckets = [verification_bucket()]
    legacy = _legacy_verification_bucket()
    if legacy:
        buckets.append(legacy)
    return buckets


# Letzter Pfadteil eines Objektschluessels, wie ihn die Presign-Endpunkte
# vergeben: eine UUID (Tests und aeltere Selfies: ein schlichter Name) und eine
# der zugelassenen Endungen. Bewusst ohne Punkte, Schraegstriche und
# Prozentzeichen im Namen.
_KEY_LEAF = r"[A-Za-z0-9_-]{1,64}\.(?:jpg|jpeg|png|webp)"


def is_own_photo_key(object_key: str, user_id: str) -> bool:
    """Stammt der Schluessel aus einem Profilfoto-Presign genau dieses Nutzers?

    Eine reine Praefixpruefung reicht nicht: ``users/<ich>/../<andere>/x.jpg``
    beginnt mit dem eigenen Praefix, als oeffentliche URL loest der Browser das
    ``..`` aber auf und zeigt das Foto einer fremden Person - man koennte sich
    so fremde Fotos ins eigene Profil holen. Ebenso wenig darf ein
    Verifizierungs-Selfie (``users/<ich>/verify/...``) als Profilfoto gelten.
    """
    return re.fullmatch(rf"users/{re.escape(user_id)}/{_KEY_LEAF}", object_key or "") is not None


def is_own_selfie_key(object_key: str, user_id: str) -> bool:
    """Wie is_own_photo_key, fuer Verifizierungs-Selfies."""
    return (
        re.fullmatch(rf"users/{re.escape(user_id)}/verify/{_KEY_LEAF}", object_key or "")
        is not None
    )


def is_document_key_for(object_key: str, request_id: str) -> bool:
    """Wie is_own_photo_key, fuer Ausweisaufnahmen eines Vorgangs."""
    return (
        re.fullmatch(
            rf"{re.escape(VERIFICATION_DOCUMENT_PREFIX)}{re.escape(request_id)}/{_KEY_LEAF}",
            object_key or "",
        )
        is not None
    )


def create_presigned_upload(user_id: str, content_type: str) -> dict:
    """Erzeugt eine Presigned-PUT-URL, gegen die der Client direkt hochladen kann.
    object_key ist mit der user_id ge-prefixed, damit register_photo() den Key
    später eindeutig dem Nutzer zuordnen und verifizieren kann."""
    ext = CONTENT_TYPE_EXTENSIONS[content_type]
    object_key = f"users/{user_id}/{uuid.uuid4()}.{ext}"

    client = get_s3_client()
    upload_url = client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": settings.s3_bucket_name,
            "Key": object_key,
            "ContentType": content_type,
        },
        ExpiresIn=300,
    )
    return {"upload_url": upload_url, "object_key": object_key}


def create_presigned_verification_upload(user_id: str, content_type: str) -> dict:
    """Presigned-PUT-URL für Verifizierungs-Selfies - eigener verify/-Unterpfad,
    damit die Keys klar von Profilfotos getrennt sind."""
    ext = CONTENT_TYPE_EXTENSIONS[content_type]
    object_key = f"users/{user_id}/verify/{uuid.uuid4()}.{ext}"

    client = get_s3_client(verification_bucket())
    upload_url = client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": verification_bucket(),
            "Key": object_key,
            "ContentType": content_type,
        },
        ExpiresIn=300,
    )
    return {"upload_url": upload_url, "object_key": object_key}


# ---------- Ausweisdokumente (hochsensibel, nur temporär) ----------

# Eigener privater Prefix. Er liegt bewusst NICHT unter users/ - alles unter
# users/ ist über S3_PUBLIC_BASE_URL öffentlich abrufbar. Ausweisaufnahmen
# bekommen nie eine öffentliche URL, sondern nur kurzlebige Signed URLs für
# angemeldete Admins.
VERIFICATION_DOCUMENT_PREFIX = "verification-documents/"

# Obergrenze pro Aufnahme. Handykameras liefern komprimiert deutlich weniger;
# alles darüber ist entweder ein Fehler oder ein Missbrauchsversuch.
MAX_DOCUMENT_BYTES = 8 * 1024 * 1024

# Gültigkeitsdauer der Signed URLs, mit denen der Admin die Aufnahmen ansieht.
# Kurz genug, dass ein kopierter Link praktisch wertlos ist.
DOCUMENT_VIEW_URL_TTL_SECONDS = 60

# Magic Bytes der zugelassenen Formate. Ein Client kann den Content-Type frei
# behaupten - geprüft wird deshalb der tatsächliche Dateianfang.
_MAGIC_BYTES = {
    "image/jpeg": (b"\xff\xd8\xff",),
    "image/png": (b"\x89PNG\r\n\x1a\n",),
}


def document_object_key(request_id: str, content_type: str) -> str:
    """Zufälliger Objektschlüssel für eine Ausweisaufnahme.

    Bewusst ohne Name, Geburtsdatum oder E-Mail im Pfad - der Schlüssel selbst
    darf nichts über die Person verraten. Die Zuordnung passiert über die ID
    des Verifizierungsvorgangs, die ebenfalls eine UUID ist.
    """
    ext = CONTENT_TYPE_EXTENSIONS[content_type]
    return f"{VERIFICATION_DOCUMENT_PREFIX}{request_id}/{uuid.uuid4()}.{ext}"


def create_presigned_document_upload(request_id: str, content_type: str) -> dict:
    """Presigned-PUT-URL für eine Ausweisaufnahme im privaten Prefix."""
    object_key = document_object_key(request_id, content_type)

    client = get_s3_client(verification_bucket())
    upload_url = client.generate_presigned_url(
        "put_object",
        Params={
            "Bucket": verification_bucket(),
            "Key": object_key,
            "ContentType": content_type,
        },
        ExpiresIn=180,
    )
    return {"upload_url": upload_url, "object_key": object_key}


def create_presigned_view_url(object_key: str, expires_in: int = DOCUMENT_VIEW_URL_TTL_SECONDS) -> str:
    """Kurzlebige Signed-GET-URL. Wird nur an authentifizierte Admins ausgegeben."""
    buckets = _buckets_for(object_key)
    bucket = buckets[0]
    if len(buckets) > 1:
        # Altbestand? Nur dann nachsehen, wenn es ueberhaupt zwei Orte gibt.
        try:
            get_s3_client(bucket).head_object(Bucket=bucket, Key=object_key)
        except Exception:
            bucket = buckets[1]
    return get_s3_client(bucket).generate_presigned_url(
        "get_object",
        Params={"Bucket": bucket, "Key": object_key},
        ExpiresIn=expires_in,
    )


def inspect_uploaded_image(object_key: str) -> dict:
    """Serverseitige Prüfung eines frisch hochgeladenen Bildes.

    Der Upload läuft am Backend vorbei direkt in den Storage - Größe und Format
    lassen sich deshalb erst danach kontrollieren. Geprüft wird die tatsächliche
    Objektgröße und der echte Dateianfang (Magic Bytes), nicht der vom Client
    behauptete Content-Type.

    Liefert ``{"ok": bool, "size": int, "detected": str|None}``.
    """
    bucket = _buckets_for(object_key)[0]
    head = get_s3_client(bucket).head_object(Bucket=bucket, Key=object_key)
    size = int(head.get("ContentLength", 0))
    if size <= 0 or size > MAX_DOCUMENT_BYTES:
        return {"ok": False, "size": size, "detected": None}

    body = get_s3_client(bucket).get_object(
        Bucket=bucket, Key=object_key, Range="bytes=0-15"
    )["Body"].read()
    detected = _sniff_image_type(body)
    return {"ok": detected is not None, "size": size, "detected": detected}


def _sniff_image_type(head_bytes: bytes) -> str | None:
    for content_type, signatures in _MAGIC_BYTES.items():
        if any(head_bytes.startswith(sig) for sig in signatures):
            return content_type
    # WebP: "RIFF" + 4 Byte Länge + "WEBP"
    if head_bytes[:4] == b"RIFF" and head_bytes[8:12] == b"WEBP":
        return "image/webp"
    return None


def list_object_keys(prefix: str) -> list[str]:
    """Alle Objektschlüssel unter einem Prefix.

    Gebraucht wird das für Uploads, die es nie in die Datenbank geschafft haben:
    Presigned PUTs laufen am Backend vorbei, und wenn der Client danach abbricht
    (Netzfehler beim Einreichen, App geschlossen), kennt kein Datensatz den
    Schlüssel mehr. Solche Objekte finden sich nur noch über ihren Prefix.

    Fehler werden geschluckt und leer beantwortet - ein Aufräumlauf, der nicht
    listen kann, darf den aufrufenden Vorgang nicht scheitern lassen.
    """
    try:
        return list_object_keys_strict(prefix)
    except Exception:
        logger.warning("Objekte unter %s konnten nicht aufgelistet werden", prefix)
        return []


def list_object_keys_strict(prefix: str) -> list[str]:
    """Wie list_object_keys, aber ein Fehler beim Auflisten wird geworfen.

    Für die endgültige Kontolöschung: Dort darf "nicht auflistbar" nicht wie
    "nichts da" aussehen - sonst verschwindet das Konto aus der Datenbank und
    mit ihm der letzte Hinweis auf liegengebliebene Aufnahmen.
    """
    if not prefix or not settings.s3_bucket_name:
        return []
    keys: list[str] = []
    for bucket in _buckets_for(prefix):
        paginator = get_s3_client(bucket).get_paginator("list_objects_v2")
        for page in paginator.paginate(Bucket=bucket, Prefix=prefix):
            keys.extend(item["Key"] for item in page.get("Contents", []))
    # Ein Schluessel kann waehrend des Uebergangs in beiden Buckets stehen.
    return list(dict.fromkeys(keys))


def delete_objects_verified(object_keys: list[str]) -> list[str]:
    """Löscht Objekte und prüft, ob sie danach wirklich weg sind.

    Gibt die Schlüssel zurück, die weiterhin existieren bzw. deren Löschung
    nicht bestätigt werden konnte. Ein nicht leeres Ergebnis bedeutet: Der
    Vorgang darf NICHT als abgeschlossen gelten (siehe
    VerificationRequest.cleanup_pending).

    Es werden bewusst nur Objektschlüssel geloggt, nie Inhalte.
    """
    remaining: list[str] = []
    if not object_keys:
        return remaining
    if not settings.s3_bucket_name:
        # Ohne konfigurierten Bucket gibt es nichts zu löschen (Entwicklung/Test)
        return remaining

    for key in object_keys:
        # Pruefaufnahmen in jedem Bucket loeschen, in dem sie liegen koennen -
        # "weg" heisst: nirgends mehr auffindbar.
        for bucket in _buckets_for(key):
            try:
                get_s3_client(bucket).delete_object(Bucket=bucket, Key=key)
            except Exception:
                logger.warning("Löschen fehlgeschlagen: %s", key)
                remaining.append(key)
                break
            try:
                get_s3_client(bucket).head_object(Bucket=bucket, Key=key)
            except Exception:
                continue  # nicht mehr auffindbar = gelöscht
            logger.warning("Objekt nach dem Löschen weiterhin vorhanden: %s", key)
            remaining.append(key)
            break
    return remaining


# Obergrenze fuer ein Profilfoto. Die Weboberflaeche rechnet vor dem Upload auf
# maximal 1080 px herunter und landet damit bei einigen hundert Kilobyte; die
# Apps skalieren ebenfalls. Acht Megabyte lassen also jedes echte Foto durch
# und ziehen trotzdem eine Grenze gegen Uploads, die keine Fotos sind.
MAX_PHOTO_BYTES = 8 * 1024 * 1024


def inspect_uploaded_photo(object_key: str) -> dict:
    """Prueft ein frisch hochgeladenes Profilfoto auf Groesse und Format.

    Warum ueberhaupt: Der Upload laeuft als Presigned PUT am Backend vorbei.
    Der Client bestimmt zwar den Content-Type mit, aber nur den *behaupteten* -
    die Signatur bindet die Zeichenkette, nicht den Inhalt. Ohne diese Pruefung
    kann unter ``image/jpeg`` beliebiger Inhalt in beliebiger Groesse liegen.

    Gleiche Mechanik wie ``inspect_uploaded_image()`` fuer Ausweisaufnahmen,
    nur mit eigener Obergrenze - deshalb hier getrennt und nicht mit einem
    Flag im selben Aufruf.

    Liefert ``{"ok": bool, "size": int, "detected": str|None}``.
    """
    client = get_s3_client()
    head = client.head_object(Bucket=settings.s3_bucket_name, Key=object_key)
    size = int(head.get("ContentLength", 0))
    if size <= 0 or size > MAX_PHOTO_BYTES:
        return {"ok": False, "size": size, "detected": None}

    body = client.get_object(
        Bucket=settings.s3_bucket_name, Key=object_key, Range="bytes=0-15"
    )["Body"].read()
    detected = _sniff_image_type(body)
    return {"ok": detected is not None, "size": size, "detected": detected}


PHOTO_CACHE_CONTROL = "public, max-age=31536000, immutable"


def content_type_for_key(object_key: str) -> str | None:
    """Content-Type aus der Dateiendung des Objektschlüssels."""
    _, _, ext = object_key.rpartition(".")
    return EXTENSION_CONTENT_TYPES.get(ext.lower())


def set_photo_headers(object_key: str, content_type: str | None = None) -> None:
    """Setzt Cache-Control **und** Content-Type auf ein hochgeladenes Objekt.

    Der Upload läuft als Presigned PUT direkt vom Client zum Storage; ein
    Cache-Control-Header müsste dafür mitsigniert *und* von jedem Client exakt
    so mitgeschickt werden, sonst schlägt die Signatur fehl. Deshalb werden die
    Header hier nachträglich per Copy-auf-sich-selbst gesetzt - der
    Upload-Vertrag bleibt für Web und App unverändert.

    Ohne Cache-Control liefert R2 gar keinen solchen Header. Clients fallen dann
    auf heuristisches Caching zurück, das sich am Alter des Objekts bemisst - bei
    einem gerade hochgeladenen Foto also praktisch null. Jede Anzeige wird zum
    Netz-Roundtrip, und bei wackligem Empfang bleibt das Bild schlicht leer.
    Die Objektschlüssel sind UUIDs und werden nie überschrieben, „immutable"
    ist deshalb korrekt.

    **Warum hier auch der Content-Type steht** (Befund vom 10.09.2026): Diese
    Funktion hiess frueher ``set_photo_cache_control`` und uebergab nur
    ``CacheControl``. ``MetadataDirective="REPLACE"`` ersetzt aber die
    *gesamten* Systemmetadaten durch das, was im Aufruf steht - der beim
    Presigned PUT korrekt gesetzte Content-Type wurde damit ausgerechnet von
    der Funktion geloescht, die das Caching reparieren sollte. R2 lieferte
    Profilfotos seither ohne Content-Type aus. Aufgefallen ist es nie, weil
    Browser ``<img>`` trotzdem rendern (``nosniff`` verhindert das Sniffing nur
    fuer Skripte und Stylesheets). Der Name der Funktion hat den Nebeneffekt
    mitverdeckt und ist deshalb mitgeaendert worden.

    ``content_type`` sollte der aus den Magic Bytes **erkannte** Typ sein
    (``inspect_uploaded_photo(...)["detected"]``), nicht der vom Client
    behauptete - der Presigned PUT bindet nur die Zeichenkette, nicht den
    Inhalt. Fehlt er, wird die Dateiendung herangezogen und zuletzt der bereits
    am Objekt stehende Typ bewahrt; keinesfalls darf er wieder verloren gehen.

    Fehler werden geschluckt: ein fehlender Header darf einen sonst
    erfolgreichen Upload nicht scheitern lassen.
    """
    try:
        client = get_s3_client()
        typ = content_type or content_type_for_key(object_key)
        if not typ:
            # Unbekannte Endung: lieber den vorhandenen Typ uebernehmen als ihn
            # durch REPLACE zu verlieren.
            typ = client.head_object(
                Bucket=settings.s3_bucket_name, Key=object_key
            ).get("ContentType")

        params = {
            "Bucket": settings.s3_bucket_name,
            "Key": object_key,
            "CopySource": {"Bucket": settings.s3_bucket_name, "Key": object_key},
            "CacheControl": PHOTO_CACHE_CONTROL,
            "MetadataDirective": "REPLACE",
        }
        if typ:
            params["ContentType"] = typ
        client.copy_object(**params)
    except Exception:  # noqa: BLE001 - bewusst breit, siehe Docstring
        logger.warning("Foto-Header konnten nicht gesetzt werden: %s", object_key, exc_info=True)


def delete_object(object_key: str) -> None:
    """Löscht ein Objekt aus dem Storage (Selfies nach Abschluss der Prüfung)."""
    client = get_s3_client()
    client.delete_object(Bucket=settings.s3_bucket_name, Key=object_key)


def public_url_for(object_key: str) -> str:
    return f"{settings.s3_public_base_url.rstrip('/')}/{object_key}"
