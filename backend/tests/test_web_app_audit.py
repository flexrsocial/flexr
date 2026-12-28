"""Web-App: Befunde aus dem Durchgang vom 28.12.2026.

Die App ist eine statische Seite ohne Build, deshalb pruefen diese Tests den
Quelltext. Das Verhalten selbst wurde im Browser durchgespielt.
"""

import re
from pathlib import Path


REPO = Path(__file__).resolve().parents[2]
APP_HTML = (REPO / "frontend" / "app" / "index.html").read_text(encoding="utf-8")
APP_I18N = (REPO / "frontend" / "app" / "i18n-app.js").read_text(encoding="utf-8")


def _funktion(name: str) -> str:
    """Quelltext einer Funktion auf oberster Ebene der App."""
    treffer = re.search(rf"\n  (?:async )?function {name}\(.*?\n  }}\n", APP_HTML, re.S)
    assert treffer, f"Funktion {name} fehlt"
    return treffer.group(0)


def test_ausloggen_raeumt_das_vorige_konto_weg():
    """Der Login-QR des vorigen Kontos wurde sonst dem naechsten gezeigt."""
    quelle = _funktion("endSession")
    assert "handoffAktuell" in quelle
    assert 'type="password"' in quelle or "type=password" in quelle


def test_rechtstexte_oeffnen_auch_nach_der_uebersetzung_im_fenster():
    """data-i18n-html ersetzt Links samt Zuhoerer. Haengt der Zuhoerer am Link,
    verlaesst ein Tipp mitten in der Registrierung die App."""
    assert "querySelectorAll('.legal-link').forEach" not in APP_HTML
    assert "closest('.legal-link[data-legal-page]')" in APP_HTML


def test_jeder_bildschirm_hat_genau_eine_hauptueberschrift():
    abschnitte = re.findall(
        r'<section class="screen[^"]*" id="(screen-[\w-]+)".*?</section>', APP_HTML, re.S)
    assert len(abschnitte) >= 15
    for teil in re.finditer(
            r'<section class="screen[^"]*" id="(screen-[\w-]+)"(.*?)</section>', APP_HTML, re.S):
        anzahl = len(re.findall(r"<h1\b", teil[2])) + teil[2].count('aria-level="1"')
        assert anzahl == 1, f"{teil[1]}: {anzahl} Hauptueberschriften"


def test_app_texte_gibt_es_in_beiden_sprachen():
    """Jeder neue Schluessel steht zweimal in der Tabelle: DE und EN."""
    for key in ("err.network", "start.title", "start.text", "start.retry", "chat.gone",
                "chat.loadFailed", "gym.resultsAria", "photo.add", "photo.moveAria",
                "photo.enlarge", "photo.nOf", "chats.unreadAria", "legal.dialogAria"):
        assert len(re.findall(rf"['\"]{re.escape(key)}['\"]\s*:", APP_I18N)) == 2, key
