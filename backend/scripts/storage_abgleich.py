"""Gleicht den Objekt-Storage (R2) mit der Datenbank ab. Nur lesen, nichts löschen.

Findet Objekte, die zu keinem bestehenden Konto bzw. Verifizierungsvorgang
mehr gehören - also Reste endgültig gelöschter Konten - und Konten, deren
Karenz abgelaufen ist, die aber noch da sind. Ausgegeben werden Summen und
Objektschlüssel (Zufalls-IDs), nie Namen, Adressen oder Bildinhalte.

Ausführen vom eigenen Rechner:

    ssh flexr-vps 'cd /flexr/backend && venv/bin/python -' < backend/scripts/storage_abgleich.py
"""

import os
import sys
from collections import Counter, defaultdict
from datetime import timedelta

sys.path.insert(0, os.getcwd())

from app.config import settings  # noqa: E402
from app.database import SessionLocal  # noqa: E402
from app.models import Photo, User, VerificationRequest  # noqa: E402
from app.retention import ACCOUNT_GRACE_PERIOD_DAYS  # noqa: E402
from app.storage import VERIFICATION_DOCUMENT_PREFIX, get_s3_client  # noqa: E402
from app.timeutil import utcnow  # noqa: E402

MAX_BEISPIELE = 30


def alle_objekte(bucket: str) -> list[dict]:
    seiten = get_s3_client(bucket).get_paginator("list_objects_v2").paginate(Bucket=bucket)
    return [o for s in seiten for o in s.get("Contents", [])]


def main() -> None:
    buckets = [b for b in dict.fromkeys([settings.s3_bucket_name, settings.s3_private_bucket_name]) if b]
    db = SessionLocal()
    try:
        konten = {uid: geloescht for uid, geloescht in db.query(User.id, User.deleted_at)}
        vorgaenge = {rid for (rid,) in db.query(VerificationRequest.id)}
        fotos = db.query(Photo).count()
    finally:
        db.close()
    grenze = utcnow() - timedelta(days=ACCOUNT_GRACE_PERIOD_DAYS)
    ueberfaellig = {uid for uid, d in konten.items() if d is not None and d < grenze}
    in_karenz = {uid for uid, d in konten.items() if d is not None and d >= grenze}

    print(f"DB: {len(konten)} Konten ({len(in_karenz)} in Karenz, {len(ueberfaellig)} Karenz abgelaufen), "
          f"{len(vorgaenge)} Verifizierungsvorgänge, {fotos} Fotos")

    befund: dict[str, list[tuple[str, str, object]]] = defaultdict(list)
    for bucket in buckets:
        objekte = alle_objekte(bucket)
        prefixe = Counter(o["Key"].split("/", 1)[0] + "/" for o in objekte)
        print(f"\nBucket {bucket}: {len(objekte)} Objekte, Prefixe: {dict(prefixe)}")
        for o in objekte:
            key, zeit = o["Key"], o["LastModified"]
            teile = key.split("/")
            if teile[0] == "users" and len(teile) > 2:
                uid = teile[1]
                art = "selfie" if "/verify/" in key else "foto"
                if uid not in konten:
                    befund[f"{art}: Konto existiert nicht mehr"].append((bucket, key, zeit))
                elif uid in ueberfaellig:
                    befund[f"{art}: Konto mit abgelaufener Karenz"].append((bucket, key, zeit))
                elif uid in in_karenz:
                    befund[f"{art}: Konto in Karenz (erwartet bei Fotos)"].append((bucket, key, zeit))
            elif key.startswith(VERIFICATION_DOCUMENT_PREFIX):
                rid = teile[1] if len(teile) > 2 else ""
                if rid not in vorgaenge:
                    befund["ausweis: Vorgang existiert nicht mehr"].append((bucket, key, zeit))
            else:
                befund["unbekannter Prefix"].append((bucket, key, zeit))

    print("\n== Befund ==")
    if not befund:
        print("Nichts gefunden - keine Reste gelöschter Konten.")
    for art, liste in sorted(befund.items()):
        konten_betroffen = {k.split("/")[1] for _, k, _ in liste if k.startswith("users/")}
        zeiten = sorted(z for _, _, z in liste)
        print(f"\n{art}: {len(liste)} Objekte"
              + (f", {len(konten_betroffen)} Konten" if konten_betroffen else "")
              + f", ältestes {zeiten[0]:%Y-%m-%d}, neuestes {zeiten[-1]:%Y-%m-%d}")
        for bucket, key, zeit in sorted(liste, key=lambda t: t[2])[:MAX_BEISPIELE]:
            print(f"  {bucket}  {zeit:%Y-%m-%d %H:%M}  {key}")
        if len(liste) > MAX_BEISPIELE:
            print(f"  ... und {len(liste) - MAX_BEISPIELE} weitere")


if __name__ == "__main__":
    main()
