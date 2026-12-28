"""Admin-Tool: Befunde aus dem Durchgang vom 28.12.2026.

Quelltextpruefungen - das Verhalten selbst wurde im Browser durchgespielt.
"""

import re
from pathlib import Path


FRONTEND = Path(__file__).resolve().parents[2] / "frontend"
ADMIN_HTML = (FRONTEND / "admin.html").read_text(encoding="utf-8")
ADMIN_JS = (FRONTEND / "admin.js").read_text(encoding="utf-8")


def test_ausloggen_leert_jede_datenflaeche():
    """Ausweise und Mailadressen blieben sonst im Dokument der Anmeldeseite.
    Ein neuer Bereich muss deshalb auch in DATENFLAECHEN stehen."""
    liste = re.search(r"const DATENFLAECHEN = \[(.*?)\]", ADMIN_JS, re.S).group(1)
    geleert = set(re.findall(r"'(\w+)'", liste))
    mit_daten = set(re.findall(r'id="(\w+)"[^>]*><div class="loading">', ADMIN_HTML))
    assert mit_daten and mit_daten <= geleert


def test_css_variablen_sind_definiert():
    """--warn wurde benutzt, aber nie gesetzt: Warnungen hatten keine Farbe."""
    definiert = set(re.findall(r"(--[\w-]+)\s*:", ADMIN_HTML))
    benutzt = set(re.findall(r"var\((--[\w-]+)", ADMIN_HTML + ADMIN_JS))
    assert benutzt <= definiert


def test_listen_verwerfen_ueberholte_antworten():
    for name in ("loadUsers", "loadPhotos", "loadGyms", "loadVerifications", "loadReports",
                 "loadNotices", "loadFlaggedMessages", "openUserModal"):
        quelle = re.search(rf"async function {name}\(.*?\n  }}\n", ADMIN_JS, re.S).group(0)
        assert "neuerAbruf(" in quelle and "if(!aktuell()) return;" in quelle, name


def test_laendercode_wird_maskiert():
    """Er stammt aus einer Kopfzeile der Anfrage, nicht aus unserem Code."""
    assert "${c.country}" not in ADMIN_JS
