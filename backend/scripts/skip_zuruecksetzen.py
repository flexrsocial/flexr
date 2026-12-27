"""Setzt einen Skip ("pass") zurueck, damit die Person wieder im Deck erscheint.

Standard ist Probelauf (zeigt nur, was geloescht wuerde). Zum Ausfuehren
SKIP_APPLY=1 setzen:

    ssh flexr-vps 'cd /flexr/backend && venv/bin/python -' < backend/scripts/skip_zuruecksetzen.py
    ssh flexr-vps 'cd /flexr/backend && SKIP_APPLY=1 venv/bin/python -' < backend/scripts/skip_zuruecksetzen.py

Von wem (E-Mail-Anfang) und an wen (Name) per SKIP_FROM / SKIP_TO_NAME
aenderbar.
"""

import os
import sys

sys.path.insert(0, os.getcwd())

from sqlalchemy import func  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.models import Swipe, User  # noqa: E402

FROM = os.environ.get("SKIP_FROM", "zahariev.bul")
TO_NAME = os.environ.get("SKIP_TO_NAME", "vivi")
APPLY = os.environ.get("SKIP_APPLY") == "1"

db = SessionLocal()
try:
    senders = db.query(User).filter(func.lower(User.email).like(f"{FROM.lower()}%")).all()
    if len(senders) != 1:
        print(f"Abbruch: {len(senders)} Konten mit E-Mail-Anfang '{FROM}' gefunden.")
        for u in senders:
            print(f"  {u.id}  {u.email}  {u.name}")
        sys.exit(1)
    me = senders[0]
    print(f"Von: {me.name} <{me.email}>")

    rows = (
        db.query(Swipe, User)
        .join(User, User.id == Swipe.to_user_id)
        .filter(
            Swipe.from_user_id == me.id,
            Swipe.action == "pass",
            func.lower(User.name).like(f"%{TO_NAME.lower()}%"),
        )
        .all()
    )
    if not rows:
        print(f"Kein Skip an einen Namen mit '{TO_NAME}' gefunden.")
        sys.exit(0)
    for s, u in rows:
        print(f"  Skip an: {u.name} (id {u.id}), am {s.created_at:%d.%m.%Y %H:%M}")
    if len(rows) > 1:
        print("Mehrere Treffer - Abbruch, bitte SKIP_TO_NAME genauer setzen.")
        sys.exit(1)

    if APPLY:
        db.delete(rows[0][0])
        db.commit()
        print("Geloescht - die Person erscheint wieder im Deck.")
    else:
        print("Probelauf. Zum Loeschen mit SKIP_APPLY=1 erneut starten.")
finally:
    db.close()
