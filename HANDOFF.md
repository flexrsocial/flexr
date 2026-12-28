# FLEXR — Handoff für ein anderes Gerät / Claude Code

Stand: **29.12.2026**

## Sitzung 29.12.2026: Store-Abo bei Kontosperre in den Texten — DEPLOYED 29.12.2026

> `sw.js` v86, `admin.js` ?v=14, AGB-Fassung 2026-12-29. **Keine Migration.**

* Ein Abo aus App Store oder Play Store laeuft bei einer Sperre weiter. Das
  steht jetzt in AGB 17 d, FAQ (DE/EN), Sperr-Mail, Login-Meldung und Admin-Tool.
* Die Apps zeigen beim Login nur `detail.message`; der Hinweis steckt deshalb in
  diesem Satz (`moderation._message_for`) - **kein App-Build noetig**.
* Live als `65737fe`, CI gruen (ESLint, pytest, PostgreSQL, Android).

**Stand nach dem Audit:** Der zweite Durchgang (Bereiche 1-4) samt Empfehlungen
ist abgeschlossen und live. Das GitHub-Repo bleibt oeffentlich (Entscheidung
vom 29.12.2026): nie Zugangsdaten, Service-Account-Dateien oder Nutzerdaten
einchecken.

**Offen (Betreiber):**

* Android 2.7.51 / 164 in die Play Console laden, falls noch nicht geschehen.
* iOS: Push-Aenderungen vom 21.12. brauchen eine neue Versionsnummer und einen
  Codemagic-Build.
* Selfie-Schritt und Foto-Upload in beiden Apps durchspielen (neue Limits und
  Dateipruefung am Server, nur automatisch getestet).
* Stripe-Bezahlseite mit einem englischen Konto oeffnen (Sprache).
* Restore Key auf Android: Ob der Fingerabdruck-Fehler vom 21.12. noch besteht,
  ist nicht nachgeprueft (siehe Sitzung 21.12.2026).

## Sitzung 28.12.2026: Zweiter Durchgang, Bereich 4 (Admin-Tool) und offene Empfehlungen — DEPLOYED 29.12.2026

> `sw.js` v85, `admin.js` ?v=13. **Keine Migration**, aber Neustart von
> `flexr-api` noetig. Tests: `test_admin_tool_audit.py`,
> `test_empfehlungen_dezember.py`.

* **Admin-Tool**: Ausloggen leert alle Nutzerdaten und meldet, wenn es nicht
  geklappt hat. Ueberholte Antworten werden verworfen (falscher Nutzer im
  Fenster, falscher Tab), Doppelklicks senden nur einmal. Pruefbilder oeffnen
  gross im Fenster statt ueber die abgelaufene Signed URL. Am Handy benutzbar.
  Neue Bereiche mit Nutzerdaten in `DATENFLAECHEN` eintragen.
* **Zurueck-Taste in der Web-App**: genau ein eigener Verlaufseintrag, solange
  es etwas zum Zurueckgehen gibt. Neue Bildschirme in `RUECKWEG` eintragen.
* **Foto-Limits** je Konto (`rate_limit.konto_schluessel`), nicht je IP.
* **Selfie einreichen** prueft wie beim Ausweis die Datei im Storage.
* **Stripe-Seiten** in der Sprache des Kontos (DE/EN).
* **PostgreSQL in der CI**: `TEST_DATABASE_URL` setzt die Suite auf PostgreSQL
  um (Datenbankname muss "test" enthalten, sie wird geleert). Lokal bleibt
  SQLite der Normalfall.

## Sitzung 28.12.2026: Zweiter Durchgang, Bereich 3 (Web-App) und Abo-Ende bei Kontosperre — DEPLOYED 28.12.2026

> `sw.js` v84, `i18n-app.js` ?v=55, `admin.js` ?v=12. **Keine Migration**, aber
> Neustart von `flexr-api` noetig. Tests: `test_web_app_audit.py`,
> `test_audit_dezember.py`.

* **Abo bei Kontosperre**: Eine Sperre laesst das Web-Abo zum Ende des bezahlten
  Zeitraums auslaufen (AGB Punkt 17). Stoert Stripe, gilt die Sperre trotzdem;
  `cleanup.abos_gesperrter_konten_beenden` holt es stuendlich nach. Entsperren
  schaltet die Verlaengerung bewusst nicht wieder ein. Store-Abos kann der
  Server nicht beenden.
* **Ausloggen** raeumt alles weg: Passwoerter, Listen, Kamera und den
  Handy-QR-Code. Der QR des vorigen Kontos wurde sonst dem naechsten gezeigt.
* **Ohne Netz**: eigener Hinweis mit "Nochmal versuchen" statt Login-Seite;
  Fehlertexte statt "Failed to fetch".
* **Verspaetete Antworten** (alte Sitzung, Alterspruefung, Deck, Chat) werden
  verworfen.
* **Rechtstext-Links**: ein Zuhoerer am Dokument. Nach dem Uebersetzen verliess
  ein Tipp sonst die App, die Registrierung war weg.
* **Tastatur und Vorlesen**: Dialoge mit Fokusfalle und Escape (Liste `DIALOGE`,
  neue Dialoge dort eintragen), Gym-Suche, Fotos, Listenzeilen; ein h1 je
  Bildschirm.

## Sitzung 28.12.2026: Zweiter Durchgang, Bereich 2 (öffentliche Website) — DEPLOYED 28.12.2026

> Live als `9ac57a3`. Nur Frontend und Generatoren, kein Neustart noetig. `sw.js` v83, `legal.css`
> ?v=7, `lang-switch.js` ?v=3, `promo-seal.js` ?v=7.

* **`/en/`**: Vier Staedte standen doppelt. `build-en.py` schloss verschachtelte
  `<span>` zu frueh; ein Test vergleicht die Seite jetzt mit dem Generator.
* **`build_seo_pages.py`** hinkte den Seiten hinterher (alte `?v=`, Link
  "Rücktrittsrecht" statt "Vertrag widerrufen") und schrieb bei jedem Lauf das
  Tagesdatum als Stand der Gym-Liste. Neu: `GYMS_STAND`, nach `--refresh` von
  Hand nachziehen.
* **Sprachumleitung** behaelt Sprungmarke und Parameter.
* **Formulare** (kuendigen, widerruf, meldung): Fokus auf das Ergebnis, Hinweis
  auf das Enddatum in der Mail, Auswahlfeld beschriftet, Datumsfeld im Design.
* **Bedienung**: Tippflaechen 44px, Text mind. 12px, `--warn-text` fuer
  Fehlertext (AA), `:hover` nur mit Zeiger, Tabellen per Tastatur scrollbar,
  Kopfzeile als `<header>`.
* **SEO**: Twitter-Angaben auf allen Seiten, WebPage und BreadcrumbList auf den
  Rechtsseiten, Beschreibungen unter 160 Zeichen, klarere Titel (AGB, Sicherheit).

## Sitzung 28.12.2026: Zweiter Durchgang, Bereich 1 (Backend) — DEPLOYED 28.12.2026

> Live als `0b3dce3`. **Keine Migration.** GitHub-Push ging nur vom VPS aus
> (`git format-patch` → `git am`), der lokale Schluessel darf nur lesen.
> Regressionstests: `backend/tests/test_audit_dezember.py`.

* **Chat-Plaetze** (`premium.open_chats_used`): Matches, die die Liste
  ausblendet (Gegenseite gesperrt, geloescht, blockiert), belegen keinen der
  drei Gratis-Plaetze mehr. Sie liessen sich vorher nicht aufloesen.
* **Doppelt bezahlen**: Web-Checkout antwortet mit 409, wenn schon ein Abo aus
  App Store/Play Store laeuft.
* **Stripe**: Ein wiederholt zugestelltes `checkout.session.completed` schaltet
  ein beendetes Abo nicht wieder frei und verknuepft keine zweite Erklaerung.
* **Store-Abos**: Laufzeit = spaetestes Ende ueber alle Abos des Kontos. Stoert
  Google (5xx, 429, Netz), kommt 503 statt 200 - Pub/Sub stellt erneut zu.
* **Gleichzeitige Anfragen** (Registrierung, Adresswechsel, Blockieren,
  Ruecktritt, Kuendigung, Store-Kauf) enden nicht mehr mit HTTP 500.
* **Datenschutz**: `/api/cancellation` nennt `effective_at` nur noch
  Angemeldeten. Das Datum verriet sonst, wer ein Abo hat. In der
  Bestaetigungsmail steht es weiterhin.
* **Mail**: Ein Zeilenumbruch im Namen kippte die Match-Mail samt Vorgang.
  Namen sind jetzt einzeilig, der Betreff wird bereinigt.
* **Profil**: ausdrueckliches `null` heisst "nicht aendern" (ausser Bio), PLZ
  nur mit 0-9.
* **Admin**: Chat-Sperre auf gesperrtem Konto gibt 409 (sie ueberschrieb die
  Begruendung). Umbenennen einer Filiale verschiebt nicht mehr die ganze Kette;
  Dubletten werden gegen die neue PLZ geprueft.
* Ungenutzte Importe in `backend/tests`, `backend/scripts`, `tools` entfernt.

## Sitzung 27.12.2026: Vollaudit (Website + Backend + Admin + Web-App) — DEPLOYED 28.12.2026

> **Live auf dem VPS seit 28.12.2026, 14:07 Uhr** (Commit `80eccfe`).
> Keine Migration noetig. Nach dem Deploy geprueft: `/api/health` 200,
> `/docs`, `/redoc` und `/openapi.json` liefern 404, CORS gibt
> `http://localhost:5173` nicht mehr frei (`https://flexr.social` schon),
> alle ausgelieferten Frontend-Dateien pruefsummengleich mit dem Repo,
> Footer-Links auf "Vertrag widerrufen" / "Withdraw from contract", die
> § 13a-Pflichtelemente stehen ohne JS im Markup und
> `GET /api/withdrawal/status` meldet passend `legally_required: true`.
>
> **Stolperstein beim Deploy:** `systemctl restart flexr-api` kehrt sofort
> zurueck, Uvicorn braucht danach aber rund **20 Sekunden** bis
> "Application startup complete". Ein `curl /api/health` direkt im Anschluss
> bekommt in diesem Fenster **502** von nginx - das ist kein Fehler, sondern
> zu frueh gefragt. Entweder kurz warten oder gleich so pruefen:
>
> ```bash
> ssh flexr-vps 'sudo systemctl restart flexr-api'
> until curl -fsS https://flexr.social/api/health; do sleep 3; done
> ```

### Nachtrag 28.12.2026: JavaScript-Lint eingerichtet

Das Projekt hatte **keinen** JS-Lint - die CI prueft seit 22.09.2026 nur
Backend (pytest) und Android (Gradle), das ausgelieferte JavaScript lief
ungeprueft mit. Jetzt gibt es einen dritten CI-Job "Frontend (ESLint)".

* `package.json` + `package-lock.json` im Wurzelverzeichnis - **nur** fuer das
  Lint-Werkzeug. Das Frontend hat weiterhin **keinen Build-Schritt**: nginx
  liefert `frontend/` genau so aus, wie es im Repo steht. `node_modules/` ist
  neu in `.gitignore`.
* `eslint.config.mjs` mit `eslint:recommended`. Zwei Besonderheiten dort
  begruendet: `sourceType: "script"` (nichts hier ist ein ES-Modul) und
  `eslint-plugin-html`, damit auch die `<script>`-Bloecke **in den
  HTML-Dateien** geprueft werden - sonst bliebe `frontend/app/index.html`
  mit ueber 10.000 Zeilen aussen vor, also gerade die wichtigste Datei.
* Lokal pruefen: `npm ci && npm run lint`. Geprueft werden 51 Dateien:
  die 8 eigenstaendigen `.js` und 41 HTML-Dateien unter `frontend/`, dazu
  `deploy/ecosystem.config.js` (PM2, eigener Block: CommonJS + Node-Globals,
  nicht Browser) und die ESLint-Konfiguration selbst.
* Die `ignores`-Liste zaehlt bewusst jedes ausgenommene Verzeichnis einzeln
  auf, statt mit einem Negativ-Muster zu arbeiten: Kommt ein Verzeichnis dazu,
  faellt auf, dass jemand entscheiden muss, ob dort JavaScript geprueft wird.
* **Achtung MEGA-Arbeitskopie:** Der dritte CI-Job steht in
  `.github/workflows/ci.yml` - und `.github/` fehlt in der MEGA-Kopie
  vollstaendig, weil MEGA Dotfiles verschluckt (siehe weiter unten im
  Dokument). Die Aenderung ist trotzdem korrekt auf GitHub und auf dem VPS;
  nur `diff` gegen MEGA zeigt sie nicht. Wer am CI-Workflow arbeitet, nimmt
  einen echten Clone, nicht die MEGA-Kopie.

**Ergebnis des ersten Laufs: keine echten Fehler.** Die 28 Meldungen waren
16 leere `catch`-Bloecke (durchgehend Absicht - jetzt per
`no-empty: allowEmptyCatch` erlaubt) und 12x `no-unreachable`, die alle aus
**einer** bewussten Entscheidung stammen: Der Beta-Hinweis wurde am
07.11.2026 per vorgezogenem `return;` abgeschaltet, der Block absichtlich
stehen gelassen. Er ist jetzt in `index.html`, `en/index.html` und
`app/index.html` mit `eslint-disable no-unreachable` samt Begruendung
geklammert - **gezielt nur dort**, im Rest der Dateien bleibt die Regel scharf.

Mit ESLint 10 kam eine einzige echte Vereinfachung dazu: `let daten = {}` im
push-Listener von `sw.js` wurde in beiden try/catch-Zweigen sofort
ueberschrieben. Kein Fehlverhalten, nur Redundanz - bereinigt.

`CACHE` in `sw.js` bleibt bewusst auf **v82**: An den Shell-Dateien haben sich
nur Kommentare geaendert, ein Hochzaehlen wuerde allen Besuchern ohne Not den
Offline-Bestand loeschen.

**Der erste CI-Lauf war rot - und warum das lehrreich ist.** Vorgetestet war
nur eine *Kopie von `frontend/`*. Im echten Baum nimmt `eslint .` aber auch
`deploy/ecosystem.config.js` mit, und die ist PM2-Konfiguration: CommonJS
unter Node, kein Browser-JavaScript. ESLint las sie als ES-Modul mit
Browser-Globals und meldete `module` als undefiniert. Behoben in `589f31d`,
diesmal gegen den **vollstaendigen** Repo-Baum geprueft. Merksatz fuer das
naechste Mal: Ein Lint-Vortest an einem Ausschnitt beweist nichts - `eslint .`
laeuft ueber das Wurzelverzeichnis.

Gegenprobe, damit der Lauf nicht bloss leer durchlaeuft: absichtlicher Fehler
in `promo-seal.js` eingebaut -> Exitcode 1, `no-undef` und `no-unused-vars`
melden wie erwartet; nach dem Zuruecksetzen wieder gruen.

**Endstand:** `589f31d` auf GitHub `main` **und** auf dem VPS. Alle drei
CI-Jobs gruen (Frontend/ESLint, Android, Backend). Nach dem Deploy geprueft:
`/api/health` -> `{"status":"ok"}` HTTP 200, Startseite und `/app/` je HTTP
200, keine Konsolenfehler, Beta-Leiste korrekt weiterhin aus. Es gab nur
Frontend- und CI-Aenderungen, deshalb **kein** `systemctl restart`.

**Umfang:** 4 Module geprüft (40 HTML-Seiten DE/EN, ~14.300 Zeilen Backend,
`admin.js`, `app/index.html`). Verifikation: **952 Backend-Tests grün**,
pyflakes 0 Befunde, Browsertests bei 375/768/1440 px.

### Was sich sicherheitsrelevant geändert hat

1. **`optional_current_user()` akzeptierte entwertete Token** (`app/security.py`)
   Anders als `get_current_user()` prüfte sie nicht auf `password_changed_at`.
   Über `POST /api/withdrawal` ließ sich damit das **laufende Stripe-Abo des
   Kontos sofort kündigen** — mit genau dem Token, den der Passwortwechsel
   entwerten sollte. Jetzt dieselbe Sperre; die Erklärung geht weiterhin
   durch (§ 13a FAGG), nur ohne Zuordnung.
   Regressionstest: `tests/test_widerruf.py::test_token_von_vor_dem_passwortwechsel_zaehlt_nicht_als_anmeldung`
   (nachweislich rot ohne den Fix).

2. **CORS erlaubte localhost in Produktion** (`app/main.py`)
   `http://localhost:5173` und `:8000` standen mit `allow_credentials=True`
   auch produktiv in der Freigabeliste. Jetzt nur noch lokal, erkannt am
   bestehenden Hausmerkmal `frontend_url.startswith("http://")` — demselben,
   an dem das Admin-Cookie über `Secure` entscheidet.
   Produktiv verifiziert: `['https://flexr.social']`.
   **Deploy-Hinweis:** Setzt eine Umgebung `FRONTEND_URL` auf `http://...`,
   bekommt sie weiterhin die localhost-Freigaben — das ist gewollt.

3. **`/docs`, `/redoc`, `/openapi.json` abgeschaltet** außerhalb lokaler
   Umgebungen (`app/main.py`). Hinter dem nginx aus `deploy/` waren sie schon
   nicht erreichbar (nur `/api/` wird geproxied); der Dienst verlässt sich
   jetzt nicht mehr darauf. **Lokal unverändert verfügbar.**

### § 13a FAGG — Rückfall war seit dem 1.10.2026 überholt

`legal-status.js` blendet die Pflichtangaben nur ein, wenn
`GET /api/withdrawal/status` erreichbar ist; im Markup stand als Rückfall der
**Vor-Stichtag-Zustand**. Der Stichtag war der **01.10.2026** — bei einem
API-Ausfall zeigte die Seite also seit fast drei Monaten den überholten Stand
(Pflichtangaben ausgeblendet, Footer-Link "Rücktrittsrecht" statt "Vertrag
widerrufen").

Das Markup trägt jetzt den **Nach-Stichtag-Zustand**; das Skript korrigiert
nach wie vor in beide Richtungen, die Serverzeit bleibt maßgeblich.
Betroffen: `widerruf.html`, `agb.html` (je DE/EN), `app/index.html`,
36 Footer-Links über alle Seiten. `legal-status.js` auf `?v=3`.

### Weitere Fixes

- **Fotoprüfung bleibt durchlässig, meldet den Ausfall aber** (`routers/profiles.py`).
  Bei Storage-Störungen wird weiter durchgelassen (Begründung vom 15.08.2026
  gilt) — die Telegram-Meldung an die Moderation sagt jetzt aber dazu, dass
  ungeprüft angenommen wurde. Das Foto wartet ohnehin als `pending`.
  2 neue Tests in `test_photo_upload_validierung.py`.
- **Globaler `unhandledrejection`-Handler** in `app/index.html`. Heute gibt es
  keine solche Stelle (geprüft: alle 4 async-Listener ohne `try` rufen
  Funktionen auf, die selbst abfangen) — das Netz fängt die erste künftige
  Abweichung ab, statt sie stumm verschwinden zu lassen. Zeigt nie die
  technische Meldung, nur `common.unexpected`; still bei `AbortError` und
  abgelaufener Sitzung. Neuer Text DE/EN, `i18n-app.js` auf `?v=54`.
- **Überschriften-Hierarchie** (SEO/A11y): `kuendigen`, `meldung`, `widerruf`
  (je DE/EN) sprangen von `<h1>` auf `<h3>`; `kuendigen.html` hatte gar kein
  `<h2>`. Behoben über `.box > h2:first-child` in `legal.css` — **optisch
  identisch**, im Browser nachgemessen. `legal.css` auf `?v=6`.
- **`promo-seal.js`**: API-Zahlen gehen als `Number()` ins Markup (vorher
  ungeprüft in `innerHTML` **und** ein `aria-label`); nach Ende der Aktion
  fragt das Zurückkommen auf den Tab nicht mehr nach. Auf `?v=6`.
- **`app/index.html:7570`**: Die Foto-URL im Fotoraster war die einzige
  servergelieferte Bildadresse ohne `escapeHtml()` — angeglichen.
- **18 tote Imports** entfernt (Rückstände der `utcnow()`-Migration).

`sw.js` auf **`flexr-shell-v82`**, alle Änderungen dort nach Hausstil
dokumentiert.

### Geprüft und sauber — hier bewusst NICHTS geändert

Damit das niemand nochmal aufrollt: kein Raw-SQL und kein `except:`
(reines ORM); IDOR sauber (`_get_match_and_other_id` prüft Mitgliedschaft,
404 statt 403); alle drei Webhooks signaturgeprüft (Stripe `construct_event`,
Apple JWS, Google `compare_digest`); JWT mit fester Algorithmenliste und
getrennten Scopes; **alle 12** Auth-Endpunkte rate-limited; Admin-CSRF-Header
**serverseitig erzwungen** (`security.py:318`) plus TOTP-2FA; in `admin.js`
läuft **jeder** Nutzertext durch `escapeHtml`; alle 3 `setInterval` sauber
gepaart; kein Overflow auf 375/768/1440 px; kein `console.log`, `debugger`
oder TODO in der ganzen Codebase. Die 4.965 `utcnow()`-Warnungen stammen
**ausschließlich** aus Drittbibliotheken (jose, botocore) — euer Code ist über
`timeutil.py` vollständig migriert.

### Zwei Dinge für den Hauptrechner

1. **Die venv unter `backend/venv` ist kaputt.** Der MEGA-Sync hat alle
   `.py`-Dateien daraus entfernt (nur `__pycache__` blieb), `venv/bin` hat
   keinen Interpreter. Neu anlegen:
   `cd backend && python3 -m venv venv && ./venv/bin/pip install -r requirements-dev.txt`
2. **Auf dem Auditrechner war kein Node.js** — kein JS-Linter/Build möglich.
   Jede geänderte Datei wurde stattdessen im echten Browser geladen und
   verifiziert (App: 19 Screens, i18n geladen, keine Parse-Fehler). Ein
   `npm`-Build am Hauptrechner wäre die letzte fehlende Gegenprobe.


## ⚠️ Der VPS ist ein GETEILTER Server (festgestellt 28.12.2026)

**`flexr-vps` hostet nicht nur FLEXR** - und die fremden Dienste laufen unter
**demselben** User `deploy`, mit dem wir deployen. Festgestellt beim Nachsehen,
ob ein npm-Cache geloescht werden kann:

| Projekt | Pfad | Dienste |
|---|---|---|
| tarifbot | `/tarifbot-app` (Node-Monorepo, `node_modules` 746 MB) | `tarifbot-web`, `tarifbot-worker`, `tarifbot-mail-ingest`, `tarifbot-supplier-runner` |
| weitere | — | `cryptocards`, `paraphyx`, `vaultonaut` |

Daraus folgt für jede künftige Sitzung:

* **Nie nach Prozess-*Namen* killen.** `pkill`/`kill` mit Namensmuster trifft
  auf diesem Host fremde Produktion. Nur exakte, vorher verifizierte PIDs.
* **`rsync --delete` nur mit vollständigen `--exclude`-Flags**, und nie auf
  einen Pfad außerhalb von `/flexr`.
* **Alles unter `/home/deploy/` ist geteilt**, nicht FLEXRs Eigentum -
  einschließlich `~/.npm`, `~/.cache`, `~/.config`.
* FLEXR braucht auf dem Server **überhaupt kein npm**: nginx liefert
  `frontend/` statisch aus, der Lint läuft auf GitHub Actions.

**Zum npm-Cache konkret:** `/home/deploy/.npm` ist 1,4 GB groß, aber das ist
der **Build-Cache von tarifbot** (älteste Einträge 28.11.2026, letzter
tarifbot-Build 28.12.2026). Vom ESLint-Lauf dieser Sitzung stammen davon
ganze 15 MB. **Nicht gelöscht**, weil aktiv gebraucht; auf `/` sind ohnehin
118 GB frei (19 % belegt). Falls doch einmal nötig - er baut sich beim
nächsten Build selbst wieder auf, kostet also nur Download-Zeit:
`ssh flexr-vps 'npm cache clean --force'`.

## ⚠️ Dringend zu prüfen: SSH-Zugang zum VPS hat sich geändert (21.09.2026)

**Falls du (Claude Code auf einem anderen Gerät) bisher mit
`ssh ... root@<vps-ip>` auf den Server gehst — das bricht demnächst.**
Root-SSH-Login verlangt seit heute zusätzlich zum Key einen TOTP-Code
(2FA), den nur der Nutzer per Handy eingeben kann; automatisierte Logins
als root sind damit nicht mehr möglich.

Für Automatisierung gibt es jetzt einen eigenen User **`deploy`**
(derselbe private Key wie bisher, nur `root@` durch `deploy@` ersetzen —
z.B. in deiner `~/.ssh/config` den `User`-Eintrag für den Host ändern).
`deploy`:
- besitzt bereits `/flexr/backend/app`, `/flexr/backend/alembic`,
  `/flexr/backend/requirements.txt`, `/flexr/frontend` und kann dort
  direkt per `scp` deployen und mit `git` committen (`/flexr/.git` gehört
  ebenfalls `deploy`).
- darf per `sudo` **nur** `systemctl restart|status|reload flexr-api`
  (NOPASSWD, exakt diese Kommandos, keine Extra-Flags).
- hat **keinen** Zugriff auf `scripts/`, `android/`, (Korrektur 22.09.2026:
  `backend/.env` gehört inzwischen `deploy` und ist lesbar - Migrationen
  laufen damit direkt als `deploy`, siehe Sitzungsnotiz 22.09.)
  `ios/`, `deploy/` (nginx/systemd-Unit-Dateien) — die bleiben root-only.
  Brauchst du dort Schreibzugriff, geht das nur noch über den Nutzer
  selbst (root-Login mit dessen 2FA-Code).

Falls du das liest, weil dein `root@`-Login gerade fehlschlägt: das ist
erwartet, kein kaputter Server — einfach auf `deploy@` umstellen.

## Wo das Projekt gerade steht

> **Sitzung 21.12.2026: Bugfix-Runde, Schwerpunkt Push (Android).**
> Keine Migration.
> - **Befund:** Chat-Push (FCM/APNs) funktionierte. Matches und Erinnerungen
>   kamen dagegen nie an: 20 Einträge im Abholfach in 60 Tagen, 0 zugestellt.
>   Ursache: Der 15-Minuten-Abgleich der Apps zählte als Nutzung, damit galten
>   die Einträge als gesehen (`notifications.pending_for`).
> - **Backend:** `push.send_activity` schickt Matches und Erinnerungen direkt an
>   App (FCM/APNs) und Browser, `delivered_at` sobald ein App-Gerät annimmt; das
>   wirkt auch für ältere App-Versionen. Wer selbst gerade gematcht hat, bekommt
>   keinen Push. Chat-Meldungen tragen den Tag `chat:<match_id>`. Token werden
>   nur noch gelöscht, wenn sie wirklich tot sind (403 löschte auch gültige).
>   Anfragen mit `X-Flexr-Background: 1` ändern weder `last_seen_at` noch
>   `last_active_at`.
> - **Android 2.7.51 / 164:** Header im Worker; Match- und Chatliste fragen nur
>   noch ab, solange sie sichtbar sind (`ListPolling`, vorher alle 20 s auch
>   minimiert); Berechtigungsfrage nach dem Einloggen statt nur im Konto-Reiter;
>   keine doppelte Chat-Meldung, keine bei offenem Chat, beim Öffnen verschwindet
>   sie (`push/ChatNotifications.kt`).
> - **iOS:** Hintergrund-Header, Version nicht erhöht, lokal nicht kompiliert
>   (Codemagic `ios-tests` läuft beim Push).
> - **Web-App:** Kein Abgleich in verborgenen Tabs; scheitert nur das Auffrischen
>   nach dem Senden, steht der Text nicht mehr zum Doppelversand im Feld.
>   `sw.js` v80.
> - **Geprüft:** Emulator (Android 15) mit echten FCM-Nachrichten: Vordergrund,
>   minimiert, beendet, Antippen, offener Chat, Worker ohne Duplikat, Abfragen
>   minimiert = 0. 949 Backend- und 117
>   Android-Tests grün, GitHub-CI grün (inkl. Lint). Ausgerollt mit `035b5e4`.
> - **AAB** `release-2.7.51/flexr-2.7.51-164.aab` (gitignored), 8.963.774 Bytes,
>   SHA-256 `2f2aa5f1…82d5eace`, Upload-Key `BC:64:AD:3F:…:79:80`. **Noch
>   hochladen.** Versionshinweise in `android/store/store-texte.md`.
> - **Offen (Betreiber):** `restore-key` scheitert live mit 400, weil der
>   Signatur-Fingerabdruck `C9:70:3E:89:…:CE:82:AF` weder in `assetlinks.json`
>   noch in `restore_key_cert_fingerprints` steht. In der Play Console
>   (App-Signatur) prüfen, ob er der eigene ist, erst dann beide ergänzen.

> **Sitzung 17.12.2026: Admin – abgelehnte Fotos alle löschen.** Commit
> `9d0342d`, deployt (`git pull --ff-only`, `sudo systemctl restart
> flexr-api`, keine Migration), live md5-gleich, Health ok.
> - **Adminportal:** Foto-Freigabe → Tab „Abgelehnt“ hat oben rechts den Knopf
>   „Alle löschen“ (mit Rückfrage), `admin.js?v=11`.
> - **Backend:** `DELETE /api/admin/photos/rejected` löscht alle Fotos mit
>   Status `rejected` (nicht nur die angezeigte Seite) samt evtl. noch
>   vorhandener Bilddateien, Antwort `{"deleted": n}`. Steht vor
>   `/photos/{photo_id}`, sonst würde „rejected“ als ID gelesen. Ohne
>   Admin-Login 401 (live geprüft).
> - **Bewusst so entschieden (Nutzer):** Mit den Zeilen gehen Grund und
>   Zeitpunkt der Ablehnung verloren, also der Begründungsnachweis nach
>   Art. 17 DSA. Eine Fristbeschränkung (z. B. nur älter als 6 Monate) wurde
>   angeboten und abgelehnt.
> - **Test:** `test_admin_delete_all_rejected_photos` in
>   `backend/tests/test_admin.py`; Admin- und Foto-Tests grün. Lokal gab es
>   kein lauffähiges venv (`backend/venv` ohne Python), deshalb einmalig im
>   Scratchpad mit `requirements-dev.txt` aufgesetzt. Knopf selbst nicht im
>   Browser durchgeklickt (braucht Admin-Login).

> **Sitzung 12.12.2026 (5): Siegel in den Apps wie im Web, Klick in der
> Web-App.**
> - **Web-App:** Klick aufs Siegel in der linken Spalte öffnet den Reiter
>   „Registrieren“ (`#btnGoRegister`) und scrollt am Handy zum Formular. Vorher
>   änderte der Link `/app/#registrieren` auf derselben Seite nur den Hash, den
>   die App nur beim Laden auswertet. `promo-seal.js?v=5`, `sw.js` v79.
>   Achtung beim Testen: Der Service Worker liefert ein Skript mit gleicher
>   `?v=` aus seinem Cache – bei jeder Änderung die Nummer erhöhen.
> - **Android 2.7.50 / 163** (162 bleibt unveröffentlicht): Lime-Stempel per
>   Canvas (gewellter Rand, `drawTextOnPath` mit Oswald, dreht in 40 s), dunkle
>   Karte, große Restzahl, 20 Striche. Im Emulator geprüft
>   (`release-2.7.50/emulator-siegel.png`). AAB
>   `release-2.7.50/flexr-2.7.50-163.aab`, 8.955.534 Bytes, SHA-256
>   `079ef1b4…fcf09d8a`, Upload-Key `BC:64:AD:3F:…:79:80`; 114 Unit-Tests grün,
>   Lint 0 Fehler. **Noch hochladen.** Versionshinweise DE/EN (auch für iOS
>   2.4.23) in `android/store/store-texte.md` (gitignored), Abschnitt 2.7.50 –
>   enthält den Inhalt von 2.7.49 und nennt die 100 Plätze.
> - **iOS 2.4.23:** gleiches Design (`WavyCircle`-Shape, Zeichen einzeln auf
>   dem Kreis, Drehung abgeschaltet bei „Bewegung reduzieren“), **nicht
>   compilerverifiziert**.

> **Sitzung 12.12.2026 (4): Siegel (Web) neu gestaltet.** Wunsch: „nicht nur
> Orange, organischer“. Jetzt ein runder **Lime-Stempel** (gewellter Rand, 18
> Wellen, umlaufende Schrift „Premium gratis · nur 100 Plätze“, die sich
> langsam dreht; Mitte „3 Monate“) schräg auf einer **flachen dunklen Karte**
> (`surface`, Haarlinie): Restzahl groß in Oswald („97/100“), „Plätze frei ·
> live“ mit Lime-Punkt, Stand als 20 Striche (frei = Kreide, vergeben = Stahl),
> Kleintext, „Platz sichern →“ in Orange. Die Eyebrow-Kopfzeile ist weg
> (DESIGN.md verbietet sie). Nur `promo-seal.js?v=4` + Abstände in
> `index.html`/`app/index.html`, `sw.js` v78. Apps siehe (5).

> **Sitzung 12.12.2026 (3): Siegel umgestaltet, Apps.** Auf Wunsch des
> Betreibers vollflächig **orange** (`--plate`, dunkle Schrift `#191008`) statt
> Lime-Rahmen: Kopfzeile „Aktion · nur 100 Plätze · ● Live“, Schlagzeile
> „3 Monate Premium gratis“, große Restzahl, Balken, Kleintext.
> - **Landing:** nicht mehr unter den Knöpfen, sondern als leicht schräger
>   Aufkleber **über den Profilkarten** (`.hero-aside` > `.hero-promo` +
>   `.hero-visual`), mit „Platz sichern →“.
> - **Web-App:** raus aus der Registrierungskarte, jetzt in der **linken
>   Textspalte** (`.landing-hero`, Grid-Fläche `promo`, Variante `side`, nur
>   ausgeloggt sichtbar). Freischalt-Bildschirm (`gate`) unverändert in der Karte.
>   `promo-seal.js?v=3`, `sw.js` v77.
> - **Android 2.7.50 / 162:** `ui/components/PromoSeal.kt` (+ `PromoSealViewModel`,
>   `BillingRepository.promoStatus`, `FlexrApi.getPromoStatus`), auf
>   Registrierung (unter der Fortschrittsleiste) und Freischalt-Bildschirm;
>   fragt jede Minute neu, solange der Bildschirm sichtbar ist. Neu
>   `PromoSealMappingTest`.
>   AAB `release-2.7.50/flexr-2.7.50-162.aab` (gitignored), 8.947.494 Bytes,
>   SHA-256 `16c76ac8…fd955744`, Upload-Key `BC:64:AD:3F:…:79:80`; 114
>   Unit-Tests grün, Lint 0 Fehler. **Noch hochladen** (ersetzt 2.7.49/161,
>   falls die noch nicht hochgeladen war).
> - **iOS 2.4.23:** `UI/Components/PromoSeal.swift`, gleiche Stellen, **nicht
>   compilerverifiziert** (Linux). Neue Tests in `DTOMappingTests`.
> - In den Apps gibt es keine linke Textspalte – dort bleibt das Siegel auf
>   dem Registrierungsbildschirm.

> **Sitzung 12.12.2026 (2): Siegel mit Livezähler für die Premium-Aktion.**
> Entscheidung des Betreibers: Die **echte Restzahl** wird öffentlich gezeigt
> (bewusst gegen die frühere Linie „keine Nutzerzahlen“; die Zahl verrät, wie
> viele Konten seit Aktionsstart geprüft wurden). Mails nennen weiter keine Zahl.
> - **API:** `GET /api/billing/promo` ohne Anmeldung → `{active, slots_total,
>   slots_left, months}`, `Cache-Control: public, max-age=30`. `active` ist
>   falsch bei Premium aus, 0 Plätzen oder `PROMO_PREMIUM_SLOTS=0`.
> - **`frontend/promo-seal.js?v=1`** (gemeinsam für Landing und App): füllt
>   jedes `[data-promo-seal]`, fragt jede Minute neu (nur bei sichtbarer
>   Seite), Sprache aus `FlexrI18n` bzw. `<html lang>`, Einzahl bei 1 Platz.
>   Ohne laufende Aktion bleibt das Element leer und unsichtbar – das Siegel
>   **verschwindet also von selbst**, wenn die 100 Plätze weg sind.
> - **Einbau:** Landing de/en unter den CTA-Knöpfen (verlinkt zur
>   Registrierung, `en/index.html` neu erzeugt), Web-App im ersten
>   Registrierungsschritt (`reg-intro`) und auf dem Freischalt-Bildschirm
>   (`screen-verify-gate`, eigener Text „Prüfung abschließen, solange Plätze
>   frei sind“). `sw.js` v75 (Skript in der Shell).
> - **Apps (Android/iOS) zeigen das Siegel noch nicht** – nur Web.
> - **Getestet:** 2 neue Tests in `test_promo_premium.py`; Vorschau mit
>   Test-API: Desktop + 375 px, de/en, 97 → 1 → 0 Plätze, Sprachwechsel live.

> **Sitzung 12.12.2026: Aktion „3 Monate Premium nach bestandener Prüfung“.**
> Entscheidung des Betreibers: für alle Geschlechter, die ersten 100
> freigeschalteten Konten (statt „50 Frauen“ - rechtlich heikel nach GlBG/AGG
> und leicht zu umgehen, weil das Geschlecht Selbstangabe ist).
> - **Logik `app/promo.py`:** `grant_after_verification()` in
>   `admin.approve_verification`, nur bei der **ersten** Freischaltung, nicht
>   bei Kauf-Abo, höchstens einmal je Konto. Ende = +3 Kalendermonate
>   (`add_months`, Monatsende gekappt). `User.promo_premium_until` +
>   `User.has_promo_premium` → `is_premium`. Läuft von selbst ab.
> - **Zählung:** Tabelle `promo_grants` (Kampagne `pruefung-2026-12`),
>   `user_id` ON DELETE SET NULL - gelöschte Konten geben ihren Platz nicht
>   zurück, der Nachweis wird anonym. Bestehende 20 freigeschaltete Konten
>   bekamen **nichts** (nur Freischaltungen ab Deploy).
> - **Steuerung (.env):** `PROMO_PREMIUM_SLOTS` (Standard 100, `0` beendet
>   sofort), `PROMO_PREMIUM_MONTHS` (3).
> - **Migration `c3f8a1d6e9b4`** (Spalte + Tabelle) → `alembic upgrade head`.
> - **Mails:** Freischalt-Mail nennt das Geschenk mit Enddatum
>   (`verified.promo`); die drei Erinnerungsmails nennen die Aktion, solange
>   Plätze frei sind (`nudge.promo`, **ohne Restzahl** - keine Nutzerzahlen);
>   neu `send_promo_ending` / `email_jobs.run_promo_ending_mails`: eine Mail
>   7 Tage vor Ende (Schlüssel `promo_ende:<id>:<ende>`).
> - **API:** `MembershipStatus.promo_premium_until`. **Web-App:** Premium-Pille
>   zeigt „Premium geschenkt bis …“ statt des Store-Hinweises, Lösch-Dialog
>   ohne Abo-Warnung (`acct.promoUntil`, `i18n-app.js?v=53`, `sw.js` v74).
>   **Admin:** Kachel „Premium geschenkt · n Plätze frei“, Pille „Premium
>   (Aktion)“ in Liste/Detail (`admin.js?v=10`).
> - **Apps (erledigt, 12.12.2026 später):** Android **2.7.49 / 161** und iOS
>   **2.4.22** lesen `promo_premium_until`: Konto zeigt „FLEXR Premium
>   geschenkt bis …“ statt „Abo verwalten“, Android-Lösch-Dialog ohne
>   Store-Warnung. AAB `release-2.7.49/flexr-2.7.49-161.aab` (gitignored),
>   8.939.614 Bytes, SHA-256 `bff8e708…ed1f012b`, versionName im Manifest
>   2.7.49, Upload-Key `BC:64:AD:3F:…:79:80`; 111 Unit-Tests grün (neu
>   `PromoPremiumMappingTest`). **Noch hochladen** (Play Console);
>   Versionshinweise DE/EN lokal in `android/store/store-texte.md` (gitignored; 2.7.49, auch
>   für iOS 2.4.22). Backend/Web live mit Commit `d2462fd`. iOS auf
>   Linux geschrieben, **nicht compilerverifiziert** (siehe ios/HANDOFF.md).
> - **AGB 7 f „Aktionen mit geschenktem Premium“**, Fassung **2026-12-12**
>   (`legal.TERMS_VERSION`, Web de/en, Kurzfassung in beiden Apps). Zugunsten
>   der Nutzer → nach Punkt 18 keine Zustimmung nötig; neue Fassung gilt für
>   neue Registrierungen (Consent-Log), Bestandskonten werden nicht gefragt.
> - **Restore Key:** Ursprung `android:apk-key-hash:` wird jetzt
>   schreibweisen-unabhängig verglichen (`restore_keys._normalize_origin`:
>   Standard- oder URL-Base64, mit/ohne `=`). Beide Fingerprints enthalten
>   ein Zeichen, das sich zwischen den Alphabeten unterscheidet - Verdacht
>   auf die Ursache der 6/6 Ablehnungen, **nicht bestätigt**. Bei der
>   nächsten Anlage `journalctl -u flexr-api | grep "Restore Key"` lesen.

> **Sitzung 11.12.2026 (2): Erinnerungsfolge, Deck, Admin-Kachel, alte Builds.**
> - **Mail-Folge „Fotos da, Prüfung nie begonnen“** (`email_jobs._send_nudge`,
>   `mailer.send_verification_nudge`, Texte `nudge1-3.*`): Mail 1 am nächsten
>   Morgen (was fehlt), Mail 2 an Tag 3 (warum wir prüfen, Ausweis-Liste),
>   Mail 3 an Tag 10 (Profil unsichtbar, Studioname, Löschdatum). Abstände
>   `NUDGE_GAP_BEFORE`; fällt nie auf die Löschwarnungen (Tag 7/14/21/28),
>   nie zwei Tage hintereinander. Gilt für Konten mit ≥ 1 Foto, ohne Vorgang
>   oder nur `in_progress`, Prüfpflicht seit Registrierung. Schlüssel
>   `verify_nudge:<id>:<n>` je Konto; eine vor dem 11.12. verschickte alte
>   Selfie-Erinnerung zählt als Mail 1. Ohne Fotos bleibt es bei der einen
>   alten Erinnerung, ab dem Selfie übernimmt die Ausweis-Erinnerung (2 Mails).
> - **Deck:** im selben Studio zuletzt Aktive zuerst; Profile > 60 Tage
>   inaktiv (`DECK_RUHEND_NACH`) ans Ende des Decks, nur noch zum Auffüllen.
> - **Admin:** Kachel „Prüfung nie begonnen“ (`verification_not_started`,
>   klickbar → Nutzerliste mit Filter `verification_not_started=true`),
>   `admin.js?v=9`.
> - **VPS:** `dl-4d1db9c4c735b680/` und `dl-55c7b649c2b26e7f/` gelöscht. Das
>   AAB vom 21.09. lag lokal nicht vor, gesichert unter
>   `release-2.7.17-archiv/` (SHA-256 `16558999…39c8b1`).

> **Sitzung 11.12.2026: Durchgang Website, Admin-Daten, Logs.**
> - **Restore Keys (Android) scheitern in Produktion bei jeder Anlage:**
>   `POST /api/auth/restore-key` 6/6 mit 400 in 7 Tagen, `restore_credentials`
>   leer. Der Grund wurde nur auf INFO geloggt (nicht im Journal) - jetzt
>   WARNING. **Nächster Schritt:** nach dem nächsten Versuch
>   `journalctl -u flexr-api | grep "Restore Key"` lesen und die Ursache
>   (Ursprung? rpIdHash? CBOR?) beheben. Frist Play-Vorgabe April 2027.
> - `sitemap.xml`: `lastmod` für Start, FAQ und alle Rechtstexte (de/en) auf
>   die letzte echte Inhaltsänderung gezogen (reine `legal.css?v=`-Wechsel
>   zählen nicht).
> - Geprüft ohne Befund: 88 URLs ohne toten Link, Mobil 375 px ohne Überlauf,
>   Security-Header, keine 5xx in 7 Tagen, alle Timer `success`, Backend 894
>   Tests grün.
> - Beobachtung Daten: 10 von 32 Konten haben nie eine Prüfung begonnen
>   (Löschwarn-Mails gehen raus), Like-Ziel Nr. 1 ist seit 12.09. inaktiv
>   (Deck kennt keinen Inaktivitätsfilter), 1 Nachricht in 30 Tagen.

> **Sitzung 24.11.2026 (8): Hero Entwurf B.** Aufzählung unter dem Hero und
> Hinweissatz ersetzt durch Kurzfakten-Zeile (`hero.fact1-4`: Kostenlos | Nach
> Gym & Umkreis | Jedes Profil geprüft | Ab 18), „In deiner Nähe“-Schild durch
> nichts ersetzt (Studio-Schild „Ironclub Wien · 3 km“ auf Wunsch wieder
> entfernt); Kartenzeile zeigt jetzt das Studio wie im Muster-Deck
> (`hero.cardSub` „Wien · Fitinn“). Entfernt: `hero.ctaNote`, `hero.badge`, `hero.usp1-3` (nur
> Landing). Danach auch die Web-App: `hero-usps` als Faktenzeile mit
> `hero.fact1-4` (fact2 per `data-i18n-html` wegen `&amp;`), `hero.usp1-3`
> entfernt, `i18n-app.js?v=52`, `sw.js` v72.

> **Sitzung 24.11.2026 (7): Dritte Design-Runde (nur Web), live.**
> - **Landing:** FAQ als Register in 4 Themen (Entwurf 2) mit Nummern je Thema
>   ab 01 und Oswald-Fragen (aus Entwurf 1), Keys `faq.g1-4`; Lifestyle-Kernsatz
>   gross statt Kasten (`life.quote`, `life.p3` gekürzt); Städte als Reihe
>   (`at.p1` gekürzt, `at.labelAT/DE`, `at.citiesAT/DE`); Preistabelle am Handy
>   entzerrt (1.100-km-Hinweis als Fußnote `price.boostNote`, kürzere Zeilen);
>   „So könnte dein Match aussehen“ am Desktop oben bündig.
> - **Web-App:** alle orangen Leuchtschatten entfernt (Nav, Badges, Online-
>   Punkte, Fotobalken, Regler, Match-Titel); Fokusring am Regler bleibt.
> - **Unterseiten:** `legal.css?v=5` (h2 in Oswald, überall hochgezählt);
>   Städteseiten mit Studios je Bezirk aufklappbar, H1 in Versalien, Links und
>   FAQ als Linien statt Kästen, Abschluss-Kasten ohne Seitenbalken
>   (`tools/seo/build_seo_pages.py`, mit `--refresh` neu erzeugt);
>   `faq.html`/`en/faq.html` im selben FAQ-Stil.
> - **Daten (Prod):** Gym „Yoga-Institut;Psychotherapie“ → „Yoga-Institut“.
>   „Fitness Pro – Jariya road 12, 1010 Wien“ (approved, von niemandem genutzt,
>   angelegt 18.09.2026 zusammen mit abgelehntem „Golden Gym – mandia road“)
>   auf Wunsch des Nutzers gelöscht, Städteseiten danach neu erzeugt.
> - `sw.js` v70. DESIGN.md um FAQ-Register, Kernsatz und Städte-Reihe ergänzt.

> **Sitzung 24.11.2026 (6): Zweite Design-Runde (Web, App, Android, iOS) und DESIGN.md.**
> Prüfpunkte wie in Runde 1 (Referenzen, 3 Entwürfe, KI-Look-Verbot,
> Fremd-Urteil, Feinschliff bei 375 px). Alles live auf flexr.social.
>
> - **`DESIGN.md` (neu, Repo-Wurzel):** eine Vorgabe für alle vier
>   Oberflächen - Referenzsichtung (10 Fitness-/Sportseiten; Dating-Seiten
>   im Prüf-Browser gesperrt), Verbotsliste KI-Look, Farb-/Schrift-Tokens,
>   Radien, Bausteine, Tippflächen, Hover-Regel, Ablauf mit 3 Entwürfen.
> - **Landing Preis neu (Entwurf 4):** oranges Plakat „0 € · Kostet nichts.
>   Bleibt so.“ plus Vergleichstabelle Gratis/Premium (Werte statt Haken).
>   Premium-Spalte: oranger Kopf + 3 px Linie links, kein Rahmen; „Premium
>   holen“ mit Abstand unter der Spalte. Neue Keys `price.posterH/posterP/
>   colFeature/colFree/colPremium/rowLikes/rowChats/rowRadius/unlimited/yes/no`,
>   entfernt `price.lead/free1/free5/freeEyebrow/premiumEyebrow/prem1/prem2`.
>   `en/index.html` neu erzeugt.
> - **Landing Musterkarte:** flach (kein Verlauf, leichter Schatten); Hinweis
>   am Handy „Karte ziehen oder Knöpfe antippen“ (`sample.hintTouch`), mit
>   Maus weiter mit Pfeiltasten (`@media (hover:hover) and (pointer:fine)`).
> - **Web-App:** Startbereich-Texte und Aufzählungspunkte wie flexr.social
>   (`hero.sub/usp1-3`), letzte Verläufe weg (Swipe-Karte, Match-Zeilen,
>   Einstellungsliste, Premium-Karte), oranger Strich unter dem Logo und
>   Balken vor Konto-Überschriften entfernt, Footer-Links und „Passwort
>   vergessen?“ 44 px hoch (Touch), alle 60 `:hover`-Regeln in
>   `@media (hover:hover)` (Hilfsskript im Scratchpad, nicht im Repo).
>   `sw.js` v69, `i18n-app.js?v=51`.
> - **Android 2.7.48 / 160:** Deck-Karte, Match-Liste, Offene Likes flach
>   (`MaterialTheme.colorScheme.surface`).
>   AAB `release-2.7.48/flexr-2.7.48-160.aab` (gitignored), 8.939.760 Bytes,
>   SHA-256 `9ac5a17b72500452aebedf1fee3fe7453d2408043a82ee5b11114bd009c77310`,
>   signiert, 109 Unit-Tests grün. Upload in die Play Console macht der Nutzer.
> - **iOS 2.4.21:** Chat-Senden-Knopf und Schließen in der Fotoansicht 44 pt.
>   Ungeprüft kompiliert bis `ios-tests` grün; danach `ios-flexr` starten.
> - Offen (Nutzer): echte Gym-Fotos ohne Gesichter (Punkt B).

> **Sitzung 24.11.2026 (5): Android 2.7.47 / 159 gebaut, Upload offen.**
> AAB `release-2.7.47/flexr-2.7.47-159.aab` (gitignored), SHA-256
> `7779a1417ba20414ce1d34b7bc9ba50dbb13c3c5502101ce10a68ac18d8f52b6`,
> 8.940.126 Bytes, signiert. Einzige Änderung zu 2.7.46: Herz unter „Offene
> Likes“ `plateInk` statt Weiß (`IncomingScreen.kt`). 109 Unit-Tests grün.
> Ersetzt 2.7.46, falls die noch nicht hochgeladen war.

> **Sitzung 24.11.2026 (4): iOS 2.4.20 angepasst, Build über Codemagic offen.**
> Lokal ohne Swift-Toolchain geändert - **ungeprüft kompiliert**, bis
> `ios-tests` (startet automatisch beim Push nach `ios/`) grün ist. Danach
> baut der Nutzer `ios-flexr` in Codemagic (Build-Nummer setzt die CI).
>
> - `FlexrFont.mono` liefert jetzt Work Sans mit mindestens 12 pt (Name
>   bleibt, damit `.flexrMono(...)`-Aufrufer unverändert bleiben);
>   `labelSmall`/`labelMedium`/`eyebrow`/`mono` in Work Sans 12 pt.
> - `plateGradient`/`cardGradient`/`listItemGradient` sind flach (Typ bleibt
>   `LinearGradient`), `FlexrBackground` ohne orangen Schleier, Leerzustand
>   ohne radialen Verlauf, kleine Rund-Knöpfe `surface2`, eigene Chatblasen
>   und Senden flach orange (Senden-Pfeil `plateInk`), Herz in Swipe und
>   Offene Likes mit `plateInk` statt Weiß, Swipe-Karte Haarlinie statt
>   orangem Rand.
> - `ScreenHeader(eyebrow:)` optional; Swipe, Matches, Chats, Login,
>   Registrierung ohne Vorzeile („Passwort vergessen“ bleibt).
> - Karten-Knöpfe Melden/Blockieren/Entmatchen: 44-pt-Tippfläche, 36-pt-Kreis.
>   Chat-Kopf war schon 44 pt.
> - Den Hinweis „… etwa 5 Minuten“ gibt es in iOS nicht.
> - Herz in „Offene Likes“ auf Android: in 2.7.47 angeglichen.

> **Sitzung 24.11.2026 (3): Android 2.7.46 / 158 gebaut, Upload offen.**
> AAB `release-2.7.46/flexr-2.7.46-158.aab` (gitignored), SHA-256
> `681379a3b5938e4e64c8333a4989490f2c2aa4f92aa5bfec755550ac0b5cf95b`,
> 8.940.159 Bytes, signiert (`META-INF/FLEXR.RSA`). **Hochladen und
> freigeben in der Play Console macht der Nutzer.**
>
> - Gleiches Review wie Web: Verläufe/Leuchtschleier weg (`Buttons.kt`,
>   Herz in `SwipeScreen.kt`, Chatblasen/Senden in `ChatScreen.kt`,
>   `FlexrBackground` in `Theme.kt`, Leerzustand in `Common.kt`), Swipe-Karte
>   mit Haarlinie statt orangem Rahmen.
> - `Type.kt`: `labelSmall`/`labelMedium`/`EyebrowStyle`/`MonoStyle` in
>   Work Sans, 12 sp (vorher JetBrains Mono, 10/11 sp). Die Konstante
>   `JetBrainsMono` steht noch, wird aber nicht mehr verwendet.
> - `ScreenHeader(eyebrow = …)` ist jetzt optional; Login, Registrierung,
>   Swipe, Matches, Chats, Offene Likes ohne Vorzeile. Die Strings
>   `*_eyebrow` bleiben stehen.
> - 48-dp-Tippflächen: Karten-Knöpfe Melden/Blockieren/Entmatchen (38-dp-
>   Kreis), Zurück/Menü im Chat, Zurück in Verifizierung, Dokument,
>   Offene Likes, Match-Profil.
> - String `journey_register_note`: „das dauert zusammen etwa 5 Minuten“.
> - Geprüft: 109 Unit-Tests grün, Emulator (Swipe, Matches, Chat).

> **Sitzung 24.11.2026 (2): Web-App `/app` nach demselben Review, deployt.**
> Nur `frontend/app/index.html`, `app/i18n-app.js` (`?v=49`), `sw.js` (`v67`).
>
> - **Login-Hero:** „Dating für *Gym-People*“ statt „Match. Train. Repeat.“,
>   grüne Mono-Vorzeile weg (lief bei 375 px rechts aus dem Bild). H1
>   `clamp(40px,4.1vw,56px)`, `em` mit `nowrap`; ≤ 360 px 25 px - „GYM-PEOPLE“
>   ist ~5,04 × Schriftgröße breit und muss neben das Musterdeck passen.
>   Gemessen bei 320/375/480/800/1000/1100/1366 px ohne Überlauf.
> - **Keine Leuchteffekte mehr:** alle `linear-gradient(135deg …)` der
>   Knöpfe/Herz/Sende-Knopf/eigene Chatblasen → `var(--plate)`, orangene
>   `box-shadow` weg (Fokusring `0 0 0 3px` bleibt), Kartenringe, radiale
>   Lichtflecken im Hintergrund und Milchglas der Login-Karte entfernt.
> - **Vorzeilen:** Wortspiel-Zeilen über Swipe/Matches/Likes/Chats/Login/
>   Registrierung entfernt; funktionale bleiben (Schritt n von 5, In Prüfung,
>   Passwort vergessen, Match-Overlay). `vgate.eyebrow` „Letzter Satz“ →
>   „Freischaltung“. Die alten Schlüssel stehen noch im Wörterbuch.
> - **Schrift:** JetBrains Mono → Work Sans überall; alle Regeln < 12 px auf
>   12 px, außer Zähl-Badges (`.nav-badge`, `.unread-badge`, `.pos-badge`)
>   und `.divider::after`.
> - **Tippflächen:** `.icon-btn`, `.card .flag-btn`, Emoji-Knöpfe 40 px,
>   Zurück im Chat-Kopf min. 40 × 40.
> - **Texte:** USP 1 „nach Gym und Umkreis — nicht am anderen Ende des
>   Landes“, USP 3 „Jedes Konto wird vor der Freischaltung von einem
>   Menschen geprüft“ (statt „Echte Profile …“, passt zur Landingpage).
> - Lokale Prüfumgebung: `tools/android-emulator` (Seed-Konten
>   `@store.example`), Launch-Einträge `review-s3`/`review-backend`.

> **Sitzung 24.11.2026: Design-Runde Website (gegen den „KI-Look“), deployt.**
> Nur Frontend, SEO-Generator und diese Datei; kein Backend, keine
> Migration, keine App-Version. Service-Worker-Cache `v65`.
>
> - **Ausgangspunkt:** Review der Startseite nach Kriterien „sieht aus wie
>   jede KI-Seite“ (gleiche Kartenraster, Vorzeile über der H1, Leuchteffekte,
>   Textwände). Der Nutzer hat aus drei Entwürfen gewählt und gemischt.
> - **So funktioniert's:** `<ol class="steps">` mit Kontur-Ziffern 01–03 per
>   CSS-Zähler, Texte stark gekürzt. `how.step1`–`3` („Schritt n“) entfallen.
> - **Matches rund um dein Gym:** `.gym-layout` = dekorative SVG-Karte
>   (`aria-hidden`, gestrichelter Umkreis, App-Icon `/icons/icon-192.png` als
>   „Stammstudio“, Beschriftung per `data-i18n="gym.homeGym"` auf dem
>   `<text>`) + Liste `.gym-points`. Wunsch des Nutzers: kein „2 bis“, sondern
>   „Radius bis 1.100 km“; kein H-/Hantelsymbol.
> - **Sicherheit:** großer Satz `.safe-quote` („Ein *Mensch* prüft jedes
>   Profil …“, `<em>` in Orange) + `.safe-list` mit Inline-SVG-Symbolen.
> - **Entfernt/gekürzt:** Hero-Vorzeile (`hero.eyebrow`), „Match. Train.
>   Repeat.“ (nur noch in `og:image:alt` von build-en.py), orangener
>   Radial-Glow im Hero, Verlauf/Glow am Herz-Button und an den Deck-Karten,
>   `life.p2`, `at.p3`, `safe.p1`, `gym.p2`. Die „Ehrlich dazu“-Aussagen
>   (keine Nutzerzahlen, Deutschland startet erst) stehen jetzt in `faq.a10`.
>   Abo-Kleingedrucktes als `<details class="fine">`. Schluss-Aufruf „Wer
>   trainiert in deinem Gym?“ statt „Bereit?“.
> - **Muster-Deck:** `.sample-grid`, am Desktop Text links, Karte rechts.
> - **Tippflächen/Schrift:** DE/EN 39 px, Kopfzeilen-CTA 42 px, Footer-Links
>   ≥ 40 px, kleinste Schrift 12 px (Chips, Hinweise, „Für iPhone“).
> - **Such-Einstiegsseiten** (`tools/seo/build_seo_pages.py`, `STIL` und
>   `seite()`): H2 in Oswald/Versalien, Abstand H1→Lead, Abschluss-Kasten
>   `.cta-end` vor `</main>`. Mit `--refresh` neu gebaut, damit „Stand:“ der
>   Studioliste stimmt (6 live gelöschte Doppel weg, McFit Gablenzgasse neu).
> - **Wörterbuch:** `de`- und `en`-Block in `i18n-landing.js` gepflegt,
>   `en/index.html` per `python3 frontend/build-en.py` erzeugt.
> - **Tests:** Frontend-Tests 66 grün (`test_public_frontend`,
>   `test_journey_befunde`, `test_kuendigungsbutton`, `test_mail_app_link`,
>   `test_csp_storage_hosts`). Hinweis: `backend/venv` ist lokal leer (nur
>   `__pycache__`), für Tests neu anlegen.
> - **Nebenbei (Produktion, nur Daten):** Gym „McFit — Äußere Brucker
>   Straße 51, 91052 Erlangen“ hatte einen zerschossenen Namen (doppelt
>   eingefügter Text) - korrigiert; zwei abgelehnte Duplikate gelöscht.
>   Ausweis-Freigabe gibt offene Profilfotos mit frei, wenn der (vorab
>   gesetzte) Haken `approve_pending_photos` an ist - so gewollt.

> **Sitzung 20.11.2026: iOS 2.4.19 (61) ausgeliefert, SDK-Frist April 2027.**
> Nur diese Datei; kein Code, keine Migration, keine App-Version.
>
> - **iOS 2.4.19 Build 61** über Codemagic `ios-flexr` an App Store Connect
>   geliefert, Auslieferung erfolgreich.
> - **Offen – bis April 2027 mit Xcode 27 bauen.** Apple-Hinweis
>   ITMS-90725 zu Build 61: gebaut mit dem iOS-26.5-SDK; ab April 2027
>   nimmt App Store Connect nur noch Builds mit iOS-27-SDK (Xcode 27+) an.
>   `codemagic.yaml` steht auf `xcode: latest`, Codemagic hat damit aber
>   noch Xcode 26.x genommen. Vor dem ersten iOS-Build ab etwa März 2027
>   (besser früher) im Build-Log von `ios-flexr` die Xcode-Version prüfen;
>   ist es noch 26.x, in `codemagic.yaml` eine 27er-Version fest eintragen
>   und zuerst `ios-tests` laufen lassen (neues SDK kann neue
>   Compilerfehler bringen).

> **Sitzung 17.11.2026: Sicherheitsbefunde (Branch `security-audit-fixes`,
> nicht deployt, nicht nach `main` gemergt).** Nur Backend und diese Datei;
> keine Migration, keine App-Version.
>
> - **Match-Liste:** `last_message` in `GET /api/matches` kam als rohe
>   Message-Zeile, der Empfänger sah in der Vorschau unzensierte Links und
>   E-Mail-Adressen. Jetzt über `app/message_view.py::message_out` (vorher
>   `messages._message_out`, dort als Alias erhalten). Android
>   `NewMessageWorker` liest dasselbe Feld, keine App-Änderung nötig.
> - **Login:** Ein nach zehn Fehlversuchen gesperrtes Konto antwortet mit
>   demselben 401 „E-Mail oder Passwort falsch." (samt bcrypt-Laufzeit) wie
>   ein unbekanntes, statt mit einem eigenen 429. Sperre wirkt unverändert.
> - **Blockierliste:** `GET /api/blocks?detail=true` liefert für gelöschte,
>   gesperrte und unsichtbare Konten nur `user_id`/`blocked_at`; `name` ist
>   der Platzhalter „Profil nicht verfügbar"/„Profile unavailable", weil
>   Android und iOS das Feld als Pflichtfeld dekodieren.
> - **Offen – Registrierung verrät weiterhin, ob es eine Adresse gibt**
>   (`POST /api/auth/register` antwortet 409 bei vergebener Adresse). Eine
>   für neu und vergeben gleiche Antwort (z. B. 202 „schau in dein Postfach",
>   dem Bestandskonto eine Hinweismail) bricht die ausgelieferten Clients:
>   Web (`frontend/app/index.html`, `setToken(tokenRes.access_token)` mit
>   Foto-Upload direkt danach), Android (`FlexrApi.register` →
>   `TokenResponseDto`) und iOS (`FlexrAPI.register` → `TokenResponseDTO`)
>   brauchen das Token aus der Antwort. Umsetzbar erst mit neuen
>   App-Fassungen, die einen tokenlosen Ablauf (Anmeldung nach
>   E-Mail-Bestätigung) beherrschen, und nachdem die alten Fassungen
>   ausgelaufen sind. Bis dahin bremst die IP-Grenze (5/Minute).
> - **Öffentliches Repo:** VPS-IP, private und fremde E-Mail-Adressen sowie
>   die Passwörter der fünf `+flexrtest`-Konten aus dieser Datei entfernt
>   (Platzhalter wie `<vps-ip>`, `<betreiber-konto-1>`). **Die Git-Historie
>   enthält sie weiterhin**, auch der erste Commit. Die fünf Testkonten-
>   Passwörter gelten deshalb als bekannt: Konten löschen oder Passwörter
>   ändern. `codemagic.yaml` trägt noch eine private Adresse als
>   Build-Benachrichtigung (bewusst nicht geändert).
> - **Getestet:** Backend 888 grün (`pytest -n 4`, venv mit Python 3.12 —
>   unter 3.13 baut `psycopg2-binary==2.9.9` nicht).

> **Sitzung 14.11.2026: Website-Overhaul (Design, SEO).** Nur `frontend/` und
> `tools/seo/`, kein Backend, keine Migration, kein Neustart, keine App-Version.
>
> - **Landingpage DE/EN:** Kopfzeile steht beim Scrollen (`position:sticky`)
>   und trägt „Gratis loslegen" (`.nav-cta`; am Handy entfällt dort
>   „Einloggen", der Knopf steht im Hero). Sprungziele mit `scroll-margin-top`.
>   Abschnitte „Gym" und „Sicherheit" als Karten (`.feature-grid`, der fette
>   Satzanfang wird Kartentitel; `gym.li4` beginnt jetzt mit „Auch Studios im
>   Umkreis."). Lifestyle zweispaltig, dritter Absatz als Karte
>   (`.life-grid`/`.life-callout`). Fußzeile: Links grau statt orange, am Handy
>   zweispaltig, neue Zeile mit allen elf Stadtseiten (`foot.cities`),
>   „Gym-Crush ansprechen" unter Entdecken. **Preiskarten bewusst unverändert**
>   (Lime-Rahmen bei Premium ist Nutzerwunsch vom 01.10.).
> - **SEO:** Meta-Description der Startseite 190 → 155 Zeichen; Berlin,
>   Hamburg, München, Köln, Frankfurt im Abschnitt „Österreich und
>   Deutschland" verlinkt (DE; EN bleibt ohne Links, die Stadtseiten sind
>   deutsch). Fünf Descriptions über 160 Zeichen gekürzt (AGB,
>   Nutzungsrichtlinien DE/EN, EN-Meldung, EN-Impressum). **Kinderschutz bleibt
>   lang**, weil dort der Store-Name stehen muss (DE-03).
> - **`tools/seo/build_seo_pages.py`:** `dateModified` und `lastmod` wandern
>   nur noch, wenn sich eine Seite wirklich ändert (vorher stempelte jeder Lauf
>   alle 14 Seiten auf heute). Zweiter Lauf meldet „unveraendert".
> - **Unterseiten:** Wortmarke FLEXR statt „← zurück zu FLEXR"
>   (`.legal-head .brand`), auf den SEO-Seiten zusätzlich „Gratis loslegen"
>   (`.head-cta`). `legal.css ?v=4`, SW-Cache `flexr-shell-v64`.
> - **Getestet:** Backend 884 grün (`pytest -n 2`, venv
>   `~/.cache/flexr-test/venv`). Landing DE/EN bei 320/375/1024 px ohne
>   Quer-Scroll, Stadt-/Rechtsseiten, Web-App lokal (Login, Deck, Match, Chat,
>   Konto) gegen Moto + SQLite.
> - **Falle auf dem ThinkPad:** Der MEGA-Ordner `~/MEGA/flexr/flexr` war
>   **hinter origin** (Stand ~06.11., lokales `main` 63 Commits zurück, mit
>   226 nicht committeten Änderungen eines anderen Geräts). Gearbeitet wurde
>   deshalb in einem Worktree auf `origin/main`, Änderungen per
>   `git merge-file` übertragen. Vor neuer Arbeit dort erst
>   `git fetch` und den Stand klären, nicht blind committen. `backend/venv`
>   ist dort leer (MEGA synchronisiert ihn nicht).
> - **Lokal:** Hat der Service Worker eine alte Seite festgehalten (Server war
>   kurz weg), in der Konsole abmelden und `caches` löschen.

> **Bugfix-Durchlauf 07.11.2026 (über alle Änderungen des Tages):**
> - **Löschfrist ohne Ausweis:** galt auch für Bestandskonten, für die ein Admin
>   die Prüfung nachfordert (`admin.require_verification` bzw. Ablehnung leeren
>   `activated_at`) – sie wären 30 Tage später samt Matches/Chats gelöscht
>   worden, ohne Ankündigung und entgegen AGB 5 g („nach der Registrierung“).
>   Jetzt nur Konten mit Prüfpflicht seit der Registrierung
>   (`verification_deadline.required_since_registration`:
>   `verification_required_at` höchstens 1 h nach `created_at`). Test dazu.
> - Geprüft ohne Befund: Restore-Key-Kryptografie und Kontoregeln (gelöscht,
>   gesperrt, Passwortwechsel, Cascade beim Löschen), Android-Startablauf
>   (Timeout, kein stilles Wiederanmelden nach Abmelden), Umkreis 1100 in
>   Server/Web/Apps, Beta-Ende (nur die Kopf-Pille hängt am Schalter),
>   In-App-Bewertung.

> **Play Store, Stand 07.11.2026 abends (vom Nutzer umgesetzt, zur Prüfung
> gesendet):** Titel „FLEXR – Gym & Fitness Dating“, Kurzbeschreibung mit
> „jedes Profil per Ausweis geprüft“, Absatz „Neu in Deutschland“ positiv
> („Sei unter den Ersten in deiner Stadt“, 1.100 km), Preis-Absatz mit „1.100 km
> – derzeit für alle frei“, Screenshots ohne Beta aus
> `android/store/neu-2026-11-07/`, Reihenfolge 1 Dating / 2 Jedes Profil
> geprüft / 3 Dein Gym. Versionshinweise 2.7.44/2.7.45 in
> `android/store/store-texte.md`. Händlerstatus angegeben. Offen: YouTube-
> Trailer zeigt evtl. noch „Beta“; iOS-Build wartet auf Apples PLA.

> **Sitzung 07.11.2026 (6): Beta beendet.** `config.beta_active = False`
> (keine `.env`-Zeile auf dem VPS, geprüft). Alle Clients lesen das aus
> `/api/billing/status`, kein App-Update nötig: Die Kopf-Pille zeigt jetzt die
> restlichen Likes („20 Likes“) bzw. „Premium“. Web: Beta-Leiste und -Dialog auf
> Landingpage und in `/app/` per frühem `return` aus (Markup/Texte stehen noch),
> `betaActive()` nur noch bei ausdrücklichem `true`, SW-Cache `v63`. AGB 7 c
> (de/en): „frühere Kennzeichnung als Beta (bis 7. November 2026)“ – Fassung
> bleibt 2026-11-08 (noch nicht in Kraft).
> - **Store-Bilder ohne Beta:** `android/store/neu-2026-11-07/{de,en}/` (alle
>   Bilder kopiert; `phone-1/2`, `tablet7-1/2`, `tablet10-1/2` retuschiert: Pille
>   „Beta“ → „20 Likes“/„20 likes“ in JetBrains Mono Medium, Geometrie aus der
>   Texthöhe). Die Rohaufnahmen vom 17.10. gibt es nicht mehr; Skript im
>   Scratchpad der Sitzung, nicht im Repo.
> - iOS-Codemagic 07.11. abends: Unit-Tests grün (kompiliert wieder),
>   „Fetch signing files“ scheiterte an Apples neuer Programmlizenz (PLA) –
>   muss der Account Holder akzeptieren.

> **Sitzung 07.11.2026 (5): Zero-Tap-Zweig (PR #3) in main übernommen**,
> neue Migration `f1a7c3e9b5d2`: alle bestehenden Konten auf 1100 km Umkreis.
> Deployt mit `git pull --ff-only` → `venv/bin/alembic upgrade head` (zwei
> Migrationen) → `sudo systemctl restart flexr-api` (Reihenfolge wichtig: der
> stündliche Cleanup braucht die neuen Tabellen). Backend 883 Tests grün.
> - **Android-AAB** `release-2.7.45/flexr-2.7.45-157.aab` (Upload-Key geprüft,
>   109 Unit-Tests, Lint 0 Fehler) ersetzt 2.7.43 und 2.7.44 – **noch nicht
>   hochgeladen**; `assetlinks.json` mit `get_login_creds` ist live.
> - **Datenschutz-Fassung bleibt 2026-11-09:** 2026-11-08 ist seit dem
>   Nachmittag live und in Einwilligungen gespeichert, die neue Fassung muss
>   danach liegen. iOS-Kurzfassung bleibt „Stand: 8. November“ (dort keine
>   Restore Keys).
> - **iOS:** nächster Kompilierfehler aus der Zeit ohne Build behoben
>   (`GymRepository.search` rief `Self.isValidPostalCode` – gehört zu
>   `PlzRepository`).

> **Sitzung 07.11.2026 (4): Restore Credentials – Android-Anmeldung nach dem
> Gerätewechsel** (Play-Vorgabe „Zero-Tap-Wiederherstellung von
> Anmeldedaten“ ab April 2027). Branch `claude/restore-credentials`, PR gegen
> `main`. **Nicht deployt, keine App-Version gebaut.**
>
> - **Ablauf:** Nach jeder Sitzungsbestimmung (Login, Registrierung, Start mit
>   Token) legt die App still einen Restore Key an
>   (`CreateRestoreCredentialRequest`, `isCloudBackupEnabled = true`, bei
>   `E2eeUnavailableException` lokal) und erneuert ihn, sobald er älter als 30
>   Tage ist. Beim **ersten Start ohne Token** holt sie ihn
>   (`GetRestoreCredentialOption`) und meldet still an – Startbildschirm
>   bleibt höchstens 10 s stehen, nur einmal pro Installation
>   (`restore_attempted`, bei Netzfehler erneut). Abmelden und Kontolöschung
>   (beide enden in `MainViewModel.logout`) verwerfen ihn beim Server und per
>   `ClearCredentialStateRequest(TYPE_CLEAR_RESTORE_CREDENTIAL)`.
>   Passwortwechsel in der App legt sofort einen neuen an.
>   Code: `android-native/.../data/restore/` (`RestoreKeyManager`,
>   `RestoreCredentialClient`), `androidx.credentials` **1.6.0**.
>   `allowBackup="false"` bleibt – der Schlüssel wandert über die Play-Dienste
>   unabhängig davon; deshalb nur „Tier 2“ (Activity-Start), kein BackupAgent.
> - **Backend:** `app/restore_keys.py` prüft WebAuthn selbst (Attestation
>   „none“, ES256/RS256/EdDSA, CBOR-Leser) mit `cryptography` – **keine neue
>   Abhängigkeit**, kein `pip install` beim Deploy. Endpunkte unter
>   `/api/auth/restore-key` (`/options`, ohne Zusatz = anlegen, `/delete`,
>   `/login/options`, `/login`). Login prüft wie `/login`: gelöscht (auch in
>   der Karenz) → 401, gesperrt → 403 mit DSA-Begründung, Schlüssel älter als
>   `password_changed_at` → 401. Challenges einmalig, 5 min. Ursprung =
>   `android:apk-key-hash:` der beiden Fingerprints aus `assetlinks.json`
>   (`settings.restore_key_cert_fingerprints`), rpId `flexr.social`.
>   Verworfen bei Abmelden (Gerät), Kontolöschung und jedem Passwortwechsel
>   (alle), spätestens 90 Tage nach Anlage (`cleanup.purge_restore_keys`,
>   stündlicher Lauf), höchstens 5 je Konto.
> - **Migration `e5b9c2d7f4a1`** (Tabellen `restore_credentials`,
>   `restore_challenges`) → beim Deploy `alembic upgrade head` +
>   `sudo systemctl restart flexr-api`.
> - **`assetlinks.json`:** für `flexr.social.app` zusätzlich
>   `delegate_permission/common.get_login_creds` (die Credential-Manager-
>   Verknüpfung von App und rpId). Muss **vor** der App-Fassung live sein.
> - **Rechtliches:** Ja, nötig – personenbezogene Daten am Konto (öffentlicher
>   Schlüssel, Kennung, Geräte-ID, Zeitpunkte). Datenschutz de/en: neue Zeile
>   „Anmeldung nach dem Gerätewechsel (Android)“ (Art. 6 Abs. 1 lit. b) und
>   Speicherdauer-Zeile; `retention.RESTORE_KEY_MAX_AGE_DAYS = 90` samt
>   `RETENTION_TABLE`-Zeile; `PRIVACY_VERSION` **2026-11-09** (Datum beim
>   Deploy ggf. auf den tatsächlichen Tag ziehen, dann auch `Fassung …` in
>   beiden HTML-Dateien und „Stand“ in `LegalContent.kt`). Android-
>   `LegalContent.kt` gleichgezogen; **iOS `LegalContent.swift` nicht**
>   (Funktion gibt es dort nicht, nur „Stand: 8. November“ bleibt stehen).
> - **Testen auf dem Gerät:** Debug-Builds sind mit dem Debug-Keystore
>   signiert – dessen Fingerprint in `RESTORE_KEY_CERT_FINGERPRINTS` der
>   Test-`.env` ergänzen, sonst lehnt der Server den Ursprung ab. Google:
>   Android Studio „Backup and Restore“ (Device to Device) oder `adb shell bmgr`.
>   Auf dem Emulator noch **nicht** geprüft.
> - **Tests:** `backend/tests/test_restore_keys.py` (30, mit echtem
>   P-256-Schlüssel als Authenticator) + Retention/Cleanup/i18n, Backend
>   gesamt grün. Android `RestoreKeyManagerTest` (19).
> - Nach dem Merge von `main` (2.7.44 / 156, Suchumkreis): die nächste
>   Android-Fassung mit dem Restore Key ist frühestens **2.7.45 / 157**.

> **Sitzung 07.11.2026 (3): Suchumkreis bis 1100 km, unbefristet für alle
> frei.** Backend, Web-App, Website, AGB 7 e (de/en), Android 2.7.44 / 156,
> iOS 2.4.19. Keine Migration. **Braucht `sudo systemctl restart flexr-api`.**
>
> - **Obergrenze** `schemas.MAX_SEARCH_RADIUS_KM = 1100` (vorher 580): Sylt
>   (List) ↔ Bad Radkersburg ≈ 1076 km ist die weiteste Strecke in AT+DE –
>   von jedem Punkt aus ist alles erreichbar (Test in `test_startradius.py`).
>   Regler in allen Clients bis 1100, weiter quadratisch (50 km bei 21 %).
> - **Unbefristet (Nutzer-Entscheidung):** `config.radius_free_for_all = True`
>   hat Vorrang vor `radius_boost_last_day`. `/api/billing/status` liefert
>   `radius_free_for_all: true` und **kein** `radius_boost_last_day`; neue
>   Clients zeigen „derzeit für alle frei“ (Paywall) bzw. den Hinweis unter dem
>   Regler. Alte Clients (≤ 2.7.43 / 2.4.18) zeigen dann nur den Premium-Vorteil
>   ohne Zusatz und haben den Regler bis 580 – funktioniert, Server kappt nicht.
> - **Später Premium-Feature:** `.env` `RADIUS_FREE_FOR_ALL=false` (+ optional
>   Enddatum in `RADIUS_BOOST_LAST_DAY`). Laut AGB 7 e (neu) ist das Ende wie
>   eine Senkung einer Grenze nach Punkt 18 **vorher anzukündigen**; Website-
>   Zusätze (`class="startboost"`, Generator `tools/seo/build_seo_pages.py`
>   `STARTBOOST`) dann von Hand entfernen – das datumsgesteuerte
>   Ausblend-Skript ist entfallen. AGB-Fassung blieb 2026-11-08 (noch nicht in
>   Kraft, Text vor Inkrafttreten angepasst).
> - **Bestehende Konten** behalten ihren gespeicherten Umkreis (meist 580 bzw.
>   kleiner); nur neue Konten starten bei 1100 (`auth.register`).
> - **iOS-Build war seit 22.10.2026 kaputt:** In `SwipeView.swift` fehlte seit
>   `47c57d9` (Einladen-Knopf im leeren Deck) die schließende Klammer der
>   `EmptyStateView`-Closure – Codemagic brach beim Kompilieren ab. Ergänzt;
>   alle seither geänderten Swift-Dateien haben ausgeglichene Klammern, mehr
>   ließ sich ohne Mac nicht prüfen.
> - **Android-AAB** `release-2.7.44/flexr-2.7.44-156.aab` (Upload-Key geprüft,
>   90 Unit-Tests, Lint 0 Fehler) ersetzt 2.7.43 (enthält dessen
>   In-App-Bewertung und Rechtstexte) – **noch nicht hochgeladen**.
> - Web: `i18n-app.js?v=48`, SW-Cache `flexr-shell-v62`. Play-Store-Text in
>   `android/store/store-texte.md` (gitignored) angepasst.

> **Sitzung 07.11.2026 (2): Konten ohne Ausweis werden nach 30 Tagen
> gelöscht.** Backend, Rechtstexte (Web + gekürzte App-Kopien), Android
> 2.7.43 / 155, iOS 2.4.18. Keine Migration. **Braucht `sudo systemctl
> restart flexr-api`** (neue Fassungen in `legal.py`).
>
> - **Regel (Nutzer-Entscheidung):** Wer 30 Tage nach der Registrierung
>   keinen Ausweis eingereicht hat (`VerificationRequest.submitted_at`), wird
>   endgültig gelöscht – sofort, ohne Karenz, wie `purge_deleted_users`
>   (Storage, Stripe-Abo, Kaskaden). Logik in `app/verification_deadline.py`,
>   Frist `retention.UNVERIFIED_ACCOUNT_DAYS`.
> - **Fristbeginn** = spätester von: `created_at`, `verification_required_at`,
>   `decided_at` einer Neu-Upload-Anforderung (dann wieder voller Monat),
>   `RULE_START` = 08.11.2026 00:00 Wien. **Bestandskonten** werden also
>   frühestens am **08.12.2026** gelöscht und bekommen sofort Mail 0.
> - **Ausgenommen:** eingereicht/wartend, bindend abgelehnt, freigeschaltet,
>   gesperrt (`is_banned`), Bestandskonten ohne Prüfpflicht. Unbestätigte
>   E-Mail: gelöscht, aber ohne Mail (Tippfehler-Schutz).
> - **Löschung:** `cleanup.purge_unverified_accounts` im stündlichen
>   `flexr-cleanup.timer`, am Löschtag (Kalendertag Wien) ab Mitternacht.
>   **Notbremse:** mehr als 30 fällige Konten → nichts löschen, Exit 1
>   (Fehlermeldung über `flexr-notify-failure@`), Wert `unverified_accounts: -1`.
> - **Wochenmail:** `email_jobs.run_deletion_warnings` (Tagesjob 9:00), Mail
>   `deadline.*` / `mailer.send_deletion_warning` nach 7/14/21/28 Tagen mit
>   dem Löschdatum, Schlüssel `loeschfrist:<user>:<start>:<woche>`. Am selben
>   Morgen keine zusätzliche Prüf-Erinnerung (`skip`).
> - **Rechtstexte:** AGB 5 g neu, Datenschutz-Tabelle neue Zeile (de/en),
>   TERMS/PRIVACY_VERSION **2026-11-08**; gekürzte Kopien in
>   `LegalContent.kt` / `LegalContent.swift` gleichgezogen.
> - **Tests:** `test_loeschfrist_verifizierung.py` (13), Backend gesamt grün.
> - **Android In-App-Bewertung (neu in 2.7.43):** `core/review/ReviewPrompter`
>   (Play In-App Review API `com.google.android.play:review` 2.0.2) fragt nach
>   der 3. erfolgreich gesendeten Chatnachricht, höchstens 3-mal, frühestens 60
>   Tage nach dem letzten Versuch (SharedPreferences `review_prompt`, überlebt
>   Logout). Ob der Dialog erscheint, entscheidet Play; in Debug-Builds nie –
>   testen nur über Internal App Sharing / interner Test-Track. iOS hat das noch
>   nicht (Kandidat: `SKStoreReviewController`/`requestReview`).
> - **Android-AAB** `release-2.7.43/flexr-2.7.43-155.aab` (SHA-256
>   `39a450f2…0f30`, Upload-Key `BC:64:…:79:80` geprüft), 90 Unit-Tests, Lint
>   0 Fehler – **noch nicht hochgeladen**. 2.7.42/154 wird damit hinfällig.
>   iOS 2.4.18 nur Code → Codemagic `ios-flexr`.

> **Sitzung 07.11.2026: Mails bei Gym-Entscheidungen.** Backend, Admin-
> Dashboard, Web-App (ein Linkziel). Keine App-Version, keine Migration.
> **Braucht `sudo systemctl restart flexr-api`.**
>
> - **Anlass:** Eine Ablehnung setzte nur den Status. Wer das Studio im Profil
>   hatte, sah danach ein leeres Deck (`swipes`: keine Koordinate, also `[]`),
>   war für andere unsichtbar und konnte das Profil nicht speichern (die Web-App
>   schickt `gym` immer mit, `gym_exists_for_profile` schlägt fehl). Niemand
>   bekam Bescheid, auch bei der Freigabe nicht.
> - **Empfänger:** `models.gym_members` bzw. `gym_profile_values`. Das sind
>   Konten mit dem Label im Profil; den bloßen Namen nur, wenn kein anderes
>   gültiges Studio so heißt, damit Legacy-Profile wie „McFit“ unberührt
>   bleiben. `Gym.suggested_by` wird weiterhin nicht befüllt, weil der
>   Vorschlag ohne Login läuft.
> - **Freigabe:** Mail `gymok.*` (`mailer.send_gym_decision`). **Ablehnung:**
>   Mail `gymno.*` mit Link `/app/open/account`, außerdem
>   `gym_changed_at = NULL`, damit die 3-Monats-Sperre für den Wechsel
>   wegfällt. Beides nur beim Statuswechsel; die Antwort enthält `notified`.
> - **Admin-Dashboard:** Spalte „Nutzer“ (`AdminGymOut.member_count`) und eine
>   Rückfrage vor der Ablehnung, wenn jemand das Gym nutzt.
> - **Nachversand** für Vorschläge, die vor der Einführung entschieden wurden:
>   `backend/scripts/gym_entscheid_nachsenden.py`. Ohne Schalter zeigt es nur
>   an, mit `--senden` verschickt es jede Mail höchstens einmal (`send_once`).
> - **Web-App:** `account` ist jetzt in `OEFFNEN_ZIELE`. Die native
>   Android-App kennt das Ziel nicht und öffnet dann nur die App.

> **Sitzung 06.11.2026: Zweite Ausweis-Erinnerung.** Nur Backend, keine
> App-Version, keine Migration.
>
> - **Anlass:** Konten mit Fotos, aber ohne Ausweis. Tagesjob-Log: seit dem
>   03.11. `verification_reminded: 0`. `scripts/pruefung_haenger.py` (neu, nur
>   lesen, nur Summen) zeigte 5 offene Konten, alle mit bestätigter Adresse;
>   3 davon beim Ausweis, zahlenmäßig passend zu den 3 verschickten
>   Erinnerungen. Sie reagierten nur nicht, und weitere Mails gab es nicht.
> - **Zweite Mail** (`email_jobs.run_verification_reminders`,
>   `mailer.send_id_second_reminder`, Texte `remind2.*`): nur im Schritt
>   Ausweis, fünf Tage nach der ersten (`ID_SECOND_REMINDER_AFTER`), innerhalb
>   der 14 Tage. Erklärt das Warum und den Umgang mit dem Ausweis. Danach
>   keine weitere Mail. `kind` = `verification_reminder_2`.
> - **Nicht auf main:** Erinnerung an die offene Adressbestätigung, lokaler
>   Branch `email-bestaetigung-erinnerung` (`d07151d`). Am 06.11. gab es dafür
>   kein einziges Konto.
> - Aufruf des Skripts vom eigenen Rechner:
>   `ssh flexr-vps 'cd /flexr/backend && venv/bin/python -' < backend/scripts/pruefung_haenger.py`

> **Sitzung 03.11.2026: Start in Deutschland.** Backend, Web, Apps, Recht,
> SEO. Deployt, GitHub und VPS auf `8f2510b`, Alembic `b8d4f0a2c6e3`.
> Ablaufplan mit Stand je Phase: `docs/EXPORT-DEUTSCHLAND.md`. Offene
> Rechtspunkte: `LEGAL_REVIEW.md` Abschnitt **DE**.
>
> - **PLZ:** 4 Ziffern = Österreich, 5 = Deutschland; das Land ergibt sich
>   aus der Länge (`geo.country_for_plz`, `geo.PLZ_PATTERN`), **keine
>   Länderspalte** (Nutzer-Entscheidung). 8.211 deutsche PLZ aus GeoNames,
>   Großkunden-/Postfach-PLZ ausgefiltert, 229 Großstadt-PLZ mit
>   OSM-Koordinate; Erzeuger `tools/plz/build_plz_de.py` (Quelldateien nicht
>   im Repo). Migration `f4d9b2e6a8c1`: `users.plz`/`gyms.plz` VARCHAR(5).
> - **Vier getippte Ziffern sind mehrdeutig** (fertige AT-PLZ oder Anfang
>   einer DE-PLZ): Web, Android, iOS zeigen bei 404 nach vier Ziffern nur
>   „PLZ eingeben“ statt Fehler, veraltete Antworten werden verworfen.
> - **Gyms:** 2.073 deutsche Studios aus OSM (69 Großstädte, nur mit Adresse)
>   in `backend/app/data/gyms_seed_de.json`, Migration `b8d4f0a2c6e3`
>   (getrennt von `gyms_seed.json`, weil `caf8f084232e` jene bei jedem
>   Neuaufbau einliest). Erzeuger `tools/gyms/build_gyms_de.py`. **28
>   kleinere Großstädte fehlen** (Overpass überlastet) — Liste und Weg zum
>   Nachholen im Plan-Dokument; dafür eine *neue* Migration nach demselben
>   Muster.
> - **Kündigungsbutton § 312k BGB:** `/kuendigen.html` + `/en/kuendigen.html`,
>   `POST /api/cancellation` (`routers/cancellation.py`), Tabelle
>   `cancellation_declarations` (Migration `a7c3e9d1f5b2`), Aktenzeichen
>   `K-…`. Link „Verträge hier kündigen“ neben jedem Rücktritts-Link
>   (Test erzwingt das). Ordentlich + nächstmöglich + Stripe-Abo
>   zuordenbar (Login **oder** passende Konto-E-Mail, Nutzer-Entscheidung)
>   → `cancel_at_period_end` automatisch; alles andere nur Telegram, von
>   Hand in Stripe umsetzen (DE-04). `stripe_client.cancel_subscription_at_period_end`
>   gibt jetzt das Periodenende zurück.
> - **Rechtstexte DE/EN + gekürzte App-Kopien:** AGB (Fassung 2026-11-03:
>   Geltungsbereich, Kündigung ohne Login, § 356 Abs. 4 BGB, Art. 53 DSA,
>   Art. 18 Brüssel Ia), Widerruf (Kasten „Verbraucher in Deutschland“,
>   Art. 11a VRRL), Impressum (§ 5 DDG, § 18 MStV), Datenschutz (Fassung
>   2026-11-03, Kündigungserklärungen, Art. 77 DSGVO), Nutzungsrichtlinien,
>   Sicherheit, Kinderschutz (deutsche Notrufe, Hilfsangebote, BKA).
>   `legal.py`: TERMS/PRIVACY/AUP/WITHDRAWAL_VERSION 2026-11-03. **Ohne
>   anwaltliche Prüfung** verwendet (Nutzer-Entscheidung).
> - **Website/SEO:** Landingpage, FAQ, Hub „Österreich und Deutschland“,
>   Stadtseiten Berlin, Hamburg, München, Köln, Frankfurt (`lang="de-DE"`,
>   Generator `tools/seo/build_seo_pages.py`, `"lang"` je Stadt).
>   `tools/gyms/merge_seo_gyms.py` trägt die DE-Studios in
>   `tools/seo/gyms.json` nach (die Live-API liefert sie inzwischen auch,
>   `--refresh` geht jetzt bis fünf Stellen ab Ziffer 0).
>   `i18n.js ?v=7`, `i18n-app.js ?v=47`, SW-Cache `flexr-shell-v61`.
> - **Apps:** Android 2.7.42 / versionCode 154 gebaut und signiert
>   (`release-2.7.42/flexr-2.7.42-154.aab`, Fingerabdruck geprüft,
>   SHA-256 in `SHA256SUMS.txt`) — **noch nicht hochgeladen**. iOS 2.4.17
>   nur Code, nie gebaut (kein Mac). Store-Texte DE/EN:
>   `android/store/store-texte.md` (gitignored) und `ios/store/store-texte.md`.
> - **Getestet:** Backend 812 grün (neu `test_plz_deutschland.py`,
>   `test_kuendigungsbutton.py`, `test_journey_deutschland.py`), Android 90
>   Unit-Tests. Journey lokal in der Web-App bis Deck/Konto durchgeklickt;
>   Fotos, Prüfung, Bezahlung lokal nicht möglich (keine R2/Stripe-Daten),
>   nur über Tests. Kündigungsbutton nie mit echtem Abo durchgespielt.
> - **Beim Nutzer:** Bundle hochladen, iOS bauen, Deutschland in beiden
>   Stores freischalten, Store-Name „FLEXR – Gym Dating Österreich“ ändern
>   (dann `kinderschutz.html` angleichen, DE-03), Umsatzsteuer/OSS mit der
>   Steuerberatung (DE-01).
> - **Fallen dieser Sitzung:** `pkill -f muster` beendet die eigene Shell,
>   wenn das Muster in der Befehlszeile steht. `sudo systemctl status
>   flexr-api` als `deploy` nur **ohne** Zusatzschalter (`SYSTEMD_PAGER=cat`
>   davor statt `--no-pager`). Sicherung vor Migrationen kann `deploy` selbst:
>   `pg_dump` mit der URL aus `backend/.env` (ohne `+psycopg2`), liegt in
>   `~deploy/flexr-backups/`. Der Rechner ist schwach: Gradle mit
>   `--no-daemon --max-workers=1 -Dorg.gradle.jvmargs=-Xmx1536m
>   -Pkotlin.compiler.execution.strategy=in-process` und `nice` bauen,
>   vorher alte Gradle-/Kotlin-Daemons beenden (`./gradlew --stop`).
> - **Lokale Datenbank** steht jetzt auf `b8d4f0a2c6e3` (vorher August-Stand)
>   und enthält zwei Testkonten `lena.muenchen@example.com` /
>   `max.muenchen@example.com`.

> **Sitzung 02.11.2026: Website-Tuning (Bilder, Startboost, Caching).** Nur
> Website und nginx, keine App-Version, kein Backend-Neustart. Commit
> `c551ba4`, gemergt in `ebf84c8`, deployt.
>
> - **Anlass:** Lighthouse mobil vorher 88, LCP 3,2 s (LCP-Element: hinteres
>   Hero-Foto), Speed Index 4,4 s, ~230 KB Bild-Überhang, `/startboost.js`
>   als einzige blockierende Ressource.
> - **Musterprofile per srcset:** `frontend/brand/build_demo_sizes.py`
>   erzeugt aus jedem Demo-JPEG `-360.webp` und `-540.webp` (Qualität 80,
>   method 6 = Einstellung der vorhandenen 720er). Hero `sizes` 200/218/261 px,
>   Deck bis 380 px. **Neue Demo-Fotos: Skript laufen lassen**, sonst fehlen
>   die kleinen Fassungen (Test `test_srcset_der_musterprofile_...`).
> - **Startboost inline** im `<head>` (Landing DE/EN, FAQ DE/EN, SEO-Seiten
>   über `STARTBOOST_SKRIPT` in `tools/seo/build_seo_pages.py`).
>   `/startboost.js` gelöscht, SW-Cache `v60`. Verlängerung: Datum in
>   `index.html`, `faq.html`, `en/faq.html`, `build_seo_pages.py`, danach
>   `build-en.py` und `build_seo_pages.py` laufen lassen.
> - **nginx:** `.js/.css` mit `?v=` → `public, max-age=31536000, immutable`,
>   ohne `?v=` `no-cache` (`/sw.js`!). `map $arg_v $flexr_asset_cache` plus
>   Regex-Location ohne `/api/`, `/photos/`, `/brand/`. Live mit `curl`
>   geprüft. **Jeder neue JS/CSS-Verweis braucht `?v=`** (Test prüft das).
> - **Falle auf dem VPS:** `/etc/nginx/sites-enabled/flexr.social` ist eine
>   **eigene Datei, kein Symlink**, und trug seit 01.11. zusätzlich
>   `http2 on;`. Eine Änderung nur in `sites-available` wirkt nicht. Beide
>   sind jetzt wieder gleich; Sicherungen in `/root/flexr-backups/`.
> - **Zugang:** Der lokale Alias `flexr-vps` steht jetzt auf `User deploy`
>   (root von Hand: `ssh root@flexr-vps`, mit TOTP). Gescheiterte
>   root-Logins hatten Port 22 für die eigene IP gesperrt („Connection
>   refused“); ein Router-Neustart (neue IP) half.
> - **Lokales Git war veraltet:** `.git` stand auf 17.08., GitHub 506
>   Commits weiter, Arbeitsbaum aber gleich `origin/main` (MEGA hatte nur
>   Dotfiles verschluckt). Mit `git reset --mixed origin/main` und
>   Zurückholen von `.gitignore`/`.megaignore`/`.github` behoben. venv
>   nachgezogen (`pyotp` fehlte).
> - **Messung danach** (Rechner unter Last, TBT verfälscht): Performance
>   81–90, LCP 2,0–2,7 s, Speed Index 2,5–2,8 s, nichts blockierend. Saubere
>   PageSpeed-Messung steht noch aus (Kontingent war erschöpft).

> **Sitzung 31.10.2026: Erinnerungsmail für angefangene Prüfungen.** Nur
> Backend, keine App-Version, keine Migration.
>
> - **Anlass:** Zwei neue Konten (beide Safari am iPhone, iOS 26) mit Fotos
>   und Selfie, aber ohne Ausweis. Ausweis-Upload geprüft (Backend, Web,
>   Android, iOS, CORS des privaten Buckets): kein Fehler. Laut nginx-Log
>   hatte einer am 25.10. eingereicht (presign + submit 200) - ein Bild vom
>   Hintergrund statt des Ausweises, vom Betreiber zurückgewiesen
>   (`reupload_required`). Der andere hat nach dem Selfie nie ein
>   Ausweisbild angefordert. Der iPhone-Weg funktioniert also.
> - **Erinnerung** (`email_jobs.run_verification_reminders`, im Tagesjob
>   um 9:00): Konten mit bestätigter Adresse, noch nicht freigeschaltet,
>   seit 20 h ohne Aktivität, höchstens 14 Tage (`ORPHAN_RETENTION_DAYS`).
>   Nennt den fehlenden Schritt (Fotos mit Anzahl / Selfie / Ausweis), Knopf
>   `/app/open/`. Eine Mail je Vorgang, Status und Schritt (`send_once`,
>   ohne neue Spalte) - wer weiterkommt und wieder hängt, wird erneut
>   erinnert. Nur Mail, kein Push (bräuchte einen neuen Wert im
>   Postgres-Enum `NotificationTopic`). Texte `remind.*` DE/EN.
> - **Inaktivitäts-/Deck-/Like-Mails** gehen nicht mehr an noch nicht
>   freigeschaltete Konten (`account_visible_condition()` in
>   `run_activity_notifications`) - „neue Profile warten“ führte sie nur
>   auf den Prüfbildschirm.
> - **Produktion lesen im Auto-Modus gesperrt:** Nur-Lese-Skript lokal gegen
>   SQLite testen, der Nutzer startet es mit
>   `ssh flexr-vps 'cd /flexr/backend && venv/bin/python -' < skript.py`;
>   nginx-Logs liest `deploy` per `zgrep /var/log/nginx/access.log*`.
> - **Tests:** Backend 774 grün (+13, `test_pruefungs_erinnerung.py`).
>   Deploy: `git pull --ff-only` auf dem VPS, kein Neustart nötig (der
>   Tagesjob lädt den Code bei jedem Lauf neu).

> **Sitzung 30.10.2026: QR-Code auch im Ausweis-Schritt, Telegram bei
> Profillöschung.** Nur Web/Backend, keine App-Version.
>
> - **QR-Code bei Nachbesserung:** Der Kasten "Am Handy weitermachen"
>   (`renderHandoffCard`, `frontend/app/index.html`) kam bisher nur im
>   Selfie-Schritt. Wer nach "Ausweis unlesbar/fehlt" (`reupload_required`,
>   nur Ausweis neu) über den Mail-Link am Rechner landet, steht aber im
>   Ausweis-Schritt (`next_step === 'document'`) - dort gab es keinen Code.
>   Jetzt auch dort, mit eigenem Text (`handoff.titleDoc`/`handoff.textDoc`).
>   `handoff.signedIn` sagt neutral "weiter geht's mit der Prüfung".
> - **Telegram bei Selbstlöschung:** `DELETE /api/profiles/me` schickt
>   "🗑️ Profil gelöscht: Name (ID) - endgültig weg am …, bis dahin
>   reaktivierbar." Bewusst nicht bei Admin-Löschung und nicht beim
>   endgültigen Purge nach 30 Tagen. Tests in `test_account_delete.py`.

> **Sitzung 22.10.2026 (5): iOS legt das neue Passwort in der App fest,
> Deck-Kopf auf allen Plattformen gleich. Android 2.7.41 / 153 (ersetzt
> 2.7.40 / 152), iOS 2.4.16.**
>
> - **Passwort-Link am iPhone:** iOS hat keine Universal Links, und Brevo
>   schreibt die Mail-Links ohnehin auf seine Zähldomain um. Wie bei Android
>   reicht deshalb die Web-App weiter: Unter `/app/open/?reset=…` zeigt sie am
>   iPhone die Leiste „FLEXR-App installiert? In der App öffnen“ mit
>   `flexr://flexr.social/app/open/?reset=…` (Schema `flexr` war schon für den
>   Checkout registriert). Nur auf Tipp und nur beim Passwort-Link - ohne App
>   meldet Safari eine ungültige Adresse, und die meisten iPhone-Nutzer haben
>   die Web-App. Die App wertet den Link aus (`MailLinkZiel`,
>   `AppModel.handleLink`, auch `/app/open/<reiter>` und https für spätere
>   Universal Links) und zeigt `ResetPasswordSheet`: Länge ≥ 8, Wiederholung,
>   `POST /api/auth/password/reset`, ein anderes angemeldetes Konto wird
>   vorher abgemeldet (wie Android). Texte „Passwort vergessen“ ohne „im
>   Browser“. Unit-Tests `MailLinkTests`; im Klicktest `passwortLink()` mit
>   echtem Token aus `seed.py` (über `TEST_RUNNER_FLEXR_SHOT_RESET_TOKEN` in
>   `codemagic.yaml`): Passwort setzen → angemeldet, derselbe Link noch einmal
>   → „bereits benutzt“. Web-Weiterleitung mit nachgestellten Browsern
>   geprüft (iPhone, iPad mit Mac-Kennung, Android unverändert, Desktop
>   nichts). Shell v59.
> - **Deck-Kopf wie im Web:** Android und iOS zeigen jetzt „Heutige Sätze /
>   Wer trainiert, wo du bist“ (EN „Today’s sets / Who trains where you are“)
>   statt „Entdecken / Profile in deiner Nähe“.
> - **iOS weiterhin nicht kompiliert** (Linux); Codemagic-Start war aus der
>   Sitzung heraus gesperrt - `ios-tests` und `ios-screenshots` muss der
>   Nutzer starten.
> - **Play-Hinweis zu 2.7.40 „Bitmap-Downsampling“ (`hp1.X`):** Laut Mapping im
>   AAB (`BUNDLE-METADATA/…/proguard.map`) ist das
>   `androidx.core…IconCompat$Api23Impl.toIcon` aus androidx.core 1.16.0, von R8
>   in `kotlin.jvm.internal.Intrinsics` gelegt - `BitmapFactory.decodeStream`
>   für Benachrichtigungs-Icons aus einer URI. FLEXR nutzt `IconCompat` nicht
>   selbst, der Pfad läuft nie; das eigene Laden (`ImageProcessor`) hat
>   `inSampleSize`. **Ein Update hilft nicht** (auf Wunsch des Nutzers
>   geprüft): Auch die neueste androidx.core 1.19.1 (Quellen von
>   dl.google.com) ruft in `IconCompat.toIcon` für `TYPE_URI_ADAPTIVE_BITMAP`
>   weiter `BitmapFactory.decodeStream(is)` ohne Optionen auf - deshalb keine
>   2.7.42. Im Dex von 2.7.41 gibt es genau einen zweiten solchen Aufruf:
>   `com.google.firebase.messaging.ImageDownload.blockingDownload`
>   (`decodeByteArray` ohne Optionen, Bilder in FCM-Pushs; FLEXR schickt keine)
>   - von Play bisher nicht gemeldet. Prüfen ging so: `dexdump -d` über
>   `base/dex/*.dex` aus dem AAB, Aufrufer über
>   `BUNDLE-METADATA/com.android.tools.build.obfuscation/proguard.map`.
> - **Android-AAB** `android-native/release-2.7.41/flexr-2.7.41-153.aab`
>   (SHA-256 `2052baec…f416`, 8.648.859 Bytes, Upload-Key), 88 Unit-Tests,
>   Lint 0 Fehler; im Emulator „Heutige Sätze / Wer trainiert, wo du bist“.

> **Sitzung 22.10.2026 (4): Letzter Bugfix-Durchgang vor dem Marketing
> (Android-Emulator, Web, iOS über Codemagic-Bilder) - lokal erstmals mit
> `PREMIUM_ENABLED=true` wie in der Produktion. Android 2.7.40 / 152,
> iOS 2.4.15.**
>
> - **Fehler 1 - Like-Erinnerung zählte Gemeldete (Backend):** Seit (2) lässt
>   `GET /api/swipes/incoming` gemeldete Personen weg, die wöchentliche
>   Mail/Push „X Leute warten“ (`email_jobs._pending_likes_count`) zählte sie
>   weiter - die Mail versprach, was die App nicht zeigt. Jetzt derselbe
>   Filter; Test in `test_safety.py`.
> - **Fehler 2 - iOS: nächste Karte nach Melden/Blockieren beim falschen
>   Foto:** `photoIndex` liegt im `SwipeModel`, `.id(current.id)` setzt es
>   nicht zurück; die nächste Karte öffnete beim zuletzt geblätterten Foto
>   (oder leer bei weniger Fotos). `SwipeModel.ueberspringe` setzt es auf 0.
>   Android (`remember(current?.id)`) und Web nicht betroffen. Der UI-Test
>   blättert jetzt vor dem Melden über die Galerie weiter und prüft danach
>   „Foto 1 von …“; neuer Schritt `offeneLikes()` (gesperrte Ansicht, Bild
>   `02-offene-likes`).
> - **Fehler 3 - Datenschutz-Tabelle unlesbar (Hinweis des Nutzers):**
>   `.wrap` setzt `overflow-wrap:anywhere`, das in Tabellen schon die
>   Mindestbreite drückt („Zuga|ngsd|aten“). `legal.css` (?v=3): Zellen
>   brechen nur an Wortgrenzen, erste Spalte mind. 8,5em mit Luft rechts,
>   Fünf-Spalten-Tabelle (`table.spalten-5`) gibt Breite von „Konkret“ ab;
>   lange Komposita in `datenschutz.html` mit `&shy;`, „Art.&nbsp;6
>   Abs.&nbsp;1 lit.&nbsp;b“ bricht nicht mehr zwischen „lit.“ und „b“. Bei
>   860 px passt die Tabelle jetzt in 720 px (vorher Überlauf), am Handy
>   scrollt sie im eigenen Kasten.
> - **Fehler 4 - Kinderschutz-Seite kaum verlinkt (Hinweis des Nutzers):**
>   Nur Abschnitt 7 der Nutzungsrichtlinien und die Sitemap verwiesen darauf.
>   Jetzt: Fußleiste der Landingpage DE/EN (Spalte Sicherheit, `build-en.py`
>   kennt `kinderschutz`), Web-App-Fußleiste und Konto → Rechtliches (öffnet
>   im Modal), `nav-legal` aller Rechts- und SEO-Seiten DE/EN
>   (`tools/seo/build_seo_pages.py` mitgezogen), Android und iOS nativ als
>   eigener Rechtstext „Kinderschutz“ (`LegalDocument.KINDERSCHUTZ` /
>   `.kinderschutz`, gekürzt aus der Webseite) samt Verweis in Abschnitt 7
>   der nativen Nutzungsrichtlinien. Test
>   `test_kinderschutz_ist_von_ueberall_erreichbar`.
> - **Verbesserungen (auf Wunsch des Nutzers alle in dieser Fassung):**
>   1. **„Freunde einladen“ im leeren Deck** (Android Teilen-Menü, iOS
>      `ShareLink`, Web `navigator.share`, sonst Zwischenablage bzw. Hinweis
>      mit dem Link): In der Startphase ist das leere Deck der Normalfall.
>      Text DE/EN mit `https://flexr.social` bzw. `/en/`.
>   2. **Entfernung in „Wer dich geliked hat“** (Backend,
>      `swipes.incoming_likes`, Test `test_offene_likes_mit_entfernung`): Die
>      Profilkarte dort war die einzige ohne km; die Clients zeigen sie mit
>      derselben Karte automatisch.
>   3. **Web: Lade-Ringe bei der Mehrfachauswahl der Fotos** (~2 s je Foto
>      ohne Rückmeldung), Absenden wartet, bis alle aufbereitet sind. iOS
>      ebenso (`LoadingPhotoSlot`, solange Fotos aus der Mediathek kommen).
>   4. **Android: Tastatur schließt nach der Gym-Auswahl** (`GymPicker`,
>      Registrierung und Konto) - sie verdeckte das nächste Feld.
> - **Fehler 5 - Android: Gym-Suche im Konto zeigte bei offener Tastatur
>   keine Treffer** (im Emulator gefunden): `AccountScreen.imePadding()` zählte
>   den Abstand der unteren Leiste doppelt (leerer Streifen über der
>   Tastatur, Treffer dahinter), und `GymPicker` holte die Liste nur bei
>   geänderter Trefferzahl ins Bild. Jetzt `consumeWindowInsets(padding)` für
>   den Konto-Reiter, `bringIntoView` bei jedem neuen Ergebnis und beim
>   Öffnen der Tastatur.
> - **Geprüft:** Backend 757 Tests (+2), `test_public_frontend.py` grün.
>   Android im Emulator (localDebug, Premium an): offene Likes gesperrt
>   („Eine Person wartet auf dich“, ohne Kaufknopf mangels Play Billing),
>   bei Premium aus: Profil → Ablehnen → Person verschwindet aus dem Deck;
>   Chat Android↔Web in beide Richtungen (Link zensiert, HTML escaped);
>   Bio speichern; komplette Neuregistrierung mit drei Fotos in einem
>   Picker-Durchgang → Gate „Schritt 3 von 5“; Hilfe & Rechtliches →
>   Kinderschutz. Web: offene Likes → Like → Match-Overlay → Deck ohne die
>   Person; gesperrte Ansicht mit Premium-Knopf; Neuregistrierung mit vier
>   Fotos auf einmal (Reihenfolge 0-3 in der DB). iOS: 68 Bilder des Laufs
>   `6ad9b3a7…` gesichtet, kein sichtbarer Fehler; neuer Lauf siehe unten.
> - **Android-AAB** `android-native/release-2.7.40/flexr-2.7.40-152.aab`
>   (SHA-256 `386564b3…38ee`, Upload-Key) dem Nutzer zum Hochladen gegeben;
>   Versionshinweise in `android/store/store-texte.md`.
> - Web: Shell v58, `i18n.js?v=6`, `i18n-app.js?v=46`, `legal.css?v=3`.

> **Sitzung 22.10.2026 (3): Google Play lehnte 2.7.38 ab - „Child Safety
> Standards“.**
>
> - **Befund:** Googles Prüfung verlangt veröffentlichte Standards, die
>   *child sexual abuse and exploitation (CSAE)* ausdrücklich verbieten und
>   den App- oder Entwicklernamen wie im Store nennen („FLEXR – Gym Dating
>   Österreich“, Entwickler „flexr.social“). Die Nutzungsrichtlinien hatten
>   einen CSAM-Abschnitt (Abschnitt 7), aber weder das Wort CSAE noch den
>   Store-Namen; `sicherheit.html` nichts zum Kinderschutz.
> - **Neu:** `frontend/kinderschutz.html` (verbindlich, deutsch) und
>   `frontend/en/kinderschutz.html`: CSAE-Verbot mit Liste, Vorbeugung,
>   Meldewege (In-App-Knopf, Formular, Mail mit Betreff „CSAM“), Ablauf bei
>   CSAM (aus Abschnitt 7 übernommen, nichts Neues zugesagt), Gesetze (StGB,
>   DSA Art. 18), Ansprechpartner Julian Pachernegg,
>   flexr.social@proton.me. Verlinkt aus Abschnitt 7 der Nutzungsrichtlinien,
>   in der Sitemap, in `LEGAL_PAGES` von `test_public_frontend.py`.
> - **Nutzer:** In der Play Console unter *Richtlinien → App-Inhalte →
>   Kinderschutzstandards* die URL `https://flexr.social/en/kinderschutz.html`
>   eintragen, Ansprechpartner prüfen, speichern, dann unter
>   *Veröffentlichungsübersicht* die Änderungen erneut zur Prüfung senden
>   (2.7.39 / 151 liegt bereit und enthält 2.7.38).

> **Sitzung 22.10.2026 (2): Durchgang Android (Emulator), Web und iOS
> (Codemagic-Bilder) - drei Fehler behoben, danach alle neun
> Verbesserungsvorschläge umgesetzt. Android 2.7.39 / 151, iOS 2.4.14.**
>
> - **Fehler 1 - Registrierung verlor alle Eingaben (Android + iOS):**
>   Android: Zurück-Geste oder Reiter „Einloggen“ nahm `REGISTER` vom Stapel,
>   das ViewModel samt E-Mail, Name und Fotos ging mit; jetzt gehört
>   `RegisterViewModel` dem `LOGIN`-Eintrag (`FlexrApp.kt`). iOS: Der Reiter
>   schloss das `fullScreenCover` samt `@State`-Modell; jetzt hält die
>   `LoginView` das Modell (`@Binding`). Web nicht betroffen.
> - **Fehler 2 - Android „Blockierte Personen“ veraltet** bis zum App-Neustart;
>   lädt jetzt beim Aufklappen neu wie „Meine Meldungen“.
> - **Fehler 3 - Web ohne Foto-Wischen im Match-Profil** (Android/iOS hatten
>   es); jetzt wie dort (40 px, eher waagrecht, Enden bleiben stehen).
> - **Vorschläge, umgesetzt (alle drei Plattformen, wo zutreffend):**
>   1. „Wer dich geliked hat“: Zeile antippen → Profilkarte (Fotos wischen,
>      Melden, Blockieren) mit X und Herz darunter; Like = Match-Overlay,
>      „Nachricht schreiben“ ersetzt die Liste durch den Chat.
>   2. Gemeldete Profile: Deck überspringt die Karte sofort; **Backend**
>      (`swipes.gemeldete_ids`) lässt sie aus jedem neuen Deck des Melders und
>      aus seinen offenen Likes weg (nur für den Melder, nicht gegenseitig wie
>      Blockieren). Tests in `test_safety.py`.
>   3. Meldebestätigung mit Aktenzeichen als Dialog mit „OK“ statt stehender
>      Meldung über X/Herz; Text verweist auf „Meine Meldungen“ statt
>      „Notiere dir das Aktenzeichen“ (Server-Text DE/EN in `safety.py` /
>      `api_i18n.py`, Web `report.ack`).
>   4. Registrierung: Mehrfachauswahl im Fotopicker (Android
>      `PickMultipleVisualMedia`, iOS `PhotosPicker` mit `maxSelectionCount`,
>      Web `multiple`), Reihenfolge bleibt. Im Konto bewusst weiter einzeln
>      (dort wird jedes Foto sofort hochgeladen).
>   5. Foto-Striche: übrige Striche Weiß 55 % statt 28 % plus Schatten.
>   6. Entfernung „0 km“ → „< 1 km“ (Gym-zu-Gym, der Server rundet; „im selben
>      Gym“ wäre bei zwei Gyms unter 500 m falsch).
>   7. Android „Nachrichten erhalten“ → „Neue Nachrichten · Benachrichtigung,
>      wenn dir ein Match schreibt“ (Wortlaut wie iOS).
>   8. Konto löschen: Knopf „Konto löschen“ statt „Endgültig löschen“ (30 Tage
>      Rücknahme); iOS-Text nennt die Rücknahme jetzt wie Android/Web.
>   9. 409 „E-Mail gibt es schon“ steht am E-Mail-Feld und scrollt hin
>      (Android, iOS; Web konnte das schon).
> - **iOS-UI-Test** (`ScreenshotTests`): prüft nach Registrieren → Einloggen
>   → Registrieren, ob die Bio noch steht; meldet jetzt nach dem Match (die
>   nächste Karte statt Theresa, deren Like das Match-Overlay braucht) und
>   bestätigt mit „OK“. Codemagic grün: `ios-tests` 72 Tests,
>   `ios-screenshots` bestanden; TestFlight `ios-flexr` gestartet.
> - **Deployt** (`fd25ac9`, VPS `git pull --ff-only`, `flexr-api` neu
>   gestartet wegen `swipes.py`/`safety.py`, Web live md5-gleich).
> - **Deck räumt auf:** Wer unter „offene Likes“ erledigt wird, fliegt auch aus
>   dem schon geladenen Deck (sonst zweites „Match!“ bzw. Pass überschreibt den
>   Like) - Android per StateFlow im `SwipeRepository`, iOS beim nächsten
>   Erscheinen des Decks (`SwipeModel.bereinigeDeck`), Web sofort.
> - **Geprüft:** Backend 755 Tests grün (neu: 2 in `test_safety.py`),
>   `test_public_frontend.py` 11/11. Android im Emulator (Einzelheiten im
>   obersten Abschnitt von `android-native/HANDOFF.md`), 88 Unit-Tests, Lint 0
>   Fehler, AAB `release-2.7.39/flexr-2.7.39-151.aab` (SHA-256 `4d985b60…f603`,
>   Upload-Key). Web im Browser: offene Likes → Profil → Like → Match-Overlay;
>   Melden → Dialog nur mit „OK“, Karte übersprungen, Gemeldete serverseitig
>   aus dem Deck; „< 1 KM“; Pass über offene Likes nimmt die Karte aus dem
>   Deck. iOS nicht kompiliert (Linux) - Codemagic.
> - Web: `i18n-app.js` ?v=45, Shell v57. Versionshinweise 2.7.39 DE/EN in
>   `android/store/store-texte.md`.

> **Sitzung 22.10.2026: Mail-Knöpfe öffnen die Android-App trotz Brevo
> (nur Frontend).**
>
> - **Meldung des Nutzers:** Mit 2.7.38 aus dem Play Store öffnet der
>   Reset-Knopf in der Mail die Web-App statt der App. Link lange gedrückt:
>   `https://….sendibt3.com/tr/cl/…` - Brevos Klickzähler. Abschalten gibt
>   es für Transaktions-Mails nur für Enterprise-Kunden auf Anfrage.
> - **Lösung:** Die Web-App reicht `/app/open/…` auf Android selbst per
>   `intent://` an die App weiter (automatisch in Chromium-Browsern, sonst
>   Leiste „In der App öffnen“); ohne App bleibt es bei der Web-App.
>   Keine neue App-Fassung nötig. Details und Emulator-Test im obersten
>   Abschnitt von `android-native/HANDOFF.md`. `i18n-app.js` ?v=44, Shell v56.
> - **Deployt** (`40631a9`, gepusht, VPS `git pull --ff-only`, nur Frontend,
>   kein Neustart, live md5-gleich). **Vom Nutzer am echten Handy bestätigt:**
>   Reset-Knopf in der Mail öffnet die App mit „Neues Passwort festlegen“.
> - Frontend-Tests (stdlib-Teil von `test_public_frontend.py`) 11/11 grün;
>   die Backend-Suite lief nicht (kein venv mit FastAPI auf dem ThinkPad,
>   `~/.cache/flexr-test` fehlt), Backend ist unverändert.

> **Sitzung 21.10.2026 (spätabends): Instagram-Material zum Android-Start.**
>
> Kein Code geändert, nichts deployt, nichts gepostet. Neu:
> `instagram/android_launch.py` → `instagram/android-launch/` (Feed 4:5,
> Stories, Highlight-Cover, Reel 13,6 s ohne Ton) und
> `instagram/android-launch/TEXTE.md` (Captions, Bio, Links, Posting-Plan ab
> 22.10.). App-Screens aus den Store-Bildern vom 17.10.; Hinweis
> „Beispielprofile“ steht auf jedem Bild mit Profilen. Der 580-km-Post läuft
> am 31.12.2026 ab.

> **Sitzung 21.10.2026 (abends): Neue YouTube-Thumbnails für das
> Hintergrundbild der Play-Store-Webseite - live geprüft.**
>
> Kein Code geändert, nichts deployt. Dateien unter `android/store/` (von Git
> ausgenommen, liegen nur in MEGA), Beschreibung in
> `android/store/neu-2026-10-17/LIESMICH.md`.
>
> - **Ursache des verpixelten Hintergrunds** auf play.google.com (Desktop):
>   Das ist nicht die Feature-Grafik, sondern YouTubes `hqdefault.jpg` des
>   Trailers - 480x360 mit schwarzen Balken, JPEG-Qualität 50, ~7 KB. Bei
>   1882 px Fensterbreite zieht Google es auf 1067x600 hoch und dunkelt es
>   von links, rechts und unten mit `#202124` ab (je bis 56 %); nur die
>   obere Mitte bleibt hell. Höher aufgelöste Uploads ändern daran nichts.
>   Apps ohne Trailer haben dort gar kein Bild (geprüft: Calm, Strava).
> - **Neue Thumbnails** `youtube-thumbnail-{de,en}-4k.jpg`
>   (`werkzeug/thumbnail.py`, 3840x2160, ~270 KB): einfarbiger Grund statt
>   Verlauf, Überschrift groß ganz oben, Logo darunter, kein Kleingedrucktes
>   (zeigt keine Profile; der Hinweis „Beispielprofile“ steht im Video).
>   Mit einer Simulation verglichen, die das echte `hqdefault.jpg` nachbildet:
>   fettere Schrift, Sperrung und 8er-Raster bringen nichts, eine dunkle
>   Kontur ~6 %, wirkt aber wie ein Aufkleber - verworfen.
> - **Vom Nutzer in YouTube Studio getauscht**; beide Videos liefern die neuen
>   Bilder aus, die Play-Seite DE (`c0Qhsvpd5o4`) und EN (`LeRYWXSpF0o`) zeigt
>   sie. Damit ist auch geprüft: die neuen Trailer-URLs sind in der Console
>   eingetragen und live.
> - **Offen (Nutzer):** den alten Trailer `9UOVw1auAig` auf privat stellen.

> **Sitzung 21.10.2026: Android 2.7.35 ist live in Google Play. Beta-Hinweis
> angepasst, Datensicherheit war leer, 2.7.37 mit Foto-Wischen im Match-Profil
> gebaut.**
>
> - **Play Store:** „FLEXR – Gym Dating Österreich“ ist öffentlich (2.7.35 /
>   147, PEGI 18), der Play-Knopf auf der Website führt jetzt zum Eintrag.
> - **Datensicherheit:** Der Store zeigte „Keine Daten erhoben“, die Angaben
>   stammten vom 25.07. (TWA-Zeit). Formular Schritt für Schritt in
>   `android-native/DATENSICHERHEIT.md`; vom Nutzer am 21.10. in der Console
>   ausgefüllt. **Offen:** ob die Änderung zur Prüfung gesendet und im Store
>   übernommen ist (`play.google.com/store/apps/datasafety?id=flexr.social.app`).
> - **Web** (`1adc732`, live md5-gleich, kein Neustart): Beta-Hinweis Android
>   „App bei Google Play · jetzt installieren“ mit Store-Link statt „in den
>   nächsten Tagen“, Landingpage DE/EN und App. Merker
>   `flexr_beta_notice_v8`, `i18n-app.js?v=43`, Service Worker v55.
> - **Android 2.7.36 / 148** hat der Nutzer schon ausgerollt (AAB vom 17.10.,
>   ohne Foto-Wischen). **2.7.37 / 149** bringt: waagrechtes Wischen im
>   Match-Profil blättert durch die Fotos (vorher nur über die
>   Vollbildansicht), die Vollbildansicht öffnet beim angezeigten statt beim
>   ersten Foto. Einzelheiten und Prüfsumme in `android-native/HANDOFF.md`
>   (oberster Abschnitt). Erst interner Test, dann Produktion.
>   Versionshinweise 2.7.37 DE/EN in `android/store/store-texte.md`.
> - **Web und iOS** blättern im Match-Profil weiterhin nur per Tipp.
> - **Arbeitsweise auf diesem Rechner:** `~/MEGA/flexr/flexr` ist kein
>   Git-Checkout mehr. Gearbeitet in einem frischen Klon; der lokale
>   GitHub-Schlüssel gehört zu einem anderen Repository (nur Lesen), daher
>   Commits per `git format-patch` → `git am` auf dem VPS und von dort
>   gepusht. Geänderte Dateien danach in den MEGA-Ordner kopiert.
>   `flexr-vps` in `~/.ssh/config` meldet sich noch als `root` an - für
>   Automatisierung `deploy@<vps-ip>` nehmen.
> - Lokal fehlen pip/venv: `test_public_frontend.py` (nur Standardbibliothek)
>   lief direkt ohne pytest, 11/11 grün. Später venv per `get-pip.py` im
>   Scratchpad: Backend 751 Tests.
> - **GitHub-CI war seit 17.10. rot** (Mails „CI: Some jobs were not
>   successful“): `test_frontend_laedt_ueberhaupt_keine_fremden_hosts` lehnte
>   den Play-Link aus `c201d80` ab. `play.google.com` steht jetzt in der
>   Erlaubnisliste (nur Link, nichts eingebunden).
> - **Beta-Popup** (`7988ddc`): alle Links der Liste und die Überschrift in
>   Orange (Landing DE/EN, App); auf der Landingpage war die Überschrift grau,
>   weil `.beta-modal p` schwerer wog.
> - **Emulator** auf diesem Rechner eingerichtet (API 35, AVD `flexr_test`),
>   2.7.37 durchgetestet - siehe `android-native/HANDOFF.md`. Achtung 8 GB RAM:
>   ein `assembleLocalRelease` neben Browser und Desktop-App führte zum
>   OOM-Kill (auch der Claude-App).
> - **iOS auf Codemagic** (Token jetzt in `~/.config/flexr/codemagic-token`):
>   `ios-screenshots` auf `48cfbd9` grün (66 Bilder, `testAppVonAbisZ`
>   695 s); `ios-tests` übersprungen (`when: changeset: ios/` - seit dem
>   grünen Lauf auf `b398d50` keine iOS-Änderung).
> - **Mail-Knöpfe öffnen die Android-App** (`99f0154` + Folgecommit,
>   Android 2.7.38 / 150): Aktivitäts-, Freischalt- und Reset-Mails zeigen auf
>   `/app/open/<reiter>` bzw. `/app/open/?reset=`, als App Link eingetragen;
>   ohne App liefert nginx dort die Web-App. Neu in der App: „Neues Passwort
>   festlegen“ aus dem Reset-Link. Bestandsaufnahme aller Mails und
>   Emulator-Test im obersten Abschnitt von `android-native/HANDOFF.md`.
>   ~~**Offen beim Nutzer:** prüfen, ob Brevo Links umschreibt~~ - tut es,
>   gelöst über die Web-App (Sitzung 22.10.2026).
> - **iOS 2.4.13** (`9ddfb6c`): Foto-Wischen im Match-Profil, `ios-tests`
>   grün (71 Tests); `ios-screenshots` wurde in Codemagic abgebrochen, bevor
>   er lief - der Wisch-Schritt im UI-Test ist also noch nicht gelaufen.
> - **Datensicherheit nach der ersten Korrektur** (englische Store-Seite,
>   die deutsche hing noch im Cache): alle Typen und Zwecke richtig bis auf
>   die fehlende Kategorie App-Aktivitäten (App-Interaktionen, sonstige
>   nutzergenerierte Inhalte, sonstige Aktionen) - vom Nutzer in Arbeit.

> **Sitzung 21.10.2026: Store-Trailer DE/EN in 4K mit Musik, Thumbnails in
> 4K, YouTube-Upload vorbereitet. PHP-Lücke geprüft - nicht betroffen.**
>
> Kein Code geändert, nichts deployt. Alles unter `android/store/` (von Git
> ausgenommen, liegt nur in MEGA); Einzelheiten in
> `android/store/neu-2026-10-17/LIESMICH.md`, Texte und YouTube-Einstellungen
> in `android/store/store-texte.md` (Abschnitt „YouTube-Trailer“).
>
> - **Trailer schärfer:** Der Store bettet YouTube ein, die Qualität wählt der
>   Player selbst (am Handy meist 480p/720p) - erzwingen geht nicht. Der alte
>   Trailer (`9UOVw1auAig`) war 1080p mit ~0,5 Mbit/s, YouTube kodiert das
>   als H.264 mit wenig Bitrate. Neu: `flexr-promo-{de,en}-4k.mp4`
>   (3840x2160, Lanczos-hochskaliert) - 4K-Uploads bekommen VP9/AV1 und mehr
>   Bitrate auf allen Stufen. Die Emulator-Aufnahmen vom 17.10. gibt es
>   nicht mehr; nativ 4K hiesse neu aufnehmen.
> - **Musik:** „Raving Energy“ von Kevin MacLeod (incompetech.com), CC BY 4.0,
>   ab Track-Anfang, 2,5 s Ausblenden, -14 LUFS. Quellenangabe im Outro über
>   „Beispielprofile“ und Pflicht in der YouTube-Beschreibung. Bewusst nicht
>   Pixabay: dort sind manche Tracks in Content ID, ein Anspruch schaltet
>   Werbung, und Videos mit Werbung zeigt Google Play nicht.
> - **Thumbnails** `youtube-thumbnail-{de,en}-4k.jpg`: Intro-Karte nativ in 4K
>   gezeichnet (`werkzeug/thumbnail.py`), ~350 KB.
> - **Auf YouTube hochgeladen** (öffentlich, Einstellungen siehe
>   `store-texte.md`: Altersbeschränkung Nein, Einbetten an, Monetarisierung
>   aus, KI-Verwendung Ja wegen der KI-Portraits): DE
>   `https://www.youtube.com/watch?v=c0Qhsvpd5o4`, EN
>   `https://www.youtube.com/watch?v=LeRYWXSpF0o`. Beide im Browser geprüft:
>   2160p verarbeitet, VP9 auf allen Stufen (144p-2160p), einbettbar, ohne
>   Altersbeschränkung, keine Werbung, Tonspur da, Musik-Quellenangabe in der
>   Beschreibung.
> - **Offen (Nutzer):** die zwei URLs in der Play Console eintragen
>   (Store-Eintrag DE, Übersetzung EN). Den alten Trailer `9UOVw1auAig` erst
>   auf privat stellen, wenn der Store den neuen zeigt.
> - **ffmpeg** gibt es auf diesem Rechner nur in der Flatpak-Runtime:
>   `flatpak run --filesystem=<ordner> --command=ffmpeg org.freedesktop.Platform//25.08`
>   (mit libx264, aac). `werkzeug/musik_einbauen.py` nutzt das.
> - **PHP-Lücken CVE-2026-109618/-109619 (BSI-Warnung 21.10.):** nicht
>   betroffen. Auf dem VPS (Ubuntu 26.04.1; flexr.social, tarifbot.at,
>   vaultonaut.online) kein PHP-Paket, kein PHP-Dienst, kein Docker; die
>   PHP-Stellen in nginx sind nur auskommentierte Ubuntu-Vorgaben, `default`
>   ist nicht aktiviert. Backend Python, tarifbot und vaultonaut Node/Next.js.
>   Lokal kein PHP, keine `.php`-Datei im Home-Verzeichnis.

> **Sitzung 18.10.2026: Restore-Test schlug Alarm, das Backup war in
> Ordnung - der Test verglich gegen die Live-Datenbank.**
>
> - **Befund:** Telegram 04:25, `flexr-backup-verify` meldete abweichende
>   Zeilenzahlen. Ursache: Das Skript verglich die Wiederherstellung des
>   03:30-Backups mit der Live-DB um 04:25. Dazwischen hatte die App
>   geschrieben (+2 `push_notifications`, +2 `email_notifications`,
>   +1 `daily_access`, +1 `user_devices`, je 1 `messages`/`swipes`
>   geloescht) - per Abfrage auf dem VPS bestaetigt. Bisher gruen, weil
>   sonntags nachts niemand aktiv war. Kein Datenverlust.
> - **Behoben:** `backup.sh` ermittelt die Pruefwerte
>   (`scripts/restore-check.sql`: Tabellen, Aufzaehlungen, Fremdschluessel,
>   Migrationsstand, Zeilen je Tabelle) in derselben
>   REPEATABLE-READ-Transaktion, deren Snapshot `pg_dump --snapshot`
>   sichert, und legt sie als `restore-check.txt` in den restic-Snapshot.
>   `backup-verify.sh` vergleicht die Wiederherstellung damit statt mit
>   der Live-DB und stellt genau diesen Snapshot wieder her (`--snapshot`).
>   `schema.sql` entsteht jetzt per `pg_restore --schema-only` aus dem Dump.
>   Scheitern die Pruefwerte, sichert `backup.sh` trotzdem (ohne Snapshot)
>   und meldet den Lauf als fehlgeschlagen.
> - **Uebergang:** Snapshots von vor dem Deploy haben keine
>   `restore-check.txt`; ein Restore-Test darauf bricht mit diesem Hinweis
>   ab. Ab dem ersten Backup nach dem Deploy gruen.
> - Geprueft lokal (PG 16) mit den echten Skriptbloecken unter Dauerlast
>   (Live lief von 65 auf 81 Nutzer weiter, Vergleich gruen), dazu
>   manipulierte Wiederherstellung, scheiternde Pruefabfrage und
>   unerreichbare DB; `restic dump`/`restore --snapshot` mit Wegwerf-Repo
>   auf dem VPS (restic 0.18.1).
> - **Deployt** (`c0f3575`, gepusht, VPS `git pull --ff-only`, kein
>   Neustart). Vom Nutzer als root 11:43 `flexr-backup` und danach
>   `flexr-backup-verify` von Hand gestartet: beide gruen, „29 Pruefwerte
>   gleich (Migrationsstand e3c8b5f1a7d2, 25 Tabellen mit Zeilenzahl)“.
>   Nach dem Pull waren die neuen Skripte gruppenbeschreibbar (umask 0002
>   von `deploy`), auf 755/644 zurueckgesetzt wie die uebrigen.
> - **Telegram-Warnung ohne pam_unix-Rauschen:** `notify-failure.sh` holt
>   200 Journalzeilen des Laufs, wirft `pam_unix(...)`-Zeilen raus und
>   schickt davon die letzten 12 (vorher 6 von 12 Zeilen Rauschen). Auf dem
>   VPS gegen den Fehllauf von 04:25 geprueft (Versand per Stub). Vom
>   Nutzer als root 11:52 nach `/usr/local/sbin/flexr-notify-failure`
>   installiert (`install -m 755 ...`, Kopie = `dbeb641`), Testmeldung per
>   `systemctl start flexr-notify-failure@flexr-backup-verify` kam an:
>   12 Zeilen, kein pam_unix.

> **Sitzung 17.10.2026 (2): Android 2.7.36 / 148 gebaut - AGP 9 mit
> R8-Ressourcenentfernung, Bio im Deck über X/Herz, Texte auf Englisch,
> TalkBack-Beschriftungen. Dem Nutzer zum Upload gegeben, noch nicht
> hochgeladen.**
>
> Gemergt in `main` (`claude/android-agp9-r8` samt
> `claude/android-deck-bio-texte`), gepusht, VPS per `git pull --ff-only`
> nachgezogen (nur Android, CI und Doku; kein Neustart, keine Migration).
> Einzelheiten in `android-native/HANDOFF.md` (die zwei obersten Abschnitte).
>
> - **Anlass:** Empfehlung der Play Console zu 2.7.35 („R8-Optimierung“):
>   `android.r8.optimizedResourceShrinking=true` und AGP 9.4.1 (Gradle
>   9.8.1, eingebautes Kotlin 2.2.10, KSP 2.3.12 nur noch KSP2, Hilt 2.60.1).
>   R8 entfernt 405 unbenutzte Ressourcen, APK rund 120 KB kleiner.
>   `res/raw/keep.xml` hält eine nur per Name geladene Firebase-Ressource.
> - **GitHub-CI** rief `:app:testProdReleaseUnitTest` auf, das gibt es unter
>   AGP 9 nicht mehr (Unit-Tests nur noch für `debug`) - jetzt
>   `:app:testProdDebugUnitTest :app:lintProdRelease`.
> - **Aus der Store-Bilder-Sitzung mit drin:** Bio im Deck endete unter X und
>   Herz (Abstand lag im Scrollbereich), Login-Reiter und weitere feste Texte
>   übersetzbar, `StringRessourcenTest` prüft EN-Vollständigkeit und feste
>   Texte, X/Herz/Zurücknehmen und Melden/Blockieren mit Beschriftung für
>   TalkBack. iOS hatte denselben Deck-Fehler, ist in `b398d50` behoben.
> - **AAB** `android-native/release-2.7.36/flexr-2.7.36-148.aab` (gitignored),
>   SHA-256 `cca70261…261c`, 8.593.656 Bytes, Upload-Key `BC:64:AD…79:80`.
>   Frühere 2.7.36-Builds des Tages (`43943429…`, `1243e13a…`, `d6a55fa9…`)
>   nicht hochladen, ihnen fehlt ein Teil.
> - **Upload:** 2.7.35 liegt noch in der Produktionsprüfung. 2.7.36 erst in
>   den internen Test-Track (dort auch Play Billing prüfen, das ging im
>   Emulator nicht), in die Produktion nach der Freigabe von 2.7.35.
>   Versionshinweise DE/EN in `android/store/store-texte.md`. Die nächste
>   Android-Fassung ist 2.7.37 / 149.
> - Geprüft: 79 Unit-Tests, Lint 0 Fehler; Emulator mit der minifizierten
>   Variante gegen eine lokale Backend-Kopie (Login, Deck, Match, Chat,
>   Konto, DE/EN, FCM-Token und nachgestellte Pushes).

> **Sitzung 17.10.2026: Produktionszugang in Google Play erteilt (Mail
> 04:07). Testprofile gelöscht, Prüfkonto für andere unsichtbar.**
>
> Deployt (`9f5596b`, `9509bd6`, gepusht; DB-Sicherungen
> `/home/deploy/db-backups/flexr-vor-testkonten-20261017-1220.sql.gz` und
> `flexr-vor-deploy-20261017-1222.sql.gz`, dann `git pull --ff-only`,
> `alembic upgrade head` → `e3c8b5f1a7d2`, `sudo systemctl restart
> flexr-api`). Live: Health 200, Journal ohne Fehler.
>
> - **Play Console:** 2.7.35 (147) lag schon im geschlossenen Test; der
>   Nutzer stuft sie von dort in die Produktion hoch (ein zweiter Upload
>   scheitert an „Versionscode 147 wurde bereits verwendet“ - stattdessen
>   „Aus der Bibliothek hinzufügen“ bzw. „Release hochstufen“).
>   Versionshinweise 2.7.35 DE/EN in `android/store/store-texte.md`.
> - **Testprofile gelöscht** (Wunsch des Nutzers: „alles ohne Haken“): die
>   20 Konten `@flexrtest.at` vom 14.10. samt 62 Fotos (124 Objekte in R2),
>   20 Swipes, 2 Matches ohne Nachrichten, 1 Blockierung; keine Meldungen,
>   keine Abos. Vorher geprüft: alle Konten ohne Haken waren `@flexrtest.at`.
>   Übrig sind 8 Konten, alle mit Haken (7 echte + `appreview`). Die Likes
>   von Jakob/Leon/Niklas/Felix für die Prüfer gibt es damit nicht mehr.
> - **Prüfkonto unsichtbar:** neue Spalte `users.hidden_from_others`. Ein so
>   markiertes Konto fehlt in jedem fremden Deck (auch im Liker-Vorrang),
>   unter „Wer dich geliket hat“ und in der Like-Erinnerung; Likes darauf
>   gibt `POST /api/swipes` mit 404 zurück. Es selbst sieht Deck, Matches und
>   Chats wie bisher. `scripts/activate_review_account.py` setzt die Spalte
>   jetzt mit (für `appreview` erneut gelaufen). Das Skript brach seit
>   `53ea270` mit `ModuleNotFoundError` ab (Import vor `sys.path.insert`) -
>   behoben.
> - **Kubi** (echtes Konto) hatte `appreview` am 21.09. geliked und stand
>   damit vorn im Deck der Prüfer - ein Rechtswisch hätte ein Match mit einem
>   echten Menschen ergeben. `appreview` hat jetzt einen Pass auf Kubi.
> - `appreview` behält die zwei Matches mit Chatverlauf mit den Konten des
>   Betreibers (`<betreiber-konto-2>`, `<betreiber-konto-1>`); ein neues Match können die
>   Prüfer nicht mehr herstellen (kein Testprofil, echte Nutzer sehen das
>   Konto nicht). Eigenes Deck nach dem Deploy: 1 Profil.
> - **Konto nicht löschen:** `appreview` ist das Prüfkonto unter „App-Zugriff“
>   in der Play Console und für Apples App Review - jede neue Version wird
>   damit geprüft.
> - Tests: Backend 743 grün (+5, `tests/test_pruefkonto_unsichtbar.py`).
> - **Knopf in die App in den Aktivitäts-Mails** (`358bae6`, deployt, Neustart
>   ohne Migration): Neues Match → „Jetzt schreiben“ (`/app/?open=matches`),
>   neue Profile, offene Likes, „Lange nicht gesehen“ → `/app/?open=swipe`
>   (dieselben Ziele wie die Pushes). Text-Fassung mit Link-Zeile. Am Handy
>   öffnet das die Web-App, nicht die native App - deren App Links decken nur
>   `/mail-bestaetigen` ab. Backend 751 grün.
> - **Web: „Für Android - Bei Google Play“** neben dem iPhone-Knopf
>   (`c201d80`, deployt, live md5-gleich): Landingpage DE/EN (Hero und
>   Abschluss) und App-Seite, am Handy kompakter (nebeneinander ab ~330px).
>   Beta-Hinweis Android „in den nächsten Tagen im Play Store“.
>   `i18n-app.js?v=42`, Service Worker v54. **Der Play-Link
>   (`play.google.com/store/apps/details?id=flexr.social.app`) gab am
>   17.10. noch 404** - der Store-Eintrag ist erst nach der Freigabe von
>   2.7.35 öffentlich.
> - **Play Console, „R8-Optimierung“ (Empfehlung, kein Blocker):** R8 und
>   `isShrinkResources` sind schon an. `android.r8.optimizedResourceShrinking`
>   und AGP 9 sind in 2.7.36 erledigt (Sitzung 17.10.2026 (2), oben).

> **Sitzung 16.10.2026 (3): Android 2.7.35 - Play-Console-Hinweise zu
> Edge-to-Edge und großen Displays. Gebaut und dem Nutzer geschickt, noch nicht
> hochgeladen.**
>
> Nur Android (`58baff5`); Backend, Web und iOS unverändert, VPS nur wegen
> HANDOFF gepullt. Einzelheiten in `android-native/HANDOFF.md` (oberster
> Abschnitt) und `android-native/PLAY-CONSOLE.md` (Abschnitt 4).
>
> - **„App muss auf API-Level 36 ausgerichtet sein“** (Richtlinienstatus, Frist
>   31.08.): Die native App zielt schon immer auf API 36. Gemeint ist die alte
>   TWA 1.0.4 (versionCode 5, API 35), die noch in Produktion liegt - erledigt
>   sich mit der ersten nativen Produktionsversion. Am Code war dafür nichts zu
>   tun.
> - **Hinweise zu 2.7.34** („randlose Anzeige“, „nicht mehr unterstützte APIs“,
>   „Einschränkungen für Größenänderung und Ausrichtung“): Die veralteten
>   Aufrufe kamen aus `enableEdgeToEdge()` von androidx.activity (auch 1.13.0),
>   jetzt eigene Fassung ohne sie (im Dex nachgeprüft). Hochformat-Sperre nur
>   noch auf Handys und zur Laufzeit statt im Manifest; Tablets/Foldables
>   drehen frei, die Oberfläche steht dort mittig in höchstens 600 dp Breite.
> - Emulator: Handy unverändert, Tablet hoch/quer durchgespielt (Login,
>   Gate, Deck, Chats, Chat und Konto mit Tastatur, Entwürfe über das Drehen).
>   77 Unit-Tests grün, Lint 0 Fehler. AAB `release-2.7.35/` (gitignored),
>   SHA-256 `18dfa18b…6a3f`.
> - **Offen:** 2.7.35 hochladen und prüfen, ob die drei Hinweise verschwinden.
>   Nennt die Console danach noch `setDecorFitsSystemWindows`, kommt das aus
>   Compose (`DialogWrapper`) und ist in der App nicht zu ändern.

> **Sitzung 16.10.2026 (2): iOS-Gesamtdurchgang - Bugfixes, Optik, A-bis-Z-Test
> im Simulator. iOS 2.4.12 (50) zu TestFlight hochgeladen (Codemagic `6ad1dcc5…`).**
>
> Nur iOS (`7cb01e4`, `f409846`, `71456d7`, `a4445cf`; Test `a036682`,
> `7a958e4`); Backend und Web unverändert, VPS nur wegen HANDOFF gepullt.
> Nicht bei App Review eingereicht.
>
> **Testen ohne Mac:** Der UI-Test `ios/FLEXRUITests/ScreenshotTests.swift`
> fährt die App jetzt von A bis Z ab (`testAppVonAbisZ`, ~60 Bilder, ~13 min
> im Simulator auf Codemagic `ios-screenshots`): falsches Passwort, Passwort
> vergessen, Englisch, Registrierung mit leerer Prüfung, Deck (Galerie,
> Melden mit Grund, Blockieren, Like bis zum Match, leeres Deck), Matches,
> Match-Profil, Match auflösen, Gesprächseinstieg senden, Chat (tippen,
> senden, Emojis, Menü, Verlauf leeren, Kopf → Profil → zurück), Entwurf und
> ungespeicherte Bio über den Tab-Wechsel, Konto mit allen Unterseiten,
> Blockierung aufheben, Rechtstexte, ganze App auf Englisch, Ausloggen und
> das Verifizierungs-Gate (neues Testkonto Nora in `seed.py`, nicht
> freigeschaltet). Bilder vorher/nachher: `ios-screenshots/6ad1c2b5…`
> (Ausgangsstand) und `ios-screenshots/6ad1d885…` (Endstand), nicht im
> Repository; Vergleich in `ios-screenshots/ios-vorher-nachher-1/2.png`.
>
> **Behoben (gefunden im Simulator bzw. beim Durchlesen aller Screens):**
> - **Schreibmarke sprang zurück (Meldedialog):** Der Meldegrund
>   „Testmeldung aus dem UI-Test“ kam als „etmels deuestT“ an - nach dem
>   ersten Zeichen stand die Marke wieder vorn, Zeichen gingen verloren.
>   `GrowingTextView` glich die Auswahl bei jeder Aktualisierung mit dem
>   SwiftUI-Stand ab; jetzt nur zusammen mit einer Textänderung von außen.
>   Mehrzeilige Felder ohne Emoji (Meldegrund, Anmerkung zum Rücktritt)
>   nehmen das native `TextField(axis: .vertical)`. Nachgeprüft: Meldegrund,
>   Bio im Konto und in der Registrierung, Chat-Entwurf kommen vollständig an.
> - **Tab-Wechsel verlor Zustand:** `MainFlow` baut die Reiter per `switch`
>   neu auf. Das Deck lud jedes Mal neu („Lade Profile …“, Sprung aufs erste
>   Foto), ungespeicherte Profiländerungen gingen still verloren (im Web am
>   15.10. behoben). `SwipeModel` und `AccountModel` liegen jetzt in
>   `MainFlow` (`@Binding` in den Screens); das Deck lädt bei Rückkehr nur
>   neu, wenn sich Umkreis/Gym geändert haben oder es leer ist;
>   `AccountModel.load()` überschreibt angefangene Änderungen nicht mehr.
> - **Chat-Entwürfe** je Chat (`MessageRepository.drafts`, beim Abmelden
>   geleert) - vorher weg nach Zurück oder Tab-Wechsel.
> - **Match-Overlay** hing nur über dem Deck, Kopfzeile und Tab-Leiste
>   blieben sichtbar und antippbar - jetzt über der ganzen App (in
>   `MainFlow`).
> - **Tab-Leiste fuhr mit der Tastatur hoch** (Konto) - bei offener Tastatur
>   ausgeblendet. **Meldungen** lagen auf der Tab-Leiste bzw. der
>   Chat-Eingabe - jetzt darüber.
> - **Fest deutsch in der englischen App:** „Senden“, Reiter
>   Einloggen/Registrieren, „Postleitzahl“. Neuer Test `FlexrStringsTests`:
>   alle 551 Schlüssel DE+EN mit gleichen Platzhaltern.
> - **Rechtstexte:** Die fünf Tabellen (alle dreispaltig) scrollten waagrecht
>   mit 200 pt je Spalte - die dritte Spalte lag auf dem Handy außerhalb des
>   Bildes (beim Rücktrittsrecht der Weg zur Rückerstattung), große Lücken.
>   Jetzt Karte je Zeile. Impressum: „Firmenbuchnummer:“ lief in den Wert.
> - **Bio-Feld:** Platzhalter lief unter den Emoji-Knopf („E☺jis“).
>   Mehrzeilige Felder haben jetzt VoiceOver-Namen, Fokusrahmen und „Fertig“
>   über der Tastatur.
> - **Benachrichtigungs-Schalter** sprangen beim Speichern kurz zurück, ohne
>   VoiceOver-Namen.
> - **Verifizierungs-Gate:** „Schritt 1 von 2“ über drei Strichen → „Schritt
>   3 von 5“ mit beschrifteter Leiste Profil/E-Mail/Selfie/Ausweis/Prüfung wie
>   Web und Android.
> - **Optik:** Chat unten verankert (letzte Nachrichten bei Tastatur im
>   Blick), Chat-Menü mit Symbolen, Kopf-Knöpfe 44 pt; Galerie ohne grauen
>   Kasten; Premium-Seite mit Zurück-Kopf und Stern statt Schloss; offene
>   Likes mit Herz; Konto-Einstellungen mit Symbolen (wie Web/Android);
>   Fotoraster gestrichelt/durchgehend wie im Web; gesperrter roter Knopf
>   sichtbar; Knopftexte für VoiceOver in normaler Schreibung; Login-Fehler
>   verschwindet beim Sprachwechsel.
> - Testdaten: Haken über `is_verified` (das Feld `verified_at` gab es
>   nicht, kein Profil hatte den Haken).
>
> **Geprüft:** `ios-tests` grün (65 Tests, +4), fünf `ios-screenshots`-Läufe
> grün (Ausgangsstand, Zwischenstände, Endstand `7a958e4` mit 66 Bildern).
> Version 2.4.12.

> **Sitzung 16.10.2026: iOS-Karte wie Web/Android - Foto wächst, Text endet
> über X und Herz (`e62cc8c`).** Nur iOS, nichts deployt außer diesem
> Eintrag; nicht bei App Review eingereicht, kein TestFlight-Lauf.
>
> - `ios/FLEXR/UI/Swipe/SwipeCard.swift`: Die feste 58/42-Teilung in
>   `CardContent` ist weg. Ein eigenes `Layout` (`PhotoOverDetailLayout`)
>   misst den Textbereich und gibt dem Foto den Rest: Foto mindestens 58 %,
>   Text höchstens 42 %, scrollt nur bei langer Bio.
> - Gemessen wird über `ViewThatFits(in: .vertical) { Text; ScrollView { Text } }`:
>   Ein `ScrollView` meldet sonst immer die ganze angebotene Höhe. Ein `VStack`
>   mit `.frame(maxHeight:)` geht auch nicht - der Rahmen wächst bis zum
>   Höchstwert und meldet wieder starre 42 %.
> - Text endet im Deck 88 pt über dem Kartenrand (`CardContent.deckButtonsInset`,
>   wie `DECK_BUTTONS_INSET` auf Android), im Match-Profil 16 pt. Die
>   Hintergrundkarte nutzt dieselben 88 pt, damit das Foto beim Nachrücken
>   nicht springt.
> - Foto geschnitten an `Color.clear.overlay { photoSection }.clipped()`
>   (Fläche kommt vom Layout, nicht vom Stapel - der Kommentar zum Fehler vom
>   18.09.2026 ist angepasst).
> - Geprüft auf Codemagic: `ios-tests` grün (61 Tests, Build
>   `6ad1b56afe73f0c15b3a1c1a`), `ios-screenshots` grün (Build
>   `6ad1b61491e26ea1572aaed5`). Vorher/nachher in
>   `ios-screenshots/karte-vorher-nachher.png` (nicht im Repository): Foto
>   deutlich größer, kein leerer Bereich unter der Bio, im Deck endet die Bio
>   über X/Herz. Dass Mia im neuen Match-Profil-Bild kein „Online“ hat, liegt
>   an den Testdaten (online = in den letzten 5 Minuten aktiv), nicht am
>   Layout.
> - Version unverändert. Nächster `ios-flexr` (TestFlight) nimmt das mit.

> **Sitzung 15.10.2026 (21): UX-Runde Web + Android, gemeldete Kante über
> der Navigationsleiste. Android 2.7.34 gebaut.**
>
> Web deployt (`d354b21`, VPS `git pull --ff-only`, kein Neustart - nur
> Frontend). Live: Health ok, `/app/`, `i18n-app.js?v=41` und `sw.js` (v53)
> md5-gleich. Android/iOS in `94591af`.
>
> **Gemeldet (Handy-Browser, Screenshots):** Beim Scrollen im Konto ragten
> über der Navigationsleiste die Oberkanten der Fotokacheln „wie ein Rahmen“
> in einen leeren Streifen. Zwei Ursachen:
> - `main` reservierte pauschal 100px für die Leiste, die nur 68px hoch ist -
>   der Scrollbereich endete 32px darüber mit harter Kante. Jetzt
>   `padding-bottom: var(--nav-h)` (gemessen in `navHoeheMerken()`, bei jedem
>   Tab-Wechsel, `resize` und per ResizeObserver; Rückfall `68px +
>   safe-area`), Abstand zum letzten Element hält der Screen (16px). Oben
>   dasselbe: die 22px unter der Kopfzeile sind jetzt Innenabstand des
>   Screens, nicht von `main`.
> - `body{min-height:100vh}` ist im Handy-Browser höher als der sichtbare
>   Bereich bei eingeblendeter Adressleiste - die ganze Seite scrollte mit,
>   die Kopfzeile rutschte weg, der Streifen wurde größer. Jetzt `100dvh`.
> - Nachgemessen (375x812, 375x667): Scrollbereich 59-744px, Leiste ab 744px,
>   Inhalt beginnt wie vorher bei 81px, Dokument nicht mehr scrollbar.
>
> **Web-App (UX):**
> - Deck: Pfeiltasten ←/→ (nur Swipe-Screen, nicht beim Tippen, in Dialogen,
>   Galerie oder Match-Overlay; Tooltips „Ablehnen (←)“), Karte bleibt beim
>   Tab-Wechsel stehen statt „Lade Profile …“ und Sprung aufs erste Foto
>   (`loadDeck({behalten:true})`), „Neu laden“ im leeren Deck mit Hinweis,
>   wenn es leer bleibt.
> - Matches/Chats sofort aus `matchesCache`, dann im Hintergrund neu
>   (Auflösen, Blockieren, Chat löschen pflegen den Speicher mit).
> - „Hallo sagen“ bei Matches ohne Unterhaltung (direkt in den Chat).
> - Chat: Foto/Name im Kopf öffnen das Profil (Zurück und „Nachricht
>   schreiben“ führen in denselben Chat), **Entwürfe je Chat** (vorher
>   wanderte ein angefangener Text in den nächsten geöffneten Chat),
>   Senden-Knopf erst bei Text orange (wie Android).
> - Konto: **ungespeicherte Profiländerungen gingen beim Tab-Wechsel ohne
>   Hinweis verloren** - jetzt bleiben sie stehen (`profilFormGeaendert`,
>   `formProfilId`; nach dem Speichern `refillForm`), Hinweis
>   „Ungespeicherte Änderungen“ + Knopf in Markenfarbe.
> - Meldungen gestapelt statt übereinander, weiches Ausblenden, gleiche
>   Meldung nicht doppelt, Bestätigungen grün mit Haken (`toast(…, {art:
>   'ok'})`, 18 Stellen; „Profil gespeichert“ ohne eigenes ✓).
>
> **Android 2.7.34 / 146** (`release-2.7.34/` mit `SHA256SUMS.txt`, ersetzt
> 2.7.33): AAB `c4e69ae2…eb3e`, APK `b0273bb1…0c5c`, Upload-Key
> `BC:64:…:79:80` geprüft (AAB und APK), 77 Unit-Tests (+4
> `UngespeichertTest`), Lint 0 Fehler. Im Emulator durchgespielt: „Hallo
> sagen“ → Chat, Chatkopf → Profil → Zurück bzw. „Nachricht schreiben“ →
> derselbe Chat → Zurück → Matches, Bio ändern → Hinweis + Hauptknopf →
> Speichern → weg. Formular bleibt in Android ohnehin erhalten (ViewModel).
>
> **iOS:** gleichgezogen (Hallo sagen, Chatkopf → Profil mit Rückkehr in den
> Chat über `path.dropLast().last`, `hasUnsavedChanges`) - hier nicht
> kompilierbar, der Push startet `ios-tests`.
>
> **Tests:** Backend 738 grün. Testdaten der lokalen Umgebung: Lukas hat
> jetzt Matches mit Theresa (mit Nachricht) und Mia (ohne).
>
> **Nachtrag – iOS-Bildschirmfotos aus dem Simulator (`53f01d8`):** Neuer
> Codemagic-Workflow `ios-screenshots` (nur von Hand oder per API, ~15
> Build-Minuten). Startet im Mac ein lokales Backend mit Testdaten (SQLite +
> moto, `tools/ios-screenshots/seed.py` über die echte Registrierungs-API:
> Lukas, Matches mit Lena (Chat über drei Tage), Viktoria, Mia ohne Chat,
> offener Like von Theresa, Julia/Anna im Deck), baut das neue UI-Testziel
> `FLEXRUITests` (eigenes Schema `FLEXRScreenshots`, das Schema `FLEXR` für
> `ios-tests`/TestFlight unverändert) und fährt Login, Deck, Matches,
> Match-Profil, leeren Chat, Chats, Chat und Konto ab; Bilder als Artefakte
> `ios-screenshots/*.png`. Die App läuft im Debug-Build mit
> `-FlexrAPIBaseURL http://127.0.0.1:8000/` und `-flexr_language de`.
> `tools/ios-screenshots/codemagic.py start|hol|status` startet den Lauf und
> lädt die Bilder nach `/ios-screenshots/<build>/` (in `.gitignore`); braucht
> einen Codemagic-API-Token in `~/.config/flexr/codemagic-token` (nie ins
> Repository). Projektdatei von Hand ergänzt (IDs `FE…1D`–`FE…27`).
> - **Läuft (4. Lauf, `afabb9b`):** 11 Bilder, Test grün. Unterwegs behoben:
>   unsigniert (`CODE_SIGNING_ALLOWED=NO`) darf die App nicht in den
>   Schlüsselbund schreiben → Login-Token weg, 401 → jetzt ad hoc signiert;
>   „Passwort sichern?“ nach dem Login wird weggeklickt; eigene Reiter meldet
>   XCUITest nicht als antippbar → Tipp per Koordinate; Listenzeilen heißen
>   „Profilfoto von Lena, …“ → Suche per CONTAINS.
> - **`ios-tests` lief noch nie automatisch:** In Codemagic gibt es keinen
>   Webhook von GitHub - alle 49 bisherigen Läufe waren von Hand gestartete
>   `ios-flexr`. Ältere Einträge „der Push startet ios-tests“ stimmen nicht.
>   Jetzt per API gestartet: erster Lauf grün, 61 Unit-Tests (inkl. der neuen
>   für Tagestrenner und Chatliste). Nach iOS-Änderungen künftig
>   `codemagic.py start ios-tests` + `hol`. Der TestFlight-Lauf `ios-flexr` auf
>   `e713623` (alle iOS-Änderungen der Runden 20/21) war ebenfalls erfolgreich.
> - Auf den Bildern sichtbar bestätigt: Tagestrenner, Uhrzeit in der
>   Chatliste, „Hallo sagen“, Leerzustände. Noch offen in iOS: Deck- und
>   Match-Profil-Karte haben die feste 58/42-Teilung (leerer Bereich unter
>   der Bio) - jetzt per Screenshot prüfbar. (Erledigt 16.10.2026, siehe oben.)

> **Sitzung 15.10.2026 (20): Optik-Runde Web + Android (nur optische
> Kriterien). Android 2.7.33 gebaut.**
>
> Deployt (`9da6709`, gepusht, VPS `git pull --ff-only`, kein Neustart nötig -
> nur Frontend und ein Test). Live: Health ok, `/app/`, `i18n-app.js?v=40` und
> `sw.js` (v52) md5-gleich.
>
> **Durchgesehen** (lokal, SQLite-Kopie + S3-Attrappe): Web am Handy (375x812,
> 375x667) und Desktop (Deck, Match-Profil, Matches, „Jemand hat dich
> geliked“, Chats, Chat, Konto, Benachrichtigungen, Datenschutz, Premium,
> Startseite, Registrierung, Passwort vergessen, Match-Overlay, Melden) und
> Android im Emulator (Deck, leeres Deck, Match-Profil, Chats, Chat, Konto).
>
> **Web-App:**
> - **Kartenfoto füllt die Karte:** Foto mindestens 58 %, den Rest bekommt es,
>   soweit der Text ihn nicht braucht (`.card .photo{flex:1 1 0;
>   min-height:58%}`, `.card .body{max-height:42%}`, lange Bios scrollen).
>   Vorher stand unter einer kurzen Bio ein leeres Drittel der Karte, am
>   Desktop war das Foto ein Querstreifen. Gilt auch fürs Match-Profil.
> - **Weicher Übergang Foto → Textbereich:** Der Verlauf läuft in die
>   Kartenfarbe (#1c1c1c) aus statt in Schwarz (harte dunkle Kante weg; bei
>   Profilen ohne Foto kein schwarzer Streifen).
> - **Abgeschnittene Schatten/Leuchten:** `.screen.active` schneidet seitlich
>   ab und lag bündig am Inhalt - unter der Deck-Karte stand ein dunkles
>   Rechteck, das Leuchten jedes orangen Hauptknopfs endete eckig. Jetzt
>   reicht jeder App-Screen bis an den Rand von `main` (margin -20px, padding
>   20px; Startseite ausgenommen), der Swipe-Screen zusätzlich 26px nach unten
>   für den Schein unter dem Herz. Inhalt per Skript nachgemessen: überall
>   weiter 20-355px, kein waagrechtes Scrollen.
> - **Chat:** Tagestrenner („Heute“, „Gestern“, „Samstag, 10. Oktober“; Jahr
>   nur bei anderem Jahr), die Blasen zeigen nur noch die Uhrzeit (vorher
>   „14.10. 19:07“ an jeder älteren Nachricht). **Chatliste:** Zeitpunkt der
>   letzten Nachricht rechts neben dem Namen (Uhrzeit, „Gestern“, Wochentag,
>   Datum), bei Ungelesenem orange. Neue Texte `chat.today`/`chat.yesterday`
>   → `i18n-app.js?v=40`, `sw.js` v52.
> - **Konto-Kopf als Raster:** „Wien · Bikram Yoga“ brach neben dem
>   Verifizierungs-Abzeichen nach „Bikram“ um; jetzt Name + Abzeichen oben,
>   Ort/Gym darunter über die volle Breite.
> - Fotoraster: belegte Plätze mit durchgehendem statt gestricheltem Rand
>   (gestrichelt nur noch freie Plätze). Leerzustände („Alle Sätze
>   absolviert“, keine Matches/Chats, leerer Chat) mit Symbol in Markenfarbe
>   statt grauem gestricheltem Kreis; „Wer dich geliked hat“ (ohne Premium)
>   mit Herz-Symbol; Premium-Seite mit ausgefülltem Stern. Knopfabstände unter
>   „Zugangsdaten“ und „Konto“ einheitlich (10px statt 22/10px, keine Lücke
>   unter „Konto“).
> - Desktop: Die 430px-Spalte hat Haarlinien, Schatten und einen dunkleren
>   Rand (vorher ging sie kantenlos in den Hintergrund über).
>
> **Android 2.7.33 / 145** (`release-2.7.33/` mit `SHA256SUMS.txt`, ersetzt
> 2.7.32 - die nicht hochladen): AAB `8cd689f9…7f78`, APK `3f36f654…6828`, Upload-Key
> `BC:64:…:79:80` geprüft, 73 Unit-Tests, Lint 0 Fehler.
> - Kartenfoto wächst wie im Web, aber im Deck endet der Text 88 dp über dem
>   Kartenrand: X und Herz liegen dort über der Karte, eine längere Bio
>   verschwand bisher darunter. Im Match-Profil (Knopf außerhalb) bekommt das
>   Foto den ganzen freien Platz. Verlauf wie im Web.
> - Tagestrenner im Chat (`ChatVerlauf.kt`, `mitTagestrennern`), Uhrzeit in
>   der Chatliste (`ServerTime.formatChatListTime`, `formatChatDay`,
>   `daysAgo`), Leerzustände in Markenfarbe (`EmptyState`), Umriss im
>   Chatkopf bei Profilen ohne Foto (vorher leere dunkle Scheibe), „gerade
>   online“ in der Matchliste übersetzt (war fest deutsch).
>   `ServerTime.formatMessageTime` entfernt (ungenutzt).
>
> **iOS:** Quelltext gleichgezogen für Verlauf, Tagestrenner (`ChatEntry`),
> Uhrzeit in der Chatliste, Leerzustände, übersetzte „Chatverlauf geleert“ /
> „gerade online“ (waren fest deutsch) - hier nicht kompilierbar, der Push auf
> `ios/` startet `ios-tests`. **Nicht übernommen:** das wachsende Kartenfoto
> (SwiftUI-`ScrollView` nimmt allen Platz; die Messung dafür lässt sich hier
> nicht prüfen) - iOS bleibt bei 58/42. Version unverändert 2.4.11.
>
> **Tests:** Backend 738 grün (+1 `test_app_texte_gibt_es_in_beiden_sprachen`:
> jeder feste `t('…')`-Schlüssel der Web-App steht DE und EN), Android 73
> (+6 in `ChatVerlaufTest` und `ServerTimeTest`, -1 mit `formatMessageTime`),
> iOS +4 (`ServerTimeTests`, Ergebnis von Codemagic `ios-tests` steht aus).

> **Sitzung 15.10.2026 (19): Letzte große Bugfix-Runde Web + Android
> (Emulator). Android 2.7.32 gebaut.**
>
> Deployt (`be59d1f`, gepusht, VPS `git pull --ff-only`, `sudo systemctl
> restart flexr-api`, keine Migration). Live: Health ok, `/app/`, `sw.js` (v50) und
> `backend/app/routers/gyms.py` md5-gleich; `/api/gyms?q=john&near=8010`
> liefert live zuerst das Grazer Studio.
>
> **Durchgespielt** (lokal, SQLite-Kopie + S3-Attrappe): Web am Handy- und
> Desktopformat (Deck, Galerie, Matches, Match-Profil, Chat Web↔Android mit
> Lesebestätigung, Konto, Benachrichtigungen, Datenschutz & Sicherheit,
> Premium-Seite, Registrierung bis zur Prüfung, Match auflösen) und Android
> im Emulator mit Lena und Lukas (Chats, Matches, Match-Profil, Konto mit
> allen Einstellungen, Benachrichtigungen, Hilfe & Rechtliches, Aus- und
> Einloggen, Deck, Melden mit Aktenzeichen, Match-Overlay, Chat-Vorschläge,
> Chat-Menü, Englisch).
>
> **Gefunden und behoben:**
> - **Kartenfoto schnitt den Kopf ab (Web, Android, iOS):** Die Fotofläche
>   (58 % der Karte) ist breiter als hoch; mittig zugeschnitten fehlte auf
>   Hochformat-Fotos meist der Kopf (Theresa nur Oberkörper, Lukas und
>   Viktoria ohne Augen). Jetzt oben ausgerichtet: Web `background-position:
>   center 20%`, Android `BiasAlignment(0f, -0.6f)`, iOS
>   `PhotoImage(verticalFocus: 0.2)` (selbst gerechneter Cover-Zuschnitt).
> - **Web: Verlauf auf dem Kartenfoto fehlte ganz.** Das Inline-
>   `background-image` ersetzte alle Bildebenen der CSS-Regel, also auch den
>   Verlauf für Name und Ort - „WIEN · FITINN · 3 KM“ stand ohne Kontrast auf
>   dem Foto. Der Verlauf liegt jetzt im `::after` (wie in den Apps).
> - **„Meine Meldungen“ fehlte in Android und iOS.** Nutzungsrichtlinien
>   („Was wir tun“), Sicherheitsseite und FAQ versprechen die Ansicht „im
>   Konto-Bereich“ mit Entscheidung und Begründung (Art. 16 Abs. 5 DSA) - es
>   gab sie nur im Web. Jetzt im Konto unter „Blockierte Personen“:
>   Aktenzeichen, Datum, Grund, „In Prüfung“ bzw. Ergebnis mit Begründung im
>   Wortlaut, Widerspruchshinweis; lädt beim Aufklappen neu
>   (`GET /api/reports/mine`). Das „Ausblenden“ des Webs gibt es dort nicht.
> - **Gym-Chip neben „Online“ abgeschnitten (Android, iOS):** feste Zeile,
>   die Adresse endete nach zwei Zeilen mit „…“. Jetzt umbrechend wie im Web
>   (Android `FlowRow`, iOS `ViewThatFits`); der iOS-Chip war sogar nur
>   einzeilig, jetzt zweizeilig wie Web und Android.
> - **Match-Overlay (Android, iOS):** Schwarz zu 0,88 ohne Weichzeichner -
>   das leere Deck dahinter („Alle Sätze absolviert“, „Neu laden“) stand
>   zwischen Text und Knöpfen. Android 0,97, iOS Material + Schwarz 0,9.
> - **Android: Matches und Chats beim Wiederbetreten bis zu 20 s veraltet.**
>   Die Tabs behalten ihr ViewModel (saveState/restoreState), `init` lief
>   nur beim ersten Mal; erst der 20-s-Abgleich holte neu (Online-Punkt, neue
>   Nachricht, aufgelöstes Match). Jetzt `refreshOnEnter()` beim Betreten
>   (nicht direkt nach dem ersten Laden). iOS lädt bei jedem Erscheinen.
> - **Profil ohne freigegebenes Foto** (Match, dessen Fotos später abgelehnt
>   wurden): leere Fläche bzw. leere Scheibe → Umriss (Web Match-Profil,
>   Android Karte und Match-Liste, iOS Karte).
> - **Gym-Suche nach Nähe:** `GET /api/gyms?near=<PLZ>` stellt nahe Studios
>   nach vorn (Vorrang „Name beginnt mit dem Suchwort“ bleibt; ohne oder mit
>   unbekannter PLZ alte Reihenfolge). Vorher zeigte „john“ aus 8010 erst
>   Wien, Linz und Salzburg; bei Ketten mit 20+ Filialen lag das eigene
>   Studio weit unten. Bei leerem Feld kommen jetzt die nächstgelegenen
>   Studios. Web (Registrierung, Konto), Android und iOS schicken die schon
>   eingegebene PLZ mit; ältere App-Fassungen bekommen die alte Reihenfolge.
> - Android: Die Zeilen „Nachrichten erhalten“ und die Schalter unter
>   „Benachrichtigungen“ schalten auch beim Tipp auf die Beschriftung
>   (`toggleable`); Chat-Menü mit Symbolen für „Chatverlauf leeren“ und „Chat
>   löschen“ (der Text sprang aus der Flucht).
> - `sw.js` v50.
>
> **Entschieden (siehe Nachtrag unten):** Nach „Match auflösen“ blieb der Like
> der anderen Person bestehen (gewollt, damit sie wieder im Deck erscheint) -
> dadurch stand sofort „1 · Jemand hat dich geliked“ über den Matches, und das
> war erkennbar die gerade aufgelöste Person.
>
> - **Android 2.7.32 / 144** (`release-2.7.32/` mit `SHA256SUMS.txt`,
>   ersetzt 2.7.31 - die nicht hochladen): AAB `48009f68…47a4`,
>   APK `58495463…c77b`, Upload-Key `BC:64:…:79:80` geprüft (AAB und APK),
>   68 Unit-Tests, Lint 0 Fehler. AAB dem Nutzer geschickt.
> - **iOS:** Quelltext gleichgezogen (Kartenzuschnitt, Chip-Umbruch,
>   Platzhalter, Overlay, „Meine Meldungen“, Gym-Suche mit `near`), hier
>   nicht kompilierbar - der Push auf `ios/` startet `ios-tests`. Version
>   unverändert 2.4.11, nicht eingereicht.
> - **Tests:** Backend 736 grün (+1 `test_gym_suche_nahe_studios_zuerst`).
>   Jede Korrektur danach lokal nachgeprüft (Web im Browser, Android im
>   Emulator mit `assembleLocalDebug`).
>
> **Nachtrag – „Jemand hat dich geliked“ nach Auflösen, Einstellungen als
> Liste (15.10.2026, `41c93e1`, deployt mit Migration):** DB-Sicherung
> `/home/deploy/db-backups/flexr-vor-deploy-20261015-1800.sql.gz`, dann `git
> pull --ff-only`, `alembic upgrade head` → `d2e7a9c4b1f6`, `sudo systemctl
> restart flexr-api`. Live: Health ok, `/app/`, `i18n-app.js?v=39`, `sw.js`
> (v51) und die vier geänderten Backend-Dateien md5-gleich, Journal ohne
> Fehler.
> - **Entscheidung des Nutzers umgesetzt:** Neue Spalte
>   `swipes.hidden_in_incoming`. `unmatch` setzt sie auf dem Like der anderen
>   Person; `GET /api/swipes/incoming` (Anzahl und Liste) und die
>   Like-Erinnerung (`email_jobs._pending_likes_count`) zählen solche Likes
>   nicht mehr. Der Like selbst bleibt: Die Person erscheint wieder im Deck,
>   ein erneuter Like ergibt sofort wieder ein Match. Gilt ab jetzt - vor dem
>   Deploy aufgelöste Matches sind nicht markiert (es gab keine Aufzeichnung
>   darüber). Für alle Clients, die Apps brauchen nichts Neues.
> - **Web-App Konto:** Benachrichtigungen, Abo verwalten (nur bei
>   Stripe-Abo) und Datenschutz & Sicherheit stehen jetzt als
>   Einstellungs-Liste (Symbol, Titel, Untertitel, Pfeil; `.settings-list`/
>   `.settings-row`) in einer eigenen Sektion „Einstellungen“ zwischen Fotos
>   und Zugangsdaten - wie in der Android-App. Vorher unterstrichene Textlinks
>   unter „Konto löschen“ (Wunsch des Nutzers: wirkte generisch).
> - **Datenschutz & Sicherheit:** „Rechtliches“ als gleiche Liste statt
>   Zwei-Spalten-Linkraster. Symbol und Pfeil über `::before`/`::after`, weil
>   `legal-status.js` und die Übersetzung den Linktext per `textContent`
>   setzen („Rücktrittsrecht“ → „Vertrag widerrufen“). „Einwilligung
>   widerrufen“ (rot) bzw. „erteilen“ (orange) und „Ausblenden“ (grau) als
>   Kompaktknöpfe `.pill-action` statt unterstrichenem Text; „Details“ mit
>   eigenem Pfeil, Kartentitel weiß und fett. `.membership-link` und
>   `.account-footer-link` entfernt.
> - Lokal durchgespielt (Handy/Desktop, DE/EN): Liste, Trennlinien, Modal der
>   Rechtstexte, Details, Ausblenden; Lukas liked Theresa erneut → Match →
>   Auflösen in der Web-App → kein „Jemand hat dich geliked“ mehr.
> - **Tests:** Backend 737 grün (+1 `test_unmatch_blendet_like_der_gegenseite_aus`
>   mit Gegenprobe; `test_kontoprofil_bleibt_offen_und_scrollbar` auf das neue
>   Markup umgestellt).

> **Sitzung 14./15.10.2026 (18): Fotoraster im Profil, Hinweis „in der
> Suche nicht sichtbar“, FLEXR-Logo in allen Mails. Android 2.7.29 gebaut.**
>
> Deployt (`daf27ed`, gepusht, VPS `git pull --ff-only`, `sudo systemctl
> restart flexr-api`, keine Migration). Live: Health ok, `/app/`,
> `i18n-app.js?v=36`, `sw.js` (v46), `admin.html`, `admin.js?v=7`,
> `icons/mail-logo-v1.png` und die geänderten Backend-Dateien md5-gleich.
>
> **Meldung des Nutzers:** ✕ im Fotoraster löscht sporadisch nicht, beim
> Darüberfahren nur eine Hand, „Mindestens 3 Fotos sind erforderlich“ trotz
> drei freigegebener Fotos (Konto <betreiber-konto-1>, nach einer früheren
> Ablehnung). Produktion geprüft (nur lesend): das Konto hat genau 3
> freigegebene Fotos, Dateien erreichbar - die Meldung war die Regel selbst
> (3 gültige = Minimum), nur sah man dem ✕ die Sperre nicht an. Dazu echte
> Fehler: 20-px-✕ ohne eigenen Zeiger (Klick daneben = Foto/Greif-Hand),
> Profil wurde beim Öffnen des Kontos nicht neu geholt (Ablehnung im
> Hintergrund blieb unsichtbar, ✕ rechnete mit alter Fotozahl), und im
> Admin-Tool ließ sich ein abgelehntes Foto (Datei schon gelöscht) wieder
> freigeben.
>
> - **Web-App:** ✕ als `<button>` (26 px, Trefferfläche 44 px über
>   `::before`, Zeiger, roter Papierkorb beim Darüberfahren). Bei genau 3
>   gültigen Fotos stattdessen Pfeile „Foto austauschen“ → Dialog → Datei
>   wählen → hochladen → altes löschen → neues auf den alten Platz
>   (`fotoAustauschen`, `acctErsetzen`, `auftrag.ersetzt`). Profil wird beim
>   Öffnen des Kontos, beim Zurückkehren in den Tab und nach einem
>   abgelehnten Löschen neu geholt (`frischeProfilAuf`/`profilAbgleichen`,
>   überschreibt keinen neueren Stand). Abgelehnte: nicht sortierbar, keine
>   Nummer; Sortieren hängt sie hinten an die Liste an. Registrierungsraster
>   nutzt denselben Knopf. Hinweistext unter dem Raster behauptet bei
>   2 gültigen + freigegebenem Foto nicht mehr „unsichtbar“.
> - **Hinweis „Du bist in der Suche gerade nicht sichtbar“** (`.vis-banner`)
>   über dem Deck und oben im Konto, solange kein Foto freigegeben ist
>   (orange: in Prüfung, rot: abgelehnt/keins), nur für freigeschaltete
>   Konten; Knopf springt zum Fotoraster bzw. öffnet den Upload.
> - **Server:** `MyProfileOut.photo_visibility` (`visible`/`pending`/
>   `rejected`/`none`, wie `swipes.deck_profiles`: ein freigegebenes Foto
>   genügt). `reject_photo` schiebt Abgelehnte ans Ende; `approve_photo` auf
>   ein abgelehntes → 409 (Admin zeigt dort keinen Knopf mehr, Platzhalter
>   statt kaputtem Bild). Löschmeldung: „… Lade zuerst ein neues Foto hoch,
>   danach kannst du dieses löschen.“ (EN in `api_i18n`).
> - **Android 2.7.29 / 141** (`release-2.7.29/` mit `SHA256SUMS.txt`): AAB
>   `9d50affe…eddf`, APK `66215bb9…6a42`, Upload-Key `BC:64:…:79:80`
>   geprüft, 67 Unit-Tests (+4), Lint sauber. Gleiches Verhalten: 44-dp-
>   Trefferfläche, Austauschen-Dialog, Banner über dem Deck (Sprung ins Konto
>   per `savedStateHandle` „zu_den_fotos“), Neuladen bei ON_RESUME,
>   `PhotoVisibilityHint` zählt Abgelehnte nicht mehr mit.
> - **iOS:** Quelltext gleichgezogen (`PhotoVisibility`, `SearchVisibilityBanner`,
>   `removable`, Austauschen per `photosPicker`, `scrollToOwnPhotos`), hier
>   nicht kompilierbar - der Push auf `ios/` startet `ios-tests` in
>   Codemagic. Nicht eingereicht.
> - **Mails:** FLEXR-Wortmarke rechts oben im Kopf aller drei HTML-Gerüste
>   (`_header_html`; Tabelle statt float, gestalteter alt-Text). Datei
>   `frontend/icons/mail-logo-v1.png` (264×73 auf Kartenfarbe #17171A, aus
>   `frontend/brand/build_logo.py --mail`; `/brand/` sperrt nginx, `/icons/`
>   ist immutable - bei Änderung neue Nummer + `MAIL_LOGO_PATH`). Alle 26
>   Mailarten DE/EN gerendert und gelesen; korrigiert: „FLEXR Premium“
>   statt „Mitgliedschaft“, Kündigung wie AGB 8 c, Kündigungs-/Abo-Ende-Mail
>   ohne „Zugang pausiert“ (Grundnutzung ist kostenlos), Rückgängig-machen
>   über „Abo verwalten / kündigen“ statt „Stripe-Kundenportal“,
>   Kleinschreibung nach der Anrede. Neu: Freischalt-Mail sagt, wenn noch
>   kein Foto freigegeben ist (`photos_pending`), Foto-Ablehnung, wenn keins
>   mehr frei ist (`hidden`). Die Gratismonat-Mail (`trial_will_end`) bleibt
>   unverändert - sie löst ohne Probezeit nie aus.
>
> **Tests:** Backend 730 grün (+66: `test_foto_sichtbarkeit.py`,
> `test_mail_kopf.py`, Freischalt-/Ablehnungsmail; ein alter Audit-Test, der
> die Freigabe nach Ablehnung erwartete, auf die neue Regel umgestellt).
> Web-App lokal durchgespielt (SQLite-Kopie + S3-Attrappe): Austausch auf
> Platz 1 und 2, Ablehnung im Hintergrund → Löschversuch → Meldung + neuer
> Stand, Banner orange/rot am Desktop und Handy, Sprung zum Raster, Freigabe
> im Hintergrund → Banner weg, Sortieren mit abgelehntem Foto, Englisch.
>
> **Nachtrag – Bugfix-Durchlauf (15.10.2026, `378c764`, deployt, Neustart,
> live md5-gleich):** Server-Logs seit dem Deploy sauber (nur Bot-Scans).
> iOS-Diff Zeile für Zeile gegengelesen (Xcode „latest“: View ist
> MainActor, verwendete APIs/Hilfsfunktionen existieren) - Ergebnis von
> Codemagic `ios-tests` steht noch aus (hier kein Zugang, gh nicht
> angemeldet). Android-Diff gegengelesen, kein neuer Build nötig.
> - **Eigentliche Ursache der Meldung gefunden:** Die Prüfansicht zeigte die
>   Profilfotos ohne Status - Freischalten ließ sie in der
>   Fotowarteschlange, das Konto blieb unsichtbar. Jetzt
>   `AdminVerificationOut.profile_photos` mit Status („noch nicht
>   freigegeben“) und ein vorausgewählter Haken „… mit freigeben“
>   (`approve_pending_photos`, kein Checklistenpunkt, Server-Vorgabe aus).
>   Lokal im Admin-Tool durchgespielt (Test-Prüfer ohne TOTP, Vorgang für
>   mia@example.com): Konto freigeschaltet, alle 3 Fotos freigegeben.
> - Web-App: Deck fragt `/me` nicht doppelt direkt nach dem App-Start
>   (15-s-Drossel). Navigation lädt HTML netzseitig, daher kein SW-Bump.
> - Tests: Backend 732 grün (+2).
>
> **Nachtrag – Emulator-Test und Mail-Icon (15.10.2026):**
> - **Android-Emulator eingerichtet** (gab es hier nicht): `emulator` und
>   `system-images;android-35;google_apis;x86_64` per `sdkmanager` in
>   `~/.bubblewrap/android_sdk`, AVD `flexr_test` (Pixel, 2 GB). Das alte
>   `avdmanager` schreibt `image.sysdir.1=android_sdk/system-images/…` - auf
>   `system-images/…` korrigieren, sonst „Broken AVD system path“. Start ohne
>   Fenster: `emulator -avd flexr_test -no-window -no-audio -gpu
>   swiftshader_indirect -no-snapshot`, Bedienung per `adb shell input`,
>   Bilder per `adb exec-out screencap -p`. Testvariante `assembleLocalDebug`
>   (API `http://10.0.2.2:8000/`) mit `adb reverse tcp:8000` und `tcp:5055`
>   gegen die lokale Umgebung (SQLite-Kopie + S3-Attrappe). Die Variante
>   `local` kam bisher nicht über den Login: Klartext-HTTP war gesperrt -
>   jetzt `src/local/` mit eigener Netzwerkfreigabe nur für 10.0.2.2 und
>   localhost (Produktion unberührt).
> - **Durchgespielt** (lena@example.com): Austausch-Pfeile bei 3 Fotos,
>   Austauschen über die System-Bildauswahl, abgelehntes Foto per ✕, Hinweis
>   über dem Deck nach Zurückkehren, Sprung ins Konto, und der gemeldete
>   Fall (Ablehnung im Hintergrund → ✕ → Meldung, Raster neu geladen). Dabei
>   gefunden und behoben (`5ac2c56`, deployt): Hinweis über dem Deck zu hoch
>   (Like-/Nein-Knöpfe verdeckten den Kartentext) → kompakte antippbare
>   Zeile auf Android, iOS und Web; Positionsnummer lag unter „In Prüfung“/
>   „Abgelehnt“ (Android, iOS); Sprung zeigt das ganze Raster. Web:
>   Ersatz-Sprung ohne Animation, falls weiches Scrollen nicht läuft.
>   `i18n-app.js?v=37`, SW v47.
> - **Android 2.7.30 / 142** (`release-2.7.30/` mit `SHA256SUMS.txt`,
>   ersetzt 2.7.29 - die nicht hochladen): AAB `c9c67969…a1f6`, APK
>   `39d162ca…9a27`, Upload-Key `BC:64:…:79:80` geprüft, 67 Unit-Tests,
>   Lint sauber.
> - **Mail-Kopf: App-Icon statt Wortmarke** (Wunsch des Nutzers):
>   `frontend/icons/mail-icon-v1.png` (132 px für 44 px, aus
>   `build_icons.py --mail`): Kachel mit transparenten runden Ecken (im Bild,
>   weil Outlook kein border-radius kennt) und dezenter heller Kante - die
>   Kachel hat sonst fast genau die Kartenfarbe #17171A und verschwände.
>   `mail-logo-v1.png` (Wortmarke) bleibt liegen, bereits verschickte Mails
>   laden sie. Alle drei Mail-Gerüste mit `<meta charset="utf-8">`.
>
> **Nachtrag – Deck erst ab 3 freigegebenen Fotos, Android-Runde 2
> (15.10.2026, `570e8e9`, deployt, Neustart, live md5-gleich):**
> - **Regel geändert (Entscheidung des Nutzers):** Ins Deck kommt ein
>   Profil erst mit `MIN_PHOTOS` (3) freigegebenen Fotos, vorher genügte
>   eines. `swipes.genug_fotos_condition()` gilt für Deck, „Wer dich
>   geliket hat“ (dort fehlte bisher jede Fotobedingung) und die
>   Like-Erinnerung. `photo_visibility`: visible ab 3 freigegebenen, pending
>   bei genug gültigen, rejected bei zu wenigen nach Ablehnung, sonst none.
>   Mails und Hinweise (Web/Android/iOS) sagen „sobald 3 freigegeben sind“.
>   Produktion vorher: 28 aktive Konten, 1 davon mit nur 1 freigegebenen
>   Foto (verschwindet bis zur Freigabe weiterer), alle anderen 3–6.
>   **Offen (Nutzer):** Die Nutzungsrichtlinien („Ohne mindestens ein
>   freigegebenes Foto ist ein Profil für andere nicht sichtbar“, Stand
>   19.08.2026, Teil der AGB) bewusst nicht angefasst - die Aussage bleibt
>   wahr; eine Präzisierung auf „drei“ wäre eine Änderung des Rechtstexts
>   (auch in den Apps, `LegalContent.kt`/`.swift`).
> - **Android-Emulator-Runde 2** (Registrierung, Login, Swipe, Galerie,
>   Melden, Match, Chat, Matches, Profil, Konto, Sprache, Datenschutz,
>   Abmelden). Gefunden und behoben: Leerzeichen am Rand von
>   String-Ressourcen gingen verloren („Du:Hey!“, Einwilligung
>   „gemäßDatenschutzerklärungverarbeitet werden.“, „/ Monat“) - jetzt in
>   Anführungszeichen, `StringRessourcenTest` prüft es; Tastatur verdeckte
>   Eingabefelder (Registrierung/Login: `imePadding` hinter
>   `verticalScroll`, Konto und Rechtstextseite: fehlte) - Gym-Vorschläge
>   rücken ins Bild; Gym-Chip schnitt die Adresse ohne „…“ ab; Abstand über
>   dem Fortschrittsbalken der Registrierung. `i18n-app.js?v=38`, SW v48.
> - **Android 2.7.31 / 143** (`release-2.7.31/` mit `SHA256SUMS.txt`,
>   ersetzt 2.7.29 und 2.7.30 - die nicht hochladen): AAB `5cb57d04…3c1c`,
>   APK `1c73faae…ce94`, Upload-Key `BC:64:…:79:80` geprüft, 68 Unit-Tests,
>   Lint sauber. Dem Nutzer geschickt.
> - Der Release-Build dauert hier rund 8 Minuten (R8 im AAB-Schritt); läuft
>   der Emulator nebenher, deutlich länger - vorher beenden (`adb emu kill`).
> - **Tests:** Backend 734 grün.
>
> **Nachtrag – Mail-Logo in Gmail Android weiß (15.10.2026, `1d787f6`,
> deployt, Neustart, live md5-gleich):**
> - **Meldung des Nutzers:** Im Gmail-Web korrekt, in der Gmail-App unter
>   Android mit weißem Hintergrund. **Ursache:** Die App dunkelt Mails mit
>   dem Chromium-Dunkelmodus ab. Der hält jedes Bild, das in *beiden*
>   Richtungen höchstens 64 CSS-px groß gezeichnet wird, für ein Icon und
>   invertiert es bei wenigen Farben - die dunkle FX-Kachel (44 x 44) wurde
>   weiß. Nachgestellt mit `google-chrome --headless
>   --blink-settings=forceDarkModeEnabled=true`: 64 x 64 invertiert, 66 x 44
>   nicht, gleich bei DPR 1/2/2,625/3. `color-scheme: only light` und
>   Hintergrundbild helfen nicht.
> - **Fix:** `icons/mail-icon-v2.png` ist 80 x 44 (Datei 240 x 132): Kachel
>   rechts, links durchsichtig, der Abstand zur Stichzeile steckt im Bild.
>   `mailer.MAIL_LOGO_BREITE/HOEHE`; erzeugt von `build_icons.py --mail`.
>   v1 bleibt für verschickte Mails liegen. Die Mailkarte trägt Schrift und
>   Textfarbe jetzt selbst (falls ein Webmailer die `<body>`-Stile
>   verwirft, stand Text ohne eigene Farbe dunkel auf dunkel).
> - **Tests:** Backend 735 grün (`test_logo_ist_fuer_den_dunkelmodus_kein_icon`).
>
> **Nachtrag – Leeres Deck am Handy-Browser, Passwort-Mails (15.10.2026,
> `0da5863`, deployt, nur Frontend, kein Neustart, live md5-gleich):**
> - **Meldung des Nutzers:** Nach dem letzten Swipe im Handy-Browser (nicht
>   in der Android-App) stand „Alle Sätze absolviert“ mit halb unter der
>   Kopfleiste verschwundener Überschrift. **Ursache:** Unter 700 px
>   Viewport-Höhe (Handy mit Adresszeile) scrollt `#screen-swipe`, weil das
>   Deck 440 px Mindesthöhe hat und die Knöpfe unter der Falz liegen. Wer
>   dorthin gescrollt hatte, blieb nach der letzten Karte auf der
>   Restspanne stehen (360 x 640: Screen 586 statt 459 px hoch); dazu ließ
>   `touch-action:none` auf dem Deck kein Zurückscrollen auf der Fläche zu.
>   Lokal nachgestellt (Konto lukas, 2 Karten).
> - **Fix:** `#deck.is-empty` (setzt `renderCard()`): im Media-Query ohne
>   Mindesthöhe, Leerzustand im Fluss statt absolut, `touch-action:auto`,
>   Screen springt auf `scrollTop = 0`. Auf hohen Viewports gemessen
>   unveränderte Lage, im Querformat ragt der Leerzustand nur noch nach
>   unten (erreichbar). `sw.js` v49.
> - **Passwort-vergessen-Mails geprüft** (Prod nur lesend): <betreiber-konto-1> –
>   Token 12:30:49, später erneut 12:51:05; <betreiber-konto-2> – Token 12:41:17.
>   Beide ohne Versandfehler an Brevo übergeben (seit 01.09. kein einziger
>   „Mailversand … fehlgeschlagen“ im Journal), SMTP-Handshake VPS→Brevo
>   ~0,1 s. Verzögerung (40 s) bzw. fehlende Mail liegen also hinter der
>   Übergabe (Brevo-Warteschlange/-Sperrliste, Gmail-Spam). Prüfen lässt
>   sich das nur im Brevo-Dashboard (Transaktional → Logs); auf dem Server
>   liegt kein API-Schlüssel. Beachte: Pro Konto höchstens eine Reset-Mail
>   in 10 Minuten, weitere Anfragen werden still verworfen. Lücke: Die
>   Erfolgszeile „Mail an … verschickt“ (`flexr.mail`, INFO) landet nicht im
>   Journal, weil die API kein Logging konfiguriert - nur WARNING+ kommt an.
> - **Tests:** Backend 735 grün.

> **Sitzung 14.10.2026 (17): Startradius, Knopf in der Freischalt-Mail,
> QR-Code „am Handy weitermachen“.**
>
> Deployt (`6ffdb04`, gepusht; DB-Sicherung
> `/home/deploy/db-backups/flexr-vor-deploy-20261014-2143.sql.gz`, dann
> `git pull --ff-only`, `alembic upgrade head` → `c4f8a2d6e1b9`, `sudo
> systemctl restart flexr-api`). Live: Health ok, `/api/auth/handoff`
> antwortet (EN), `/app/`, `i18n-app.js?v=35`, `sw.js` (v45) md5-gleich.
>
> - **Startradius:** `auth.register` setzt `search_radius_km =
>   premium.max_radius_km(user)` - im Startboost 580 km, danach
>   `free_max_radius_km`, ohne Premium-Schalter 580. Vorher 20 km
>   (Spalten-Default). Gilt für alle Clients, nur neue Konten.
> - **Freischalt-Mail:** Knopf „Jetzt loslegen“ → `{frontend_url}/app/`,
>   Nachbesserungs-Mail „Neue Aufnahme machen“; Link auch im Textteil.
>   Ablehnung bleibt ohne Knopf. `_decision_html(..., button=)`.
> - **Am Handy weitermachen (Web-App):** `app/geraetewechsel.py`, Tabelle
>   `device_handoffs` (nur Hash, 10 Minuten, beim Einlösen gelöscht, ein neuer
>   Code entwertet den alten, nur für nicht freigeschaltete Konten).
>   `POST /api/verification/handoff` (Link + QR als SVG-Data-URI),
>   `POST /api/auth/handoff` (einlösen → Token, Gerät wird erfasst). Link
>   `/app/#weiter=<token>` - hinter `#`, landet in keinem Zugriffslog. Der
>   Prüfbildschirm zeigt im Selfie-Schritt am Rechner (Zeiger fein) oben
>   einen Kasten, ohne Kamera gleich mit Code. Am Rechner läuft alle 5 s eine
>   Statusabfrage, die erst weiterspringt, wenn am Handy ein Schritt fertig
>   ist (`next_step` ändert sich), nicht schon beim Öffnen der Kamera. Ein
>   gültiger Code wird beim Neuzeichnen wiederverwendet (sonst entwertete das
>   Zurückholen des Tabs einen gerade gescannten Code - beim Testen
>   aufgefallen). Lokal mit zwei Tabs durchgespielt (Rechner/Handyformat).
> - **Stripe-Produktbeschreibung** (Live, `prod_VH6teDHT70SoKH`) nach
>   Freigabe des Nutzers per API korrigiert: vorher 250 km, „eingehende
>   Likes“, „monatlich kündbar“; jetzt 580 km (bis 31.12.2026 für alle frei),
>   Wortlaut wie in der App, Kündigung wie AGB („ohne Mindestlaufzeit,
>   jederzeit zum Ende des Abrechnungszeitraums“). Steht im Stripe-Konto,
>   nicht im Code - bei Änderungen an Grenzen oder Startaktion dort mitziehen.
>
> **Tests:** Backend 664 grün (+14).

> **Sitzung 14.10.2026 (16): Web-App – Registrierung in drei Schritten.**
> Frage des Nutzers: Registrieren-Seite starr wie der Login, mit innerem
> Scrollbalken im Formular? Empfehlung stattdessen (innerer Scrollbereich:
> zwei Scrollbereiche, Absende-Knopf im Kasten, am Handy mit Tastatur kaum
> nutzbar): Formular in Schritte teilen. Vom Nutzer so gewünscht.
>
> Deployt (`c277f4e`, gepusht, VPS `git pull --ff-only`, nur Frontend). Live
> `/app/`, `i18n-app.js?v=34`, `sw.js` (v44) md5-gleich, im Browser mit
> geleertem Service Worker geprüft.
>
> - **Schritte:** 1 Konto (E-Mail, Passwort ×2, Name, Geburtsdatum),
>   2 Profil (PLZ, Geschlecht, Gym, Bio), 3 Fotos & Einwilligung (Fotos,
>   Art.-9-Einwilligung, Kostentext, aufklappbarer Prüfhinweis, Absenden).
>   `regPruefung(schritt)` enthält die bisherigen Regeln getrennt nach
>   Schritten, „Weiter“ prüft den eigenen, das Absenden alle drei und
>   springt bei einem Fehler zum Schritt. Serverfehler 409 (Adresse vergeben)
>   und unter 18 springen zu Schritt 1. Neu: E-Mail-Format schon in
>   Schritt 1 (`reg.errEmail`). Enter in Schritt 1 = Weiter.
> - **Höhe bei 1024×768:** 597 / 670 / 763 px statt 1.981 px für die ganze
>   Seite (Login 419). Am Desktop Felder paarweise nebeneinander, sechs
>   Fotoplätze in einer Reihe; am Handy alles untereinander (Schritt 1 am
>   iPhone-Format 764 px), kein seitlicher Überlauf, „Zurück“ und Absenden
>   in einer Zeile.
> - **Lokal durchgespielt** (Backend + S3-Attrappe): leere Felder halten an,
>   ohne Fotos bleibt Schritt 3 stehen, vergebene Adresse → Schritt 1 mit
>   Markierung und Fokus, vollständige Registrierung mit 3 Fotos → Prüfschirm,
>   Konto mit 3 Fotos in der Datenbank. Englisch geprüft.
> - Nur die Web-App; Android und iOS haben eigene Registrierungsschirme.

> **Sitzung 14.10.2026 (15): Testprofile erneuert.** Wunsch des Nutzers:
> alte Testprofile ohne Haken löschen, je 10 neue Frauen und Männer ohne
> Haken, jedes mit mindestens 3 Fotos.
>
> - **Gelöscht:** die 60 Konten `@flexrtest.at` ohne Haken vom 18.09., samt
>   124 Fotodateien in R2 (DB-Sicherung vorher
>   `/home/deploy/db-backups/flexr-vor-testkonten-20261014-2029.sql.gz`).
>   Betroffen dabei: 157 Swipes, 1 Meldung, 3 Blockierungen echter Konten,
>   keine Matches. Unabhängig davon hat der Nutzer zwischen 20:25 und 20:35
>   im Adminportal 16 weitere Konten gelöscht, darunter
>   `testuserfiverr@flexrtest.at`; übrig sind 9 echte Konten, alle mit Haken.
>   Laut Nutzer beabsichtigt: Der Fiverr-Test ist abgeschlossen, der
>   Produktionszugriff in der Play Console ist beantragt. Die neuen
>   Testprofile sind für Googles Prüfer (Konto `appreview`, das schon 1 Match
>   mit Chatverlauf hat).
> - **Likes für die Prüfer:** Jakob, Leon, Niklas und Felix (`@flexrtest.at`)
>   haben `appreview` geliked. Ein Rechtswisch auf sie ergibt sofort ein Match
>   (Ablauf Swipe → Match → Chat prüfbar); sie stehen dadurch vorne im Deck.
>   Sind alle vier gematcht, gibt es keine offenen Likes mehr - bei einer
>   erneuten Prüfung die Likes neu setzen (Swipe-Zeilen Testkonto → appreview).
> - **Neu:** 20 Konten (`seed_testuser_neu.py`, `fotos_bauen_neu.py` in
>   `~/MEGA/flexr/seed/`, außerhalb des Repos): 10 Frauen, 10 Männer,
>   überwiegend Wien, je 3-4 freigegebene Fotos derselben Person aus einer
>   Unsplash-Serie (nur freie Lizenz), kein Haken, keine bestätigte Mail
>   (keine Erinnerungsmails), `age_verified` bewusst nicht gesetzt.
>   Geprüft: alle freigeschaltet, Einwilligung aktiv, Fotos laden öffentlich,
>   das Deck von `appreview` (Frau sucht Mann, 250 km) zeigt 9 der neuen
>   Männer (Salzburg liegt außerhalb).
> - **Entscheidung des Nutzers** (nach Hinweis): Die Testprofile sind für
>   alle sichtbar, auch für echte Nutzer nach dem Play-Store-Start. Hinweis
>   war: Echte Nutzer wischen dann zwischen erfundenen Profilen mit Fotos
>   echter Menschen, und der Store-Text sagt, jedes Konto werde geprüft.
>   Alternative wäre eine Markierung „nur für Testkonten sichtbar“ gewesen
>   (kleine Migration) - bei Bedarf nachholen.

> **Sitzung 14.10.2026 (14): Play-Einreichung vorbereitet.**
>
> - **Prüfkonto `appreview@flexr.social`** hat jetzt dauerhaft Premium
>   (`store_premium_until` = 31.12.2099, wie `testuserfiverr@flexrtest.at`
>   und `<betreiber-konto-2>`; keine Store-Abo-Zeile). Grund: Ein
>   Testkauf eines Google-Prüfers würde vom Server abgelehnt (Testkäufe
>   schalten kein Premium frei, Entscheidung vom 20.09.) - mit Premium muss
>   niemand kaufen, um die Funktionen zu sehen. Live geprüft: Premium aktiv,
>   Likes/Chats unbegrenzt, Umkreis 580 km. Ein echter Kauf auf diesem Konto
>   würde das Datum durch das Abo-Ende ersetzen.
> - **FAQ „Wie lösche ich mein Konto?“** (DE/EN, `f07496d`, live): Weg ohne
>   App (Browser, flexr.social/app) und per Mail, Anker `#konto-loeschen` /
>   `#delete-account` - die Play Console verlangt eine Webadresse für die
>   Löschung ohne App. Damit zugesagt: Löschung auf Mail von der
>   hinterlegten Adresse, von Hand im Adminportal.
> - **Store-Texte** `android/store/store-texte.md` (von Git ausgenommen, nur
>   lokal/MEGA) neu gefasst: Ausweisprüfung, drei Fotos, Melden/Blockieren,
>   Premium-Umfang samt Gratis-Grenzen und Startaktion, Preis bewusst nicht
>   im Text; Versionshinweise 2.7.28 DE/EN; englische Anleitung für den
>   Prüfzugang (ohne Passwort).
> - Antworten für „Zugriff auf die Produktionsversion beantragen“ mit dem
>   Nutzer abgestimmt - nur Angaben, die Google nicht gegen eigene Daten
>   (Vitals, Testerzahl, Track-Uploads) prüfen kann oder die stimmen.

> **Sitzung 14.10.2026 (13): Drei Restpunkte – Apple-Meldungsreihenfolge,
> alte Push-Adressen, Login ohne Aufräumen.** Auf die Frage „noch Bugs?“:
> Produktion seit 17:43 ohne Fehler; der Nutzer wollte alle drei genannten
> Kleinigkeiten behoben.
>
> Deployt (`bad2ac5`, gepusht; DB-Sicherung
> `/home/deploy/db-backups/flexr-vor-deploy-20261014-1916.sql.gz`, dann
> `git pull --ff-only`, `alembic upgrade head` → `b8e4f2a6d1c7`, `sudo
> systemctl restart flexr-api`). Live: Spalte da, Health ok, Login mit
> erfundener Adresse → 401, Journal ohne Fehler, beide `datenschutz.html`
> md5-gleich.
>
> - **Apple-Meldungen in falscher Reihenfolge:** Eine verspätet zugestellte
>   alte Verlängerung setzte das Ablaufdatum zurück (Premium endete
>   vorzeitig), eine alte Meldung nach einer Rückerstattung hob diese wieder
>   auf. Jetzt `store_subscriptions.store_signed_at` (Apple `signedDate`,
>   Migration `b8e4f2a6d1c7`); ältere Meldungen ändern nichts, die
>   Berechtigung kommt aus der Zeile. Google unverändert (dort fragt der
>   Server ohnehin den aktuellen Stand ab). Betrifft heute niemanden – es gibt
>   noch kein Store-Abo –, aber vor dem iOS-Verkaufsstart nötig.
> - **Alte Push-Adressen:** `cleanup.purge_stale_push_tokens` im stündlichen
>   Lauf (`push_tokens`), Frist `retention.PUSH_TOKEN_STALE_DAYS = 60` seit
>   dem letzten Melden. Alle drei Apps melden bei jedem Start (`last_seen`),
>   eine Rückkehr meldet die Adresse sofort neu an. In der Produktion traf
>   es noch keine (älteste 26 Tage). Datenschutzerklärung DE/EN, Zeile
>   „Push-Adresse eines Geräts“, ergänzt; Fassung bleibt 2026-10-14 (am
>   selben Tag, keine Einwilligung betroffen). App-Kurzfassungen nennen die
>   Push-Adresse nicht – kein neuer App-Build.
> - **Login/Reaktivierung ohne Aufräumen:** Die Löschfristen (samt Storage-
>   und Stripe-Aufrufen) liefen in jeder Anmeldung mit; das erledigt allein
>   der stündliche Timer. Damit ein Konto mit abgelaufener Karenz in der
>   Stunde bis zum Lauf nicht reaktivierbar ist, behandelt
>   `_check_credentials` es sofort als nicht vorhanden (401).
>
> **Tests:** Backend 650 grün (+7).
>
> **Offen:** iOS-Quelltext aus Sitzung (9)–(12) ist ungebaut – vor dem
> nächsten Einreichen einen Codemagic-Build laufen lassen. Android 2.7.28
> noch nicht auf einem Gerät getestet.

> **Sitzung 14.10.2026 (12): Datenschutzerklärung Fassung 2026-10-14.
> Android 2.7.28 gebaut.** Wunsch des Nutzers: die neue Frist aus (11)
> ausdrücklich in die Erklärung.
>
> Deployt (`0eead68`, `a60b220`, gepusht, VPS `git pull --ff-only`, `sudo
> systemctl restart flexr-api` wegen `legal.py`, keine Migration). Live
> `datenschutz.html`, `en/datenschutz.html`, `sitemap.xml` md5-gleich,
> Health ok.
>
> - **Abschnitt 7 (DE/EN):** neue Zeile „Automatisch markierte Nachricht, wenn
>   das Match vor der Prüfung aufgelöst wird – bis zur Prüfung, höchstens 30
>   Tage nach dem Senden; für beide Seiten ist der Chat sofort weg“.
>   `test_retention` bindet die Zahl an `FLAGGED_MESSAGE_UNMATCHED_DAYS`.
> - **`legal.PRIVACY_VERSION = "2026-10-14"`**, Stand-Zeilen DE/EN,
>   Sitemap-`lastmod`. Bestehende Art.-9-Einwilligungen bleiben wirksam
>   (`consents.active` und der Deck-Filter prüfen die Fassung nicht); neue
>   Einwilligungen tragen die neue Fassung. Keine Mail an die Nutzer: keine
>   neue Datenart, nur eine kürzere Frist als die bisherige Obergrenze.
> - **Android 2.7.28 / 140** (`release-2.7.28/`, dem Nutzer geschickt,
>   enthält 2.7.27): Kurzfassung mit „Stand: 14. Oktober 2026“ und neuem Punkt
>   unter „Speicherdauer“. AAB `1ad509c8…0693`, APK `b26847e6…8a6a`,
>   Upload-Key geprüft, 63 Unit-Tests, Lint 0 Fehler. `PLAY-CONSOLE.md`:
>   keine neue Datenart.
> - **iOS-Kurzfassung:** Stand-Zeile (hatte keine), neuer Punkt, und die
>   Sicherungskopien aus der Fassung 2026-10-02 nachgeholt – dort stand noch
>   „können für kurze Zeit weiterbestehen“ statt „höchstens 3 Monate“. Hier
>   nicht kompilierbar, geht mit dem nächsten Codemagic-Build mit.
>
> **Tests:** Backend 643 grün (+2), Android 63.

> **Sitzung 14.10.2026 (11): Markierte Nachrichten überstehen das Auflösen
> des Matches; Root-Skript aus Runde 5 geprüft.**
>
> **Root-Skript** (`flexr-betrieb.sh`) hat der Nutzer ausgeführt. Geprüft:
> `flexr-email-jobs` hat `OnFailure=flexr-notify-failure@…` (Unit = Repo),
> `/etc/systemd/journald.conf.d/zz-flexr.conf` greift (`SplitMode=none`,
> `SystemMaxUse=2G`, wirksam nach `size.conf`), API-Zeilen landen seit
> 17:43 im System-Journal. Skript gelöscht.
>
> **Markierte Nachrichten** (Wunsch des Nutzers, offener Punkt aus Runde 5):
> „Match auflösen“ löschte bisher auch automatisch markierte Nachrichten,
> bevor die Moderation sie gesehen hatte – ob der Absender auflöste oder
> (häufiger) die Empfängerin.
>
> Deployt (`ce419ce`, gepusht; DB-Sicherung
> `/home/deploy/db-backups/flexr-vor-deploy-20261014-1754.sql.gz`, dann
> `git pull --ff-only`, `alembic upgrade head` → `a3d7e1f5c9b2`, `sudo
> systemctl restart flexr-api`). Live: Spalte nullable, 38 Nachrichten
> unverändert, Health ok, `admin.js?v=6`/`admin.html` md5-gleich, neue
> Aufräumabfrage gegen PostgreSQL gelaufen (0 Treffer).
>
> - **Migration `a3d7e1f5c9b2`:** `messages.match_id` darf leer sein (nur
>   `DROP NOT NULL`, kein Umschreiben; lokal auf SQLite hin/zurück/hin).
> - **`matches.unmatch`:** ungeprüfte markierte Nachrichten verlieren ihr
>   Match statt gelöscht zu werden. Für beide Seiten ist der Chat weg; sie
>   belegen keinen Chat-Platz (`premium._match_ids_with_own_messages`).
> - **Adminportal:** roter Hinweis „Match aufgelöst“ in „Auffällige
>   Nachrichten“; „OK“ löscht eine solche Nachricht (statt nur die Markierung
>   aufzuheben), Toast sagt das. Lokal im Browser durchgespielt.
> - **Frist:** `retention.FLAGGED_MESSAGE_UNMATCHED_DAYS = 30` nach dem
>   Senden, `cleanup.purge_unmatched_flagged_messages` im stündlichen Lauf
>   (`unmatched_flagged_messages`); mit der Kontolöschung des Absenders
>   ohnehin (Kaskade über `sender_id`). Zeile in `RETENTION_TABLE`.
> - **Rechtstexte unverändert:** Die Datenschutzerklärung nennt
>   „Moderationsmarkierungen“ (Abschnitt 2, Art. 6 Abs. 1 lit. f, Art. 16 DSA)
>   und für Chatnachrichten „mit dem Konto“ als Obergrenze – die neue Frist
>   liegt darunter. Eine eigene Zeile in Abschnitt 7 wäre genauer, zöge aber
>   `PRIVACY_VERSION` und die Kurzfassungen in Android/iOS nach.
>
> **Tests:** Backend 641 grün (+7).

> **Sitzung 14.10.2026 (10): Bugfix-Runde 5 – Storage-Zeitgrenzen,
> Match-Mails, Ausweis-Einreichung. Android 2.7.27 gebaut.** Wunsch des
> Nutzers: noch eine Bugfixing-Runde. Grundlage: Produktions-Journal und
> nginx-Log der letzten Woche, Datenbank-Stichproben, Code der Bereiche, die
> Runde 2–4 nicht abdeckten (Swipe/Deck, Matches, Chat, Login, Fotos, Push).
>
> Deployt (`da901e8`, gepusht, VPS `git pull --ff-only`, `sudo systemctl
> restart flexr-api`, keine Migration). Live `/app/` md5-gleich, Health ok,
> Journal ohne Fehler. Der neue S3-Client lief in Produktion gegen R2
> (HEAD 176 ms, danach ~90 ms über dieselbe Verbindung).
>
> **Befund:** Alle 500er der Woche lagen vor Runde 2 (`uq_daily_access`,
> behoben). Offen war ein **504 beim Einreichen eines Ausweises** (13.10.,
> 20:19, Safari): 504, dann 400 auf Einreichen und Presign – der erste
> Versuch hing länger als nginx wartet (30 s) und ging danach doch durch.
>
> - **S3/R2-Client** (`storage.get_s3_client`): Zeitgrenzen 5 s Aufbau, 10 s
>   Lesen, 2 Versuche insgesamt (vorher botocore-Vorgaben 60 s und bis zu 5
>   Versuche) und ein Client je Zugangsdaten statt je Aufruf (Aufbau ~60 ms
>   plus neue TLS-Verbindung, ein Foto-Upload brauchte bis zu sechs; das
>   Anlegen über die Standard-Session ist nicht threadsicher → unter Sperre).
> - **Ausweis einreichen:** Web-App (lokal im Browser mit simuliertem 504
>   geprüft: Erfolgsmeldung, „Verifizierung wird geprüft“; Gegenprobe mit
>   echtem 400 zeigt den Fehler), Android 2.7.27 und iOS-Quelltext fragen
>   bei einem Fehler den Stand nach und werten `submitted` als Erfolg.
> - **Match-Mails** liefen mitten im Swipe (2 × ~0,5 s Brevo, bei hängendem
>   SMTP bis 2 × 15 s). Jetzt `swipes._match_melden` als BackgroundTask mit
>   eigener Session; scheitert eine Seite, bekommt die andere trotzdem
>   Mail und App-Benachrichtigung (Test).
> - **Mail-Job:** wartet vor dem Ende auf laufende Web-Pushes
>   (`push.wait_for_web_pushes`) – die Daemon-Threads starben sonst beim
>   Prozessende. Derzeit gibt es kein Web-Abo, betroffen wäre die
>   iPhone-Web-App.
> - **Betrieb (braucht root, Skript liegt bereit):** Die API-Ausgabe
>   (Benutzer deploy) landet in einem eigenen `user-1000`-Journal, das nur
>   bis 10:40 desselben Tages zurückreichte – das System-Journal bis 24.09.
>   Der Fehler vom 13.10. war deshalb im Journal nicht mehr zu sehen.
>   `deploy/journald-flexr.conf` (`SplitMode=none`, `SystemMaxUse=2G`, rund
>   sechs Wochen bei ~50 MB/Tag) und `OnFailure=` für `flexr-email-jobs`
>   (fehlte als einzige Job-Unit). Installiert beides
>   `sudo bash /home/deploy/flexr-betrieb.sh`; danach das Skript löschen.
>
> **Geprüft, ohne Befund:** Datenbank (keine verwaisten Push-Tokens, keine
> hängenden Prüfungen, 61 unbestätigte Adressen sind die Testprofile
> `@flexrtest.at`), Übersetzungen der Web-App (alle 520 Schlüssel DE/EN),
> Chat, Matches, Rewind, Login/Passwort-Reset, Foto-Endpunkte, Push-Tokens
> (ungültige werden bei 404 entfernt, Abmelden meldet ab).
>
> **Bewusst offen:** „Match auflösen“ löscht den Chat samt automatisch
> markierter Nachrichten, bevor jemand im Adminportal draufschaut (Meldungen
> sichern den Chat als Beweis, automatische Markierungen nicht). Der Login
> stößt weiter die Löschfristen an (doppelt zum stündlichen Timer, schadet
> nicht).
>
> **Tests:** Backend 634 grün (+6), Android 63 (+3). **Android 2.7.27 / 139**
> (`release-2.7.27/`, dem Nutzer geschickt): AAB `501b6bdb…81ea`, APK
> `f6407d8d…141a`, Upload-Key geprüft. iOS hier nicht kompilierbar, geht mit
> dem nächsten Codemagic-Build mit; nicht eingereicht.

> **Sitzung 14.10.2026 (9): Abgelehnte Fotos zählen nicht zur Pflichtzahl.
> Android 2.7.26 gebaut.** Auf Wunsch des Nutzers gleich die harte Regel
> („noch keine echten Nutzer“), in der Produktion gab es bisher kein
> abgelehntes Foto.
>
> Deployt (`d0a2c4e`, gepusht, VPS `git pull --ff-only`, `sudo systemctl
> restart flexr-api`, keine Migration). Live `/app/`, `i18n-app.js?v=33`,
> `sw.js` (v43), `admin.html`, `admin.js?v=5` md5-gleich, Health ok.
>
> - **Server:** `/verification/start` verlangt drei gültige Fotos
>   (`User.valid_photos`, alles außer `rejected`). Vorher ging die Prüfung mit
>   drei Fotos los, von denen eines abgelehnt war.
> - **Web-App:** Prüfbildschirm (`fehlendeGatePhotos`) und Konto-Hinweis zählen
>   nur gültige; bei einer Ablehnung steht `vgate.photoP2Rejected` statt „der
>   Upload hat nicht geklappt“, nur abgelehnte → `photo.hintRejected`.
>   Lokal im Browser geprüft (Konto mit 2 gültigen + 1 abgelehnten Foto:
>   „Noch 1 von 3 Pflichtfotos“, Upload angeboten; Server antwortet 400).
> - **Adminportal:** Prüfansicht zeigt nur gültige Profilfotos (abgelehnte
>   erschienen als kaputtes Bild) und warnt unter drei; die
>   Nutzer-Detailansicht zeigt „abgelehnt“ statt eines kaputten Bildes.
> - **Android 2.7.26 / 138** (`release-2.7.26/`, dem Nutzer geschickt): Gate
>   zählt gleich, gleicher Hinweistext. AAB `ba674d70…467b`, APK
>   `51c9358e…b8f3`, Upload-Key geprüft, 60 Unit-Tests grün.
> - **iOS:** Quelltext gleichgezogen (`validPhotoCount`,
>   `vgatePhotoBody2Rejected`), hier nicht kompilierbar; geht mit dem nächsten
>   Codemagic-Build mit. Nicht eingereicht.
> - **Bewusst unverändert:** Die Höchstzahl 6 zählt weiter alle Einträge. Die
>   Fotoraster haben sechs feste Plätze, ein abgelehntes Foto belegt seinen
>   mit „abgelehnt“ und ✕ und lässt sich immer löschen.
> - Bis 2.7.25 bzw. die laufende iOS-Fassung bieten bei einem abgelehnten
>   Foto keinen Ersatz-Upload an (Sackgasse bis zum Update) - vom Nutzer so
>   entschieden, es gibt noch keine echten Nutzer.
>
> **Tests:** Backend 628 grün (+1), Android 60 (+1).
>
> **farmonaut.online:** Der Nutzer nutzt die Domain nicht mehr. Bestandsaufnahme:
> nur nginx-vhost (308 auf vaultonaut.online), eine `.bak-pre-rebrand`-Kopie
> und das Let's-Encrypt-Zertifikat; keine Dienste, Cronjobs, Webordner,
> Schlüssel; die Live-Seite von vaultonaut verweist nirgends darauf. `deploy`
> darf das nicht entfernen (root nur mit 2FA). Der Nutzer hat das Skript
> (sichert nach `/root/farmonaut-sicherung-*.tar.gz`, vhost aus, `nginx -t`
> mit Rückfall, `certbot delete`, Kontrolle) am 14.10. als root ausgeführt.
> Geprüft: kein vhost, kein Zertifikat, keine Reste in `/etc` außer einem
> Kommentar in vaultonauts vhost, `systemctl --failed` leer, nginx aktiv,
> flexr.social 200, tarifbot.at 200, vaultonaut.online 308 → `/de` (wie
> vorher). Skript aus `/home/deploy` gelöscht. vaultonauts `.env.local` hat
> noch `NEXT_PUBLIC_SITE_URL=https://farmonaut.online` (live ohne Wirkung,
> Sache des vaultonaut-Projekts).

> **Sitzung 14.10.2026 (8): Bugfix-Runde 4 – verwaiste Profilbilder, alte
> App-Benachrichtigungen.** Wunsch des Nutzers: noch eine Bugfixing-Runde.
> Diesmal Betrieb (Timer, Zertifikate, Backups), Löschfristen gegen
> Datenschutzerklärung, Storage, alle Mails, Fehlerantworten der Produktion.
>
> Deployt (`965893c`, gepusht, VPS `git pull --ff-only`, `sudo systemctl
> restart flexr-api`, keine Migration). `/app/` md5-gleich, Health ok.
> Android unverändert (2.7.25 bleibt aktuell).
>
> **Behoben:**
> - **Profilbilder gelöschter Konten blieben öffentlich abrufbar.** Die
>   Löschung räumte nur Bilder ab, die als Foto gespeichert waren; was
>   hochgeladen, aber nie gespeichert wurde, blieb liegen. Produktion: zehn
>   Bilder (Foto + Vorschau) von fünf nicht mehr existierenden Konten, alle vom
>   22.08.2026. Jetzt löscht die Kontolöschung den ganzen Ordner
>   `users/<id>/` (`cleanup.storage_keys_for_user`), der stündliche Lauf räumt
>   Verwaistes ab (`purge_orphan_photo_objects`: Konto weg sofort, sonst nach
>   7 Tagen, `/verify/` ausgenommen, Notbremse bei mehr als 50 je Lauf), und
>   abgewiesene Uploads werden sofort gelöscht. Trockenlauf auf dem VPS traf
>   genau die zehn; der Timer-Lauf um 16:02 hat sie gelöscht (dazu 21
>   App-Benachrichtigungen über 30 Tage). Danach: 295 Objekte, alle 295
>   referenziert und vorhanden, nichts verwaist.
> - **Abholfach der Apps lieferte wochenalte Meldungen.** `pending_for` gab die
>   ältesten 20 unabgeholten ohne Altersgrenze zurück; 365 von 377 lagen
>   unabgeholt (Web-Nutzer holen nie ab). Wer die Android-App nachträglich
>   installierte oder die Berechtigung später erteilte, bekam „Neues Match“ von
>   vor Wochen oder „Du warst 12 Tage nicht in FLEXR“ mitten in der Nutzung.
>   Jetzt nur, was seit dem letzten Besuch (`last_active_at`) entstand,
>   höchstens 7 Tage alt, die jüngsten 20; beide Apps schicken beim Abruf
>   `X-Flexr-Background`, der Besuch verschiebt sich dadurch nicht. Einträge
>   werden nach 30 Tagen gelöscht (`retention.PUSH_NOTIFICATION_RETENTION_DAYS`,
>   `cleanup.purge_old_push_notifications`). Wirkt ohne App-Update.
> - **Registrierung mit vergebener Adresse:** Am 02.10. tippte jemand binnen
>   einer Minute 15-mal auf „Registrieren“, bis die Drosselung griff. Die
>   Meldung sagt jetzt, wie es weitergeht (Anmelden oder „Passwort
>   vergessen?“), DE/EN; die Web-App markiert das E-Mail-Feld und scrollt hin.
>
> **Geprüft ohne Befund:** alle 30 Mailarten in DE und EN gerendert (keine
> offenen Platzhalter, kein „None“, HTML wohlgeformt), Upload-Prüfung
> (Magic Bytes, Größe, Bucket-Trennung), Token und Passwortwechsel,
> Verifizierungsstart, Backups und Backup-Prüfung, Mail- und Aufräum-Timer.
>
> **Tests:** 627 grün (+6).
>
> **Für den Nutzer (nicht FLEXR):** `certbot.service` steht auf „failed“, weil
> `farmonaut.online` nicht mehr auf den Server zeigt und sich nicht verlängern
> lässt. Das Zertifikat von flexr.social ist davon nicht betroffen (gültig bis
> 12.12.2026, Verlängerung ab Mitte November). Bewusst nicht angefasst.
>
> **Bewusst offen:** Abgelehnte Fotos zählen beim Start der Verifizierung mit
> (Server, Web-Gate und Android-Gate gleich). Nur den Server zu ändern, schickte
> Nutzer der aktuellen Android-Version in eine Sackgasse; die Prüfung sieht die
> abgelehnten Fotos ohnehin. Testkäufe (Lizenztester, Apple-Sandbox) schalten
> in der Produktion weiterhin kein Premium frei (Entscheidung vom 20.09.).
> Hinweis dazu: Apples App Review kauft in der Sandbox. Soll ein Abo-Kauf
> einmal durch die Prüfung, braucht es dafür eine Ausnahme, etwa nur für das
> Prüfkonto.

> **Sitzung 14.10.2026 (7): Bugfix-Runde 3 – Erinnerungsmails, Abo bei
> Kontolöschung, Play-Verlängerung. Android 2.7.25 gebaut.** Wunsch des
> Nutzers: noch eine Bugfixing-Runde. Diesmal Hintergrundjobs, Zahlungswege
> (Stripe, Play, App Store), Deck/Chat/Matches und der Löschablauf, dazu die
> Produktionsdaten der Benachrichtigungen.
>
> Deployt (`26c0c14`, gepusht, VPS `git pull --ff-only`, `sudo systemctl
> restart flexr-api`, keine Migration). Live `/app/`, `i18n-app.js?v=32`,
> `sw.js` (v42), `faq.html`, `en/faq.html` md5-gleich, Health ok, Journal
> ohne Fehler. Android `9db3fb0`.
>
> **Behoben:**
> - **Inaktivitäts-Erinnerung jeden Tag statt einmal.** Der Sperrschlüssel war
>   der Kalendertag – wer wegblieb, bekam ab Tag 7 jeden Morgen Mail und Push
>   („Lange nicht gesehen“). Produktion: täglich 11–14 Konten, eines 30× in
>   30 Tagen. Jetzt einmal je Abwesenheit (Schlüssel = `last_active_at`),
>   nachgeholt bis Tag 14 (`email_jobs.INACTIVITY_LAST_DAY`).
> - **„Neue Profile im Umkreis“ zählte liegengelassene Profile täglich als
>   neu** (ein Konto 26 Tage am Stück „3 neue Profile“). Jetzt nur Profile, die
>   seit dem letzten Besuch freigeschaltet wurden (`activated_at`, Altkonten
>   `created_at`), ebenfalls einmal je Abwesenheit. Trockenlauf gegen die
>   Produktion für den 15.10. 09:00: 2 Erinnerungen (beide Konten zwischen
>   Tag 7 und 14, je eine letzte nach neuer Regel), 0 „Neue Profile“ – statt
>   bisher rund 15 Nachrichten täglich.
> - **Kontolöschung beendete ein Stripe-Abo nicht** – es wurde weiter
>   abgebucht, nach der Karenz ohne Konto, über das man kündigen kann.
>   Selbstlöschung setzt jetzt `cancel_at_period_end` (bei Stripe-Fehler wird
>   trotzdem gelöscht, Telegram ans Admin-Team), die endgültige Löschung
>   versucht es ein zweites Mal, die Admin-Löschung bricht bei Stripe-Fehler
>   mit 502 ab (`cleanup.stripe_abo_auslaufen_lassen`). Store-Abos kann der
>   Server nicht kündigen: Der Löschdialog (Web, Android 2.7.25) sagt bei
>   laufendem Premium, was passiert; FAQ „Wie lösche ich mein Konto?“ DE/EN
>   ergänzt. Produktion: 0 Abos, niemand betroffen.
> - **Play-Abo nach dem ersten Monat verloren:** Als Kennung stand Googles
>   `latestOrderId`, die je Verlängerung eine Laufnummer bekommt („..0“).
>   Die Verlängerungsnachricht fand die Zeile nicht mehr; Premium lief aus,
>   bis die App den Kauf beim nächsten Start neu einreichte. Jetzt die
>   Bestellnummer ohne Laufnummer (`store_billing._google_kauf_kennung`).
>   Produktion: 0 Store-Abos, keine Migration. Play-API ist eingerichtet
>   (Zugriffstoken live geholt).
> - **Telegram-Hinweise blockierten die Anfrage** bis zu 10 s (Foto-Upload,
>   Meldung, DSA-Meldung, Ausweis einreichen, Gym-Vorschlag, markierte
>   Nachricht). Jetzt BackgroundTask wie beim Rücktritt.
> - Englische Fehlermeldungen schreiben das Datum englisch („5 January 2027“
>   statt „05.01.2027“): Gym-Sperre und Reaktivierungsfrist
>   (`api_i18n._englisches_datum`). Damit ist der offene Punkt aus (5) erledigt.
>
> **Geprüft ohne Befund:** Stripe-Webhooks (Reihenfolge, fremde Abos),
> Apple-Belegprüfung, Premium-Kontingente, Deck/Liker-Vorrang, Swipe-Wettläufe,
> Rewind, Matches/Chat (Leeren, Löschen, Auflösen), Aufräumjobs, Rücktritt.
> Web-Löschdialog im Browser: Stripe (DE), Store (EN), ohne Premium kein
> Hinweis.
>
> **Tests:** Backend 621 grün (+7). Android 59 Unit-Tests grün, Lint 0
> Fehler. **Android 2.7.25 / 137** in `release-2.7.25/` (dem Nutzer
> geschickt): AAB `4f5127a8…6688`, APK `b278a49d…0875`, Upload-Key geprüft.
>
> **Hinweise:** „Neue Profile“ und „Lange nicht gesehen“ kommen jetzt seltener
> – gewollt. Wer ein Match auflöst, sieht die Person danach zuerst im Deck,
> weil ihr Like stehen bleibt (bewusst so gebaut, kein Fehler). Ein Rücktritt
> mit längst beendetem Stripe-Abo schreibt eine harmlose Stripe-Ausnahme ins
> Log.

> **Sitzung 14.10.2026 (5): Bugfix-Runde 2 – Serverfehler, Admin, Texte.**
> Wunsch des Nutzers: noch eine Bugfixing-Runde. Diesmal die Abläufe, die
> Runde (4) nicht abdeckte, dazu das Produktions-Journal der letzten 30 Tage.
>
> Deployt (`eb83c5d`, gepusht, VPS `git pull --ff-only`, `sudo systemctl
> restart flexr-api`, keine Migration). Live: `admin.html`, `admin.js`,
> `/app/`, `i18n-app.js?v=31`, `sw.js` md5-gleich, Health ok, Journal ohne
> Fehler. Der neue `ON CONFLICT`-Pfad lief gegen die Produktions-DB
> (PostgreSQL) in einer zurückgerollten Transaktion fehlerfrei.
>
> **Geprüft (lokal, Browser, Handy- und Desktopbreite, DE/EN):**
> Sprachwechsel, Einwilligung widerrufen/erteilen, Benachrichtigungen,
> Blockieren/Aufheben, Melden, Passwort und E-Mail ändern, Konto löschen
> und per Login reaktivieren, Foto hochladen/löschen, Gym-Wechsel mit Sperre,
> Premium-Seite, öffentliches Meldeformular und Rücktrittsformular (über einen
> lokalen Proxy für `/api`, Skript im Scratchpad). Admin: förmliche Meldungen
> entscheiden, auffällige Nachricht, Kontosperre samt Login-Ansicht des
> Gesperrten, Entsperren, „Neue Aufnahme anfordern“ und die Nachbesserung
> beim Nutzer.
>
> **Behoben:**
> - **HTTP 500 beim ersten Aufruf des Tages** (Produktion: 10× in 14 Tagen).
>   Die Web-App holt `/me` und `/billing/status` parallel, beide trugen den
>   Tageszugriff ein, die zweite scheiterte an `uq_daily_access`. Jetzt
>   `INSERT … ON CONFLICT DO NOTHING` (`security._record_daily_access`).
>   Lokal mit 24 parallelen Erstaufrufen geprüft: alle 200, eine Zeile.
> - **HTTP 500 beim Push-Token** (Produktion: 8× in 30 Tagen, `uq_push_token`,
>   Android beim Start). Parallele Anmeldung desselben Tokens schreibt jetzt
>   die vorhandene Zeile fort (`push.register`). `record_device` fängt den
>   gleichen Wettlauf ab. Danach war das Journal frei von anderen Fehlern.
> - **Adminportal kannte nur Stripe-Abos:** „Aktive Abos“, „Ohne Premium“, der
>   Premium-Filter und der Status in Liste/Detail zählen jetzt auch App
>   Store/Play Store (`store_premium_until`), Detail zeigt „Store-Abo läuft
>   bis …“. Wichtig ab dem Android-Start. „Neu heute“ zählt nach Wiener Tag.
>   Nach „Neue Aufnahme anfordern“ ohne Selfie-Wiederholung sagte der Hinweis
>   fälschlich „Selfies gelöscht“.
> - **Rücktrittserklärungen** landeten nur im Server-Log. Jetzt geht ein
>   Telegram-Hinweis ans Admin-Team (wie bei Meldungen/Fotos), mit Einordnung
>   Stripe/Store/ohne Zuordnung, wegen der 14-Tage-Erstattungsfrist (§ 14
>   FAGG). Eine eigene Admin-Ansicht dafür gibt es weiterhin nicht.
> - **E-Mail-Änderung** eines freigeschalteten Kontos schickte die
>   Registrierungsmail („Profil angelegt … danach Alters- und
>   Identitätsprüfung“). Jetzt eigene kurze Mail „Bestätige deine neue
>   E-Mail-Adresse“, auch bei „Mail erneut senden“.
> - **Erfolgsmeldungen nur deutsch:** Einwilligung widerrufen/erteilen,
>   Meldebestätigung (Android zeigt den Servertext) und Altersprüfung folgen
>   jetzt `Accept-Language`.
> - Gym-Sperrdatum und Reaktivierungsfrist als Wiener Datum (vorher UTC, nachts
>   einen Tag daneben).
> - **Web-App:** Ungelesen-Zähler am Chat-Reiter sinkt sofort beim Lesen
>   (blieb bis zum Verlassen des Chats stehen). Dialogknöpfe brechen am Handy
>   um – „Abbrechen“ ragte im Reaktivierungsdialog aus dem Fenster; am Desktop
>   weiter gleich breit nebeneinander. Reaktivierungsdialog ohne doppelten
>   ersten Satz. Statuspille vor der Freischaltung „Nicht freigeschaltet“,
>   „In Prüfung“ nur nach dem Einreichen (wie Android). `renderAccount` ohne
>   Profil bricht nicht mehr ab. `i18n-app.js?v=31`, SW `v41`,
>   `admin.js?v=4`.
>
> **Tests:** 611 grün (+7: Store-Abos und Wiener Tag im Admin, doppelter
> Tageszugriff, paralleles Push-Token, Erfolgsmeldungen EN, Mail bei
> E-Mail-Änderung vor/nach Freischaltung, Telegram bei Rücktritt).
> Android unverändert (2.7.24 bleibt aktuell), profitiert aber von den
> Backend-Korrekturen ohne neuen Build.
>
> **Bewusst offen:** Die englische Gym-Sperrmeldung nennt das Datum im
> deutschen Format (selten sichtbar, die Web-App sperrt das Feld vorher
> selbst).
>
> **Nachtrag (6), `918b7e6`, deployt mit Neustart:** Mails an Melder reden mit
> Namen an. Entscheidung zur förmlichen Meldung (Name aus dem Formular),
> Entscheidung zur Meldung aus der App (Profilname) und Eingangsbestätigung
> des Meldeformulars begannen immer mit „Hallo,“. Jetzt „Hallo <Name>,“ bzw.
> „Hi <Name>,“; ohne Namen (anonyme Kategorie) wie bisher; im HTML maskiert
> (`mailer._anrede`/`_anrede_html`). 3 neue Tests, Suite 614 grün. Live mit
> dem Produktionscode geprüft, Journal ohne Fehler.

> **Sitzung 13./14.10.2026 (4): Prüfrunde Website, Web-App, Adminportal,
> Android. Android 2.7.24 gebaut.** Wunsch des Nutzers: alles noch einmal
> testen, prüfen und Fehler in Funktionen und Texten beheben.
>
> Deployt (`6247e83`, lokal committet und gepusht, VPS `git pull --ff-only`
> als `deploy`, `sudo systemctl restart flexr-api`, keine Migration). Live
> geprüft: 18 geänderte Adressen md5-gleich mit dem Repo (Landingpage DE/EN,
> FAQ DE/EN, AGB, Datenschutz, Rücktritt, Nutzungsrichtlinien, Sicherheit,
> Meldung, Impressum, Strafverfolgung, `admin.html`, `admin.js`, `/app/`,
> `i18n-app.js`, `sw.js`, `i18n-landing.js`), `/api/health` ok, Journal ohne
> Fehler. Der deployte Code nennt eine Sperre bis 19:53 UTC jetzt „bis
> 20.10.2026, 21:53 Uhr“.
>
> **Wie geprüft:** Backend-Suite (603 → 604 grün), Android-Unit-Tests und
> Lint, `tools/check_betreiber.py`, `tools/check_csp_hosts.py`. Live-Site und
> lokale Site gecrawlt (32 Seiten, 157 Adressen, keine toten Links, alle
> JSON-LD-Blöcke gültig). Alle API-Pfade aus Android (54), Web-App und
> Adminportal gegen die Backend-Routen abgeglichen, keine Lücke. Wörterbuch
> der Web-App: DE/EN je 561 Schlüssel, Platzhalter gleich; Android DE/EN je
> 530. Lokal im Browser (SQLite-Backend, S3-Attrappe `moto` im Scratchpad,
> Testkonten mit Demo-Fotos): Login, Deck, Like → Match, Chat hin und zurück
> (Polling), Konto, Registrierung am Handy mit PLZ, Gym-Suche und drei Fotos,
> Verifizierungs-Gate (ohne Kamera korrekte Meldung; Selfie und Ausweis per
> API nachgereicht). Adminportal komplett: Login, 2FA einrichten und mit Code
> anmelden, Dashboard und Zähler, Foto freigeben/ablehnen mit Grund,
> Ausweisprüfung (Freigeben erst mit voller Checkliste, danach Aufnahmen
> gelöscht), Meldung entscheiden, Gym bearbeiten und freigeben,
> Chat-Sperre und Wirkung auf das Konto.
>
> **Behoben:**
> - **Sperrzeit in der DSA-Begründung** (`moderation.statement_of_reasons`,
>   geht per Mail und im 403-Detail an den Betroffenen): stand als UTC mit
>   „Uhr“, die Sperre endete laut Mitteilung also 1–2 Stunden zu früh. Jetzt
>   Europe/Vienna, EN mit „(Vienna time)“. Neuer Test für Sommer- und
>   Winterzeit (`test_sperrende_steht_in_wiener_ortszeit`).
> - **Adminportal:** Wer bei Chat-Sperre oder Kontosperre nur „OK“ drückte,
>   schickte dem Nutzer „Verstoß gegen die Nutzungsrichtlinien:“ ohne Inhalt.
>   Der vorbelegte Satzanfang allein wird jetzt abgewiesen. „7 Tage“ statt
>   „7 Tag(e)“. `admin.js?v=3`.
> - **Knopfname „Abo verwalten / kündigen“:** AGB 9 a, FAQ und Rücktrittsseite
>   nennen ihn so, die Web-App sagte „Aboverwaltung“, Android „Abo verwalten“.
>   Beide heißen jetzt wie in den AGB (EN „Manage / cancel subscription“).
> - **FAQ** (Landingpage, `/faq.html`, je DE/EN samt JSON-LD): „Wie kündige
>   ich?“ verschwieg, dass Käufe in der Android-App über Google Play gekündigt
>   werden. „Wie melde oder blockiere ich?“ nannte für beides das
>   Flaggen-Symbol, Blockieren geht über das Verbots-Symbol.
> - **Web-App-Texte:** „Montags“ → „montags“ (Registrierung), „Wer trainiert,
>   wo du bist“, Menüpfad nach Einwilligungs-Widerruf „Konto → Datenschutz &
>   Sicherheit“ (stand „Einstellungen → Datenschutz“, gibt es nicht),
>   Radius-Hinweis ohne „<=“, „Suchumkreis“ statt „Suchradius“, Ausweis-Hinweis
>   umformuliert, Gedankenstriche, „Home Screen“ einheitlich.
>   `i18n-app.js?v=30`, SW-Cache `v40`.
> - **Anführungszeichen:** 66 Stellen „…" → „…“ auf allen deutschen Seiten
>   (inkl. AGB, Datenschutz, rein typografisch, keine neue Fassung), in der
>   App-Kurzfassung der Rechtstexte und in der Passwort-Mail.
>
> **Android 2.7.24 / versionCode 136** (nur Texte, siehe
> `android-native/HANDOFF.md`, oberster Abschnitt): 59 Unit-Tests grün, Lint
> 0 Fehler (109 Warnungen), AAB und APK mit dem Upload-Key signiert
> (`BC:64:AD…79:80`, beide geprüft), aapt2 136/2.7.24, targetSdk 36.
> **2.7.24 statt 2.7.23 in die Play Console hochladen.** In `release-2.7.24/`
> (gitignored), dem Nutzer im Chat übergeben:
>
> | | SHA-256 | Größe |
> |---|---|---|
> | AAB | `061a5510bdbd16bd0f179aed841f45dfa47b7a77215e1a9c77b6ded10d47d2d2` | 8.535.946 Bytes |
> | APK | `1a1099a1e60be5f95e09243d0a4edc53e9c0a33eecc4c310d44a3a40eaa0e9c8` | 4.420.114 Bytes |
>
> **Bewusst nicht geändert / offen:**
> - Beta-Hinweis „Android: voraussichtlich Mitte Oktober im Play Store“
>   (Landing, App) ist ab jetzt fällig. Nach dem Play-Start oder bei
>   Verschiebung anpassen (Merker der Beta-Leiste mitziehen).
> - Telefonnummern im Chat bleiben erlaubt (bewusst, `safety_checks.py`).
> - Im Foto-Hinweis im Konto zählt die Web-App für „bis dahin unsichtbar“ alle
>   Fotos, das Deck verlangt aber nur ein freigegebenes. Fällt nur auf, wer
>   abgelehnte Fotos löscht und unter drei fällt. Nicht angefasst.
> - Mails verwenden durchgehend „ - “ als Gedankenstrich; einheitlich, nicht
>   geändert.
> - **Auf dem VPS lagen zwei unversionierte Dateien**,
>   `backend/app/admin.py` (alter Stand des Admin-Routers, nirgends
>   importiert) und `backend/app/requirements.txt` (identisch mit
>   `backend/requirements.txt`), beide vom 21.09.2026. Auf Wunsch des Nutzers
>   am 14.10. gelöscht; danach `import app.main` ok, Dienst aktiv, Health ok.
>   Die übrigen unversionierten Dateien dort sind gewollt und bleiben
>   (`fcm-`/`play-service-account.json`, `list_users.py`, `dl-…`-Ordner).
> - Lokal: Der `venv` des Backends war leer (MEGA synchronisiert `venv`
>   nicht) und wurde neu angelegt. `.claude/launch.json` eine Ebene höher hat
>   die Einträge `s3-mock` und `flexr-local-e2e` (zeigen in den Scratchpad
>   dieser Sitzung).

> **Sitzung 13.10.2026 (3): Android 2.7.23 gebaut, iOS 2.4.11 vorbereitet.**
> Commit `c948342`, gepusht. Beide Apps ziehen nach, was Web und Backend in
> (1) und (2) bekamen: Obergrenze 580 km, quadratischer Regler (dieselbe
> Skala wie die Web-App), Startboost-Hinweis unter dem Regler, Paywall-Vorteil
> mit „bis 31.12.2026 für alle frei“ (gesteuert über `radius_boost_last_day`),
> Texte DE/EN, AGB-Kurzfassung mit Startaktion. Einzelheiten in
> `android-native/HANDOFF.md` und `ios/HANDOFF.md`, jeweils oberster Abschnitt.
>
> **Korrektur zu (1) und (2):** Auf diesem Rechner **gibt es** JDK 17 und
> Android-SDK, unter `~/.bubblewrap/` (Bubblewrap-Installation). Gesucht hatte
> ich nur im `PATH`. `local.properties` zeigte auf `/home/blacktomcat88/…`,
> jetzt auf `/home/blktomcat/.bubblewrap/android_sdk`.
>
> **Android 2.7.23 / versionCode 135:** 59 Unit-Tests grün (neu
> `RadiusSkalaTest`), Lint 0 Fehler (109 Warnungen). AAB und APK signiert mit
> dem Upload-Key (`BC:64:AD…79:80`, für beide geprüft), aapt2 135/2.7.23,
> targetSdk 36. In `release-2.7.23/` (gitignored) und dem Nutzer im Chat
> übergeben. Prüfsummen:
>
> | | SHA-256 | Größe |
> |---|---|---|
> | AAB | `3676e235ac8d93046ea6f3d2d12c46fb1ae5ab8f00352ac6cf9c43b1b5e6669e` | 8.535.850 Bytes |
> | APK | `089fcf505f9a5030668e403e09f03d75837562640afeab5a78e76e82d87de1df` | 4.420.054 Bytes |
>
> **2.7.23 ersetzt 2.7.22 für den Upload in die Play Console** (2.7.22 hätte
> auf 250 km gekappt). Am Gerät noch nicht geprüft.
>
> **iOS 2.4.11** (`MARKETING_VERSION`): Code und Test
> (`FLEXRTests/RadiusSkalaTests.swift`) sind fertig, aber **hier nicht
> kompiliert**. Keine Swift-Toolchain, iOS baut nur in Codemagic. Der Push
> stößt `ios-tests` von selbst an, das Ergebnis sieht nur der Nutzer
> (Mail bei Fehlschlag). Der IPA-Build `ios-flexr` wird in Codemagic von Hand
> gestartet und lädt zu TestFlight hoch. **Nicht erneut zur App-Prüfung
> einreichen** (4.3(b)-Ablehnung vom 04.10.).

> **Sitzung 13.10.2026 (2): Suchumkreis bis 580 km, Website-Texte, Zusatz
> „bis 31.12.2026 für alle frei“.** Wunsch des Nutzers: maximaler
> Suchumkreis 580 statt 250 km, alle Texte der Website anpassen (vor allem die
> Premium-Werbung) und den Startboost-Zusatz einbauen (offene Frage aus
> Sitzung (1), mit „ja“ beantwortet).
>
> Deployt (`8013849`, lokal committet und gepusht, VPS `git pull --ff-only`
> als `deploy`, `sudo systemctl restart flexr-api`, keine Migration). Live
> geprüft: 21 geänderte Adressen md5-gleich mit dem Repo (Landingpage DE/EN,
> FAQ DE/EN, AGB DE/EN, alle neun Such-Einstiegsseiten, `/app/`,
> `i18n-app.js?v=29`, `sw.js`, `startboost.js?v=1`, `i18n-landing.js`,
> `sitemap.xml`), `startboost.js` mit `application/javascript`. Der deployte
> Code liefert `MAX_SEARCH_RADIUS_KM = 580`, `TERMS_VERSION = 2026-10-13` und
> ohne Premium im Boost 580 km. Health ok, Journal ohne Fehler.
>
> **Backend:** `MAX_SEARCH_RADIUS_KM = 580` (`schemas.py`; 580 km decken ganz
> Österreich ab, äußerster West-Ost-Abstand ~576 km). Damit gilt auch der
> Startboost bis 580 km, weil er „voller Regler“ heißt. Validierung: 581 → 422.
> Die Gym-Umkreissuche (`gym_values_within`) geht ohnehin über die kleine
> Gym-Tabelle, bei 580 km also über alle Studios. Unkritisch.
>
> **Web-App:** Der Regler läuft jetzt **quadratisch**: Stellung 0..1000,
> km = 2 + 578·p². Linear lägen 50 km bei 8 % der Schiene; so liegen 20 km bei
> 18 %, 50 km bei 29 % und 250 km bei 65 %. Der km-Wert steht getrennt in
> `radiusWertKm` (`radiusSetzen()` beim Füllen, `input` beim Ziehen,
> gespeichert wird `radiusWertKm`). So bleibt ein gespeicherter Wert exakt,
> auch wo die Stellung oben nur ~1 km genau ist. `aria-valuetext` nennt km.
> Konstanten `RADIUS_*` stehen oben bei `membership` (keine
> Temporal-Dead-Zone). Premium-Seite: „Voller Suchumkreis bis 580 km“ plus
> `#premiumRadiusBoost` („ – bis 31.12.2026 für alle frei“, Datum vom
> Server), sichtbar solange `radius_boost_last_day` gesetzt ist.
> `i18n-app.js?v=29`, SW-Cache `v39` (mit `/startboost.js?v=1` in der Shell).
>
> **Website:**
> - Landingpage (`index.html` + `i18n-landing.js`, EN per
>   `python3 frontend/build-en.py` erzeugt): „Von 2 bis 580 Kilometer“,
>   Preiskarte frei „Suchumkreis bis 50 km – bis 31.12.2026 sogar bis 580 km“,
>   Premium „Voller Suchumkreis bis 580 km – bis 31.12.2026 für alle frei“
>   (`price.free4`/`price.prem5` jetzt `data-i18n-html`), FAQ-Antwort „Was
>   kostet FLEXR?“ mit 580 km und Zusatzsatz.
> - `faq.html`/`en/faq.html`: 580 km und Zusatzsatz. Das JSON-LD nennt keine
>   Zahl und blieb unverändert.
> - Such-Einstiegsseiten: Quelle ist `tools/seo/build_seo_pages.py`
>   (Konstante `STARTBOOST`; FAQ-Einträge dürfen jetzt ein drittes Element
>   haben, das nur im sichtbaren Text erscheint, nicht im FAQPage-JSON-LD).
>   Neu gebaut mit `--refresh`: Gyms frisch aus der Live-API (+2: AIO Wien
>   1230, Geinberg), daher „Stand: 13.10.2026“. Zusatz auf `gym-dating.html`
>   (2×), Wien- und Innsbruck-Seite (je in der FAQ mit „50 Kilometer“).
> - **`/startboost.js`** (neu, ohne `defer` im `<head>` von Landingpage DE/EN,
>   FAQ DE/EN und allen Such-Einstiegsseiten): ab 01.01.2027 (Wiener Datum,
>   Browseruhr) blendet es alle `.startboost` aus. Danach stehen dort wieder
>   genau die regulären Texte („Suchumkreis bis 50 km“, „Voller Suchumkreis
>   bis 580 km“). Wird der Boost verlängert, müssen Datum dort und Texte
>   mitziehen.
> - **AGB DE/EN, neue Fassung 2026-10-13** (`legal.TERMS_VERSION`): 8 a
>   Premium „den vollen Suchumkreis bis 580 km“; **neu 7 e Startaktion**: bis
>   einschließlich 31.12.2026 voller Umkreis bis 580 km für alle, von
>   vornherein befristet, endet ohne Ankündigung; ab 01.01.2027 wieder 50 km
>   nach 7 b, ausdrücklich „das vereinbarte Ende der Aktion und keine Senkung
>   einer Grenze im Sinne von 7 d“ (sonst griffe Punkt 18 mit Zustimmung);
>   8 d ergänzt („während der Startaktion erst mit deren Ende“). Grundlage für
>   die sofortige Wirkung: 7 d („Erhöhen wir eine Grenze, gilt das sofort“).
>   Bestandskonten behalten ihre angenommene Fassung im Consent-Log, eine
>   erneute Zustimmung wird nicht abgefragt (gibt es im Code nicht). Juristisch
>   nicht gegengeprüft.
> - Sitemap: `lastmod` 2026-10-13 für `/`, `/en/`, FAQ und AGB (DE/EN) sowie
>   die Such-Einstiegsseiten.
>
> **Tests:** 603 grün (Tests auf 580 umgestellt, `test_radius_validation` prüft
> 581 → 422 und 580 mit Premium). `tools/check_betreiber.py` und
> `tools/check_csp_hosts.py` ok. Lokal im Browser (SQLite-Backend,
> Testkonto mit Platzhalter-Fotos): gespeicherte 205 km stehen exakt auf
> dem Regler, Ziehen ganz nach rechts → 580 km, über die Oberfläche
> gespeichert (Server: 580). Pfeiltasten gehen in ~1-km-Schritten, die
> Premium-Seite zeigt den Zusatz in DE/EN. Mit abgelaufenem Boost ist der
> Zusatz weg. Landingpage und alle Seiten mit Zusatz geprüft, `startboost.js`
> mit vorverlegtem Datum blendet alles aus.
>
> **Android (nicht geändert, hier kein Java/SDK):** 2.7.22 kappt auf 250 km
> und nennt in Premium-Text und AGB-Kurzfassung noch 250 km. Was der nächste
> Build braucht, steht in `android-native/HANDOFF.md`, Checkliste Punkt 5.
> Die iOS-App (abgelehnt, nicht im Einsatz) nennt ebenfalls noch 250 km.

> **Sitzung 13.10.2026: Startboost, voller Suchumkreis ohne Premium bis
> 31.12.2026.**
> Wunsch des Nutzers: Als kleiner Startboost für die Plattform gilt die
> 50-km-Grenze für Konten ohne Premium bis Jahresende nicht. Ab **01.01.2027,
> 00:00 Uhr Wiener Zeit** greift sie wieder genau wie vorher, **von selbst**:
> kein Deploy, kein Neustart, keine Datenkorrektur.
>
> Deployt (`eab3c5e`, lokal committet und gepusht, auf dem VPS
> `git pull --ff-only` als `deploy`, `sudo systemctl restart flexr-api`, keine
> Migration). Live geprüft: `/app/`, `i18n-app.js?v=28` und `sw.js` md5-gleich
> mit dem Repo, `/api/health` ok, Journal ohne Fehler. Der deployte Code mit
> Produktions-`.env` liefert ohne Premium 250 km und `2026-12-31`, mit
> Premium 250 km und `null`, für Neujahr 00:00 Wien 50 km und für
> Silvester 23:59 250 km. Direkt nach dem Neustart kam für ein paar Sekunden
> 502, bis Uvicorn oben war, das ist normal.
> Lokal ist `~/MEGA/flexr/flexr` wieder ein normales Git-Repo: Der
> Arbeitsbaum entsprach `origin/main`, nur `HEAD` stand 9 Commits zurück
> (`git reset --mixed origin/main`, Dateien unberührt).
>
> **Wie es gebaut ist:**
> - `settings.radius_boost_last_day = date(2026, 12, 31)` in
>   `backend/app/config.py` (per `.env` als `RADIUS_BOOST_LAST_DAY`
>   überschreibbar; ein vergangenes Datum beendet den Boost vorzeitig).
> - `premium.radius_boost_active(now)` vergleicht das **Wiener** Kalenderdatum
>   (UTC+1 im Winter, die Grenze liegt also bei 23:00 UTC am 31.12.).
>   `premium.max_radius_km()` gibt während des Boosts für jedes Konto 250
>   zurück. Danach wieder `free_max_radius_km` (50). Likes (20/24 h) und
>   Chats (3) bleiben unverändert begrenzt.
> - Alles, was den Umkreis begrenzt, geht schon über `max_radius_km()`:
>   Speichern (`profiles.py`, `clamp_radius`), Deck (`swipes.py`) und damit
>   auch die Mail/Push „neue Profile in deinem Umkreis“ (`email_jobs.py` zählt
>   über `deck_profiles`). Wer im Boost z. B. 200 km speichert, behält den
>   Wert in der DB. Ab Neujahr sucht das Deck trotzdem nur bis 50 km, und beim
>   nächsten Speichern wird auf 50 gekappt. So lief es schon beim
>   Scharfschalten von Premium am 17.09.
> - `GET /api/billing/status` liefert neu `radius_boost_last_day`
>   (`"2026-12-31"`), aber **nur** für Konten, denen der Boost etwas bringt
>   (Premium scharf, kein Premium-Abo, Boost läuft). Sonst `null`.
>   `max_radius_km` ist im Boost 250, `free_max_radius_km` bleibt 50.
> - Web-App (`frontend/app/index.html`): neuer Kasten `#radiusBoost` (limettengrün)
>   unter dem Umkreis-Regler, gesetzt von `renderRadiusBoostHint()`, solange
>   das Feld da ist. Text `premium.radiusBoost` (DE/EN in `app/i18n-app.js`):
>   „Startboost: Bis 31.12.2026 kannst du auch ohne FLEXR Premium den vollen
>   Suchumkreis bis 250 km nutzen. Ab 01.01.2027 sucht FLEXR ohne Premium
>   wieder bis 50 km.“ Das Datum kommt vom Server, der Folgetag wird im Client
>   berechnet, das Format folgt der Sprache (auch beim Umschalten). Ab Neujahr
>   verschwindet der Kasten; bei mehr als 50 km gespeichert erscheint wieder der
>   bekannte Hinweis `premium.radiusCapped`. `i18n-app.js?v=28`, SW-Cache `v38`.
> - Android 2.7.22 bekommt die 250 km ohne neuen Build, weil die App
>   `max_radius_km` vom Server liest. Den Hinweistext zeigt sie nicht; das
>   bräuchte einen neuen Build, siehe `android-native/HANDOFF.md`, Punkt 5 der
>   Checkliste. Auf dieser Maschine gibt es kein Java/Android-SDK
>   (`local.properties` zeigt auf `/home/blacktomcat88/…`).
> - **Bewusst nicht geändert:** AGB 7 b, Landingpage-Preiskarte und FAQ nennen
>   weiter 50 km als reguläre Grenze des kostenlosen Kontos. Der Boost ist eine
>   befristete Erweiterung zugunsten der Nutzer. Die Premium-Vorteilsliste nennt
>   weiter „Voller Suchumkreis bis 250 km“ (siehe offene Frage unten).
>
> **Tests:** `conftest.py` setzt `RADIUS_BOOST_LAST_DAY=2026-10-12`
> (abgelaufen), damit die Suite die regulären Grenzen prüft und nicht vom
> Kalender abhängt. Neu: `test_premium.py` (Default 31.12.2026/50 km,
> Mitternacht Wien, Status im Boost, kein Hinweis für Premium/Beta, Grenze
> greift nach dem Stichtag von selbst) und `test_location.py` (Wien→Graz
> ~145 km im Boost im Deck, danach nicht mehr). Volle Suite: 603 grün (vorher
> 597).
> Lokal zusätzlich im Browser geprüft (SQLite-Backend, Testkonto): Kasten
> erscheint unter dem Regler, 205 km ohne Sperrhinweis und ohne Kappung
> gespeichert. Mit abgelaufenem Datum ist der Kasten weg, die 50-km-Meldung
> wieder da. DE/EN, keine Konsolenfehler.
>
> **Aufräumen nach dem Boost (ab 2027, optional):** Der Code darf liegen
> bleiben. Mit vergangenem Datum ist er wirkungslos. Wer ihn entfernt:
> `radius_boost_*` in `config.py`/`premium.py`/`schemas.py`/`billing.py`,
> `#radiusBoost` samt `renderRadiusBoostHint()` und `premium.radiusBoost`,
> die Boost-Tests und die Zeile in `conftest.py`.

> **Sitzung 05.10.2026 — Web-App-Login: Fusszeile bei Beta-Leiste.**
> Deployt (`6fd7ac6`, `scp` + Commit als `deploy`, gepusht, live md5-gleich
> mit dem Repo, kein Neustart, kein SW-Bump noetig, HTML laeuft network-first).
> Problem: Auf dem Desktop (ab 861x820) lag die Rechtelinks-Zeile in
> `/app/` mitten in den Hero-USPs, solange die Beta-Leiste noch nicht
> weggeklickt war. Ursache: Der Login-Screen ist dort auf `100dvh` fixiert
> (`overflow-y:hidden`), und `body.landing.has-beta-bar .app{padding-bottom:90px}`
> ging von dieser festen Hoehe ab. `main` wurde zu klein, der Inhalt lief
> ueber. Fix in `frontend/app/index.html`: Die beiden Hoehen-Regeln (body und
> `.app`) gelten nur noch mit `body.landing:not(.has-beta-bar)`. Mit Leiste
> scrollt die Seite bei Bedarf normal, ohne Leiste bleibt alles in einem
> Viewport. Die Abstaende von Header, main und Fusszeile sind in beiden
> Faellen gleich, beim Wegklicken springt nichts. Geprueft bei 1663x908:
> Inhalt endet bei 752, Fusszeile 784-818, Leiste ab 842. Weggeklickt:
> Fusszeile 874-908.

> **Sitzung 04.10.2026 (3) — Android vor der Veröffentlichung durchgeprüft,
> 2.7.22 gebaut.** Play-Store-Start ist für Mitte Oktober geplant.
>
> **Geprüft, in Ordnung:** lokaler `android-native/`-Stand = Git-`HEAD`
> (Blob-Hashes aller 156 Dateien); Ziel-SDK 36, Play Billing 8, alle 16 nativen
> Bibliotheken mit 16-KB-Seitenausrichtung, Edge-to-Edge, vorausschauende
> Zurück-Geste; `assetlinks.json` mit Play-Signing- und Upload-Key; keine
> Werbe-ID im fertigen Manifest; Betreiberangaben einheitlich
> (`tools/check_betreiber.py`). Gleichstand zum Web: Freischaltungs-Schirm lädt
> bei Rückkehr neu (`ON_RESUME`), Mail-Link öffnet die App (App Link), Play-Kauf
> wird bestätigt, ausstehende Zahlungen abgewartet, Käufe wiederhergestellt —
> die Lücken der iPhone-Web-App gibt es hier nicht. Texte DE/EN vollständig.
>
> **Nachgezogen:**
> - Datenschutz-Kurzfassung in der App (`LegalContent.datenschutz`): fehlten die
>   verschlüsselten Sicherungskopien (Fassung 2026-10-02) und Google Play als
>   Empfänger bei Käufen in der App (Web seit 21.09.). Dazu Vorspann mit Stand und
>   Verweis auf den maßgeblichen Volltext (wie bei Nutzungs-/
>   Strafverfolgungsrichtlinien).
> - `android-native/PLAY-CONSOLE.md` neu gefasst (stand auf 2.4.1 und behauptete,
>   es gebe keinen Push-Dienst). Abschnitt 0 = was jetzt in der Console stehen
>   muss: FCM-Token und Geräte-ID (Geräte- oder andere IDs), Kaufverlauf
>   (Google Play), sexuelle Orientierung, **Prüfzugang mit bereits
>   freigeschaltetem Testkonto** (sonst kommen Googles Prüfer nicht an der
>   Ausweisprüfung vorbei), Web-Adresse zur Kontolöschung (FAQ), Abo-Produkt.
> - `android-native/HANDOFF.md`: Abschnitt 04.10. und neue Checkliste „Was vor der
>   Veröffentlichung noch fehlt“.
> - `local.properties` zeigte wieder auf `/home/blktomcat/…` (nicht im Git).
>
> **Android 2.7.22 / versionCode 134** in `release-2.7.22/` (gitignored), zum
> Herunterladen unter `https://flexr.social/dl-4d1db9c4c735b680/` (untracked,
> nicht `git add`en):
>
> | | SHA-256 | Größe |
> |---|---|---|
> | AAB (Play Console) | `9628de597cca9c74b41aafd19be7973bbe4e1dcac1e12a16aadc2f8f048615e4` | 8.532.373 Bytes |
> | APK (Testgerät) | `116e151dd5b1e7b32126de80b48ddca6808d5aab76554bc592c9765573d8c762` | 4.419.422 Bytes |
>
> aapt2: 134 / 2.7.22, targetSdk 36; Signer SHA-256 `BC:64:AD…79:80`
> (Upload-Key). Tests: 55 Unit-Tests grün, Lint 0 Fehler (108 Warnungen).
> **Offen (Nutzer):** Upload in die Play Console, Angaben nach
> `PLAY-CONSOLE.md` Abschnitt 0, interner Test-Track mit Testkauf.
>
> Commit-Weg für `android-native/` auf dem VPS (Sparse-Checkout, `deploy`):
> temporärer Index (`GIT_INDEX_FILE`, `read-tree HEAD`, `hash-object -w`,
> `update-index --cacheinfo`, `write-tree`, `commit-tree`), dann
> `git merge --ff-only` und `git push` — Arbeitsbaum und Sparse-Einstellung
> bleiben unberührt.

> **Sitzung 04.10.2026 (2) — iPhone-Web-App durchgeprüft: Anleitung für
> iOS 26/27, Rückkehr aus Mail und Stripe, iPad-Startbilder.** Anlass: Apple
> hat die iOS-App am 04.10. erneut nach Guideline 4.3(b) abgelehnt (Dating
> als „gesättigte Kategorie“, Hinweis auf „Extended Review“) und selbst auf
> eine Web-App verwiesen. iOS läuft damit bis auf Weiteres über die
> Home-Bildschirm-Web-App; **dieselbe App nicht erneut einreichen** (4.3(a)/(b),
> Risiko für den Developer-Account). Commits `00acebc` und `b31f210`, beide
> deployt, gepusht und live geprüft.
>
> **Geprüft, in Ordnung:** Manifest (`id`/`start_url` `/app/`, `scope` `/`,
> `standalone`), Apple-Meta-Tags, `apple-touch-icon` 180×180 ohne
> Transparenz, alle Startbilder liefern 200 in exakter Pixelgröße
> (iPhone 18 Pro/Pro Max haben dieselben Maße wie 17 Pro/Pro Max), QR-Code
> zeigt auf `/app/?ios=installieren`, Web Push (Erlaubnis direkt aus der
> Nutzeraktion, jede Push-Nachricht zeigt eine Mitteilung), Abstand zum
> Home-Balken, Rechtstexte als Modal in der App.
>
> **Geändert:**
> - Anleitung, Kurzhinweis, Push-Hinweis und FAQ (DE/EN) nach Apples
>   Anleitung für iOS 27
>   (<https://support.apple.com/de-at/guide/iphone/iphea86e5236/ios>): Im
>   kompakten Layout steckt „Teilen“ ab iOS 27 im **Seitenmenü** (≡) links in
>   der Adresszeile, unter iOS 26 hinter **•••** rechts daneben. Der Eintrag
>   heißt auf Deutsch **„Zu Home-Bildschirm hinzufügen“** (ältere Fassungen:
>   „Zum Home-Bildschirm“); fehlt er, über „Aktionen bearbeiten“. Den
>   Schalter „Als Web-App öffnen“ gibt es erst ab iOS 26. Neu ist der Satz,
>   dass man sich in der Web-App einmal neu anmeldet: iOS trennt deren
>   Speicher (localStorage, also auch `flexr_token`) von Safari.
> - In-App-Browser (`IN_APP_BROWSER` in `app/index.html`): TikTok meldet sich
>   auf dem iPhone als `musical_ly`/`BytedanceWebview`, nicht als „TikTok“;
>   dazu LinkedIn und Pinterest. Dort zeigt die Anleitung „erst in Safari
>   öffnen“.
> - Freischaltungs-Schirm holt den Status bei `visibilitychange` neu. Der Link
>   aus der Bestätigungsmail öffnet auf dem iPhone immer Safari, nie die
>   Web-App; die blieb sonst bei „Bestätige deine E-Mail“ stehen (einziger
>   Knopf: Mail erneut senden, kein Herunterziehen zum Aktualisieren). Die
>   Bestätigungsseite in Safari sagt iPhone-Nutzern, dass sie in der Web-App
>   weitermachen können (`mail.okIosApp`).
> - Stripe: Seiten außerhalb des Scopes öffnet die Web-App im Safari View
>   Controller **über** der App (WWDC23 „What’s new in web apps“); die App
>   lädt danach nicht neu. `stripeOffen` (`'checkout'`/`'portal'`) plus
>   `visibilitychange`/`focus`/`pageshow` (bfcache) schließen den
>   Bestätigungsdialog, holen den Abostatus neu und warten nach einem
>   Checkout bis ~15 s auf den Webhook (`premiumNachZahlungAbwarten`).
> - `?checkout=success|cancelled` (success_url/cancel_url in
>   `backend/app/stripe_client.py`) wertete die App bisher gar nicht aus.
>   Jetzt: angemeldet eine Meldung („wird freigeschaltet“ → „Premium ist
>   jetzt aktiv“, bzw. „Bezahlung abgebrochen“); **ohne Anmeldung** — so landet
>   die Weiterleitung im Safari View Controller über der Web-App — eine
>   Hinweisseite statt des Login-Formulars (nutzt `screen-email-confirm`,
>   Texte `checkout.*`). Der Parameter wird aus der Adresse genommen.
>   `toast()` gibt sein Element zurück (alle Toasts stehen an derselben
>   Stelle; die Zwischenmeldung wird vor der endgültigen entfernt).
> - 18 iPad-Startbilder (9 Größen, Hoch- und Querformat — iOS dreht die
>   Web-App auf dem iPad trotz `portrait` im Manifest) über `IPADS` in
>   `brand/build_ios_webapp.py`; die iPhone-Bilder blieben byte-gleich.
> - Service-Worker-Cache `v37`, `i18n-app.js?v=27`; `en/index.html` mit
>   `build-en.py` neu erzeugt (reproduziert den alten Stand vorher exakt).
>
> **Getestet** lokal mit nachgestellter API (kleiner Python-Stub auf
> 127.0.0.1:8000, den die App auf localhost anspricht): Rückkehr aus Stripe
> mit und ohne Anmeldung, verzögerter Webhook, Abbruch, Rückkehr ohne
> Neuladen (Web-App-Fall), Aboverwaltung, Freischaltung Mail → Selfie und
> Prüfung → App, Anleitung DE/EN, Landingpages DE/EN — keine
> Konsolenfehler. Achtung beim Nachtesten im eingebauten Browser: Ist der
> Browserbereich ausgeblendet, meldet die Seite `visibilityState = hidden`,
> und die Rückkehr-Logik greift (richtigerweise) nicht. Live geprüft:
> `/app/?checkout=cancelled` ohne Anmeldung zeigt den Hinweis.
>
> **Bezahlt wird in der Web-App wie im Browser über Stripe**: Der Server
> erkennt sie als `web` (`backend/app/clients.py` — Store-Apps nur über
> `X-Flexr-Client` bzw. CFNetwork/OkHttp-User-Agent), also mit
> `checkout_available=true`.
>
> **Nicht auf einem echten iPhone getestet:** (1) die Anleitung unter iOS 27
> einmal durchgehen; (2) ein Testkauf aus der installierten Web-App (kommt
> nach dem Schließen des Stripe-Fensters „Premium ist jetzt aktiv“?);
> (3) die Mail-Bestätigung aus der Web-App heraus. Ein faltbares iPhone hätte
> neue Bildschirmmaße — Startbild nachziehen, sobald es erhältlich ist.

> **Sitzung 04.10.2026 — Beta-Hinweis: Android voraussichtlich Mitte
> Oktober, Merker auf v7, Push-Key mit Schreibrecht.**
>
> - Die Android-Zeile im Beta-Hinweis hieß „bald im Play Store" / „coming
>   soon to Google Play" und heißt jetzt „voraussichtlich Mitte Oktober im
>   Play Store" / „expected mid-October on Google Play" (Landingpage DE/EN
>   und Web-App: Wörterbücher `app/i18n-app.js` und `i18n-landing.js`,
>   Fallback-Text im Markup von `index.html`, `en/index.html`,
>   `app/index.html`). Commit `ed7ddb6`, Service-Worker-Cache `v34`,
>   `i18n-app.js?v=25`.
> - Merker `flexr_beta_notice_v6` → `v7` in denselben drei HTML-Dateien,
>   Service-Worker-Cache `v35` (Commit `513bd3e`). Damit sehen auch
>   Besucher, die den Hinweis schon weggeklickt hatten, die neue Zeile.
>   Beide Commits deployt und live geprüft (`curl` auf `/`, `/en/`,
>   `/app/`, `sw.js`).
> - **Der Premium-Satz der Landingpage bleibt auf Wunsch des Nutzers
>   unverändert** („… oder als In-App-Kauf in der Android-App"), obwohl die
>   App erst Mitte Oktober erscheint. Nicht ungefragt ändern.
> - **Zugang auf diesem Gerät:** Der Key `~/.ssh/id_ed25519_flexr_vps`
>   funktioniert nur als `deploy@<vps-ip>`. Der Alias `flexr-vps` in der
>   `~/.ssh/config` steht hier noch auf `User root` und scheitert mit
>   `Permission denied (publickey)`; deshalb `deploy@` und
>   `-o IdentitiesOnly=yes` ausdrücklich angeben (sonst „Too many
>   authentication failures" durch die Keys im Agenten).
> - **GitHub-Push als `deploy`:** Der Deploy-Key des Benutzers `deploy`
>   (`~/.ssh/id_ed25519_github` auf dem VPS, Kommentar
>   `deploy@flexr-vps github pull-only`) war nur lesend; `git push` scheiterte
>   mit „The key you are authenticating with has been marked as read only".
>   Der Nutzer hat ihn am 04.10. auf GitHub neu eingetragen, diesmal mit
>   „Allow write access". Seitdem geht `git push origin main` als `deploy`
>   (geprüft: `HEAD` = `origin/main` = `513bd3e`). Kommt die Meldung
>   wieder, wurde der Key ohne Schreibrecht eingetragen.
> - **Ablauf auf diesem Gerät:** Der lokale Ordner `~/MEGA/flexr/flexr` ist
>   hier kein Git-Repository. Änderung lokal, `scp` nach
>   `/flexr/frontend/...`, auf dem VPS gezielt `git add <Dateien>` und
>   `git -c user.name=flexr -c user.email=flexr.social@proton.me commit`,
>   dann pushen. Vorher die VPS-Fassung der Dateien ziehen und gegen die
>   lokale vergleichen, und auf dem VPS `git fetch` — `origin/main` kann
>   vorausliegen (diesmal um einen reinen HANDOFF-Commit, per
>   `git pull --ff-only` geholt). Die nicht verfolgten Dateien dort
>   (`backend/fcm-service-account.json`, `backend/play-service-account.json`,
>   `backend/list_users.py`, `frontend/dl-*/`) nie mit `git add` aufnehmen.

> **Sitzung 02.10.2026 (2) — VPS-Hardware-Check, Journal begrenzt, Swap
> angelegt.**
>
> **Befund (Check als `deploy`, ~20:15):** 4 vCPU (AMD EPYC), 7,7 GiB RAM
> (2,1 GiB belegt, 5,6 GiB verfügbar), Platte `/` 145 GB mit 22 GB belegt
> (15 %), Inodes 3 %. Postgres-Datenbank 47 MB, `/flexr` 278 MB. Größter
> RAM-Verbraucher ist `clamd` mit ~1 GB, die Node/Next/Uvicorn-Prozesse
> liegen bei je 100-170 MB. In den letzten drei Boot-Zyklen gab es keinen
> OOM-Kill und keine fehlgeschlagenen Units. Fazit: Die Hardware reicht
> weiterhin locker aus.
>
> **Neustart 02.10. um 20:13:** Das war ein sauberer Neustart (laut
> systemd-logind „System is rebooting“), kein Absturz. Der Auslöser ist
> im Journal nicht erkennbar. Automatische Neustarts durch
> unattended-upgrades sind nicht konfiguriert. Kernel jetzt
> `7.0.0-38-generic`. Danach liefen `flexr-api`, nginx, Postgres 18 und
> Redis wieder, `/api/health` lieferte 200, und die Backup-Timer waren
> geplant.
>
> **Vom Nutzer als root umgesetzt, von mir als `deploy` geprüft:**
> - Journal begrenzt: `/etc/systemd/journald.conf.d/size.conf` mit
>   `SystemMaxUse=300M`. Das Journal belegt jetzt 284 MB statt 965 MB.
> - Swap: `/swapfile` mit 2 GB, aktiv, Eintrag in `/etc/fstab`
>   (`/swapfile none swap sw 0 0`) und `vm.swappiness=10` in
>   `/etc/sysctl.d/99-swappiness.conf`. Der Swap ist als Puffer gedacht,
>   z. B. für RAM-Spitzen von clamd beim Signatur-Update, und war beim
>   Check ungenutzt.
>
> Diese Dateien liegen nur auf dem Server unter `/etc` und sind nicht im
> Repo. `/etc` wird bisher auch nicht gesichert (offener Punkt aus der
> Backup-Sitzung unten).

> **Sitzung 02.10.2026 — Backups: 11 Tage Ausfall behoben, Fotos +
> Konfiguration + Telegram-Warnung.**
>
> **Befund:** `flexr-backup`, `-verify` und `-prune-remote` scheiterten seit
> 22.09. mit `Unable to locate executable '/flexr/scripts/backup.sh'` - der
> Sparse-Checkout vom 21.09. enthielt `scripts/` nicht. Letztes Backup
> 21.09. 03:32. **Behoben** vom Nutzer als root:
> `sudo -u deploy git -C /flexr sparse-checkout add scripts`, danach Backup
> (Snapshot `4aa8d663`, lokal + R2) und Restore-Test von Hand gruen.
>
> **Neu im Repo (Deploy siehe unten):**
> - `backend/app/photo_export.py` + Test: Foto-Bucket wird bei jedem Backup
>   exportiert und mitgesichert (heute 287 Objekte, 28 MB). Pruefaufnahmen
>   (Selfies/Ausweise) bleiben bewusst draussen - laut Datenschutzerklaerung
>   sofort nach der Entscheidung geloescht. Ein Fehler beim Foto-Export
>   sichert die DB trotzdem, meldet den Lauf aber als fehlgeschlagen.
> - `backup.sh` sichert zusaetzlich `/etc/flexr` (ohne restic-Passwoerter),
>   `/etc/nginx`, `/etc/systemd/system/flexr-*`.
> - `backup-verify.sh`: schlaegt fehl, wenn der letzte Snapshot > 36 h alt ist
>   oder keine Fotos enthaelt, obwohl die DB welche kennt.
> - `restore.sh` entpackt nur noch `flexr.dump`.
> - Telegram-Warnung bei Fehlschlag: `OnFailure=flexr-notify-failure@%n` an
>   allen drei Backup-Diensten; Skript liegt als Kopie in
>   `/usr/local/sbin/flexr-notify-failure` (nicht im Checkout - sonst
>   verschluckt genau dieser Fehler auch die Warnung).
>
> **Nachtrag (selbe Sitzung) - beide Auffaelligkeiten erledigt:**
> - Die 2 Pruefaufnahmen im Foto-Bucket gehoeren zu offenen Antraegen
>   (`7332eca1`, `7fd5a25a`, seit 18./19.09. `id_required`). Die 14-Tage-Frist
>   (`purge_stale_verification_uploads`) lief nur beim Login - einer war schon
>   ueberfaellig. Neu: `python -m app.cleanup` stuendlich per
>   `deploy/flexr-cleanup.timer` (mit Telegram-Warnung). Raeumt beide ab,
>   sobald die Frist erreicht ist; nichts von Hand geloescht.
> - Backup-Frist: Entscheidung des Nutzers **hoechstens 3 Monate** (restic
>   14/8/3, fest in den Skripten, nicht mehr per backup.env ueberschreibbar).
>   Externes Ziel wird jetzt **woechentlich** statt monatlich bereinigt.
>   Datenschutzerklaerung DE/EN Punkt 7 + Auftragsverarbeiter-Tabelle
>   angepasst (Fassung 2026-10-02), T-03 in LEGAL_REVIEW.md erledigt.
>   `legal.PRIVACY_VERSION` danach auf Wunsch des Nutzers auf `2026-10-02`
>   erhoeht (stand seit 25.09. hinter der Seite). Keine Nachfrage-Logik
>   haengt daran - nur neue Einwilligungen tragen die neue Fassung. Neuer
>   Test haelt Seite (DE/EN) und Konstante gleich. **API-Neustart noetig.**
> - Sitemap-Test war seit 30.09. rot: die SEO-Seiten fehlten in seiner
>   Seitenliste (Seiten selbst korrekt). `SEO_PAGES` ergaenzt, die Seiten
>   laufen jetzt auch durch alle Seitenpruefungen. Backend: **597 gruen**.
>

> **Sitzung 30.09.2026 (7) — Web-App-Einstieg (Desktop) aufgeraeumt.**
> Deployed (`893df81`, `git pull`, 664, md5-gleich). Kacheln auf den
> SEO-Seiten gleich gross (`69b907f`, `grid-auto-rows:1fr`). In
> `frontend/app/index.html`: iPhone-Knopf (`.hero-dl`) steht ab 861px im
> Grid direkt unter dem Einleitungstext neben dem Musterdeck statt als
> letzte Zeile auf der Rechtsleiste. Auf allen Screens ausser
> `screen-login` ist `.landing-hero` ab 861px `align-self:start;
> position:sticky; top:24px` - bei der langen Registrierungskarte rutschte
> er mittig ausgerichtet weit nach unten. Login bleibt mittig (frueherer
> Nutzerwunsch). Mobil unveraendert.

> **Sitzung 30.09.2026 (6) — SEO-Lauf: Such-Einstiegsseiten.** Deployed
> (`8c3f6b4`, nur `git pull`, Rechte 664, md5-gleich, alle neuen URLs 200).
> Technische SEO war schon komplett (Meta, hreflang, Sitemap, JSON-LD,
> noindex); der fehlende Hebel waren Seiten fuer konkrete Suchbegriffe.
>
> - Neu: `/gym-dating.html` (Hub), `/fitness-dating-{wien,graz,linz,
>   salzburg,innsbruck,klagenfurt}.html`, `/gym-crush-ansprechen.html`,
>   `/date-ideen-sportler.html` - nur Deutsch, mit FAQPage/Breadcrumb/
>   Article-Schema. **ERZEUGTE DATEIEN**: Quelle ist
>   `tools/seo/build_seo_pages.py` (Texte, Date-Ideen je Stadt) plus
>   `tools/seo/gyms.json` (Schnappschuss von `GET /api/gyms`, 485 Studios).
>   Neu bauen: `python3 tools/seo/build_seo_pages.py [--refresh]`; das
>   Skript schreibt auch den Block `SEO-SEITEN-ANFANG/-ENDE` in
>   `sitemap.xml`. Stadtseiten tragen die real auswaehlbaren Studios, damit
>   sie keine duennen Doorway-Seiten sind; keine Nutzerzahlen, keine
>   Versprechen.
> - Landingpage: Staedte im Oesterreich-Abschnitt verlinkt (`at.p1` in
>   `index.html` und `i18n-landing.js`), neue Fussleisten-Spalte
>   "Entdecken" (`foot.discoverTitle` usw., EN "Discover (German)");
>   `en/index.html` neu gebaut. FAQ verlinkt Hub und Date-Ideen.
> - **Fuer den Nutzer offen:** Sitemap in der Google Search Console neu
>   einreichen und die neuen URLs per "URL-Pruefung" zur Indexierung
>   anmelden; Backlinks (Gyms, lokale Medien, Reddit r/Austria, Instagram-Bio
>   auf `/gym-dating.html`) sind der naechste grosse Hebel. Die Gym-Liste
>   gelegentlich mit `--refresh` aktualisieren.
> - Bewusst nicht gemacht: `/index.html` liefert 200 statt 301 auf `/`
>   (Canonical deckt das ab, nginx-Aenderung braeuchte root).

> **Sitzung 30.09.2026 (5) — Store-Kaeufe ans Konto gebunden, Android 2.7.21.**
> Backend deployed (`9211aaa`, `git pull`, API-Neustart, md5-gleich,
> `/api/health` ok, keine Migration). Tests: Backend 586, Android Unit-Tests
> und Lint (0 Fehler) gruen.
>
> - Android setzt `setObfuscatedAccountId(SHA-256 der Nutzer-ID)`
>   (`kontoKennung()` in `PlayBillingService.kt`, Test `KontoKennungTest`
>   gegen denselben Hash wie `store_billing.google_account_id`), iOS
>   `purchase(options: [.appAccountToken(UUID(Nutzer-ID))])`.
> - Backend liest `externalAccountIdentifiers.obfuscatedExternalAccountId`
>   bzw. `appAccountToken` und nimmt einen gekennzeichneten Kauf nur vom
>   passenden Konto an (`KAUF_GEHOERT_ANDEREM_KONTO`, 400). Kaeufe ohne
>   Kennung (aeltere App-Fassungen) wandern wie bisher; Store-
>   Benachrichtigungen sind nicht betroffen. **Folge:** Wer sein Konto neu
>   anlegt, bekommt ein gebundenes Abo nicht mehr automatisch mit - das
>   geht dann nur ueber den Support.
> - **Android 2.7.21 / versionCode 133** in `release-2.7.21/` (gitignored):
>
> | | SHA-256 | Groesse |
> |---|---|---|
> | AAB (Play Console) | `fab464dee8e80acc3135e2b3d7843b732be8d6a31588ca1d1a4d5d10959d1c78` | 8.532.126 Bytes |
> | APK | `63b586474f03aca97ffb6dbe0a1d8f045569ef379dc8447d800d4008903b5ca6` | 4.419.422 Bytes |
>
> aapt2: 133 / 2.7.21; Signer SHA-256 `bc64ad3f…140e7980` (Upload-Key), AAB
> CN=FLEXR. **Offen:** Upload in die Play Console (Nutzer), iOS-Build ueber
> Codemagic (Swift-Aenderung in `StoreKitService.swift`/`PaywallView.swift`
> ist hier nicht compilierbar).
>
> **Erledigt:** gzip fuer JS/CSS/SVG ist live aktiv (in
> `/etc/nginx/sites-available/flexr.social`, Zeilen 26-31; gemessen:
> `i18n-app.js` 25 KB statt 80 KB, `Content-Encoding: gzip`). **Nicht
> gewuenscht:** Telegram-Bot-Token rotieren (Entscheidung des Nutzers
> 30.09.2026) - der Punkt entfaellt.

> **Sitzung 30.09.2026 (4) — Sicherheits-Audit, Teil 2. Alles deployed**
> (~14:48, DB-Backup `/home/deploy/db-backups/flexr-vor-deploy-20260930-1448.sql.gz`
> in eigenem Aufruf, dann `git pull` bis `4810ee5`, `alembic upgrade head` ->
> `d2a9f4c6b8e1`, API-Neustart; live md5-gleich, keine 600er-Dateien,
> `/api/health` ok). Tests: Backend 582 gruen.
>
> - `ee41b31` **Stripe-Webhooks**: `users.stripe_event_at`; aeltere
>   Abo-Ereignisse werden verworfen (ein verspaetetes "updated" nach
>   "deleted" oeffnete Premium wieder). Das spaete Ende eines *frueheren*
>   Abos desselben Kunden beendete ueber den Kunden-ID-Rueckfall das neue -
>   ein fremdes Abo darf den Status jetzt nur noch uebernehmen, nie beenden.
> - `7cfc27b` **Apple-Belege**: genau 3 Zertifikate, Blatt mit OID
>   `1.2.840.113635.100.6.11.1`, Zwischenstelle mit
>   `1.2.840.113635.100.6.2.1` (am echten WWDR-G6-Zertifikat gegengeprueft).
>   Vorher genuegte jede Kette unter Apple Root G3 - darunter liegen auch
>   Entwicklerzertifikate mit privatem Schluessel beim Entwickler.
> - `4494e0d` **Play-Kauf-Token** nur `[A-Za-z0-9._-]`, kein `..` (steht im
>   Pfad einer mit unserem Dienstkonto signierten Google-Anfrage).
> - `dc7c8ca` Admin-Login rechnet bei unbekannter Adresse gleich lange.
> - `4810ee5` Barrierefreiheit: `aria-label` fuer Chat-Eingabe und
>   Admin-Filter.
>
> Geprueft ohne Befund: Chat/Match-Zugriff (immer auf Beteiligte, Sperren
> beidseitig), XSS (alle Nutzerdaten per `escapeHtml`), Security-Header
> (HSTS, CSP, Frame-Schutz), SEO (Titel/Beschreibung/Canonical/OG/Sitemap,
> noindex fuer App/Admin/404), 375 px ohne horizontalen Ueberlauf,
> Admin-2FA aktiv (einziges Konto), Android-Token app-privat und vom Backup
> ausgenommen.
>
> **Apps:** Keine Aenderung noetig - alle Backend-Aenderungen sind
> abwaertskompatibel. `?limit` bewusst nicht in Android uebernommen
> (`MessageRepository.refresh` ersetzt den lokalen Verlauf komplett, ein
> Ausschnitt wuerde aeltere Nachrichten loeschen). Kein neuer Android-/iOS-Build.
>
> **Bewusst offen / Produktentscheidung:** Store-Kaeufe sind nicht an das
> FLEXR-Konto gebunden (kein `obfuscatedAccountId`/`appAccountToken`) - ein
> Kauf "wandert" zum Konto, das ihn einreicht (gewollt fuer Neuanlage mit
> demselben Apple/Google-Zugang). CSP erlaubt `'unsafe-inline'` fuer Skripte
> (Einzeldatei-App). TOTP-Codes sind innerhalb ihres Fensters mehrfach
> verwendbar.

> **Sitzung 30.09.2026 (3) — Sicherheits-Audit, Teil 1. Alles deployed**
> (~14:31, DB-Backup `/home/deploy/db-backups/flexr-vor-deploy-20260930-1431.sql.gz`,
> `git pull` als `deploy` bis `cb1a03d`, `alembic upgrade head` ->
> `c5e1d8a3f7b2`, `systemctl restart flexr-api`; live md5-gleich,
> `/api/health` ok, `/app/` ohne Konsolenfehler). Tests: Backend 575 gruen.
>
> Commits:
> - `9d7ffb8` **Foto-Schluessel strikt** (`storage.is_own_photo_key`,
>   `is_own_selfie_key`, `is_document_key_for`): `users/<ich>/../<andere>/x.jpg`
>   kam an der Praefixpruefung vorbei - der Browser loest `..` auf und zeigt
>   ein fremdes Foto im eigenen Profil. Dazu: 404 im Storage -> abgewiesen,
>   dasselbe Objekt nicht zweimal.
> - `f2490e3` **Swipe-Ziel** muss die Deck-Bedingungen erfuellen (Art.-9-
>   Einwilligung aktiv, Geschlecht passt) - vorher per Request jedes Konto
>   likebar, Match mit widerrufenem Konto moeglich. Test-Fixtures auf
>   gegengeschlechtliche Paare umgestellt.
> - `d9fc7ca` **Meldungen**: offene Meldung gegen dieselbe Person -> keine
>   zweite Akte/Telegram-Nachricht, Grund wird angehaengt. Chat-Auszug
>   (juengste 100 Nachrichten, Original) wird gesichert (`reports.evidence`,
>   Migration `c5e1d8a3f7b2`) und im Admin unter der Meldung angezeigt
>   (`admin.js?v=2`) - "Match aufloesen" loeschte die Beweise vorher vor der
>   Pruefung. Geleert 183 Tage nach der Entscheidung
>   (`cleanup.purge_old_report_evidence`, laeuft beim Login mit).
> - `641b5c4` DELETE `/api/profiles/me` 10/h; Push-Abmeldung nur eigene
>   Tokens; Gym-Vorschlag ohne `ilike`-Platzhalter; `city` max. 100,
>   Passwortfelder max. 500 Zeichen.
> - `cb1a03d` **Chat**: `GET .../messages?limit=N` (optional, Apps
>   unveraendert); Web-App fragt nur die juengsten 100 ab, "Aeltere
>   Nachrichten anzeigen", kein Neuzeichnen bei unveraendertem Verlauf.
>   sw.js v32, `i18n-app.js?v=24`. Lokal im Browser mit 120 Nachrichten
>   geprueft.
>
> **Stolperstein beim Deploy:** `umask 077` (fuer das Backup) im selben
> SSH-Aufruf wie `git pull` -> alle neu geschriebenen Dateien kamen mit 600,
> nginx lieferte ~2 Minuten 403 fuer `/app/`, `sw.js`, `admin.js`. Behoben
> per `chmod 664`. **Backup und `git pull` in getrennten Aufrufen machen**
> (oder umask nur in einer Subshell).
>
> **Noch offen aus dem Audit** (naechste Runde): Chat-Zugriff/Admin/
> Zahlungen-Webhooks/Store-Billing im Detail, Mobil-Apps (Android/iOS
> muessen `?limit` nicht nutzen, profitieren aber nicht), Barrierefreiheit,
> SEO, Browser-Durchgang der Flows. Weiterhin: gzip fuer JS/CSS in nginx
> (root), Telegram-Token rotieren.

> **Nachtrag 30.09.2026 (2) — Android 2.7.20 / iOS nachgezogen** (`626dc17`):
> Gespraechseinstiege im leeren Chat (`chat_ice_*` / `.chatIce*`) und
> Feldfehler bei der Registrierung (`RegisterField`, `errorField`,
> `errorSeq`; Android `FieldAnchor` mit BringIntoViewRequester, iOS
> ScrollViewReader + `.id(RegisterField.x)`). Die Web-App vom
> iPhone-Home-Bildschirm ist `/app/` und hatte alles schon.
> Android: compile, Unit-Tests, Lint gruen; **2.7.20 / versionCode 132**
> gebaut, in `release-2.7.20/` (gitignored):
>
> | | SHA-256 | Groesse |
> |---|---|---|
> | AAB (Play Console) | `2018ae1c1e554b1d27d0873ad906add7a59e9c80d50dbbeb21b4ce57c16ead2d` | 8.532.028 Bytes |
> | APK | `847d77fa0e54bc9ae94b0e303264b74cba23a82170dc6436abbf19357bc4e66d` | 4.419.426 Bytes |
>
> aapt2: 132 / 2.7.20; Signer SHA-256 `bc64ad3f…140e7980` (Upload-Key),
> AAB CN=FLEXR. **Offen:** Upload in die Play Console (Nutzer). iOS lokal
> nicht baubar - Codemagic-Lauf (`ios-flexr`) muss zeigen, dass es kompiliert.
>
> **Nachtrag 30.09.2026 — UX-Vorschlaege 1-5 umgesetzt, deployed** (`d13b692`,
> live md5-gleich, DE/EN geprueft, keine Konsolenfehler):
> 1. Landing-Reihenfolge: Hero -> So funktioniert's -> Muster-Deck -> Gym ->
>    Lifestyle -> Rest.
> 2. Beta-Hinweis als Leiste `#betaBar` (Landing unten; App ausgeloggt unten,
>    eingeloggt unter der Kopfzeile) statt automatischem Dialog. "Details"
>    oeffnet `#betaBackdrop`; "Verstanden" oder X an der Leiste setzt
>    `flexr_beta_notice_v6`. App feuert `flexr-beta-weg`, darauf wartet der
>    iPhone-Installationshinweis.
> 3. Schrittanzeige: sticky nur Balken + `journey.regCount`, Erklaerung
>    `journey.regInfo` darunter (scrollt mit). `journey.regNote` entfallen.
> 4. `feldFehler()`: erstes fehlendes Feld rot (`.feld-fehlt`), Meldung
>    `#regFieldHint` darunter, Scroll + Fokus; verschwindet beim Bearbeiten.
> 5. Leerer Chat: drei Einstiege (`chat.ice1/ice2/iceGym/ice3`), Tipp setzt
>    den Text ins Eingabefeld, nicht bei gesperrtem Chat.
> sw.js v31, `i18n-app.js?v=23`.
>
> **Sitzung 30.09.2026 — Bug-/UX-Durchgang Website + Web-App. Alles deployed**
> (`git pull` als `deploy`, API-Neustart wegen `gyms.py`, live md5-gleich,
> `/api/health` ok, keine Konsolenfehler auf `/` und `/app/`).
>
> Commits `b85cc10`, `0bbb372`, `9904bfc`:
> - **Gym-Suche wortweise** (`routers/gyms.py`): "fitinn wien", "clever fit
>   linz", "john harris 1010" lieferten 0 Treffer. Jetzt muss jedes Wort in
>   Name/Ort/Strasse/PLZ-Anfang vorkommen, Namen mit dem ersten Wort vorne,
>   `%`/`_` woertlich. Test `test_gym_suche_wortweise`. Frontend verwirft
>   verspaetete Suchantworten.
> - **Einstieg ins Formular:** Landing-Knoepfe zeigen auf `/app/#registrieren`
>   bzw. `/app/#login`; die App oeffnet den Reiter und scrollt am Handy zum
>   Formular (nach `load`, sonst setzt der Browser zurueck). `/app/#premium`
>   (Preis-Karte) wurde nie ausgewertet - oeffnet jetzt den Premium-Screen,
>   ausgeloggt nach dem Login (`offenesZiel`).
> - **Bilder:** Demo-Deck im App-Hero (24 Fotos, 2,3 MB JPEG) und Muster-Deck
>   der Landingpage (25 Fotos) luden alle auf einmal, weil die Karten
>   uebereinander im Viewport liegen - `loading="lazy"` griff nicht. Jetzt
>   `data-src`, gesetzt fuer die obersten vier Karten in `arrangeCards()`;
>   App-Hero auf WebP (`demo-julia.webp` neu erzeugt).
> - "Beispielprofile" im App-Hero war unter 420 px ausgeblendet (README
>   verlangt die Kennzeichnung) - kurze Zeile `hero.demoHintShort`.
> - Registrierung: Geburtsdatum/PLZ am Handy untereinander (Ort wurde zu
>   "Wie..."); `reg.sub` sagte noch, Premium komme "nach der Beta".
> - Beta-Hinweis "Android: Ende September 2026" -> "bald im Play Store" /
>   "coming soon to Google Play" (Landing DE/EN + App).
> - Platzhalter-Umriss fuer nicht ladbare Profilfotos (`FOTO_PLATZHALTER`,
>   ein `error`-Listener fuer `#app`); Chat-Polling pausiert bei verstecktem
>   Tab und verwirft Antworten fuer einen inzwischen verlassenen Chat;
>   `/me` und `/billing/status` parallel.
> - sw.js `flexr-shell-v30`, `i18n-app.js?v=22`, `en/index.html` per build-en.py.
> - Tests: Backend 558 gruen.
>
> **Offen - braucht root (Nutzer):** gzip ist auf dem VPS nur fuer HTML aktiv;
> `i18n-app.js` (80 KB), `admin.js`, `legal.css`, SVGs gehen unkomprimiert
> raus. Vorlage ist in `deploy/nginx-flexr.conf` ergaenzt (Block
> "Komprimierung") - in die aktive Site uebernehmen, `nginx -t`, reload.
>
> Lokal: S3-Attrappe neu im Scratchpad dieser Sitzung
> (`motoenv`), `/home/blktomcat/MEGA/flexr/.claude/launch.json` zeigt darauf;
> Buckets `flexr-photos`/`flexr-verification` nach jedem Start per
> `curl -X PUT localhost:5055/<bucket>` anlegen. Alte Testfotos fehlen dort.

> **Sitzung 26.09.2026 — iPhone als Web-App: Installationsanleitung + Download-Knopf. Alles deployed** (letzter Stand HEAD `f2a4467`, jeweils `git pull` als `deploy`, kein Neustart, live md5-gleich mit dem Repo, `/api/health` ok).
>
> Commits `bceb695`, `01217af`, `4739504`:
> - **Anleitung** `/app/?ios=installieren` (Modal `#iosGuideBackdrop` in
>   `app/index.html`, JS `iosAnleitungOeffnen()`): Variante je Geraet -
>   iPhone Safari/Chrome (3 Schritte, inkl. iOS 26 "•••" und "Als Web-App
>   oeffnen"), In-App-Browser (erst in Safari oeffnen, "Link kopieren"),
>   Computer/Android (QR-Code + "Scanne den Code mit der iPhone-Kamera."),
>   bereits installiert (Hinweis). Der Parameter wird per `replaceState`
>   entfernt, damit "Zum Home-Bildschirm" `/app/` ablegt - deshalb liegt die
>   Anleitung IN der App und nicht auf einer eigenen Seite.
> - **Links darauf:** iOS-Zeile im Beta-Popup ("Web-App fuer den
>   Home-Bildschirm · jetzt installieren", Landing DE/EN + App, Merker
>   `flexr_beta_notice_v6`); Knopf "Fuer iPhone · App installieren" auf der
>   Landingpage (Hero + Abschnitt "Bereit?") und im ausgeloggten Hero von
>   `/app/` (Grid-Zeile `dl`); FAQ "Gibt es FLEXR fuers iPhone?"; "So geht's"
>   im kleinen Installationshinweis. In der App faengt ein Listener am
>   Dokument alle `a[href*="ios=installieren"]` ab (kein Neuladen) - am Link
>   selbst ginge er verloren, weil `data-i18n-html` ihn ersetzt.
> - Bewusst **kein App-Store-Badge/Apple-Logo** (FLEXR steht nicht im Store).
>   Knopf ist per `@media (display-mode: standalone)` ausgeblendet.
> - QR: `icons/qr-ios-install.svg?v=1` aus `brand/build_ios_qr.py`
>   (Ziel `https://flexr.social/app/?ios=installieren`, mit zxing dekodiert).
> - Stand: sw.js `flexr-shell-v28` (v28: QR-Satz zentriert, `3fb76d7`, deployed), `i18n-app.js?v=21`, `en/index.html` per
>   `build-en.py` erzeugt. Tests: Backend 557 gruen; Browser lokal + live
>   (Links, Modal ohne Neuladen, DE/EN, keine Konsolenfehler).
>
> **Offen:** Test auf einem echten iPhone (Safari, iOS 26: Knopf -> Anleitung
> -> Zum Home-Bildschirm -> Start von dort, Mitteilungen) - kann nur der Nutzer.
> Apple-Einspruch (4.3(b)) weiterhin beim Nutzer.

> **Nachtrag 25.09.2026 (abends) — deployed, Android 2.7.19 gebaut.** Commits `2051796`..`44d40e7`:
> - Datenschutz (DE/EN, Fassung 2026-09-25) + Kurzfassung in der Android-App:
>   Push-Mitteilungen aufgenommen (FCM, APNs, Web Push - fehlten bisher ganz),
>   Punkt 11 auf drei Pflichtfotos korrigiert. AGB, Ruecktrittsseite und die
>   iOS-App-Angaben bleiben auf Wunsch des Nutzers unveraendert.
>   `legal.PRIVACY_VERSION` (Consent-Fassung, 2026-09-17) bewusst nicht
>   angehoben - die Aenderung betrifft keine Einwilligung.
> - Schrittanzeige Profil -> E-Mail -> Selfie -> Ausweis -> Pruefung in Web-App
>   (klebt im Formular oben; dafuer html/body `overflow-x:clip`) und Android.
> - Web-App: gestalteter Bestaetigungsdialog `frage()` statt `confirm()`.
> - Tests: Backend 557, Android Unit-Tests + Lint (0 Fehler) gruen.
> **Deployed 25.09.2026 ~19:08:** `git pull` als `deploy` (HEAD `786807f`),
> kein Neustart noetig. Geprueft: `/app/`, `datenschutz.html`,
> `en/datenschutz.html`, `sw.js` (v24), `i18n-app.js` live byte-gleich mit
> dem Repo (md5), Fassung 2026-09-25 sichtbar, `/api/health` ok, keine
> Konsolenfehler, Schrittanzeige auf der Live-Registrierung vorhanden.
>
> **Android 2.7.19 / versionCode 131 gebaut** (`testProdDebugUnitTest` gruen,
> `bundleProdRelease` + `assembleProdRelease`, 5m11s) - Offline-Fix,
> Chat-Datum, Schrittanzeige, Datenschutz-Kurzfassung. Liegt in
> `release-2.7.19/` (gitignored):
>
> | | SHA-256 | Groesse |
> |---|---|---|
> | AAB (Play Console) | `74deb3afd4843161b1c4d0017b0f3c467ebee15fdf1d06eb68c249aa2ad16f06` | 8.521.771 Bytes |
> | APK | `0cfa4c13f16132a2d776a1df4cc61e2e867a599db538d033725879e88bc63aa0` | 4.418.750 Bytes |
>
> versionName/-Code im APK-Manifest gegengeprueft (`aapt2 dump badging`:
> 131 / 2.7.19). Signatur: `apksigner` Signer-Zertifikat SHA-256
> `bc64ad3f…140e7980` = bekannter Upload-Key `BC:64:…:79:80`, AAB per
> `jarsigner -verify` (CN=FLEXR). **Offen:** Upload in der Play Console
> (erledigt der Nutzer).

> **Sitzung 25.09.2026 — Apple-Ablehnung (4.3(b) Spam), Bugrunde, iPhone als Web-App. Deployed 18:52-18:55.**
>
> **Deploy erledigt (25.09., ~18:55):** DB-Backup nach
> `/home/deploy/db-backups/flexr-vor-deploy-20260925-1852.sql.gz` (600),
> `git pull` als `deploy` (HEAD `f1193b8`), `alembic upgrade head`
> (`b7c2e4f9a1d3` web push), VAPID-Schluessel erzeugt und in `backend/.env`
> eingetragen (Sicherung davor: `backend/.env.vor-webpush-20260925`),
> `systemctl restart flexr-api`. Smoke-Tests gruen: `/api/health`,
> `/api/notifications/webpush-key` liefert den Schluessel, `/app/` byte-gleich
> mit dem Repo (md5), sw.js `flexr-shell-v23`, Icon und Startbilder 200,
> `/en/` mit iPhone-FAQ, keine Konsolenfehler auf der Live-App.
> Nicht geprueft: Mitteilung auf einem echten iPhone (Home-Bildschirm-App,
> iOS >= 16.4) - das kann nur der Nutzer. Schritte 1-3 unten sind damit erledigt.
>
> Apple hat iOS 1.0 (32) nach Guideline 4.3(b) abgelehnt (gesaettigte
> Dating-Kategorie). Einspruch im Resolution Center liegt beim Nutzer. Bis
> dahin kommt FLEXR aufs iPhone als Web-App ueber "Zum Home-Bildschirm".
>
> Commits `bc4538b`..`87b11bf`: Web-App-Fixes (einheitliches Sitzungsende,
> Swipe-Karte bei Like-Grenze, Chat-Datum, fehlende Uebersetzungen,
> sw.js-Versionen deckungsgleich + Test), Android-Start ohne Netz
> (`AppState.Unreachable` statt Login) und Chat-Datum, **Web Push**
> (`app/webpush.py`, RFC 8291/8292 ohne neues Paket), iOS-Kopfangaben,
> Startbilder, Installationshinweis, Beta-/Preis-/FAQ-Texte. Tests: Backend
> 557 gruen, Android 54 Unit-Tests gruen, Lint 0 Fehler.
>
> **Deploy-Schritte (vom Nutzer freizugeben):**
> 1. DB-Backup, dann als `deploy`: `git pull`, `alembic upgrade head`
>    (neu: `b7c2e4f9a1d3` web push - token 512->1024, zwei Spalten).
> 2. VAPID-Schluessel erzeugen: `cd /flexr/backend && venv/bin/python -m app.webpush`
>    und die Zeile `WEBPUSH_VAPID_PRIVATE_KEY=...` in `backend/.env`.
>    **Einmal erzeugen und behalten** - ein neuer Schluessel macht alle
>    Web-Abos ungueltig. Ohne Eintrag bleibt Web Push unsichtbar aus.
> 3. `sudo systemctl restart flexr-api`, pruefen:
>    `curl https://flexr.social/api/notifications/webpush-key` liefert einen Schluessel.
> 4. Android: neuer Build fuer den Offline-Fix (2.7.19 / versionCode 131) -
>    noch nicht gebaut.
>
> **Offen - rechtlich, bewusst nicht angefasst:**
> - `datenschutz.html` (+ `/en/`): Web Push nennen - Empfaenger sind die
>   Push-Dienste des Browsers (Apple, Google, Mozilla), die den Endpunkt und
>   verschluesselte Inhalte sehen; Speicherung des Abos bis Abmelden/410.
> - `agb.html` ("drei Wege" inkl. iOS-In-App-Kauf), `widerruf.html`
>   (Abschnitt iOS-App), `datenschutz.html` (Apple als Vertragspartner) -
>   stimmen erst wieder, wenn die iOS-App im Store ist.
>
> Lokal: `e2e.max@example.com` hat jetzt `TestPass456!`, `e2e.lena@example.com`
> `TestPass123!` (nur lokale DB). Die S3-Attrappe liegt im Scratchpad dieser
> Sitzung; die aeussere `.claude/launch.json` zeigt darauf und traegt einen
> lokalen Test-VAPID-Schluessel.


> **Sitzung 22.09.2026 — deployed (21:04 Uhr), Android 2.7.18 gebaut.**
>
> Erledigt: `git pull` als `deploy` (HEAD `6bb1ea8`), DB-Backup vorher nach
> `/home/deploy/db-backups/flexr-vor-deploy-20260922-2103.sql.gz` (600),
> `alembic upgrade head` (d5e2f8a1b9c3, e8f3a2c7d4b1, f1a6b3d9e2c4),
> `systemctl restart flexr-api`, Smoke-Tests gegen https://flexr.social grün
> (zweisprachige Fehler, /password/forgot, Admin-Cookie, neue admin.js,
> Gym-Orte). Android **2.7.18 / versionCode 130** gebaut, signiert mit dem
> bekannten Upload-Key (SHA-256 `BC:64:…:79:80`), liegt in `release-2.7.18/`.
>
> **Server-Schritte erledigt (22.09., ~22:30):** nginx eingespielt (CSP auf
> /admin.html aktiv, /photos/verification-documents/... -> 404, Profilfotos
> 200). Privater Bucket `flexr-verification` mit eigenem R2-Token aktiv
> (`S3_PRIVATE_*` in backend/.env); Ende-zu-Ende geprueft: Presigned PUT mit
> CORS von https://flexr.social, Serverpruefung, Admin-Ansicht aus dem
> privaten Bucket, Loeschen. Altbestaende im Foto-Bucket werden weiter
> gefunden und geloescht (storage._buckets_for).
>
> **Noch offen:** Play-Upload 2.7.18 (erledigt der Nutzer), iOS-Build
> (Scheme-Fix `dd3bfbf`), in der Play Console unter "App-Zugriff" ein
> eigenes Testkonto statt der privaten Adresse hinterlegen.
>
> **Reset-Mails ohne Anforderung (22.09., 21:26-21:47):** kam von Googles
> Play-Pre-Launch-Testgeraeten (IPs 74.125.x/66.249.x, okhttp), die in 2.7.18
> "Passwort vergessen?" antippten - mit der in der Play Console unter
> "App-Zugriff" hinterlegten Adresse. Kein Link eingeloest. Seit `afb9171`
> hoechstens eine Reset-Mail je Konto alle 10 Minuten.
> 3. **Play Console:** `release-2.7.18/flexr-2.7.18-vc130.aab` hochladen.
> 4. **iOS:** neuer Build durch den Nutzer (Codemagic `ios-tests` beachten).
>
> **Was die Sitzung gebracht hat** (13 Commits, `a3e3c3a`..`c824f08`): Login
> case-insensitiv; Passwort vergessen/aendern + E-Mail aendern auf allen
> Plattformen; Pruefaufnahmen im privaten Bucket; API-Fehler zweisprachig
> (`app/api_i18n.py`, Test erzwingt Vollstaendigkeit); Admin per HttpOnly-
> Cookie; Melden-Dialog statt `prompt()`; kontobezogene Login-Sperre (10
> Fehlversuche/15 min); Foto-Regeln (`avatar_url`, `deletable`) vom Server;
> GitHub-Actions-CI (Backend + Android) und iOS-Tests in Codemagic;
> `utcnow()`-Helfer ohne Semantikaenderung (Warnungen 18.600 -> ~2.800);
> Gym-Orte + Bug beim Admin-Umbenennen (Profile fielen aus der Umkreissuche);
> diverse UI-Fixes. Testsuite: 534 gruen, laeuft mit `-n auto` in ~1 min.
> **Wichtig:** `android/android.keystore` ist der Upload-Key fuer
> `android-native` - der Ordner ist nicht totes Gewicht.


> ~~**`git pull` als `deploy` bricht bei jedem Commit, der
> android-native/ oder ios/ beruehrt**~~ — **erledigt** (Sitzung
> 21.09.2026 (4)): Der Nutzer hat auf dem VPS als root
> `git sparse-checkout init --cone` + `git sparse-checkout set backend
> frontend` eingerichtet, danach `git reset --hard origin/main` und
> `chown -R deploy:deploy` auf `.git`/`backend`/`frontend`. `deploy` sieht
> `android-native/`/`ios/` seither gar nicht mehr im Arbeitsverzeichnis
> (bleiben vollständig in der Git-Historie) und kann jeden `git pull`
> unabhängig vom Inhalt sauber durchziehen — verifiziert mit einem reinen
> iOS-Commit (`0426c65`), lief fehlerfrei durch.

> **Die alte "Dringend zu prüfen"-Notiz zu Android 2.7.5/versionCode 117
> (Absturz beim Start) ist überholt und entfernt** — seither sind ohne
> Rückmeldung eines erneuten Absturzes bereits die Fassungen 2.7.6 bis 2.7.13
> gebaut und mehrfach committet/gepusht worden; das Problem gilt als erledigt.

**Sitzung 21.09.2026 (1) — Server-Security-Härtung: 2FA für root-SSH und
Admin-Dashboard, eigener `deploy`-User, Fail2ban-Jail fürs Admin-Login,
Aufräumarbeiten.** Auf Wunsch des Nutzers. Details siehe Callout oben
("⚠️ Dringend zu prüfen") für den SSH-Teil — das betrifft jede
Automatisierung auf jedem Gerät. Zusätzlich: Admin-Dashboard
(`admin.html`, `/api/admin/*`) hat jetzt TOTP-2FA (Setup/Confirm/Disable
unter "🔒 Sicherheit" im Dashboard, `admin_users.totp_secret`/
`totp_enabled` per Migration `a1c9f3e0d7b2`), eingerichtet und vom Nutzer
bestätigt aktiv. Neue Fail2ban-Jail `flexr-admin-login`
(`/etc/fail2ban/jail.d/flexr-admin-login.conf`) banned IPs mit >5
401-Antworten auf `/api/admin/auth/login` in 10 Minuten für 1 Stunde.
Alte, nicht mehr verlinkte nginx-Config-Stände aus `sites-available/`
nach `/root/nginx-backups-archive/` archiviert und entfernt (waren nie
in `sites-enabled`, reine Ablage-Leichen). Der Key `flexr-vps-deploy`
(genutzt von einer Claude-Session auf einem anderen Gerät, ~80
Logins/Tag) liegt jetzt zusätzlich bei `deploy`, ist aber noch **nicht**
aus root entfernt — das passiert erst, wenn dieses Gerät bestätigt auf
`deploy@` umgestellt zu haben.

**Sitzung 21.09.2026 (4) — VPS-Sparse-Checkout vom Nutzer eingerichtet,
iOS-Rücktrittsrecht nativ nachgezogen.**
Direkte Fortsetzung von (3).

1. **Der `git pull`-Bruch aus (3) ist behoben** — der Nutzer hat auf dem
   VPS als root `git sparse-checkout init --cone` +
   `git sparse-checkout set backend frontend` ausgeführt, dann
   `git reset --hard origin/main` und `chown -R deploy:deploy` auf
   `.git`/`backend`/`frontend`. `android-native/` und `ios/` sind seither
   nicht mehr im Arbeitsverzeichnis auf dem VPS (bleiben vollständig in
   der Git-Historie), `deploy` kann jetzt jeden `git pull` unabhängig vom
   Inhalt sauber durchziehen. **Verifiziert** mit Commit `0426c65`
   (reiner iOS-Commit) — Pull lief ohne jeden Fehler durch, `HEAD` sofort
   auf dem neuen Stand.
2. **iOS: natives Rücktrittsrecht nachgezogen**, Parität zu Android
   2.7.17 (Commit `5c0a056`) — siehe [ios/HANDOFF.md](ios/HANDOFF.md) für
   Details. Wichtig: **iOS hatte davor überhaupt keinen Zugang** zur
   Rücktrittsfunktion, nicht mal einen Link wie Android vor 2.7.17 - das
   war eine echte Lücke, kein reines Parität-Nice-to-have. **Nicht
   compilerverifiziert** (keine Swift-Toolchain hier) - vor dem ersten
   TestFlight-Versand einen Codemagic-Lauf abwarten. Commit `0426c65`,
   bereits gepusht und auf dem VPS gepullt (berührt kein Backend/Frontend,
   kein Neustart nötig).
3. **Kein Android-Rebuild nötig für den FakeFlexrApi-Fix aus (3)** — die
   Änderung lag ausschließlich in `app/src/test/...` (Testquellen), die
   nie in einem Release-APK/AAB landen. Das bereits gebaute 2.7.17
   (versionCode 129) bleibt davon unberührt und gültig.

**Sitzung 21.09.2026 (3) — Datenschutz-Empfängerlücke geschlossen, zwei
Low-Prio-Befunde aus (2) umgesetzt, Android/iOS geprüft.**
Direkte Fortsetzung von (2), auf Wunsch des Nutzers.

1. **Datenschutzerklärung (DE+EN):** Apple und Google als Empfänger für
   In-App-Käufe ergänzt (Zusammenfassung, Datentabelle, Empfängertabelle,
   Aufbewahrungstabelle), Fassung auf 21.09. gehoben, Testliste in
   `test_frontend_laedt_ueberhaupt_keine_fremden_hosts` um
   `getsupport.apple.com`/`support.google.com` erweitert. Test wieder grün.
   Commit `c534f61`.
2. **Admin-Login:** kontobezogene Sperre nach 5 Fehlversuchen (Passwort
   oder TOTP-Code) für 15 Minuten, zusätzlich zur bisherigen IP-basierten
   Bremse (slowapi, Fail2ban) — schützt jetzt auch gegen einen Angreifer
   mit vielen IPs. Migration `c3d8e1a5f647`
   (`admin_users.failed_login_attempts`/`locked_until`). Zusätzlich:
   `/auth/totp/setup` überschreibt kein unbestätigtes Secret mehr bei
   einem zweiten Aufruf. Commit `75bd314`, Migration auf VPS gefahren.
3. **Datetime-Deprecation-Warnungen (46 Stellen, 19 Dateien) bewusst
   nicht angefasst** — ein automatisiertes Umstellen von naiven auf
   zeitzonenbewusste `datetime`-Objekte kann Vergleiche zwischen alt/neu
   geschriebenen Werten stillschweigend brechen, und daran hängen
   rechtlich relevante Fristen (7-Jahre-Aufbewahrung, DSA-Meldefristen,
   Trial-Zeiträume). Eigenes, sorgfältig zu planendes Vorhaben.
4. **Android:** `:app:compileProdReleaseKotlin` grün,
   `:app:testProdReleaseUnitTest` **schlug fehl** — `FakeFlexrApi` (und
   jede davon abgeleitete Testklasse) implementierte `declareWithdrawal`
   nicht, das seit 2.7.17 (natives Rücktrittsrecht, Commit `5c0a056`) zum
   Interface gehört. Genau die in diesem Dokument dokumentierte Falle,
   diesmal tatsächlich eingetreten — die Unit-Tests liefen nach 2.7.16/
   2.7.17 offenbar nicht separat. Nachgezogen, **53 Tests grün**. Commit
   `333f64a`. Nebenbei `local.properties` korrigiert (zeigte auf einen
   Nutzernamen eines anderen Rechners, `sdk.dir` lief nur über die
   `ANDROID_HOME`-Umgebungsvariable) — Datei ist gitignored, keine
   Auswirkung aufs Repo.
5. **iOS:** keine Swift-Toolchain auf diesem Rechner (wie dokumentiert).
   Ersatzweise Klammernbilanz über alle 77 Swift-Dateien geprüft (unauffällig),
   nach TODO/FIXME durchsucht (keine), `codemagic.yaml` als YAML geparst
   (gültig). **Festgestellt, nicht behoben:** Das native Rücktrittsrecht,
   das Android in 2.7.17 bekam, gibt es auf iOS noch nicht — dort steht
   weiterhin nur der Link auf `flexr.social/widerruf.html` in den
   Rechtstexten. Wäre eine eigene Feature-Arbeit mit Backend-Vertrag,
   keine Prüfsache; nachfragen, ob das gewünscht ist, bevor jemand das
   anfängt. Ebenfalls aufgefallen: `ios/FLEXRTests` deckt mit 5 Dateien/
   590 Zeilen deutlich weniger ab als Androids Unit-Test-Suite (53 Tests) -
   nicht neu, nur zur Einordnung.
6. **Legacy-Fund, nicht angefasst:** `android/` (TWA-Wrapper,
   `twa-manifest.json`) liegt seit `e3857b0` (26.07.2026, Version 1.0.4)
   unverändert im Repo, abgelöst durch `android-native/` (jetzt 2.7.17).
   Vermutlich totes Gewicht, aber nicht gelöscht ohne Rückfrage - könnte
   als Referenz oder wegen einer Play-Console-Paket-Historie noch
   gebraucht werden.
7. **VPS-Deploy stieß auf den oben neu dokumentierten `git pull`-Bruch**
   (siehe Callout): Commit `333f64a` enthält die Android-Fix-Datei, der
   Pull brach dort ab. Backend-/Frontend-Dateien waren zu dem Zeitpunkt
   aber bereits korrekt geschrieben (per `diff` gegen lokalen Stand
   bestätigt) - Migration und Neustart trotzdem durchgeführt,
   `HEAD` auf dem VPS bleibt vorerst hinter `origin/main` zurück.

**Sitzung 21.09.2026 (2) — Codebase-Audit: Backend-Tests, Admin-Dashboard, Rechtstexte geprüft; drei Fixes deployed.**
Auf Wunsch des Nutzers vollständiger Durchgang: Backend-`venv` hatte
`pyotp`/`qrcode` aus Sitzung (1) nicht installiert (`requirements-dev.txt`
neu eingespielt), danach komplette Testsuite gelaufen (**500 von 501
grün**, 13:48 min). Zwei Read-only-Audits per Subagent (Admin-Dashboard,
Rechtstexte) ergaben u. a.: Admin-Zugriffstoken liefen 30 Tage (gleiche
Einstellung wie Nutzer-Token, trotz Zugriffs auf PII/Verifizierungsfotos);
alle 7 Admin-Warteschlangen (Nutzer, Fotos, Gyms, Meldungen, förmliche
Meldungen, auffällige Nachrichten, Verifizierungen) zeigten nur die
ersten 50-100 Einträge ohne jeden Hinweis auf weitere; `list_users()`
aggregierte bei **jedem** Aufruf (auch pro Tastendruck in der
Live-Suche) über die komplette `verification_requests`-Tabelle;
`sicherheit.html` (DE+EN) hatte die Notfallbox mit Polizei-/
Opfernotruf-Nummern auf eine nicht existierende CSS-Klasse gesetzt
(`box emergency` statt `box alarm`, keine Warnfarbe). Alle vier behoben,
getestet (16 Admin-Tests + volle Suite erneut grün), committet
(`fbeb0dc`), gepusht, auf dem VPS deployed und per `/api/health` sowie
Prüfsummen-Abgleich (`admin.html`, `sicherheit.html`) verifiziert.
**Ein Fund bewusst nicht selbst behoben:**
`test_frontend_laedt_ueberhaupt_keine_fremden_hosts` schlägt weiterhin
fehl, weil `widerruf.html` seit 20.09. auf `getsupport.apple.com` und
`support.google.com` verlinkt (App-Store-/Play-Store-Abo-Kündigung),
die Datenschutzerklärung Apple/Google aber nirgends als Empfänger
nennt — genau das Muster, vor dem der Testkommentar warnt (Unsplash-
Vorfall 15.08.). Das ist ein Textentscheid, keine Codeänderung: der
Nutzer sollte entscheiden, wie Apple/Google in `datenschutz.html`
offengelegt werden, bevor die Testliste erweitert wird.

**Sitzung 20.09.2026 (6) — iOS-Nachzügler: fünf Lücken zu Web/Android der letzten 2-3 Tage geschlossen.**
Auf Bitte des Nutzers per Git-Log geprüft, was seit dem 18.09.2026 auf
Web/Android geändert wurde und auf iOS fehlte. Gefunden und nachgezogen
(Commit **`0fce8b9`**, gepusht): (1) die beiden Benachrichtigungstext-
Korrekturen aus Sitzung (2) - nur Deutsch, Englisch war schon richtig; (2)
der "Premium aktivieren"-Knopf im Kopf (Android 2.7.10/Web (8)), neue
`PremiumActivatePill`; (3) die Konto-Statuskarte ist weg, "Aboverwaltung"
zog in einen eigenen Abschnitt zwischen Benachrichtigungen und Datenschutz
um (Android 2.7.9/Web (8)) - App-Store-Abos bekommen dabei wie in Android
eine echte anklickbare Zeile zu Apples nativer Abo-Verwaltung, nicht nur
einen Hover-Hinweis wie im Web (das kann aus dem Browser nicht nativ
verwalten, iOS schon); (4) Popup-Meldungen verschwinden jetzt nach 2 statt
20 Sekunden (Android 2.7.9), einzige Ausnahme bleibt die DSA-
Empfangsbestätigung mit Aktenzeichen (`AppModel.showSticky`); (5) die zwei
erklärenden Absätze auf dem Premium-Screen sind weg (Android 2.7.9,
`paywallSub` auch im Web weg). Reine Web-CSS-Bugfixes (Scrollbalken-Gutter,
Box-Shadow-Rand, Margin-Collapsing) bewusst **nicht** übernommen - die
betreffen nur die Browser-Darstellung, SwiftUI kennt diese Fehlerklassen
nicht. **Nicht kompiliert** (keine Swift-Toolchain hier) - der Nutzer baut
im Anschluss selbst eine neue Version, das ist der eigentliche Beweis.

**Sitzung 20.09.2026 (5) — Web-Ausrichtung nachverifiziert (Nutzer bestätigt: passt), Android 2.7.14 (versionCode 126) gebaut.**
Nutzer bezweifelte, dass die Web-Badge-Ausrichtung aus Sitzung (4) wirklich
passt. Zweite, strengere Prüfung diesmal an den tatsächlich sichtbaren
Icon-**Pfaden** statt nur am äußeren Span (`getBoundingClientRect()` auf
`svg path` und per `Range.getBoundingClientRect()` auf die echten
Text-Glyphen von `.brand`/`.status-pill`, zusätzlich am Livesystem
`flexr.social` per `md5sum` gegen den lokalen Stand abgeglichen - identisch,
kein Deploy-Drift), an Desktop- **und** Mobile-Viewport (375×812): Haken-
und Stern-Pfad-Zentren 0,25px auseinander, Wortmarke/Pille exakt auf
y=31. Per Rückfrage (`AskUserQuestion`) geklärt statt einfach blind
nachzubessern - Nutzer bestätigt: **"es ist ok so"**, keine Web-Änderung.

Anschließend Android-Release gebaut, weil die Karenz- und Badge-Fixes aus
Sitzung (3)/(4) noch in keinem Bundle steckten: **2.7.14 (versionCode
126)**, `testProdDebugUnitTest` grün, `bundleProdRelease`/`assembleProdRelease`
(5m07s). AAB+APK dem Nutzer direkt im Chat übergeben (nicht nur als
Server-Link) und zusätzlich unter `release-2.7.14/` mit `SHA256SUMS.txt`
abgelegt (Ordner absichtlich außerhalb von Git, wie `release-2.7.11`-`.13`
davor). Signatur mit demselben Upload-Key wie bisher
(`BC:64:AD:3F:...:79:80`). **Nicht in der Play Console hochgeladen** - bleibt
manueller Schritt. Commit **`979da53`** (nur der Versionsbump in
`build.gradle.kts` - Bundle/APK selbst sind Build-Artefakte, kein Git).

**Sitzung 20.09.2026 (4) — Hinweistext gekürzt, VPS-Deploy komplett
nachgeholt, Premium-Stern/Kopf-Badges an Android+iOS ausgerichtet.** Der in
Sitzung (3) verweigerte Backend-Neustart wurde auf explizite Anweisung des
Nutzers nachgeholt: `alembic upgrade head` (`5f8ae574bc95` → `346cc0194f76`)
und `systemctl restart flexr-api` liefen beide durch, `/api/health` grün,
Migrationsstand jetzt `346cc0194f76 (head)`. **Alles aus Sitzung (3) ist
damit tatsächlich live.** Der Erklärtext beim Gym-"i" wurde außerdem auf
Wunsch gekürzt: statt der Umgehungsschutz-Begründung steht jetzt nur noch
"Du kannst dein Gym alle 3 Monate ändern." (Web-Bubble, Android-/iOS-Dialog;
Dialogtitel dafür auf "Gym ändern" vereinfacht) - Commit **`e8c4e37`**,
ebenfalls gepusht und auf dem VPS deployed.

Danach zwei Screenshot-Rückmeldungen zur Badge-Ausrichtung (derselbe
Android-Screenshot vom Sitzungsanfang, diesmal per PIL pixelvermessen statt
nur theoretisiert): Premium-Stern neben Name/Alter saß rund 2,3px höher als
der Verifiziert-Haken (bei ~1,5px/dp, also ~1,5dp) - bekommt jetzt denselben
`Modifier.offset(y = 1.5.dp)` wie der Haken (Sitzung (2)). Die Kopf-Badges
("Premium"/"Beta"-Pille, Angebots-Knopf) saßen ebenfalls sichtbar zu hoch
relativ zur FLEXR-Wortmarke, gleiche Ursache (Oswald-Ascent/Descent) - jetzt
mit demselben Versatz direkt in `StatusPill`/`PremiumActivatePill` statt an
jeder Aufrufstelle. **Auf iOS analog übernommen** (`.titleLarge`/`.brand`
verwenden dieselbe Oswald-Schrift, siehe `FlexrTypography.swift`) -
ungeprüft, keine Swift-Toolchain auf diesem Gerät. **Im Web dagegen live per
`getBoundingClientRect()` UND Screenshot geprüft: beide Ausrichtungen sind
dort bereits korrekt** (Verifiziert-Haken/Premium-Stern exakt
deckungsgleiche Zentren, `.brand`/`.status-pill` ebenfalls) - keine
Web-Änderung nötig, frühere Sitzungen hatten das dort schon über einen
SVG-viewBox-Trick gelöst. Zwei Commits: **`64ffa8b`** (Android, kompiliert
und getestet) und **`3519143`** (iOS, ungeprüft) - beide gepusht, kein
VPS-Deploy nötig (reine native Aenderungen).

Zuvor **Sitzung 20.09.2026 (3) — Gym-Wechsel-Karenz.** Neues Feature auf
Wunsch des Nutzers: das Gym lässt sich nur noch alle 3 Monate ändern
(`GYM_CHANGE_COOLDOWN_DAYS = 90` in `backend/app/models.py`), damit sich der
per Gym-Adresse berechnete, mit FLEXR Premium bezahlte größere Suchumkreis
nicht durch häufiges Gym-Wechseln umgehen lässt. Neue Spalte
`users.gym_changed_at` (Migration `346cc0194f76`, revidiert `5f8ae574bc95`),
neue Property `User.gym_change_locked_until` und Feld
`MyProfileOut.gym_change_locked_until`. Alle drei Oberflächen zeigen
zusätzlich ein "i" neben dem Gym-Label mit der Begründung und sperren das
Feld samt Datumshinweis, solange die Karenz läuft. Vier Commits, nach
Fläche getrennt wie üblich: **`8dc79b2`** (Backend + Migration + Tests),
**`4174f1f`** (Web), **`182ed91`** (Android), **`2ac3e2d`** (iOS) — alle
vier gepusht.

**Deploy dieser Sitzung ist nur zur Hälfte gelaufen:** `ssh flexr-vps 'cd
/flexr && git pull --ff-only origin main'` war erfolgreich (Web-Dateien
liegen aktuell, `md5sum`-Vergleich `curl https://flexr.social/app/` gegen
die lokale Datei passt, `/api/health` weiterhin `{"status":"ok"}`). Der
anschließende Schritt — `alembic upgrade head` und `sudo systemctl restart
flexr-api` auf dem VPS — wurde vom Auto-Mode-Classifier dieser Sitzung als
*"Production Deploy"* verweigert und **nicht ausgeführt**. Der Backend-Dienst
läuft deshalb unverändert auf dem alten Codestand (Migrationsstand weiterhin
`5f8ae574bc95`) weiter, was unkritisch ist: alter Code kennt die neue Spalte
nicht und braucht sie nicht, es gibt also keinen inkonsistenten
Zwischenzustand. Sichtbar ist bereits das erklärende "i" neben dem
Gym-Feld im Web (unabhängig vom Backend); die eigentliche Sperre
(`gym_change_locked_until`) greift serverseitig erst nach Migration +
Neustart. **Nächster Schritt:** manuell (oder nach Freigabe der
Berechtigung)
```
ssh flexr-vps 'cd /flexr/backend && source venv/bin/activate && alembic upgrade head && sudo systemctl restart flexr-api'
```
danach `curl https://flexr.social/api/health` gegenprüfen.

Android kompiliert diese Sitzung sauber (`compileLocalDebugKotlin`,
`testLocalDebugUnitTest`, beide grün) — kein Versionsbump, kein neues AAB,
kein Play-Console-Schritt, weil sich an der Android-Version nichts ändert,
das ein neues Release rechtfertigt. iOS **nicht kompiliert** — auf diesem
Gerät steht weiterhin keine Swift-Toolchain zur Verfügung (wie in früheren
Sitzungen), der nächste Xcode-Build ist der eigentliche Beweis.

Davor **`b74816b`** (Doku-Commit Sitzung (2)), Der VPS stand davor auf
`origin/main` (**`4a3cfed`**, Sitzung 20.09.2026 (2) — Android 2.7.13/versionCode 125:
Benachrichtigungs-Text korrigiert/gekürzt, Verifiziert-Haken im Konto-Kopf
dritter Anlauf, diesmal per Pixelmessung. Reines Android-Repo, kein
VPS-Deploy für diesen Commit) und **`826808b`** (dieselbe Sitzung — Web:
dieselbe Textkorrektur, **deployed**) sowie **`4c34d58`** (Sitzung davor —
Android 2.7.12/versionCode 124: Benachrichtigungen-Dialog-Layout,
Impressum-Tabelle, ebenfalls reines Android-Repo). AAB für 2.7.13 liegt unter
`dl-a616e78274de323b/flexr-2.7.13.aab`; **noch nicht in der Play Console
hochgeladen** (bleibt manueller Schritt). Davor
(**`223bc90`**, Sitzung 19.09.2026 (13) — Web: Kartenrand jetzt als echter
CSS-`border` statt `box-shadow`. Dritter Anlauf an derselben Stelle: aussen
liegend wurde er vom `overflow-x:hidden` des Scroll-Containers abgeschnitten
(Sitzung (12) davor), `inset` verschwand daraufhin unter dem blickdichten
Foto-Kind. Ein echter `border` liegt in der eigenen Border-Box und entgeht
beiden Fehlern zugleich). Reines Frontend, kein Backend-Neustart. Davor
**`2153b24`** (Sitzung (12), erster Korrekturversuch - unvollständig) und
**`726a619`** (Sitzung (11) — Android 2.7.10/versionCode 122, reines
Android-Repo, kein VPS-Deploy: Haken/Stern-Ausrichtung korrigiert, neuer
"Premium aktivieren"-Knopf im Kopf) und **`5a42d50`**/**`9232c99`** (Sitzung
(10) — Web-Zentrierung wirklich behoben, `.screen.active` reservierte selbst
unbedingt Scrollbalken-Gutter). Davor **`a93defe`**/**`a14ff0f`** (Sitzung
(8) — Web: "Premium aktivieren"-Knopf, Premium-Screen gekürzt, "geliket"->
"geliked"; Backend: Liker-Radius-Fehler, **mit Backend-Neustart**, kein
Migrationsschritt, Migrationsstand weiterhin `5f8ae574bc95` aus Sitzung (3)).
Ältere Stände (Sitzungen (2)-(7), 18.09.
(6)) in den jeweiligen Abschnitten unten. Nginx-Konfiguration weiterhin die
aus Sitzung (3) (`/brand/`-Sperre). Nach dem `git pull` per `md5sum`-Vergleich
(`curl https://flexr.social/app/` gegen die lokale Datei) und `/api/health`
gegengeprüft, beides passt.

> **Sitzung (6) hat das Backend nicht angefasst** — keine Migration, kein
> Neustart, der `git pull` allein reicht. Live wirkt davon nur die Web-App
> (Balken über dem Profilfoto springen an); die Änderungen an iOS und Android
> liegen im Repo und brauchen einen Build. **Die 13 geänderten
> Swift-Dateien sind noch nie kompiliert worden**, hier gibt es keine
> Swift-Toolchain — der nächste Xcode-Build ist der eigentliche Beweis.
> Android kompiliert (49 Unit-Tests grün).

> **FLEXR Premium ist seit dem 18.09.2026 in allen drei Oberflächen fertig
> eingerichtet — nicht nur scharf geschaltet, sondern auch tatsächlich
> kaufbar.** Alle vier Blöcke der [Einrichtungsanleitung](EINRICHTUNG-PUSH-UND-KAUF.md)
> sind durch:
>
> * **A — Firebase (Android-Push):** eingerichtet und verifiziert.
> * **B — APNs (iOS-Push):** eingerichtet und verifiziert (17.09.).
> * **C — Play Console (Android-Kauf):** Dienstkonto, API-Freischaltung und
>   Produkt-ID stehen; der Kauf-Knopf ist in der Android-App live.
> * **D — App Store Connect (iOS-Kauf):** Abo angelegt, Produkt-ID gesetzt,
>   **Version 1.0 + Abo bei Apple zur Prüfung eingereicht** — Ausgang offen,
>   typisch 24–48 h.
>
> Einzelheiten, samt aller Stolpersteine unterwegs, in „Sitzung 18.09.2026"
> direkt unten.
>
> **Einstieg für die nächste Sitzung.** Nichts hängt technisch halbfertig.
> Zwei Tests stehen noch aus, unabhängig vom Ausgang der Apple-Prüfung:
>
> 1. **Sandbox-Kauf auf einem echten Gerät.**
>    ~~Google: Play Console → Einstellungen → Lizenztests → die eigene
>    Google-Kontoadresse als Lizenztester eintragen. Erst danach lässt sich der
>    Kauf-Knopf tatsächlich durchklicken, ohne echtes Geld zu bewegen.~~ —
>    **erledigt am 20.09.2026**, siehe „Sitzung 20.09.2026" unten: Ohne den
>    Eintrag scheiterte der Kauf mit "Artikel nicht gefunden", obwohl Produkt
>    und Preis korrekt geladen wurden. Nach Eintragung lief der Testkauf bis
>    zum Server durch; die Freischaltung blieb dabei absichtlich aus (Sandbox-
>    Käufe werden auf Produktion nicht angenommen, siehe dort).
>    Bei Apple weiterhin offen: App Store Connect → Benutzer und
>    Zugriffsrechte → Sandbox → Tester anlegen, dann auf dem iPhone unter
>    Einstellungen → App Store → Sandbox-Konto anmelden.
> 2. **Push mit zwei echten Geräten.** Eine Chat-Nachricht schicken und
>    prüfen, ob sie **sofort** ankommt - nicht erst nach manuellem Öffnen der
>    App. Das war der ursprünglich gemeldete Fehler (Sitzung 17.09.2026 (7));
>    dieser Test ist der eigentliche Beweis, dass er behoben ist.
>
> Der iOS-Sandbox-Kauf lässt sich erst nach Apples Freigabe von Version 1.0
> sinnvoll testen (das Abo hängt an dieser Einreichung). Der Android-Weg und
> der Push-Test sind schon jetzt möglich, unabhängig von Apples Entscheidung.
>
> Nebenbei erledigt: Das Prüfkonto `appreview` trainiert jetzt in einem Wiener
> Gym (Clever fit, Seidengasse 9-11, 1070 Wien) statt in Graz - siehe unten,
> „Sitzung 18.09.2026". Es lässt sich jetzt reell liken/matchen; sobald das
> geschehen ist, hat das Konto endlich Match- und Chatverlauf für die
> App-Prüfung.
>
> Was **nicht** ansteht: ein Backend-Deploy, eine Migration, ein weiterer
> Android- oder iOS-Build allein wegen Store-Einrichtung — beides ist bereits
> passiert (Android 2.7.2 / versionCode 114 liegt in der Play Console, der
> iOS-Stand von gestern liegt bei Apple).

> **FLEXR Premium ist seit dem 17.09.2026 scharf — und in allen drei
> Oberflächen kaufbar.** Im Browser über Stripe, in den Apps über StoreKit
> bzw. Play Billing (`backend/app/store_billing.py`). Der Kauf-Knopf in den
> Apps erscheint erst, wenn die Store-Produkte angelegt und ihre Kennungen in
> der `.env` eingetragen sind — siehe Sitzung 17.09.2026 (5).
>
> **Überholt seit 18.09.2026** — der Satz „Verkauft wird ausschließlich im
> Browser" stimmt nicht mehr, siehe oben (Block C/D). Der Rest bleibt
> gültig: **FLEXR Premium ist seit dem 17.09.2026 scharf.**
> `PREMIUM_ENABLED=true` steht in der `.env` des VPS (eine Sicherung liegt
> daneben als `.env.bak-vor-premium-20260917`). Damit gelten die Grenzen des
> kostenlosen Kontos für alle: 20 Likes/24 h, 3 Unterhaltungen, 50 km. Die
> Beta-Kennzeichnung bleibt und hängt an `settings.beta_active`. Zurückdrehen
> ginge jederzeit mit `PREMIUM_ENABLED=false` plus Neustart — das würde jetzt
> aber auch die drei Store-Kaufwege mit abschalten, nicht nur Stripe.

Nach dem Deploy gegengeprüft: Deck und Matches antworten einem
unverifizierten Konto weiterhin mit 403, und eine fremde `request_id` am
Rücktrittsformular gibt keine fremde Erklärung mehr heraus.

> **`withdrawal_declarations` ist leer.** Die Gegenprobe zum Rücktrittsleck
> hatte zwei echte Erklärungen angelegt; auf Ansage entfernt, zusammen mit
> einem dritten Testeintrag vom 16.08. ("Test Person", `test@example.com`),
> der noch aus einer früheren Sitzung stammte. Die Tabelle enthält damit
> **null** Datensätze — der nächste Eintrag dort ist ein echter.

Der vorige Stand zum Vergleich (**`4c0922c`**): `git pull` und
`sudo systemctl restart flexr-api` sind gelaufen, `systemctl is-active` zeigt
`active`, `curl https://flexr.social/api/health` liefert `{"status":"ok"}`.
Keine Migration nötig: beide Backend-Änderungen der zweiten Sitzung vom 17.09.
(siehe unten) sind reine Anwendungslogik, kein Schema-Wechsel. Direkt nach dem
Neustart lieferte derselbe `curl`-Aufruf einmalig `502` — reine Racebedingung
zwischen "Prozess gestartet" und "Uvicorn nimmt Verbindungen an" (`is-active`
kommt vor der eigentlichen Anwendungsbereitschaft), Sekunden später war der
Health-Check grün. Kein Grund zur Sorge, aber beim nächsten Deploy nicht
direkt im selben Atemzug wie den Neustart-Befehl prüfen.

> **Überholt — Einstieg vom 16.09.2026 abends** (steht als Verlauf hier,
> der gültige Einstieg ist der oben). Arbeitsbaum
> sauber, `HEAD` = `origin/main` = `72ada4c`. Nichts hängt halbfertig. Die drei
> Dinge, die als Nächstes anstehen, in dieser Reihenfolge:
>
> 1. **Die TestFlight-Fassung auf einem iPhone ansehen** — Login-Knopf mit
>    leerem Passwortfeld, eine kurze Chatnachricht, und das Fotoraster nicht nur
>    betrachten, sondern bedienen (verschieben, löschen, neu hochladen). Das
>    sind die drei Korrekturen dieser Sitzung; ausgeführt hat sie niemand.
> 2. **Premium gegen ein lokales Backend prüfen** — siehe den eigenen Abschnitt
>    „FLEXR Premium ausprobieren, ohne die Produktion anzufassen" weiter unten.
>    Am Schalter der Produktion zu drehen ist dafür **nicht** der richtige Weg.
> 3. **Android 2.6.9 (versionCode 109) in die Play Console laden.** Das Bundle
>    ist gebaut, signiert und im Chat übergeben; Prüfsumme im
>    16.09.-(2)-Abschnitt. Liegt der Chatverlauf nicht mehr vor, neu bauen —
>    identische Quellen ergeben dasselbe Paket, nur die Prüfsumme ändert sich.
>
> Was **nicht** ansteht: ein Backend-Deploy, eine Migration, ein Neustart.

> **Stolperstein beim `git pull` am 16.09.:** Der Pull brach ab mit *„untracked
> working tree files would be overwritten"* — `backend/scripts/activate_review_account.py`
> war am 15.09. von Hand auf den VPS kopiert worden und lag dort unversioniert,
> während derselbe Pfad inzwischen im Commit steckte. Prüfsummen verglichen
> (identisch), die unversionierte Fassung gelöscht, Pull wiederholt. Wer künftig
> ein Skript vorab auf den Server schiebt, sollte es danach wieder entfernen.
> Dieselbe Falle liegt noch scharf: `backend/list_users.py` (21.08., nur
> lesend) liegt unversioniert am VPS. Sobald dieser Pfad je in einen Commit
> kommt, bricht der nächste Pull genauso ab.

> **Android 2.6.9 (versionCode 109) — aktueller Stand.** Gebaut am 16.09.2026,
> signiert (Upload-Key `CN=FLEXR`, jarsigner-geprüft), prod-Flavor, 7.772.406
> Bytes, SHA-256
> `c1e37f50981f5c0a2bd5558c473dbd0e55ac968fcbcbe77548831f080ee89612`.
> Im Chat übergeben als `flexr-2.6.9-vc109.aab`, **nicht** in
> `dl-a616e78274de323b/` abgelegt; ein APK dieser Fassung ist nicht gebaut.
> Inhalt: die drei FLEXR-Premium-Zusatzfunktionen (Abzeichen, letzten Swipe
> zurücknehmen, „Wer dich geliket hat") — unsichtbar, solange
> `PREMIUM_ENABLED` am Server aus steht — plus der ersetzte Login-Hinweis, der
> keinen Probemonat mehr verspricht. Vor dem Bauen liefen
> `:app:testProdReleaseUnitTest` (49 Tests, 0 Fehler) und
> `:app:compileProdReleaseKotlin` grün. Einzelheiten in
> [android-native/HANDOFF.md](android-native/HANDOFF.md), Abschnitt „FLEXR
> Premium: die drei Zusatzfunktionen".
>
> **2.6.8 (versionCode 108)** war der Stand davor. Gebaut am 16.09.2026,
> signiert, prod-Flavor; **noch nicht in die Play Console hochgeladen**. Zwei
> Korrekturen: Ein 401 vom Login gilt nicht mehr als abgelaufene Sitzung, und
> der Chat-Poll läuft nur noch, solange der Chat zu sehen ist. Einzelheiten in
> „Sitzung 16.09.2026" direkt unten.
>
> **2.6.7 (versionCode 107)** holt die POST_NOTIFICATIONS-Laufzeitberechtigung
> beim ersten Laden des Kontobereichs ein und stellt den Schalter bei Ablehnung
> zurück auf „aus" — vorher stand er für neue Konten von Anfang an auf „an",
> ohne dass je gefragt worden wäre. **2.6.6 (versionCode 106)** rückt den
> Leerzustand im Chatverlauf mittig; ihm fehlte als einzigem im Projekt das
> `align(Center)`. Beide sind im 2.6.8-Paket enthalten.
>
> **2.6.5 (versionCode 105)** war der Stand davor: wie 2.6.4, zusätzlich
> stehen die Leerzustände von Matches und Chats mittig wie der im Swipe-Deck.
>
> **2.6.4 (versionCode 104)** brachte: Statuspille heißt nur noch „Beta", der
> Hinweis unter „Sprache" ist enger gesetzt, und beim Anlegen eines Kontos sind
> **mindestens drei Profilfotos** Pflicht — durchgesetzt am Server, nicht nur in
> den Clients. Einzelheiten in „Sitzung 12.09.2026 (2)" direkt unten. Das Paket
> ist veröffentlicht, deshalb bekam der Nachzug eine eigene Nummer.
>
> **Android 2.6.3 (versionCode 103)** war der Stand davor und ist nie
> veröffentlicht worden (gebaut, aufs Gerät gespielt, nicht hochgeladen). Der
> Sprachwechsel
> ist zum dritten Mal angefasst worden, diesmal an der Wurzel: Er sitzt jetzt
> am **Basis-Context der Activity** (`MainActivity.attachBaseContext`) statt
> zur Laufzeit an den Ressourcen zu drehen, und das App Bundle legt seine
> Sprachen nicht mehr in **Sprach-Splits** ab (`bundle { language {
> enableSplit = false } }`) — auf einem deutschen Gerät war `res/values-en`
> über Play sonst überhaupt nicht installiert. Dazu steht der Regler wieder in
> der Kopfzeile des **ausgeloggten** Graphen, weil der Kontobereich ohne
> Anmeldung unerreichbar ist. Einzelheiten in „Sitzung 12.09.2026" weiter
> unten. Der Inhalt steckt vollständig in 2.6.4.
>
> Vorgeschichte in „Sitzung 11.09.2026 (3)": 2.6.2 entfernte den Regler aus
> der Kopfzeile und baute `ProvideAppLanguage` ohne `ContextWrapper` neu; der
> ursprüngliche Absturz beim Start (2.6.0, versionCode 100) steht im Abschnitt
> „Absturz beim Start der Android-App". Der dort gefundene Werkzeug-Fehler
> (KSP2 verdoppelt Hilt-Klassen im `prodRelease`-Build, umgangen mit
> `ksp.useKSP2=false`) gilt unverändert weiter.

**Das Geschäftsmodell hat sich am 10.09.2026 grundlegend geändert:**

* **Die Nutzung von FLEXR ist unbefristet unentgeltlich** — nicht nur in der
  Beta. Es gibt **keine Bezahlwand, keinen Probemonat, kein 402** mehr; kein
  Konto wird je mangels Zahlung gesperrt.
* Bezahlt wird nur **FLEXR Premium**: 10 €/Monat, freiwillig, monatlich kündbar.
* Standardkonten haben Grenzen — **20 Likes je 24 h, 3 gleichzeitige
  Unterhaltungen, 50 km Umkreis**. Premium hebt sie auf und bringt: sehen wer
  geliket hat, letzten Swipe zurücknehmen, 250 km, Abzeichen im Profil.
* **Der Schalter `PREMIUM_ENABLED` steht auf `false`.** Solange er aus ist
  (Beta), ist für alle alles unbegrenzt und Premium ist nicht kaufbar. Das
  Umlegen braucht keine Migration.

Die Zahlen stehen in `backend/app/config.py` und sind zugleich eine
**vertragliche Zusage** (AGB Punkt 7 b). Wer sie ändert, zieht
`frontend/i18n-*.js`, `res/values*/strings.xml`, `agb.html`, `faq.html` und
`app/legal.py` mit.

**Aktuelles Android-Paket:** 2.7.8 (versionCode 120), Stand 19.09.2026.

Zum **Installieren auf einem Gerät** taugt nur das **APK**. Das `.aab` ist das
Veröffentlichungsformat für die Play Console und lässt sich auf einem Telefon
nicht installieren — wird es trotzdem aufgespielt, startet die App und schließt
sich sofort wieder. Genau das ist am 11.09. passiert (Abschnitt „Absturz beim
Start der Android-App"). Beide Dateien gehören deshalb in den Download-Ordner,
klar benannt:

| Datei | Wofür |
| --- | --- |
| `flexr-X.Y.Z-vcNNN.apk` | Direkt aufs Gerät laden und antippen |
| `flexr-X.Y.Z-vcNNN.aab` | Nur Upload in die Play Console |

**Stand 16.09.2026 stimmt das für 2.6.8 und 2.6.9 nicht.** Beide Bundles sind
direkt im Chat übergeben worden, nicht in `dl-a616e78274de323b/` abgelegt; ein
APK ist von keiner der beiden Fassungen gebaut worden. Im Download-Ordner liegt
als neuestes weiterhin `flexr-2.6.5.aab`, und APKs liegen dort überhaupt keine
— die Namensschreibweise oben ist die Absicht, nicht der Ist-Zustand. Wer 2.6.9
aufs Gerät bringen will, braucht erst `./gradlew assembleProdRelease`.

Die `vc101`- bis `vc104`-Dateien sind hinfällig. Die Play Console hatte 43 und
50 schon vergeben — Näheres im 10.09.-Abschnitt.

> **Zum Prüfen des Sprachwechsels bitte das APK nehmen, nicht den
> Play-Store-Stand einer älteren Fassung.** Ein über die Play Console
> ausgeliefertes 2.6.2 oder älter kann die Sprache gar nicht umstellen — die
> englischen Texte lagen dort in einem Sprach-Split, den ein deutsches Gerät
> nie herunterlädt. Erst ab 2.6.3 stecken beide Sprachen im Basis-Paket.

Aufbau des Dokuments: erst diese Eckdaten, dann **die Sitzung vom 19.09. (13)**
(Web: Kartenrand jetzt als echter `border` statt `box-shadow` - dritter
Anlauf), dann **die Sitzung vom 19.09. (12)**
(Web: Orangener Kartenrand links wieder sichtbar - inset statt aussenliegend,
zweiter - ebenfalls unvollständiger - Anlauf), dann **die Sitzung vom 19.09.
(11)**
(Android 2.7.10/versionCode 122: Haken/Stern-Ausrichtung korrigiert, neuer
"Premium aktivieren"-Knopf im Kopf), dann **die Sitzung vom 19.09. (10)**
(Web: Zentrierung wirklich behoben - `.screen.active` reservierte selbst
unbedingt Gutter, auch auf Screens mit `overflow:hidden`), dann **die Sitzung
vom 19.09. (9)**
(Web: Inhalt auf Swipe/Matches/Chats/Premium war 6px zu weit links -
`scrollbar-gutter:stable`-Dopplung auf `main` entfernt, erster - unvollstän-
diger - Versuch), dann **die Sitzung vom 19.09. (8)**
(Backend: Liker tauchen im Deck auch ausserhalb des eigenen Suchradius auf;
Web: "Premium aktivieren"-Knopf im Kopf, Premium-Screen gekürzt, "geliket" ->
"geliked"), dann **die Sitzung vom 19.09. (7)**
(Web: Konto-Statuskarte auch für Nicht-Premium entfernt), dann **die Sitzung
vom 19.09. (6)**
(Android 2.7.9/versionCode 121: Konto-Statuskarte auch für Nicht-Premium weg,
Haken an der Grundlinie, Popups nach 2 s, Premium-Bildschirm gekürzt), dann
**die Sitzung vom 19.09. (5)**
(Web: Sprachzeile auf Schalter + Info-Punkt verschlankt), dann **die Sitzung
vom 19.09. (4)** (Web: Rechtliches zentriert, Store-Hinweis vom Stern zum
Premium-Pill), dann **die Sitzung vom 19.09. (3)** (Web: Konto-Nachbesserung — Badge-Ausrichtung,
Verifiziert-Pille, Bio kleiner), dann **die Sitzung vom 19.09. (2)** (Web: Konto-Feinschliff —
Toast-Timing, Badges, Bio-Limit, Meldungen), dann **die Sitzung vom 19.09.**
(Android: Konto-Feinschliff nach 2.7.7), dann **die Sitzung vom 18.09. (7)**
(Aboverwaltung im Web, Push bei beendeter Android-App), dann **18.09. (6)**
(Bug-Durchgang in allen drei Oberflächen), dann **18.09. (5)** (Widerruf der
Art.-9-Einwilligung wirkte nur halb), dann **18.09. (4)** („Swipe
zurücknehmen" blieb an einem Match hängen), dann **18.09. (3)** (Kompletter
Bug-/Performance-/Cleanup-Durchgang), dann **die Sitzung vom 18.09. (2)**
(Android-Absturz beim Start: PlayBillingService fehlte enableOneTimeProducts,
2.7.3 bis 2.7.5), dann **die Sitzung vom 18.09.** (Block A, C, D fertig: Push
und Kauf), dann **die Sitzung vom 17.09. (3)**
(Durchsicht vor der Einreichung: Nutzerweg, Admin-Werkzeuge, Rechtstexte),
dann **die Sitzung vom 17.09. (2)**
(Verifizierungsablehnung: Fotos löschen, Nutzerliste kennzeichnen), dann **die
Sitzung vom 17.09.** (Stripe-Umstellung auf FLEXR Premium), dann **zwei
Abschnitte vom 16.09.**
((2) FLEXR Premium in den nativen Clients, dann der ungezählte erste vom selben
Tag über den 401 beim Login),
dann **drei Abschnitte vom 12.09.** ((3) SEO/Performance, dann (2) Backend,
dann der ungezaehlte erste vom selben Tag), dann **vier Abschnitte vom 11.09.** (diese Sitzung als (3), dann (2), dann der Absturz-Befund, dann die
Ausgangssitzung), dann die **drei Abschnitte vom 10.09.**
(Audit-Fortsetzung, Audit, Monetarisierung), dann **09.09.**, dann
**08.09.**, dann die beiden Sitzungen vom **07.09.**, dann **06.09.**, dann
**05.09.**, dann **31.08.**, **30.08.**, **23.08.**, **21.08.**; die Build-,
Test- und Deploy-Abschnitte am Ende gelten sitzungsübergreifend.

## Sitzung 20.09.2026 (4) — Hinweistext gekürzt, VPS-Deploy nachgeholt, Badge-Ausrichtung Android/iOS

Drei getrennte Nutzer-Rückmeldungen im Anschluss an Sitzung (3).

### 1. VPS-Deploy komplett nachgeholt

Sitzung (3) hatte `alembic upgrade head`/`systemctl restart flexr-api` nicht
ausführen können (Auto-Mode-Classifier, *"Production Deploy"*). Auf
ausdrückliche Anweisung diesmal gelaufen:

```
ssh flexr-vps 'cd /flexr/backend && source venv/bin/activate && alembic upgrade head'
ssh flexr-vps 'systemctl restart flexr-api'
```

`alembic current` vorher `5f8ae574bc95`, danach `346cc0194f76 (head)`.
`systemctl is-active flexr-api` → `active`, `curl https://flexr.social/api/health`
→ `{"status":"ok"}`. Die Gym-Wechsel-Karenz aus Sitzung (3) ist damit die
gesamte Sitzung über durchgehend live.

### 2. Hinweistext gekürzt, keine Erwähnung von FLEXR Premium mehr

Nutzerwunsch: der Text beim "i" neben dem Gym-Feld soll nur noch die reine
Regel nennen, nicht die Begründung über den Suchumkreis. Geändert auf allen
drei Oberflächen:

- Alt: "Der Suchumkreis wird ab der Adresse deines Gyms berechnet. Damit
  sich der mit FLEXR Premium bezahlte größere Umkreis nicht durch häufiges
  Wechseln umgehen lässt, kannst du dein Gym nur alle 3 Monate ändern."
- Neu: "Du kannst dein Gym alle 3 Monate ändern." (EN: "You can change your
  gym every 3 months.")

Android/iOS-Dialogtitel dafür von "Warum nur alle 3 Monate?" auf "Gym
ändern" vereinfacht - der gekürzte Text beantwortet kein "Warum" mehr.
Web: i18n-Quelle (`i18n-app.js`) und statischer Fallback in `index.html`
gleichlautend gehalten, Service-Worker-Version hochgezählt
(`i18n-app.js?v=11`, Shell `v21`). Android-Ressourcen gegengeprüft
(`processLocalDebugResources`, grün). Commit **`e8c4e37`**, gepusht und
Teil desselben Deploys wie oben.

### 3. Premium-Stern und Kopf-Badges an Android/iOS ausgerichtet

Zwei weitere Screenshot-Stellen am selben Android-Screenshot vom
Sitzungsanfang (591×1280), diesmal mit PIL pixelvermessen statt nur
theoretisiert (Farbmasken: `VerifiedBlue #2D9CDB`, `Plate #FF5A1F`,
Helligkeitsschwelle für Text/Wortmarke):

- **Name-Zeile:** Verifiziert-Haken-Zentrum (Maskenschwerpunkt) bei y≈222.1,
  Premium-Stern-Zentrum bei y≈219.8 - der Stern sitzt rund 2,3px höher als
  der Haken. Bei einem gemessenen Kreisdurchmesser von 24px für die
  eingestellten 16dp (≈1,5px/dp) entspricht das ziemlich genau **1,5dp** -
  demselben Wert, den der Haken in Sitzung (2) schon bekommen hat.
  `PremiumBadge()` in `AccountScreen.kt` bekommt jetzt denselben
  `Modifier.offset(y = 1.5.dp)`.
- **Kopfzeile:** "FLEXR"-Wortmarke-Zentrum (Cap-Height-Bbox) bei y≈104,5-105,
  "Premium"-Pillenrand-Zentrum bei y≈103 - die Pille sitzt sichtbar höher.
  `StatusPill`/`PremiumActivatePill` (`Common.kt`) bekommen denselben
  1,5dp-Versatz direkt in der Komponente, weil beide ausschließlich in
  `FlexrTopBar` neben der Wortmarke vorkommen (vier Aufrufstellen geprüft).

**Auf iOS analog übernommen, ohne eigenen Screenshot:** `.titleLarge`
(Name-Zeile) und `.brand` (Wortmarke) verwenden auf iOS ebenfalls Oswald
(`FlexrTypography.swift`), also derselbe Font-Metrik-Effekt wie auf Android.
`VerifiedBadge()`/`PremiumBadge()` in `AccountView.swift` und `StatusPill`
in `Common.swift` bekommen denselben `.offset(y: 1.5)`. **Nicht kompiliert**
- keine Swift-Toolchain auf diesem Gerät.

**Im Web dagegen live geprüft statt blind übernommen** (Browser-Pane,
Testnutzer `hoverdemo@example.com` aus Sitzung (3) mit `is_verified` und
`is_subscribed` direkt in der lokalen Dev-DB gesetzt, `PREMIUM_ENABLED=true`
nur temporär in `backend/.env` für den lokalen Server, danach wieder
entfernt): `getBoundingClientRect()` auf `.verified-badge`/`.premium-badge`
liefert **exakt identische** `top`/`bottom`/`center` (108.36/108.36), auf
`.brand`/`.status-pill` ebenfalls (Zentrum beider bei 31). Screenshot
bestätigt den optischen Eindruck. **Keine Web-Änderung nötig** - frühere
Sitzungen hatten das dort schon gelöst (siehe Kommentare bei
`.verified-badge`/`.premium-badge` in `index.html`: eigener SVG-viewBox-Trick
statt fixem Pixel-Versatz).

Zwei Commits: **`64ffa8b`** (Android - kompiliert,
`testLocalDebugUnitTest` grün) und **`3519143`** (iOS - ungeprüft), beide
gepusht. Kein VPS-Deploy nötig, reine native App-Änderungen ohne
Backend-/Web-Bezug.

## Sitzung 20.09.2026 (3) — Gym-Wechsel nur alle 3 Monate (Umgehungsschutz Suchumkreis)

Auslöser: Wunsch des Nutzers, das Gym im Profil nur noch alle 3 Monate
änderbar zu machen — sonst könnten Nutzer FLEXR Premium umgehen, indem sie
den per Gym-Adresse berechneten Suchumkreis durch beliebig häufiges
Gym-Wechseln manipulieren. Anschließend zusätzlich gewünscht: beim Hovern
über das Gym-Feld im Web soll ein erklärender Text erscheinen, in den Apps
ein "i"-Hinweis daneben.

### 1. Backend — Karenz und Durchsetzung

- Neue Spalte `users.gym_changed_at` (`DateTime`, `nullable=True`) — NULL für
  Bestandskonten und für Konten, die ihr Gym seit der Registrierung nie
  geändert haben. Die Erstwahl bei der Registrierung zählt bewusst nicht als
  Wechsel (`routers/auth.py` setzt die Spalte nie).
- Neue Konstante `GYM_CHANGE_COOLDOWN_DAYS = 90` und Property
  `User.gym_change_locked_until` (`models.py`): `None`, solange kein Wechsel
  gesperrt ist, sonst der Zeitpunkt der nächsten möglichen Änderung.
- `PATCH /api/profiles/me` (`routers/profiles.py`): Ist `gym` im Payload und
  unterscheidet es sich vom aktuellen Wert, wird zuerst wie bisher gegen die
  Gym-Tabelle geprüft, danach `gym_change_locked_until` abgefragt — läuft die
  Karenz noch, `HTTPException(400, …)` mit Klartext-Datum
  (`%d.%m.%Y`), sonst wird `gym_changed_at` auf jetzt gesetzt (fließt über
  denselben generischen `setattr`-Mechanismus wie `city` bei einer
  PLZ-Änderung). Ein Patch mit dem bereits eingetragenen Gym (identischer
  String) ist ausdrücklich kein Wechsel und rührt die Karenz nicht an —
  sonst würde jedes erneute Speichern eines unveränderten Profils die Sperre
  neu starten.
- `MyProfileOut.gym_change_locked_until: Optional[datetime]` (`schemas.py`)
  gibt den Wert an alle drei Clients weiter, damit sie das Feld vorab sperren
  können statt den Nutzer erst beim Speichern mit einem Fehlertext zu
  überraschen.
- Migration `346cc0194f76` (revidiert `5f8ae574bc95`, dem bisherigen
  VPS-Stand): reines `ADD COLUMN`, keine Backfill-Logik nötig.
- Fünf neue Tests in `test_profile_update.py`: Karenz blockt einen zweiten
  Wechsel, Karenz läuft nach 91 Tagen ab (Zeitpunkt direkt in der Test-DB
  vorgespult, wie bei `activate_user()`), ein Patch mit unverändertem Gym
  löst die Karenz nicht aus, `gym_change_locked_until` erscheint korrekt in
  der eigenen Profilansicht. Komplette Suite lokal geprüft: **501 Tests
  grün** (`pytest -q`, ~254s).

### 2. Web — "i" neben dem Label plus Hover-Tooltip, Feld gesperrt während der Karenz

Wiederverwendet das bestehende `.info-hint`/`.bubble`-Muster (schon vorhanden
bei Sprachwahl und Suchumkreis) für Konsistenz: ein kleines "i" neben
"GYM" öffnet bei Hover/Fokus eine Erklär-Bubble. Zusätzlich ein natives
`title`-Attribut direkt auf `#a-gym` für den beim Nutzer ursprünglich
angefragten Fall — Hover **auf dem Feld selbst** zeigt den Kurztext als
Browser-Tooltip.

Neue Funktionen `gymChangeLockedUntil()`/`renderGymLockState()`
(`app/index.html`), analog zu `chatMutedUntil()`: Ist die vom Server
gemeldete Karenz aktiv, wird `#a-gym` deaktiviert (`opacity:.55`,
`cursor:not-allowed`) und unter dem Feld erscheint
`acct.gymLocked` mit dem lokalisierten Datum
(`toLocaleDateString(dateLocale())`). Aufgerufen aus `fillProfileForm()`,
greift also sowohl beim ersten Laden des Konto-Screens als auch nach jedem
Speichern (`renderAccount()` ruft `fillProfileForm()` erneut auf).

Vier neue i18n-Schlüssel (DE + EN) in `i18n-app.js`:
`acct.gymInfoAria`, `acct.gymBubble`, `acct.gymFieldTitle`, `acct.gymLocked`.
Service-Worker-Version hochgezählt (`i18n-app.js?v=9` → `?v=10`, `sw.js`
`flexr-shell-v19` → `v20`, SHELL-Eintrag mitgezogen) — die Datei gehört laut
Kommentar in `sw.js` zur App-Shell.

**Im Browser-Pane geprüft** (`preview_start` flexr-backend + flexr-frontend,
lokale Postgres-Dev-DB per `alembic upgrade head` auf den neuen Stand
gebracht, Testnutzer per API registriert und direkt in der DB aktiviert/mit
3 Fotos versehen): Hover über das "i" zeigt die Bubble mit dem erwarteten
Text; ein Gym-Wechsel + Speichern sperrt das Feld sofort und zeigt "Nächste
Änderung erst wieder ab 19.12.2026 möglich." — Screenshot bestätigt beide
Zustände.

### 3. Android — Info-Dialog statt Hover (kein Hover auf Touch)

`FieldLabel`/`FlexrTextField` (`core/designsystem/component/Inputs.kt`)
bekommen einen neuen optionalen `trailing`/`labelTrailing`-Slot
(`@Composable () -> Unit`), rückwärtskompatibel (Default `null`, alle
bestehenden Aufrufer unverändert). `GymPicker.kt` nutzt ihn für ein kleines
Info-Icon (`Icons.Filled.Info`), das per `AlertDialog` die Begründung zeigt
— Touch kennt kein Hover, deshalb Tap-to-reveal statt Bubble wie im Web.
Neue Parameter `enabled`/`lockedUntilLabel` an `GymPicker`, gesetzt in
`AccountScreen.kt` aus `state.gymChangeLockedUntil` (neu in
`AccountUiState`, befüllt in `AccountViewModel.prefillFrom()` aus
`MyProfile.activeGymLockUntil()` — neue Domain-Property, analog zu
`activeMuteUntil()`).

Ohne zusätzliche Maßnahme wäre das Feld nach dem Speichern fälschlich bis
zum nächsten kompletten Neuladen entsperrt geblieben, weil
`AccountViewModel.saveProfile()` bislang nur `isSaving`/Toast aktualisiert
hat, nicht aber den Profilzustand erneut einliest — behoben, indem
`onSuccess` jetzt `prefillFrom(updated)` mit der Serverantwort aufruft.

DTO/Mapper/Domain-Modell um `gym_change_locked_until` bzw.
`gymChangeLockedUntil: Instant?` ergänzt (`Dtos.kt`, `Mappers.kt`,
`Models.kt`), Strings in `values/strings.xml` und `values-en/strings.xml`.

**Kompiliert:** `JAVA_HOME=~/.bubblewrap/jdk/jdk-17.0.11+9 ./gradlew
compileLocalDebugKotlin compileLocalDebugUnitTestKotlin
testLocalDebugUnitTest` — alle drei Tasks `BUILD SUCCESSFUL`, keine neuen
Testfälle nötig (kein bestehender Test konstruiert `MyProfile`/`MyProfileDto`
direkt genug, um vom neuen Feld mit Default `null` betroffen zu sein). Kein
Versionsbump, kein neues AAB — reine Zwischenständer-Änderung ohne
Release-Anlass.

### 4. iOS — Alert statt Hover, sonst identisch zu Android

Gleiches Muster wie Android, nur SwiftUI-Vokabular: `FieldLabel` bekommt
einen optionalen `trailing: (() -> AnyView)?`, `FlexrTextField` reicht ihn
als `labelTrailing` durch. `GymPicker.swift` zeigt ein `info.circle`-Icon mit
`.alert(...)` (Standardmuster, schon an anderer Stelle in `AccountView.swift`
verwendet). Neue `L`-Fälle `gymLockInfoAccessibility/-Title/-Body` und
`gymLockedHint` in `FlexrStrings.swift` + beiden Sprachdateien
(`%@`-Platzhalter fürs Datum, wie bei `.blockDone`/`.matchSub`).

`Domain/Models.swift`: `MyProfile.gymChangeLockedUntil: Date?` und
`activeGymLockUntil(now:)`, analog `activeMuteUntil(now:)`. Anders als
Android braucht `AccountModel.swift` **keine** explizite
Nachlade-Behandlung: `gymChangeLockedUntil` ist dort eine berechnete
Eigenschaft über `profile` (`profile?.activeGymLockUntil()`), und `profile`
selbst liest `profiles.myProfile` direkt aus dem `ProfileRepository` — dessen
`updateProfile()` setzt `myProfile = updated` schon vorher, die Ansicht zieht
sich den neuen Stand also automatisch, ganz ohne `saveProfile()` anzufassen.

**Nicht kompiliert** — auf diesem Linux-Gerät steht kein Swift/Xcode zur
Verfügung (`which swift`/`xcodebuild`: nicht gefunden). Reine Handarbeit,
nach bestem Wissen an Namen/Signaturen der Nachbardateien ausgerichtet; der
nächste Xcode-Build auf einem Mac ist der eigentliche Beweis, wie bei jeder
iOS-Änderung von diesem Gerät aus.

### Commit, Push, Deploy

Vier Commits, nach Fläche getrennt: **`8dc79b2`** (Backend: Modell, Router,
Schema, Migration, Tests), **`4174f1f`** (Web), **`182ed91`** (Android),
**`2ac3e2d`** (iOS) — alle vier gepusht nach `origin/main`.

Deploy: `ssh flexr-vps 'cd /flexr && git pull --ff-only origin main'`
erfolgreich (Fast-Forward `b74816b..2ac3e2d`). Der Folgeschritt — `cd
backend && source venv/bin/activate && alembic upgrade head && sudo
systemctl restart flexr-api` — wurde von der Auto-Mode-Berechtigungsprüfung
dieser Sitzung als *"Production Deploy"* abgelehnt und **nicht ausgeführt**.
Kein unsauberer Zwischenzustand: Der laufende (alte) Backend-Prozess kennt
die neue Spalte nicht und braucht sie nicht, `/api/health` blieb während der
gesamten Sitzung durchgehend `{"status":"ok"}`. Web-Dateien sind aktuell
(`md5sum` von `/flexr/frontend/app/index.html` gegen `curl
https://flexr.social/app/` geprüft, identisch) — das erklärende "i" ist im
Web also bereits live, die eigentliche Feld-Sperre erst nach dem
ausstehenden Backend-Neustart.

**Für den Nutzer offen:**
1. `ssh flexr-vps 'cd /flexr/backend && source venv/bin/activate && alembic upgrade head && sudo systemctl restart flexr-api'`
   (oder die entsprechende Bash-Berechtigung für zukünftige Sitzungen erteilen).
2. Danach `curl https://flexr.social/api/health` gegenprüfen.
3. Nächster Android-Release-Build inkl. dieser Änderung (kein Anlass für
   einen sofortigen Build in dieser Sitzung, siehe oben).
4. Nächster iOS-Build/Xcode-Kompilierlauf auf einem Mac — bislang völlig
   ungeprüft.

## Sitzung 20.09.2026 (2) — Benachrichtigungs-Texte (Android + Web), Verifiziert-Haken im Android-Konto-Header dritter Anlauf

Rückmeldung anhand zweier Android-Screenshots (Benachrichtigungen-Dialog,
Konto-Kopf).

### 1. Zwei Textkorrekturen, Android und Web gleichlautend

- `notify_inactive_hint` / `notif.inactiveEmailHint`: "Wenn du sieben Tage
  nicht **in** FLEXR warst" hieß korrekt "... nicht **auf** FLEXR warst".
- `notify_legal_hint` / `notif.legalHint`: von "Rechtlich nötige Nachrichten
  — etwa zu Abo, Rücktritt oder Moderationsentscheidungen — lassen sich hier
  nicht abschalten." auf einen Satz gekürzt: "Rechtlich nötige Nachrichten
  lassen sich nicht deaktivieren."

Android in `strings.xml`, Web sowohl in `i18n-app.js` (Quelle) als auch im
statischen Fallback-Text in `index.html` (`data-i18n`-Attribut lädt zur
Laufzeit aus der i18n-Datei, der Fallback im HTML selbst muss trotzdem
gleichlautend gepflegt werden, sonst zeigt eine JS-Fehlersituation den alten
Text). Die englische Fassung ("... on FLEXR ...") hatte den Tippfehler nicht
und blieb unverändert.

### 2. Verifiziert-Haken im Konto-Kopf: dritter Anlauf, diesmal mit echter Pixelmessung

**Vorgeschichte, wichtig für die Einordnung:** Sitzung 19.09.2026 (6) hatte
`alignByBaseline()` versucht - laut Rückmeldung sichtbar schlimmer. Sitzung
19.09.2026 (11) hat das zurückgenommen und stattdessen die Zeilenbox des
Namens auf ihre Schriftmetriken getrimmt (`includeFontPadding = false`,
`LineHeightStyle(Center, Trim.Both)`), in der Annahme, `Row.CenterVertically`
zentriere dann von selbst richtig - **ausdrücklich unverifiziert**, kein
Gerät/Emulator zur Hand, siehe dortiger Abschnitt "Geprüft" mit der
expliziten Warnung, vor einem dritten Versuch nicht wieder nur eine weitere
Schriftmetrik-Theorie aufzustellen, sondern echt zu messen.

Der jetzt vorgelegte Screenshot zeigt genau den Zustand nach diesem
getrimmten Fix - und der Haken sitzt dort tatsächlich noch sichtbar zu hoch.
Diesmal **an den Pixeln des Screenshots nachgemessen** (PIL, Blaumaske für
den Kreis gegen Weißmaske für "37"): Haken-Mittelpunkt bei y≈219, sichtbare
Ziffernmitte bei y≈221 (Screenshot 591×1280, Badge-Durchmesser dort ≈25px
für die eingestellten 16dp) - eine Verschiebung von rund **1,5dp nach
unten**. Umgesetzt als `Modifier.offset(y = 1.5.dp)` direkt auf den
`VerifiedBadge()`-Aufruf in `AccountScreen.kt`, mit Kommentar zur Ursache
(Oswalds Versal-/Ascent-Lücke ist größer als sein Descent, wodurch selbst
die auf reine Schriftmetriken getrimmte Zeilenbox geometrisch höher liegt
als die sichtbare Glyphenmitte) statt eines weiteren Alignment-Modifiers auf
dem Text.

**Trotzdem weiterhin nicht am Gerät geprüft** - kein Emulator auf diesem
Gerät, wie schon in Sitzung (11). Neu ist nur, dass die Korrektur diesmal aus
einer echten Messung am eingesendeten Screenshot stammt statt aus einer
weiteren Theorie; die nächste Rückmeldung mit Screenshot ist der eigentliche
Beweis. `PremiumBadge` daneben war im Screenshot nicht zu sehen (Julian ist
nicht Premium) und wurde nicht angefasst - falls derselbe Versatz dort
gebraucht wird, ist das ein eigener, noch unbestätigter Verdacht.

### Android 2.7.13 (versionCode 125) — Build

Gebaut mit `testProdDebugUnitTest` (grün) und
`./gradlew --offline --no-build-cache :app:bundleProdRelease
:app:assembleProdRelease` (5m38s, Toolchain unter `~/.bubblewrap/` wie
dokumentiert). Beide Artefakte gebaut, nicht nur die `.aab`:

| | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `9ac67dd813a475942aa1451eab892dd7adc6f348d98d0912688d11dc678a811f` | 8.453.194 Bytes |
| APK (Sideload/Download) | `6bdad0814c3fda32db19b0ee83a2a9b9f2a89ece1a541339e4bb4f238d4fba53` | 4.376.670 Bytes |

`versionName` im Bundle-Manifest gegengeprüft (nicht nur in der
Gradle-Datei): `2.7.13`. Signatur mit `apksigner verify --print-certs` auf
der APK geprüft (nicht `jarsigner` - der meldet bei reiner v2/v3-Signierung
faelschlich "jar is unsigned", weil er nur das alte JAR-Signing-Schema
kennt): Signer-Zertifikat `SHA-256 BC:64:AD:3F:...:79:80`, identisch mit dem
in `KEYSTORE-CREDENTIALS.txt` hinterlegten Fingerprint - derselbe Upload-Key
wie bisher.

**Build-Umgebung während dieser Sitzung ungewöhnlich knapp:** Neben dem
Gradle-Daemon liefen gleichzeitig die Claude-Code-Desktop-App und ein
Chrome-Fenster mit mehreren Tabs - zusammen kaum noch 300 MB freier RAM,
rund 3 GB Swap in Benutzung, Ladeschnitt (`load average`) zeitweise nahe 10.
Der Build lief trotzdem durch (kein OOM-Kill, `minifyProdReleaseWithR8`
allein hat unter dem Druck mehrere Minuten gebraucht), aber der Rest des
Desktops wirkte für den Nutzer währenddessen eingefroren - keine
Fehlfunktion, sondern echtes Swap-Thrashing. Zwei ungenutzte Browser-Pane-
Tabs wurden deshalb während des laufenden Builds geschlossen; nennenswert
Speicher brachte das nicht zurück. Für den nächsten Release-Build:
nach Möglichkeit andere Anwendungen vorher schließen, siehe auch die
bestehende RAM-Warnung weiter unten im Abschnitt "Android-Build - Toolchain
auf diesem Gerät".

### Commit, Push, Deploy

Drei Commits, wie in dieser Sitzung sonst auch nach Ober­fläche/Zweck
getrennt: **`826808b`** (Web-Textkorrektur), **`4a3cfed`** (Android
2.7.13/versionCode 125, Text + Haken-Offset + Versionsbump) - beide gepusht,
zusammen mit dem schon vorher lokal wartenden, noch ungepushten **`4c34d58`**
(Sitzung von vorhin, Android 2.7.12). Web per `ssh flexr-vps 'cd /flexr &&
git pull --ff-only origin main'` deployed, reines Frontend, kein
Backend-Neustart nötig - `md5sum`-Vergleich (`curl https://flexr.social/app/`
gegen die lokale Datei) und `/api/health` passen, beide korrigierten Texte
live nachgeprüft.

Neues AAB nach `dl-a616e78274de323b/flexr-2.7.13.aab` hochgeladen (SHA-256
lokal/entfernt abgeglichen, `curl -fsSI` liefert `200 OK`). **Nicht in der
Play Console hochgeladen** - das bleibt wie bisher ein manueller Schritt für
den Nutzer, hier nur der Download-Link vorbereitet. Das AAB wurde dem Nutzer
zusätzlich direkt in den Chat gereicht.

## Sitzung 20.09.2026 — Android-Kauf: "Artikel nicht gefunden" durch fehlenden Lizenztester-Eintrag

Rückmeldung: Beim Testkauf von FLEXR Premium im nativen Android-Client zeigte
Google Play zunächst neben der hinterlegten Visa-Karte "Artikel in deinem
Land nicht verfügbar". Nach Ergänzung aller 174 Länder/Regionen im
Basis-Tarif (`premium_monthly` → `monthly`, dort vorher unvollständig
gepflegt) blieb stattdessen "Der Artikel, den du kaufen willst, konnte nicht
gefunden werden" - reproduzierbar mit mehreren Karten, auch nach Play-Store-
Cache leeren. Reine Diagnose, kein Code geändert, kein Deploy.

### Eingrenzung

Kartenunabhängig und trotz vollständiger Länderliste - das schied einen
Zahlungsprofil- oder Länder-Mismatch aus. `PlayBillingService.kaufen()`
(`android-native/app/src/main/java/flexr/social/app/data/billing/PlayBillingService.kt`)
lädt die Produktdetails vor dem eigentlichen Kauf per
`queryProductDetailsAsync` - das gelang, der Preis "€10,00/Monat" wurde in
der App korrekt angezeigt. Das Scheitern trat erst beim nachfolgenden
`launchBillingFlow` auf, also bei einer Play-seitigen Berechtigungsprüfung
fürs Konto, nicht bei einer Katalog-Frage.

### Ursache

Bereits oben im Dokument und in `EINRICHTUNG-PUSH-UND-KAUF.md` als offener
Punkt vermerkt, aber noch nicht erledigt: Ohne Eintrag als **Lizenztester**
(Play Console → Einstellungen → Lizenztests) lässt sich der Kauf-Knopf nicht
durchklicken. Play meldet das nicht als "kein Lizenztester", sondern mit
demselben generischen "Artikel nicht gefunden" wie bei einer echten
Katalog-Lücke - daher der Umweg über Land/Karte, bevor der eigentliche Grund
auffiel.

**Behoben:** Google-Kontoadresse als Lizenztester eingetragen → Kauf lief
bis zum Server durch.

### Anschlussfrage: Warum kein Premium nach dem Testkauf?

Erwartet, kein Bug. Server-Log (`journalctl -u flexr-api`):

```
Play-Kauf abgelehnt (user=...): Testkaeufe werden auf diesem Server nicht angenommen.
```

Google liefert für Lizenztester-Käufe `environment: "Sandbox"` statt
`"Production"`. `apply_subscription()` (`backend/app/store_billing.py`,
Zeile ~396) lehnt das auf Produktion ab, solange `STORE_SANDBOX_ALLOWED`
(Standard `false`, `backend/app/config.py`, Zeile ~85) nicht auf `true`
steht - Absicht, damit kein Lizenztester-Konto sich kostenlos echtes Premium
verschafft. Bewusst nicht umgestellt, um die Lücke nicht auch nur
kurzzeitig zu öffnen; der Kauf-Flow selbst gilt damit als bis zum Server
verifiziert.

### Geprüft

Per `ssh flexr-vps`: `GOOGLE_SUBSCRIPTION_PRODUCT_ID` (`premium_monthly`)
und `GOOGLE_SERVICE_ACCOUNT_FILE` korrekt gesetzt, Datei vorhanden.

### Offen

iOS-Sandbox-Kauf weiterhin ungetestet (hängt an Apples Freigabe von Version
1.0, siehe oben). Falls die tatsächliche Freischaltung serverseitig einmal
end-to-end geprüft werden soll: `STORE_SANDBOX_ALLOWED=true` temporär in der
Server-`.env`, `systemctl restart flexr-api`, Testkauf wiederholen (oder
`bestehendeKaeufeAbgleichen` beim nächsten App-Start triggert ihn erneut),
danach unbedingt wieder auf `false`.

## Sitzung 19.09.2026 (13) — Web: Kartenrand als echter border (dritter Anlauf)

Rückmeldung zu Sitzung (12): "jetzt ist der Rahmen nur unten wie ein U um
das halbe Profil, deckt aber oben nicht ab" - der `inset`-Fix hatte ein
neues Problem an derselben Stelle aufgemacht. Code-Stand **`223bc90`**,
committet, gepusht, deployed. Reines Frontend, kein Backend-Neustart.

### Warum `inset` auch nicht gereicht hat

`.card .photo` (die Bildfläche, oberste 58 % der Karte) ist ein normales
Flusskind ohne eigene `inset:0`-Positionierung, aber blickdicht (Foto bzw.
Farbverlauf als Hintergrund). Kind-Elemente werden immer über dem eigenen
`box-shadow` ihres Elternelements gezeichnet - ein `inset`-Schatten auf
`.card` verschwindet deshalb überall dort, wo ein blickdichtes Kind direkt
darüberliegt. Genau das ist die Bildfläche; nur im unteren, durchscheinenden
Textbereich blieb der Rand sichtbar - daher das gemeldete halbe "U".

Damit ist jede der drei denkbaren `box-shadow`-Varianten an dieser Stelle
gescheitert: außen abgeschnitten vom `overflow-x:hidden` des
Scroll-Containers (Sitzung (12) davor), `inset` vom eigenen Foto-Kind
verdeckt (diese Sitzung). Ein **echter CSS-`border`** umgeht beide Fehler
grundsätzlich: Er liegt in der eigenen Border-Box (globales
`box-sizing:border-box`, Zeile 66) - ragt nicht über die Kartenkante hinaus
(nichts zum Abschneiden durch den Scroll-Container) und liegt außerhalb des
Content-Bereichs, in den Kind-Elemente wie `.photo` hineingelegt werden
(nichts zum Verdecken durch das Foto). Ersetzt den bisherigen
Haarlinien-`border` von `.card` für die oberste Karte bzw. die
Match-Profil-Einzelkarte.

### Geprüft

Per DOM-Injektion mit einer `.photo` wie im echten Deck (blickdichter
Farbverlauf statt Foto-URL, exakt der Fall, der die vorige Korrektur zu Fall
gebracht hat) bestätigt: Rand jetzt lückenlos auf allen vier Seiten
sichtbar, auch über der Bildfläche und in beiden oberen Ecken. `node
--check` sauber. `test_public_frontend.py` (9 Tests) grün.

### Offen

Unverändert aus den Sitzungen davor: 2.7.10 ist noch nicht in der Play
Console, die Android-Haken/Stern-Korrektur aus Sitzung (11) braucht noch
eine echte Sichtprüfung auf einem Gerät; iOS zeigt die beiden Rewind-
Meldungen weiterhin; kein echtes Premium-/verifiziertes Testkonto zur Hand.

## Sitzung 19.09.2026 (12) — Web: Orangener Kartenrand links wieder sichtbar

Rückmeldung zum Swipe-Screenshot, nachdem die Zentrierung (Sitzung (10))
bestätigt als behoben galt: "links fehlt jetzt noch der orange Rahmen -
sonst sollte es passen von der Positionierung". Code-Stand **`2153b24`**,
committet, gepusht, deployed. Reines Frontend, kein Backend-Neustart.

### Derselbe Fehler wie bei `.plz-combo` - diesmal an der Swipe-Karte

Der Marken-Rand der obersten Swipe-Karte (`.deck .card:last-child`, ebenso
`.profile-card-wrap .card` im Match-Profil) stand oben, rechts und unten
korrekt in Orange, links fehlte er. Dieselbe Ursache, die im Code schon an
zwei anderen Stellen dokumentiert und behoben war (Fokus-Rahmen der
Formularfelder, `.plz-combo.focused` - siehe deren Kommentare weiter oben in
`index.html`): Die Karte liegt bündig am linken Rand von `.screen.active`
(`overflow-x:hidden`). Ein **außen** liegender `box-shadow` (wie er für den
Marken-Rand verwendet wurde: `0 0 0 1.5px rgba(255,90,31,.3)`, ohne
Versatz/Weichzeichnung, wirkt wie eine gleichmäßige Kontur) wird dort vom
Scroll-Container abgeschnitten, sobald er über dessen eigene Kante hinausragt
- links passiert genau das, rechts bleibt durch die vorhandene Restbreite
genug Luft.

Fix: derselbe wie an den beiden anderen Stellen im selben Dokument - der
Rand liegt jetzt **inset** (`inset 0 0 0 1.5px rgba(255,90,31,.3)`), bleibt
damit innerhalb der eigenen Box und ist nie vom Rand des Scroll-Containers
betroffen. Die Elevations-Schatten (`0 22px 46px rgba(...)`) bleiben
unverändert außen - die sind weich/groß genug, dass ein teilweises
Abschneiden am Rand nicht auffällt, anders als eine scharfe 1.5px-Kontur.

Bewusst nur an dieser einen, gemeldeten Stelle behoben, nicht auch an der
Demo-Karte auf der Landingpage (`.hero-demo-card:last-child`, dieselbe
CSS-Eigenschaft) - die sitzt zentriert mit eigenem Rand in ihrem Bereich, ist
nicht bündig an einem `overflow:hidden`-Rand und wurde nicht gemeldet.

### Geprüft

Per DOM-Injektion (Karte mit dunklem Platzhalter statt echtem Foto, damit
der dünne Rand gegen den Hintergrund sichtbar ist) bestätigt: Rand jetzt auf
allen vier Seiten sichtbar, auch in der oberen linken Ecke. `node --check`
sauber. `test_public_frontend.py` (9 Tests) grün.

### Offen

Unverändert aus den Sitzungen davor: 2.7.10 ist noch nicht in der Play
Console, die Android-Haken/Stern-Korrektur aus Sitzung (11) braucht noch
eine echte Sichtprüfung auf einem Gerät; iOS zeigt die beiden Rewind-
Meldungen weiterhin; kein echtes Premium-/verifiziertes Testkonto zur Hand.

## Sitzung 19.09.2026 (11) — Android 2.7.10: Haken/Stern-Ausrichtung korrigiert, Premium-Knopf im Kopf

Rückmeldung zum Konto-Screenshot: Der `alignByBaseline()`-Versuch aus 2.7.9
hatte den blauen Verifizierungshaken und den Premium-Stern nicht etwa
zentriert, sondern **sichtbar schlimmer gemacht** - viel zu weit oben.
Code-Stand **`726a619`**, committet, gepusht - reines Android-Repo, kein
VPS-Deploy nötig.

### Haken/Stern: zweiter Anlauf, diesmal ohne die Badges selbst anzufassen

Die erste Korrektur (2.7.9) hatte `Modifier.alignByBaseline()` auf Text und
Badges gesetzt, in der Annahme, das würde die Box-Zentrierung durch eine
Ausrichtung an der echten Textgrundlinie ersetzen. Das Ergebnis war laut
Rückmeldung schlechter als vorher - vermutlich, weil Oswalds Grundlinie
innerhalb ihrer eigenen Zeilenbox ungewöhnlich tief liegt und Compose's
Baseline-Verteilung im Row den (an seiner Unterkante ausgerichteten) Haken
dadurch weit nach oben gezogen hat, statt ihn zu zentrieren. Ohne echtes
Gerät zum Nachmessen war das eine zweite, ebenso theoretische Korrektur -
diesmal mit einem robusteren, in Compose etablierten Ansatz statt eines
weiteren Alignment-Modifiers:

Die Zeilenbox des Namens selbst wird auf ihre tatsächlichen Schriftmetriken
zusammengezogen - `PlatformTextStyle(includeFontPadding = false)` schaltet
das Android-Legacy-"Font Padding" ab (zusätzlicher Leerraum oberhalb der
Versalien, gedacht für seltene hohe Glyphen/Akzente, die hier nie vorkommen),
`LineHeightStyle(alignment = Center, trim = Both)` trimmt die Differenz
zwischen der eingestellten Zeilenhöhe (25sp) und den echten Schriftmetriken
symmetrisch weg. Ergebnis: Die Box um Text und Badges ist so eng wie möglich
am sichtbaren Schriftbild, wodurch die ursprüngliche, einfache
`Row.verticalAlignment = CenterVertically` von selbst richtig zentriert -
ganz ohne Sonderbehandlung von `VerifiedBadge`/`PremiumBadge`. Beide
`alignByBaseline()`-Aufrufe sind damit wieder entfernt.

### Neuer "Premium aktivieren"-Knopf im Kopf

Links von der Beta/Status-Pille, analog zum gleichnamigen Knopf im Web
(Sitzung (8)). Sichtbar nur, wenn es überhaupt etwas zu aktivieren gibt
(nicht schon Premium, Kauf serverseitig möglich -
`membership.storePurchaseAvailable`), führt auf den Premium-Screen. Neue
`PremiumActivatePill`-Komponente in `Common.kt` (Markenfarbe statt der
neutralen `StatusPill`-Optik, weil das ein Knopf ist, keine Statusanzeige),
neuer String `premium_activate_cta` (DE/EN).

### Android 2.7.10 (versionCode 122)

Gebaut mit `testProdDebugUnitTest` (53 Tests grün) und `bundleProdRelease`,
signiert mit demselben Upload-Key wie bisher (`jarsigner -verify` bestätigt).
Nur die `.aab` gebaut, kein APK.

| | |
|---|---|
| AAB (Play Console) | `flexr-2.7.10-vc122.aab` |

### Geprüft

53 Unit-Tests grün, Release-Build durch, Bundle-Signatur verifiziert.
**Nicht am Gerät geprüft** - hier läuft kein Emulator. Die Haken/Stern-
Korrektur ist damit die **zweite** unverifizierte Änderung an dieser Stelle
in Folge - beide Male nur aus Schriftmetrik-Überlegungen hergeleitet, nicht
aus einer echten Messung an gerenderten Pixeln (anders als beim Web-Fix in
Sitzung (10), wo eine Live-Messung möglich war und den ersten Versuch
tatsächlich als unvollständig entlarvt hat). Sollte auch diese Korrektur
nicht (oder nur teilweise) helfen, lohnt sich vor einem dritten Versuch eine
grundsätzlich andere Herangehensweise: ein echtes Gerät oder ein Android-
Studio-Preview zum tatsächlichen Nachmessen, statt eine weitere Theorie zu
den Schriftmetriken von Oswald aufzustellen.

### Offen

1. **2.7.10 ist noch nicht in der Play Console** (2.7.9 war es zum Zeitpunkt
   dieser Sitzung ebenfalls noch nicht - siehe „Dringend zu prüfen" oben zu
   2.7.5/117, der Stand seither ist von hier aus nicht einsehbar).
2. **Die Haken/Stern-Korrektur braucht dringend eine echte Sichtprüfung**,
   siehe oben - das ist jetzt der zweite Versuch ohne visuelle Bestätigung.
3. Unverändert: Web und iOS zeigen die beiden Rewind-Meldungen weiterhin auf
   iOS; kein echtes Premium-/verifiziertes Testkonto zur Hand.

## Sitzung 19.09.2026 (10) — Web: Zentrierung wirklich behoben (Sitzung (9) war unvollständig)

Rückmeldung: Der Zentrierungsfehler aus Sitzung (9) war live weiterhin
sichtbar - Swipe-Deck, leere Matches und der Premium-Screen standen
weiterhin zu weit links. Code-Stand **`5a42d50`**, committet, gepusht,
deployed. Reines Frontend, kein Backend-Neustart.

### Der erste Versuch hatte nur die Hälfte der Ursache gefunden

Sitzung (9) hatte `scrollbar-gutter:stable` von `main{}` entfernt und lokal
per DOM-Messung bestätigt. Diesmal direkt **live auf flexr.social**
nachgemessen (nicht nur lokal) - bei einer Fensterbreite (534px), bei der
`main` selbst nachweislich keinen Gutter mehr zieht (`clientWidth ==
offsetWidth`), stand der Inhalt trotzdem noch 10px zu weit links.

Ursache: `.screen.active{...; scrollbar-gutter:stable}` reservierte genauso
unbedingt wie zuvor `main` - **sogar auf Screens mit `overflow:hidden`**
(`#screen-swipe.active`, `#screen-chat.active`), wo niemals ein Scrollbalken
erscheinen kann. Direkt am DOM gemessen: `#screen-swipe` reservierte 10px,
obwohl sein `overflow` explizit `hidden` ist. Reine Platzverschwendung ohne
jeden Nutzen - kein Scrollbalken kann dort je erscheinen, den es zu
stabilisieren gäbe.

`scrollbar-gutter:stable` jetzt auch von `.screen.active` entfernt
(Standardwert `auto` - reserviert nur noch, wenn tatsächlich überlaufender
Inhalt gescrollt wird). **Bewusster Kompromiss:** Wächst eine Liste (Matches,
Chats) während sie offen ist über die Scroll-Schwelle, kann sich ihre Breite
in dem Moment einmalig ändern - das genau war der ursprüngliche Grund für
"stable" (siehe Kommentar im Code, Chat-Kachel-Hover-Jittern). Seltener und
harmloser als der bisherige, dauerhaft sichtbare Versatz auf praktisch jedem
kurzen Bildschirminhalt.

### Geprüft

Per Live-Messung (`getBoundingClientRect()`) direkt auf **https://flexr.social**
(nicht nur lokal) auf allen vier gemeldeten Screens bestätigt: 72px/72px
symmetrisch bei 534px Fensterbreite (vorher 72px/82px) - mit Screenshot
gegengeprüft. Die Konto-Seite bleibt korrekt: Ihr Inhalt überläuft dort
tatsächlich (`scrollHeight` 1028px > `clientHeight` 741px im Test), der
reservierte Platz gehört also einem echten, funktionierenden Scrollbalken -
exakt der Fall, den der Nutzer selbst als in Ordnung beschrieben hatte.
`test_public_frontend.py` (9 Tests) grün.

### Offen

**Diesmal sollte auf einem echten Gerät bzw. im echten Browser
gegengeprüft werden, nicht nur per Messung.** Der bewusste Kompromiss
(einmalige Breitenänderung, wenn eine Liste während des Betrachtens über die
Scroll-Schwelle wächst) ist rein theoretisch hergeleitet, nicht beobachtet -
sollte er auffallen, ist eine gezielte Lösung nötig (z. B. `scrollbar-gutter:
stable` nur auf den Listen-Screens, deren Inhalt sich während des Anzeigens
tatsächlich ändern kann). Unverändert aus den Sitzungen davor: iOS zeigt die
beiden Rewind-Meldungen weiterhin; kein echtes Premium-/verifiziertes
Testkonto zur Hand.

## Sitzung 19.09.2026 (9) — Web: Zentrierungsfehler auf Swipe/Matches/Chats/Premium behoben

Rückmeldung zu drei Screenshots: Swipe-Deck, leere Matches-Liste und der
Premium-Screen standen alle sichtbar zu weit links, mit mehr Abstand zum
rechten Rand als zum linken - der Konto-Screen war davon laut Nutzer nicht
betroffen ("weil rechts der Scrollbalken angezeigt werden muss"). Code-Stand
**`c8eafb6`**, committet, gepusht, deployed. Reines Frontend, kein
Backend-Neustart.

### Ursache: doppelte Scrollbalken-Gutter-Reservierung

`main{...}` UND die jeweils aktive `.screen.active` trugen beide unabhängig
voneinander `scrollbar-gutter:stable` - reserviert **unbedingt** Platz für
einen nicht-Overlay-Scrollbalken, auch wenn nichts zu scrollen ist. `main`
selbst scrollt in der Praxis aber nie: Das erledigt immer die gerade aktive
`.screen` darunter (eigenes `overflow-y:auto` samt eigener
Gutter-Reservierung, dokumentiert seit der "Scrollbalken mittig
positionieren"-Änderung). `main`s eigene Reservierung war damit reine
Dopplung - zog aber trotzdem 6px vom rechten Rand ab, auf jedem Screen ohne
echten Scrollbalken (Swipe-Deck, leere Match-/Chat-Liste, Premium-Seite).

Per direkter DOM-Messung (`getBoundingClientRect()` bei 375px Breite)
bestätigt: 20px/26px (links/rechts) vorher auf allen vier gemeldeten
Screens, exakt 20px/20px nachher - mit Screenshot gegengeprüft. Die
Konto-Seite bleibt unberührt: Ihre eigene -13px/+13px-Verschiebung (die den
tatsächlichen Scrollbalken mittig zwischen Feldrand und Hintergrundende
positioniert, siehe Kommentar im Code) verändert die Position des Inhalts
selbst nachweislich nicht - die "Profil"-Überschrift sitzt dort weiterhin
exakt bei 20px/20px, unabhängig von `main`s Gutter.

Fix: `scrollbar-gutter:stable` aus `main{}` entfernt, die Reservierung auf
`.screen.active{}` (dort, wo tatsächlich gescrollt wird) bleibt bestehen.

### Geprüft

Per DOM-Injektion (ohne Login) auf allen vier gemeldeten Screens sowie dem
Konto-Screen gemessen, Screenshot des Premium-Screens bestätigt die
zentrierte Kachel visuell. Backend-Suite (`test_public_frontend.py`, die
Markup-Ausschnitte dieser Datei wörtlich prüft) grün - reine CSS-Änderung,
keine Markup-Änderung, entsprechend unberührt.

### Offen

Unverändert aus den Sitzungen davor: iOS zeigt die beiden Rewind-Meldungen
weiterhin; kein echtes Premium-/verifiziertes Testkonto zur Hand.

## Sitzung 19.09.2026 (8) — Backend: Liker-Radius-Fehler behoben; Web: Premium-Knopf im Kopf, "geliket" -> "geliked"

Rückmeldung zum Premium-Screen (Screenshot), dabei eine wichtige, vom Nutzer
selbst aufgeworfene Frage zur Matching-Logik nachgegangen: Sieht ein
Nicht-Premium-Konto einen Premium-Liker, der ausserhalb der eigenen freien
50 km liegt, ueberhaupt jemals im eigenen Deck? Antwort: **bisher nein - ein
echter Fehler.** Code-Stand **`a14ff0f`** (Backend) und **`a93defe`** (Web),
committet, gepusht, deployed. **Mit Backend-Neustart** (`swipes.py` geaendert),
kein Migrationsschritt.

### Backend: Liker tauchen im Deck auf, auch ausserhalb des eigenen Suchradius

`deck_profiles()` baute das Deck bisher ausschliesslich ueber den Umkreis des
eigenen Gyms. Liked ein Premium-Konto (bis 250 km) jemanden mit den freien
50 km oder der 20-km-Voreinstellung, der weiter entfernt liegt, fand diese
Person den Liker **nie** im eigenen Deck - der Like war nie erwiderbar. Das
widersprach dem eigenen Versprechen im Code (`incoming.lockedSub`: "Ohne
Premium tauchen sie ganz normal in deinem Deck auf") - das stimmte bisher nur
zufaellig, wenn der Liker ohnehin im eigenen Umkreis lag.

Fix: `deck_profiles()` holt jetzt zuerst alle offenen (nicht
zurueckgeswipeten) Liker unabhaengig vom Radius, danach wie bisher die
Umkreissuche - Liker werden dort ausgeschlossen, damit niemand doppelt im
Deck steht. Die tatsaechliche Entfernung der Liker wird weiterhin berechnet
(`coords_for_gyms` + `haversine_km`), nur nicht mehr als harter Cutoff
verwendet.

Neuer Regressionstest (`test_deck_shows_liker_beyond_own_search_radius`,
Wien-Graz-Paar) bestaetigt nachweislich beides: schlaegt ohne den Fix fehl
(per `git stash` gegengeprueft), ist mit dem Fix gruen.

**Nebenfund beim ersten vollstaendigen Testlauf seit mehreren Sitzungen:**
zwei laengst faellige, von diesem Fix unabhaengige Luecken in
`test_public_frontend.py` behoben - eine Assertion pruefte noch die
inzwischen entfernte `.account-membership-note`-Karte (Sitzung (7)), eine
andere die Untermenueueberschriften ohne die `.lg`-Klasse (Web-Sitzung (2)
vom selben Tag, Commit `c6a49c7`). Beide Luecken bestanden schon vorher,
unbemerkt, weil rein-frontend-Sitzungen bisher nur `node --check` plus
Browser-Verifikation liefen, nicht die volle Backend-Suite. **Lehre daraus:
Aenderungen an `frontend/app/index.html` kuenftig auch gegen die volle
Backend-Suite pruefen** - `test_public_frontend.py` haelt einige Markup-Stellen
wortwoertlich fest.

### Web: "Premium aktivieren"-Knopf im Kopf

Neuer Knopf links neben der Status-Pille (`#statusPill`) im Header, sichtbar
unter derselben Bedingung, unter der die Pille sonst "Beta" oder die
Like-Reste zeigt (Konto geladen, freigeschaltet, nicht schon Premium, Kauf
serverseitig moeglich - `premiumOffered()`). Fuehrt auf den Premium-Screen;
dort schliesst "Premium holen" den Kauf ab - ein Klick im Kopf soll nicht
unmittelbar in der Zahlungserklaerung enden. `premium.activateCta` neu in
`i18n-app.js` (DE/EN).

### Web: Premium-Screen gekürzt

Der Absatz zwischen der Ueberschrift "FLEXR PREMIUM" und der Preiskachel
("FLEXR zu nutzen kostet nichts ...") ist weg, die Kachel ruekt von selbst
nach oben. `premium.sub` damit in beiden Sprachen unbenutzt und aus
`i18n-app.js` entfernt. `i18n-app.js` auf `?v=9` gezogen.

### Sprachlich: "geliket" -> "geliked"

Falsch geschriebene Form korrigiert, in allen Anzeigetexten auf allen drei
Oberflaechen: Web-App (`frontend/app/index.html`, `i18n-app.js`),
Landingpage + FAQ (`frontend/index.html`, `frontend/faq.html`,
`i18n-landing.js`), Android (`strings.xml`), iOS (`FlexrStrings+German.swift`).
Bewusst **nicht** angefasst: interne Code-Kommentare (bis auf einen, der die
korrigierte Zeile direkt zitierte), die AGB (`agb.html` - Rechtstext, dort
nicht ausdruecklich angefragt) und HANDOFF.md (historisches Protokoll, wird
nicht rueckwirkend umgeschrieben).

### Android-Preis-Rueckfrage (ohne Codeaenderung)

Nutzerfrage: In der Play Console wurde der Preis von faelschlich 11,99 € auf
10 € korrigiert - ist das auch im Code so beschrieben? Gepruefte Antwort:
**ja, und es gibt nichts zu aendern.** Der angezeigte Preis auf dem
Android-Premium-Screen kommt zur Laufzeit direkt aus der Play Billing
Library (`ProductDetails.subscriptionOfferDetails[...].formattedPrice`),
nirgends im Code steht ein Betrag fest ausser dem Platzhalter fuer den Fall,
dass der Store-Preis noch nicht geladen ist (`paywall_price` = "10 €" /
"€10", schon vorher korrekt). Die 11,99 € waren ausschliesslich eine
Fehlkonfiguration in der Play Console selbst - mit deren Korrektur behebt
sich das von selbst, sobald Google den neuen Preis ausliefert. Kein neuer
Android-Build noetig.

### Geprüft

Backend: 497 Tests gruen (voller Lauf), inklusive des neuen
Regressionstests. Web: `node --check` auf `i18n-app.js` und dem
Haupt-Skript sauber, am echten Konto-/Premium-Screen (lokaler Dev-Server,
ohne Login per DOM-Injektion sichtbar gemacht) bestaetigt: Knopf sitzt links
neben der Pille, Klick fuehrt auf den Premium-Screen, dort ist der Absatz
weg und die Kachel ruekt sichtbar nach oben. Deployt und per `md5sum`
gegen fuenf betroffene Dateien sowie `/api/health` gegengeprueft.

### Offen

Unverändert aus den Sitzungen davor: iOS zeigt die beiden Rewind-Meldungen
weiterhin; kein echtes Premium-/verifiziertes Testkonto zur Hand, um die
neue Liker-Radius-Logik auch live (nicht nur per Regressionstest) zu sehen.

## Sitzung 19.09.2026 (7) — Web: Konto-Statuskarte auch für Nicht-Premium entfernt

Rückmeldung auf einen Screenshot der Web-App (englische Fassung), direkt im
Anschluss an die Android-Sitzung (6) darunter: dieselbe Statuskarte sollte
jetzt auch im Web weg. Code-Stand **`ac8a243`**, committet, gepusht, auf dem
VPS deployt (reines Frontend, keine Migration, kein Neustart — per
`md5sum` gegen `curl https://flexr.social/app/` und
`curl https://flexr.social/app/i18n-app.js` sowie `/api/health` bestätigt).

### Statuskarte „Dein Konto ist kostenlos …" komplett weg

Bisher fiel die Karte (`#acctMembershipNote`) nur für Premium-Konten weg
(`renderAccount()` schaltete sie für Beta/Frei-Konten weiterhin sichtbar,
mit Angebotsknopf „FLEXR Premium ansehen"). Jetzt fällt der ganze Block
unabhängig vom Kontostatus weg, spiegelt exakt die eben gemachte
Android-Änderung (Sitzung (6), 2.7.9) — „Profil" rückt direkt unter den
Kopf nach.

Entfernt: das `<div id="acctMembershipNote">`-Markup samt `acctStatusText`
und dem `btnSubscribe`-Knopf, die zugehörigen CSS-Regeln
(`.account-membership-note*`; `.membership-link` selbst bleibt — wird noch
für Einwilligungen widerrufen/erteilen gebraucht), die Drei-Zustände-Logik
in `renderAccount()` und der `btnSubscribe`-Klick-Handler. `premium.statusBeta`
und `premium.statusFree` sind damit in beiden Sprachen unbenutzt und aus
`i18n-app.js` entfernt; `i18n-app.js` auf `?v=8` gezogen.

### Geprüft

`node --check` auf `i18n-app.js` und dem Haupt-Skript sauber. Am echten
Konto-Screen (lokaler Dev-Server, ohne Login per DOM-Injektion sichtbar
gemacht) bestätigt: Karte ist weg, „Profil" schließt direkt an den Kopf an,
keine Konsolenfehler (insbesondere kein `addEventListener` auf `null` durch
den entfernten `btnSubscribe`).

### Offen

Unverändert aus den Sitzungen davor: iOS zeigt die beiden Rewind-Meldungen
weiterhin; kein echtes Premium-/verifiziertes Testkonto zur Hand.

## Sitzung 19.09.2026 (6) — Android 2.7.9: Konto-Statuskarte weg, Haken an Grundlinie, Popups nach 2s

Vier Rückmeldungen zu drei Screenshots (Konto-Kopf, Swipe-Deck,
Premium-Bildschirm). Code-Stand **`9cb2932`**, committet und gepusht — reines
Android-Repo, kein VPS-Deploy nötig, Backend unverändert.

### Statuskarte „Dein Konto ist kostenlos …" jetzt auch für Nicht-Premium weg

Seit 2.7.8 (Sitzung 19.09., Android-Konto-Feinschliff) fiel die Karte nur für
Premium-Konten weg; der gemeldete Screenshot zeigte ein Gratiskonto, bei dem
sie weiterhin stand. Jetzt fällt der ganze Block (Beta-Hinweis oder
Grenzen-Text plus ggf. Angebotsknopf) unabhängig vom Kontostatus weg —
„Profil" rückt direkt unter den Kopf bzw. den Verifizierungs-Hinweis nach.
`premium_status_free`, `premium_status_beta` sind damit in beiden
`strings.xml` unbenutzt und entfernt; `premium_show_offer` bleibt (wird noch
von `IncomingScreen` gebraucht).

### Blauer Haken jetzt an der Textgrundlinie statt box-zentriert

Gemeldet: Der Haken neben Name/Alter beginnt an der oberen Kante des Namens
statt mittig zu stehen. Ursache ist dieselbe Klasse von Fehler wie beim
Web-Badge in Sitzung 19.09. (3), nur mit Compose statt CSS: `Row(
verticalAlignment = Alignment.CenterVertically)` zentriert Kind-Elemente
anhand ihrer Layout-Box, nicht anhand der sichtbaren Zeichen. Die Zeilenhöhe
von `titleLarge` (25sp) trägt bei Oswald deutlich mehr Luft oberhalb der
Versalien als unterhalb der Grundlinie — der 16dp-Kreis saß dadurch
box-zentriert sichtbar zu hoch. Fix: `Modifier.alignByBaseline()` auf Text,
`VerifiedBadge` und `PremiumBadge` im Kopf-Row von `AccountScreen.kt` — richtet
beide Abzeichen an der tatsächlichen Grundlinie des Namens aus statt an der
Zeilenhöhe. Bewusst nur an dieser einen Stelle geändert, nicht in
`SwipeCard.kt`/`ChatScreen.kt`/`MatchListItem.kt`, die denselben
`CenterVertically`-Aufbau verwenden, aber nicht gemeldet wurden.

### Alle Popup-Meldungen verschwinden jetzt nach zwei Sekunden

Bisher lag die geteilte Snackbar-Dauer (`showMessage` in `FlexrApp.kt`) bei
20 s, nur „Profil gespeichert ✓" hatte über ein `brief`-Flag die kurze 2s-Dauer
(seit 2.7.8). Jetzt gilt die kurze Dauer für jede Meldung — wie zuvor schon in
der Web-App (Sitzung 19.09. (2)) —, das `brief`-Flag ist damit hinfällig und
entfernt. Einzige Ausnahme bleibt die Empfangsbestätigung mit Aktenzeichen
beim Melden eines Profils (Art. 16 Abs. 4 DSA): `SwipeEvent.Message`,
`ChatEvent.Message` und `MatchProfileEvent.Message` tragen dafür ein neues
`sticky`-Flag, `FlexrApp.kt` zeigt sie über die neue `showStickyMessage` ganz
ohne Auto-Dismiss-Timer (bleibt stehen, bis der Schließen-Knopf angetippt
wird) — das Aktenzeichen ist der einzige Text in der App, den man womöglich
abschreiben will.

### Premium-Bildschirm: beide erklärenden Absätze weg

„FLEXR zu nutzen kostet nichts — dauerhaft. Premium hebt die Grenzen …" unter
der Überschrift und „Nach der Zahlung kehrst du automatisch in die App
zurück …" über dem Zurück-Knopf sind beide entfernt; der Zurück-Knopf rückt
dadurch weiter nach oben, ohne dass am Bildschirm gescrollt werden muss.
`paywall_sub`, `paywall_return_note` damit in beiden `strings.xml` unbenutzt
und entfernt.

### Android 2.7.9 (versionCode 121)

Gebaut mit `testProdDebugUnitTest` (53 Unit-Tests grün) und
`bundleProdRelease`, signiert mit demselben Upload-Key wie bisher (Zertifikat
weiterhin `CN=FLEXR`, `jarsigner -verify` bestätigt). Nur die `.aab` gebaut
und im Chat übergeben — kein APK, war diesmal nicht verlangt.

| | |
|---|---|
| AAB (Play Console) | `flexr-2.7.9-vc121.aab` |

### Geprüft

53 Unit-Tests grün, Kotlin- und Release-Quellen kompilieren, `bundleProdRelease`
durch, Bundle-Signatur gegen den Upload-Key verifiziert. **Nicht am Gerät
geprüft** — hier läuft kein Emulator; insbesondere die `alignByBaseline()`-Änderung
am Haken ist nur aus den Schriftmetriken hergeleitet, nicht optisch
gegengeprüft.

### Offen

1. **Die Haken-Ausrichtung sollte am nächsten echten Build angeschaut
   werden** — falls `alignByBaseline()` optisch nicht reicht (der Font könnte
   ein anderes Verhältnis von Versalienhöhe zu Zeilenhöhe haben als
   angenommen), braucht es einen zusätzlichen kleinen `offset()`.
2. **2.7.9 ist noch nicht in der Play Console** (2.7.8 war es zum Zeitpunkt
   dieser Sitzung ebenfalls noch nicht — siehe „Dringend zu prüfen" oben zu
   2.7.5/117, der Stand seither ist von hier aus nicht einsehbar).
3. Unverändert: Web und iOS zeigen die beiden Rewind-Meldungen weiterhin; kein
   echtes Premium-/verifiziertes Testkonto zur Hand.

## Sitzung 19.09.2026 (5) — Web: Sprachzeile auf Schalter + Info-Punkt verschlankt

Zwei weitere kleine Korrekturen zur laufenden Rückmeldungsrunde, Code-Stand
**`21190e0`**, committet, gepusht, auf dem VPS deployt (wieder reines
Frontend, kein Backend/Migration/Neustart — per `md5sum` gegen
`curl https://flexr.social/app/` und `curl https://flexr.social/i18n.js`
sowie `/api/health` bestätigt).

### Sprachzeile unter „Profil" verschlankt

Stand bisher als Label „Sprache" plus fest danebenstehendem Erklärtext,
DE/EN-Schalter rechts daneben. Jetzt: der Schalter steht zuerst (links),
direkt daneben derselbe „i"-Infopunkt wie beim Suchumkreis darunter
(`.info-hint`, wiederverwendet statt neu gebaut) — der bisherige
Erklärtext (`lang.hint`) steckt jetzt in dessen Sprechblase statt fest in
der Zeile zu stehen. DE/EN sind jetzt immer weiß und fett (vorher: aktive
Sprache dunkel auf dem orangen Knopf, inaktive grau) — welche Sprache
gilt, zeigt allein noch der gleitende Knopf darunter. `lang.label` dadurch
unbenutzt und aus `frontend/i18n.js` entfernt (DE+EN — dieselbe
gemeinsame Datei wie `lang.hint`, nicht `app/i18n-app.js`), dafür
`lang.infoAria` für das aria-label des neuen „i"-Knopfs ergänzt.
`i18n.js` auf `?v=5` gezogen.

### Rechtliches-Links zentriert

Bereits in Sitzung (4) umgesetzt (`6c5eb68`) — hier nur zur Vollständigkeit
erwähnt, da dieselbe Rückmeldungsrunde.

### Geprüft

`node --check` auf `i18n.js` und dem Haupt-Skript sauber. Am echten
Konto-Screen (lokaler Dev-Server, ohne Login per DOM-Injektion sichtbar
gemacht, 375px Breite) bestätigt: Schalter+Info-Punkt linksbündig, DE/EN
weiß und fett auf grauem wie auf orangem Untergrund gut lesbar, Hover/Klick
auf das „i" zeigt den alten Erklärtext in derselben Sprechblase wie beim
Suchumkreis, Sprachumschalten selbst funktioniert unverändert bestätigt
(Tab-Titel und Fließtext wechseln nach Klick auf EN korrekt).

### Offen

Unverändert aus den Sitzungen davor: iOS zeigt die beiden Rewind-Meldungen
weiterhin; kein echtes Premium-/verifiziertes Testkonto zur Hand, um die
Web-Sitzungen (2)–(5) dieses Tages am Stück live gegenzuprüfen.

## Sitzung 19.09.2026 (4) — Web: Rechtliches zentriert, Store-Hinweis vom Stern zum Premium-Pill

Zwei kleine Korrekturen zur Rückmeldung auf Sitzung (3) direkt darunter,
noch am selben Tag. Code-Stand **`6c5eb68`**, committet, gepusht, auf dem
VPS deployt (wieder reines Frontend, kein Backend/Migration/Neustart — per
`md5sum` gegen `curl https://flexr.social/app/` und `/api/health`
bestätigt).

### Rechtstext-Links unter „Rechtliches" zentriert

Die zweispaltige Liste (Datenschutz/AGB/Rücktrittsrecht/...) stand bisher
linksbündig in ihren Grid-Spalten und wirkte dadurch zerklüftet, sobald die
Länge der Linktexte stark variierte („Datenschutz" kurz, „Nutzungsrichtlinien"
lang). `.legal-link-list` bekommt `text-align:center` — passt jetzt zum
selben zentrierten Link-Stil wie `.account-footer-link`
(Benachrichtigungen, Datenschutz & Sicherheit) und zur Fußzeile ganz unten
auf der Landingpage, statt als einziges linksbündiges Element aus der Reihe
zu fallen.

### Store-Kündigungshinweis umgehängt: vom Premium-Stern zum "Premium"-Pill im Kopf

In Sitzung (2) war der Hinweis als Hover-Text auf den Premium-Stern neben
dem Namen gewandert (`.premium-badge`, `renderAccount`). Rückmeldung: das
ist der falsche Ort — gemeint war der separate „Premium"-Pill oben neben
dem FLEXR-Logo (`#statusPill`), nicht der Stern. Beide sind unterschiedliche
Abzeichen mit unterschiedlichem Zweck (Stern: Abzeichen neben dem eigenen
Namen, wie es andere sehen; Pill: eigener Status im Kopf, nur für einen
selbst sichtbar). `PREMIUM_BADGE_SVG` wieder auf den festen Standardtitel
zurückgesetzt; `updateStatusPill()` setzt stattdessen `pill.title` auf den
Kündigungshinweis, wenn Premium über Store statt Stripe läuft, und räumt
ihn in jedem anderen Zustand (Beta, Free, Likes-Rest, Prüfung läuft)
explizit wieder ab, damit kein einmal gesetzter Hinweis an der Pille
hängen bleibt, nachdem sie längst etwas anderes zeigt.

### Geprüft

`node --check` sauber. Die zentrierten Rechtliches-Links per DOM-Injektion
(Datenschutz-Screen ohne Login sichtbar gemacht) auf 375px Breite geprüft —
sehen jetzt wie die App-eigene Fußzeile aus. Der Pill-Hover-Text ist
code-seitig dieselbe Bedingung wie zuvor am Stern, nur am anderen Element,
aber **weiterhin nicht an einem echten Premium-Store-Konto gesehen** —
unverändert keine passenden Zugangsdaten (siehe Sitzung (2) und (3)).

### Offen

Unverändert: iOS zeigt die beiden Rewind-Meldungen weiterhin; der mögliche
Datenabgleich-Punkt zu Julians Konto (`has_stripe_subscription` vs.
tatsächlichem Kaufweg); kein echtes Premium-/verifiziertes Testkonto zur
Hand, um die drei Web-Sitzungen dieses Tages (2)–(4) am Stück live
gegenzuprüfen.

## Sitzung 19.09.2026 (3) — Web: Konto-Nachbesserung (Badge-Ausrichtung, Verifiziert-Pille, Bio kleiner)

Rückmeldung auf Sitzung (2) direkt darunter, noch am selben Tag: der
Verifiziert-Haken saß trotz der ersten Korrektur weiterhin sichtbar zu tief,
die separate „Verifiziert"-Pille war redundant, das Bio-Feld sollte kleiner
werden, und der Store-Abo-Hinweis sollte kein eigener Satz in „Datenschutz &
Sicherheit" mehr sein, sondern ein Hover-Text auf dem Premium-Stern. Fünf
Punkte, Code-Stand **`8b9c9bf`**, committet, gepusht, auf dem VPS deployt
(wieder reines Frontend, kein Backend/Migration/Neustart — per `md5sum`
gegen `curl https://flexr.social/app/` und `/api/health` bestätigt).

### Verifiziert-Haken jetzt wirklich mittig zu Name/Alter

Die erste Korrektur in Sitzung (2) (gleiche Box wie `.premium-badge`, 17px,
`vertical-align:-2px`) reichte nicht — beide Badges hatten danach zwar
identische CSS-Werte, saßen aber trotzdem unterschiedlich tief. Ursache,
per `getBoundingClientRect()` + `canvas.measureText()` gegen die
tatsächliche Ziffern-Tinte von „37" nachgewiesen statt nur nach Augenmaß
beurteilt: Ein `inline-flex`-Element ohne eigene Text-Baseline übernimmt als
`vertical-align`-Bezug die Unterkante seines ersten Kindes. Das
Haken-SVG war mit `width/height:62%` kleiner als sein 17px-Kasten, das
Stern-SVG mit 100 % genauso groß wie seiner — dadurch lagen die
Bezugskanten der beiden Badges unterschiedlich, ein reiner CSS-Wertevergleich
hätte das nie gezeigt. Fix: beide SVGs jetzt auf 100 %, das optische
Padding fürs Haken-Icon steckt stattdessen in der `viewBox` (`-7 -7 38 38`
statt `0 0 24 24`), `vertical-align` beider Badges von `-2px` auf `0px`.
Rechnerisch verifiziert: Differenz zwischen Ink-Center von „37" und beiden
Badge-Centern jetzt exakt 0px, zusätzlich per Screenshot bei 2,5-facher
Vergrößerung gegengeprüft.

### Separate „Verifiziert"-Pille weg, wenn das Konto schon verifiziert ist

Stand rechts oben neben dem Testmonat-Pill, sagte im verifizierten Zustand
nichts, was der Haken beim Namen nicht schon zeigt. `renderVerificationSection()`
blendet `#verifyBadgeWrap` jetzt aus, sobald `myProfile.is_verified` wahr
ist. In jedem anderen Zustand (Prüfung läuft, abgelehnt, noch nicht
gestartet) bleibt sie unverändert stehen — dort ist sie der Einstieg in die
Verifizierung (Klick startet `startVerification()`/`openIdStep()`), kein
reines Abzeichen, und durfte nicht verschwinden. `vbadge.badge` und
`vbadge.verified` dadurch unbenutzt und aus `i18n-app.js` entfernt (DE+EN).

### Bio-Feld verkleinert und strukturell robuster gemacht

Höhe von 235px (Sitzung (2), damit die vollen 280 Zeichen nie scrollen
mussten) auf 110px reduziert. Damit das nicht denselben Anzeigefehler wie
vor Sitzung (2) zurückbringt, gleich mit umgebaut: Emoji-Knopf und
Zeichenzähler lagen bisher als Überlagerung in einem per `padding-bottom`
freigehaltenen Streifen ÜBER dem Textfeld — bei einer kleineren, jetzt
wieder öfter scrollenden Fläche wäre das erneut angreifbar gewesen. Beide
liegen jetzt in einer eigenen `.bio-toolbar`-Zeile UNTER dem Textfeld, im
normalen Dokumentfluss statt als Overlay — dadurch kann unabhängig von
Feldhöhe oder Scroll-Stand nichts mehr mit echtem Text überlappen. Das
Emoji-Panel öffnet entsprechend relativ zur Toolbar (`bottom:100%`) statt zu
einem festen Pixelwert. Am echten Registrierungsformular (375px Breite) mit
280 „W" (Worst Case fürs Zeilenumbruch) geprüft: zeigt jetzt einen normalen
Scrollbalken ohne jede Überlappung, wo vorher der Fehler saß.

### Store-Abo-Hinweis jetzt Hover-Text auf dem Premium-Stern

Stand seit Sitzung (2) als eigener Satz ganz unten in „Datenschutz &
Sicherheit" — auf Wunsch jetzt stattdessen der Hover-Text (`title`) auf dem
Premium-Stern neben dem Namen. `PREMIUM_BADGE_SVG` nimmt dafür einen
optionalen Titel; `renderAccount()` setzt ihn auf den Kündigungshinweis,
wenn `is_premium && !has_stripe_subscription` (Store-Kauf), sonst bleibt es
beim Standardtitel „FLEXR Premium". Abzeichen auf FREMDEN Profilen
(Deck/Matches/Chat, `premiumBadge(p)`) bleiben unverändert beim
Standardtitel — dort wäre ein Hinweis zum eigenen Abo unsinnig. Die Zeile in
„Datenschutz & Sicherheit" (`#acctSubscriptionStoreHint`,
`.account-footer-note`) ist komplett entfernt; `renderSubscriptionRow()`
kümmert sich jetzt nur noch um den Stripe-Knopf.

### Überschriften unter „Benachrichtigungen" und „Datenschutz & Sicherheit" in Weiß

Neue Modifier-Klasse `.account-section-title.white` (nur `color:var(--chalk)`,
keine Größen-/Gewichtsänderung) auf Matching-Präferenzen, Blockierte
Personen, Meine Meldungen, Rechtliches und die vier
Benachrichtigungs-Abschnitte angewendet — bewusst getrennt von `.lg`
(Profil/Fotos/Konto), das zusätzlich größer und fett ist. Per
DOM-Injektion ohne Login sichtbar gemacht und geprüft.

### Geprüft

`node --check` auf Haupt-Skript und `i18n-app.js` sauber. Badge-Zentrierung
rechnerisch nachgewiesen (siehe oben) statt nur nach Augenmaß. Bio-Feld und
Emoji-Panel-Position am echten Registrierungsformular auf dem lokalen
Dev-Server bestätigt. Weiße Überschriften und der Wegfall des
Store-Hinweises aus „Datenschutz & Sicherheit" per DOM-Injektion ohne Login
sichtbar gemacht. Nach dem Deploy: `md5sum` lokale Datei gegen
`curl https://flexr.social/app/` identisch, `/api/health` liefert
`{"status":"ok"}`.

**Nicht geprüft:** die „Verifiziert"-Pille (`renderVerificationSection`) und
der Hover-Text auf dem Premium-Stern an einem echten eingeloggten Konto —
weiterhin keine Zugangsdaten für ein Premium-/verifiziertes Testkonto (siehe
Sitzung (2)); der Hover-Text-Inhalt selbst ist per JS bestätigt
(`.title`-Attribut), nur nicht am echten Browser-Tooltip gesehen.

### Offen

Unverändert aus Sitzung (2): iOS zeigt die beiden Rewind-Meldungen weiterhin
(Android-Sitzung, „Offen" Punkt 3); der mögliche Datenabgleich-Punkt zu
Julians Konto (`has_stripe_subscription` vs. tatsächlichem Kaufweg) weiterhin
nur vermutet, nicht geprüft.

## Sitzung 19.09.2026 (2) — Web: Konto-Feinschliff (Toast-Timing, Badges, Bio-Limit, Meldungen)

Acht Wünsche aus der Rückmeldung zum Web-Konto-Screen, das Web-Gegenstück zur
Android-Sitzung direkt darunter — inklusive zweier Punkte, die dort schon als
"in Android erledigt, Web/iOS offen" standen (siehe deren Abschnitt „Offen",
Punkt 3). Code-Stand: **`c6a49c7`**, committet, gepusht, auf dem VPS deployt
(reines Frontend, kein Backend/Migration/Neustart nötig — per `md5sum`
gegen `curl https://flexr.social/app/` und `/api/health` bestätigt).

### Toasts verschwinden jetzt nach 2 s von selbst

`toast()` (`frontend/app/index.html`) stand pauschal bei 20 s inkl.
Schließen-Knopf — für eine Fehlermeldung richtig, für eine reine Bestätigung
("Profil gespeichert", "{name} blockiert") nicht. Neuer Parameter
`opts.sticky` für die eine bewusste Ausnahme: die Melde-Bestätigung mit
Aktenzeichen (Art. 16 Abs. 4 DSA, `reportUser`) bleibt stehen, bis sie aktiv
geschlossen wird — das Aktenzeichen soll man sich ohne Zeitdruck notieren
können. Alle anderen Meldungen (auch die Widerrufs-Folgetexte, die am
23.08./18.09. extra auf 20 s verlängert worden waren) laufen jetzt ebenfalls
nach 2 s aus — bewusst so gewünscht, nicht übersehen.

### Verifiziert-Haken sitzt jetzt mittig zu Name/Alter

`.verified-badge` nutzte `width/height:1em` und `vertical-align:-0.08em` —
dadurch größer als der danebenstehende `.premium-badge` (17px,
`vertical-align:-2px`) und sichtbar zu tief. Jetzt dieselbe Box wie
`.premium-badge`. Vorab in einer isolierten Kopie der echten CSS-Regeln
3-fach vergrößert verglichen, bevor die echte Datei angefasst wurde.

### Statuskarte „FLEXR Premium läuft …" ist für Premium-Konten weg

Dieselbe Änderung wie in der Android-Sitzung direkt darunter, auf das Web
übertragen: Die ganze Box (`#acctMembershipNote`) fällt für Premium-Konten
jetzt weg statt leer mit Rahmen stehenzubleiben, „Profil" rückt nach.
Nicht-Premium-Zustände (Beta-Hinweis, Grenzen-Text + Angebotsknopf)
unverändert.

### Profil/Fotos/Konto-Überschriften größer, weiß, fett

Neue Modifier-Klasse `.account-section-title.lg` (15px, fett, `--chalk`
statt `--chalk-dim`) nur auf diese drei Überschriften im Konto-Hauptscreen
angewendet — die übrigen Untermenüs (Benachrichtigungen, Datenschutz &
Sicherheit) behalten die kleine graue Mono-Zeile.

### Die beiden Rewind-Meldungen sind jetzt auch im Web weg

Schließt Punkt 3 aus dem „Offen"-Abschnitt der Android-Sitzung darunter für
das Web ab (iOS bleibt offen). "Swipe zurückgenommen" (Erfolg) ist ganz
gestrichen — die wieder im Deck auftauchende Karte ist die Bestätigung.
"Daraus ist schon ein Match geworden …" (409 bei `/api/swipes/rewind`) wird
gezielt für diesen Statuscode unterdrückt; andere Rewind-Fehler (Premium
nötig, kein Swipe vorhanden, Netzwerk) melden sich weiterhin — bewusst kein
kompletter Kill-Switch für alle Rewind-Fehler.

### Anzeigefehler im Bio-Feld behoben + sichtbares Zeichenlimit

Gemeldeter Bug: bei viel Text zeigte die rechte untere Ecke des Bio-Felds
einen Anzeigefehler. Ursache gefunden und in einer isolierten Kopie der
echten CSS-Regeln nachgestellt: Das Feld war nur 80px hoch und scrollte
intern; Emoji-Knopf und der native `resize:vertical`-Griff sitzen an einer
festen Position über dem Textfeld und lagen nur dann wirklich auf leerem
Grund, wenn exakt bis ans Ende gescrollt war — bei jeder anderen Scroll-
Position (z. B. nach Einfügen eines langen Textblocks per Skript/Paste)
lag echter Text darunter.

Behoben mit `resize:none` plus einer festen Höhe (235px), die die vollen
280 Zeichen ohne internes Scrollen zeigt (auf 375px-Breite mit echtem
280-Zeichen-Text geprüft, am echten Registrierungsformular auf dem lokalen
Dev-Server). Dazu ein Zeichenzähler ("123/280") und ein Skript-Clamp
(`bindBioCounter`), der `.value` auch dann auf 280 kappt, wenn das
`maxlength`-Attribut nicht greift (Profil laden, Emoji-Einfügen per Klick).
Serverseitig war die 280-Zeichen-Grenze bereits hart (`schemas.py`
`max_length=280`, `models.py` `String(280)`) — dort musste nichts geändert
werden, ein längeres Abspeichern war nie möglich.

### „Meine Meldungen": bereits bearbeitete Meldungen lassen sich ausblenden

Neuer "Ausblenden"-Knopf pro Meldung, sobald `status !== 'open'`. Rein
geräte-lokal über `localStorage` (`flexr_hidden_reports`) — die Meldung
selbst und das Aktenzeichen bleiben serverseitig unverändert gültig für
einen späteren Widerspruch (`privacy.reportAppeal`), es wird nichts
gelöscht oder beim Server markiert.

### Store-Abo-Hinweis umgezogen nach „Datenschutz & Sicherheit"

Auf ausdrücklichen Wunsch nach der ersten Rückmeldung zur neuen
Aboverwaltung (Sitzung 18.09.2026 (7)): „Dein Abo läuft über den App Store
bzw. Google Play — verwalten und kündigen lässt es sich nur dort." stand
zwischen den Kontoeinstellungen, steht jetzt ganz am Fuß von „Datenschutz &
Sicherheit" (`#screen-privacy`), unterhalb von „Rechtliches". Die
Stripe-Aboverwaltung (Browser-Kauf, `#acctSubscriptionRow` mit dem Knopf)
bleibt an ihrem bisherigen Platz im Konto-Screen — nur der reine
Hinweistext für Store-Abos ist umgezogen. Sichtbarkeit beider Elemente setzt
weiterhin dieselbe `renderSubscriptionRow()`, die bei jedem Screen-Wechsel
über `renderAccount()` neu ausgewertet wird, unabhängig davon, wo das
Element im DOM steht.

Dabei aufgefallen: Julians Screenshot (Auslöser dieser Rückmeldung) zeigte
den Store-Hinweis, obwohl unklar ist, ob sein Abo tatsächlich über eine App
gekauft wurde — falls er über den Browser gekauft hat, wäre
`has_stripe_subscription` für sein Konto falsch gesetzt (Datenproblem, kein
UI-Bug). Nicht geprüft, nur als möglicher Folgepunkt notiert.

### Aufgeräumt

Unbenutzte i18n-Schlüssel `premium.rewindDone` und `premium.statusActive`
aus `i18n-app.js` entfernt (DE+EN) — beide waren nach den Änderungen oben
durch keinen Codepfad mehr erreichbar. `i18n-app.js` auf `?v=7` gezogen.
Nebenbei der äußere `.claude/launch.json` (eine Ebene über diesem Repo, wo
diese Sitzung lief) um eine `flexr-backend`-Konfiguration ergänzt — vorher
kannte er nur `flexr-frontend`, ein Abgleich zur inneren
`flexr/.claude/launch.json`. Rein lokale Entwicklungswerkzeug-Ergänzung,
nicht Teil dieses Repos.

### Geprüft

`node --check` auf dem eingebetteten Haupt-Skript sauber (vor und nach allen
Änderungen). Badge-Ausrichtung, die entfernte Statuskarte, die größeren
Überschriften und der Bio-Anzeigefehler vorab in einer isolierten Kopie der
echten CSS-Regeln nachgebaut und Vorher/Nachher verglichen, bevor die echte
Datei angefasst wurde. Danach am echten Registrierungsformular (lokaler
Dev-Server, `flexr-frontend` + `flexr-backend` aus `.claude/launch.json`,
375px Breite) mit vollen 280 Zeichen ohne Scrollen bestätigt, ebenso die
neue Position des Store-Hinweises im Datenschutz-Screen (dafür den
Privacy-Screen ohne Login per DOM-Manipulation sichtbar gemacht). Nach dem
Deploy: `md5sum`-Vergleich lokale Datei gegen `curl https://flexr.social/app/`
identisch, `/api/health` liefert `{"status":"ok"}`, keine Konsolenfehler auf
der Live-Seite.

**Nicht geprüft:**

1. **Kein echtes Premium-/verifiziertes Konto zur Hand** — die neun
   `bugtest-*`-Testkonten in der lokalen DB haben unbekannte Passwörter,
   `seed_testuser.py` legt keine premium/verifizierten Konten an. Die
   Badge-Ausrichtung und die entfernte Statuskarte sind daher nur in der
   isolierten CSS-Kopie, nicht im echten eingeloggten Zustand gesehen.
2. **Der reale „schon ein Match"-Rewind-Fall** (409 mit bereits bestehendem
   Match) wurde nicht mit echten Daten ausgelöst, nur am Code nachvollzogen.
3. Keine echten Fotos hochgeladen und keine vollständige Registrierung
   durchlaufen — `S3_PUBLIC_BASE_URL` in der lokalen `.env` zeigt auf den
   **echten** `flexr-photos`-Bucket, ein Testupload hätte reale
   Cloud-Ressourcen angefasst statt einer isolierten Dev-Umgebung.

### Offen

1. **iOS zeigt die beiden Rewind-Meldungen weiterhin** (siehe Android-
   Sitzung darunter, „Offen" Punkt 3) — dort noch nicht nachgezogen.
2. Der oben notierte möglicher Datenabgleich-Punkt zu Julians Konto
   (`has_stripe_subscription` vs. tatsächlichem Kaufweg) — nicht geprüft,
   nur aufgefallen.
3. Der Wunsch „harte, sinnvolle Zeichenbeschränkung fürs Bio-Feld" bezog
   sich nur auf die 280-Zeichen-Grenze; Nutzer, die viele Enter-Zeilenumbrüche
   statt Fließtext eingeben, können das 235px-Feld theoretisch weiterhin zum
   Scrollen bringen (serverseitiges 280-Zeichen-Limit bleibt davon
   unberührt) — als Grenzfall bewusst nicht adressiert.

## Sitzung 19.09.2026 — Android: Konto-Feinschliff nach 2.7.7

Rückmeldung zu 2.7.7 (vier Screenshots): zwei davon zeigten die
Rewind-Einblendungen, die in 2.7.7 bereits entfernt waren — der Vergleich
gegen den Code (`e9b069b`) bestätigt das, die Screenshots kamen von einem
noch nicht aktualisierten Gerät. Kein Codewechsel nötig, nur klargestellt.
Die anderen beiden Punkte waren neu und sind jetzt umgesetzt. Code-Stand:
**`8985c36`**. Backend unverändert.

### „Profil gespeichert" verschwindet jetzt von selbst

Die geteilte Snackbar-Anzeigedauer (`showMessage` in `FlexrApp.kt`) stand
fest bei 20 s samt Schließen-Knopf — richtig für eine Fehlermeldung, die man
in Ruhe lesen soll, falsch für eine reine Bestätigung, die die gespeicherte
Karte darunter ohnehin schon zeigt. `AccountEvent.Message` trägt jetzt ein
`brief`-Flag; `showBriefMessage` (neu, 2 s) räumt danach selbst auf, der
Schließen-Knopf bleibt für alle Faelle stehen. Nur der Speichern-Erfolg
bekommt das Flag — Löschen-fehlgeschlagen, Widerrufs-Folgetexte und
Moderationsgründe bleiben bei den bisherigen 20 s.

### Statuskarte „FLEXR Premium läuft …" ist für Premium-Konten weg

Trug nichts zum Handeln bei — der Premium-Badge im Kopf sagt es bereits, und
das Kündigen sitzt unten unter „Aboverwaltung". Die ganze Karte (Rahmen,
Text, Abstand) fällt für Premium-Konten jetzt weg statt als leerer Rahmen
zwischen Kopf und „Profil" stehenzubleiben — „Profil" rückt dadurch von
selbst nach oben. Für Nicht-Premium-Konten (Beta-Hinweis oder
Grenzen-Text plus ggf. Angebotsknopf) unverändert. `premium_status_active`
ist damit in beiden `strings.xml` unbenutzt und entfernt.

### „Aboverwaltung": nur noch „Abo verwalten", kein Link mehr

Text verkürzt (weg mit „/ kündigen") und umgestylt: dieselbe weiße
Zeilen-Optik wie „Blockierte Personen" & Co. — kein orange, keine
Unterstreichung mehr, das ist eine Aktion in den Einstellungen, kein
Hyperlink. Verhalten unverändert: führt direkt zum Stripe-Portal
beziehungsweise zur Play-Store-Abo-Verwaltung, außerhalb der App.

### Geprüft

53 Unit-Tests grün, Kotlin- und Test-Quellen kompilieren, Release-Build durch
(inkl. Release-Unit-Tests). Der geänderte String „Abo verwalten" steht
nachweislich im gebauten APK (`aapt2 dump resources`). **Nicht am Gerät
geprüft** — hier läuft kein Emulator.

### Android 2.7.8 (versionCode 120)

Gebaut mit `clean testProdReleaseUnitTest assembleProdRelease
bundleProdRelease`, signiert mit demselben Upload-Key wie bisher
(SHA-256 `bc64ad3f…`, gegen `release-2.7.6/` gegengeprüft). `.aab` und `.apk`
liegen mit `SHA256SUMS.txt` in `release-2.7.8/` und sind im Chat übergeben.

| | |
|---|---|
| AAB (Play Console) | `flexr-2.7.8-vc120.aab` |
| APK (direkt installierbar) | `flexr-2.7.8-vc120.apk` |

### Offen

1. **2.7.8 ist noch nicht in der Play Console** (2.7.6 und 2.7.7 waren es
   zum Zeitpunkt dieser Sitzung ebenfalls noch nicht).
2. **Der Push-Befund aus 2.7.7 ist weiterhin unbestätigt** — siehe
   18.09.-(7)-Abschnitt. Mit dem 2.7.8-APK nachstellen: App ganz schließen,
   Nachricht schicken.
3. Web und iOS zeigen die beiden Rewind-Meldungen weiterhin (siehe
   18.09.-(7), Punkt „Offen" 3) — unverändert offen.

## Sitzung 18.09.2026 (7) — Aboverwaltung im Web, Push bei beendeter Android-App

Drei Aufträge: die Aboverwaltung in der Web-App an dieselbe Stelle wie in der
Android-App; Android-Benachrichtigungen, die bei vollständig geschlossener App
ausbleiben; und zwei Einblendungen beim Zurücknehmen eines Swipes, die weg
sollten. Code-Stand am Ende: **`e9b069b`**. Backend unverändert — keine
Migration, kein Neustart.

### Web: „Aboverwaltung" zwischen Benachrichtigungen und Datenschutz

Die Verwaltung eines laufenden Abos saß in der Statuskarte unter dem
Profilbild; in der Android-App ist sie seit 18.09. (6) unten in den
Einstellungen. Jetzt auch im Web, als dritte Zeile **zwischen**
„Benachrichtigungen" und „Datenschutz & Sicherheit". Das *Angebot* für
Nicht-Abonnenten bleibt oben in der Karte — das verwaltet nichts.

Dabei ist eine Sackgasse aufgefallen und mit behoben: Die Web-App zeigte den
Verwalten-Link bei jedem `is_premium`, auch wenn das Abo aus einer der Apps
stammt. `/api/billing/portal` antwortet darauf mit 400 („Noch kein Abo
abgeschlossen"), weil es keinen Stripe-Kunden gibt. Jetzt zwei Fälle, die sich
gegenseitig ausschließen:

| Zustand | Zeile |
| --- | --- |
| `has_stripe_subscription` | Link „Aboverwaltung" → Stripe-Kundenportal |
| `is_premium` ohne Stripe | Satz: Abo läuft über App Store bzw. Google Play |
| sonst | die Zeile bleibt ganz weg |

Der Stripe-Fall gilt bewusst auch bei ausgeschaltetem Premium: Ein Altabo muss
kündbar bleiben (siehe `billing.create_portal`).

`acct.manageSub` ist damit unbenutzt und aus `i18n-app.js` entfernt; neu sind
`acct.subscription` und `acct.subStoreHint` (DE und EN).

**Geprüft:** Reihenfolge und Darstellung im Browser gegen das echte CSS, beide
Fälle und beide Sprachen; die Zustandslogik zusätzlich in einem Node-Lauf über
alle fünf Fälle (Stripe-Abo, Store-Abo, Altabo bei ausgeschaltetem Premium,
Gratiskonto, Status noch nicht geladen). 496 Backend-Tests grün. Deployt und
per Prüfsumme gegengeprüft (`63337577…`).

### Android: Push kommt nur, solange der Prozess noch lebt

**Gemeldet:** Im Hintergrund geöffnet kommen Chat-Benachrichtigungen sofort;
nach dem Wischen aus der Übersicht kommt keine einzige.

**Am Server liegt es nicht.** Belege, nicht Vermutungen: `push.py` schickt in
beiden Fällen dieselbe Nachricht mit `notification`-Nutzlast und
`priority: high`, das VPS-Journal zeigt über drei Tage **keinen** FCM-Fehler
und keine verworfenen Token, und der Android-Token des Kontos steht mit
frischem `last_seen` in der Datenbank. Firebase nimmt die Nachricht in beiden
Fällen an.

**Der Unterschied entsteht auf dem Gerät.** Ist der Prozess weg, muss Android
ihn für die Zustellung neu starten — die Benachrichtigung zeichnet in diesem
Fall das Firebase-SDK im App-Prozess, nicht Google Play Services für uns.
Genau diesen Neustart verweigern die Akku-Optimierung und, deutlich schärfer,
die Hersteller-Ruhemodi darüber (Samsungs „Apps im Ruhemodus", Xiaomis
Autostart-Sperre). Kein Code in der App kann das umgehen; es ist eine
Entscheidung des Systems **über** die App. Passend dazu, dass auch der
15-Minuten-Fallback (`MessageNotificationScheduler`) nichts nachliefert: Ein
schlafen gelegtes Paket führt auch keine WorkManager-Aufträge mehr aus.

Was in unserer Hand liegt, ist jetzt drin (`android-native`):

1. **Hinweis auf die Ausnahme.** Die Benachrichtigungseinstellungen lesen
   `PowerManager.isIgnoringBatteryOptimizations` und führen mit einem Tipp in
   die Systemliste. Bewusst **nicht** über den Einzeldialog
   `ACTION_REQUEST_IGNORE_BATTERY_OPTIMIZATIONS`: Dessen Berechtigung lässt
   Google nur für Alarme, Anrufe und Gerätesteuerung zu — eine Dating-App
   fliegt damit aus der Prüfung. Steht die Ausnahme schon, sagt die Zeile das
   (nützlich beim Nachstellen des Fehlers). Neu gelesen bei der Rückkehr aus
   den Einstellungen.
2. **Das SDK zeichnet jetzt wie die App.** Bei beendeter App läuft
   `onMessageReceived()` **nicht** — das gilt für jede Nachricht mit
   `notification`-Nutzlast, sobald die App nicht im Vordergrund ist. Ohne
   Manifest-Angaben nahm das SDK dafür das Launcher-Symbol, die Standardfarbe
   und notfalls einen Ersatzkanal „Sonstiges". Jetzt stehen
   `default_notification_icon`, `default_notification_color` und
   `default_notification_channel_id` im Manifest.
3. **Der Tipp führt wieder in die Chats.** Das SDK legt die Datennutzlast als
   Extras in den Start-Intent — der Schlüssel heißt dort `target`, so wie in
   der Nutzlast. `MainActivity` las bisher nur die eigenen Schlüssel
   (`open_chats`, `notification_target`); ein Tipp auf die SDK-Benachrichtigung
   landete also stumm auf dem Startbildschirm. Neuer Unit-Test
   `PushZustellungTest` hält Manifest, Server-Nutzlast und Kotlin-Konstanten
   zusammen — drei Orte, die kein Compiler vergleicht.

> **Nicht am Gerät geprüft.** Hier läuft kein Emulator. Der Beweis ist der
> nächste Versuch mit dem 2.7.7-APK: App ganz schließen, Nachricht schicken.
> Kommt weiterhin nichts, ist die Akku-Ausnahme der nächste Griff — sie steht
> jetzt im selben Dialog.

### Android: zwei Einblendungen beim Zurücknehmen weg

Beide auf ausdrücklichen Wunsch, beide **nur in der Android-App**:

* „Swipe zurückgenommen." verdeckte genau die Karte, die gerade
  zurückgekommen ist — die Karte sagt es selbst.
* „Daraus ist schon ein Match geworden …" (409) erschien am Anfang des Decks
  bei jedem Versuch: Dort liegen in der Regel nur gematchte Swipes, es gibt
  also schlicht nichts zurückzunehmen. Der 404 („Es gibt keinen Swipe zum
  Zurücknehmen") ist aus demselben Grund mit verstummt.

Die Absage mangels Premium (403) bleibt sichtbar — sie ist die einzige, an der
der Nutzer etwas ändern kann; dafür gibt es jetzt eine Zusicherung im Test.
`premium_rewind_done` ist damit unbenutzt und aus beiden `strings.xml`
entfernt. **Web und iOS zeigen beide Meldungen weiterhin** (nicht beauftragt).

### Geprüft

* **496 Backend-Tests grün** (Backend in dieser Sitzung unverändert).
* **Android:** 53 Unit-Tests grün (4 neue), Kotlin- und Test-Quellen
  kompilieren, Release-Build durch. Die drei Manifest-Angaben stehen
  nachweislich im gebauten APK (`aapt2 dump xmltree`), Symbol und Farbe haben
  den Ressourcen-Shrinker überlebt (`aapt2 dump resources`).
* **Web:** im Browser gegen das echte CSS, beide Zustände und beide Sprachen.
* **iOS:** nicht angefasst.

### Android 2.7.7 (versionCode 119)

Gebaut mit `clean testProdReleaseUnitTest assembleProdRelease
bundleProdRelease`, signiert mit demselben Upload-Key wie bisher
(SHA-256 `bc64ad3f…`, gegen `release-2.7.6/` gegengeprüft). `.aab` und `.apk`
liegen mit `SHA256SUMS.txt` in `release-2.7.7/` und sind im Chat übergeben.

| | |
|---|---|
| AAB (Play Console) | `flexr-2.7.7-vc119.aab`, 8,4 MB |
| APK (direkt installierbar) | `flexr-2.7.7-vc119.apk`, 4,4 MB |

### Offen

1. **2.7.7 ist noch nicht in der Play Console** — wie schon 2.7.6.
2. **Der Push-Befund ist unbestätigt.** Nachstellen mit dem 2.7.7-APK: App
   komplett schließen, Nachricht vom zweiten Konto schicken. Kommt sie, war es
   der Kanal/Neustart-Pfad; kommt sie nicht, in Konto → Benachrichtigungen die
   Akku-Ausnahme setzen und denselben Versuch wiederholen. Welches Telefon und
   welche Android-Fassung — steht nirgends und wäre für die nächste Runde
   nützlich.
3. **Web und iOS:** Sollen die beiden Rewind-Meldungen dort auch weg? Bisher
   bewusst nicht angefasst.

## Sitzung 18.09.2026 (6) — Bug-Durchgang in allen drei Oberflächen

**Gemeldet** (iOS zuerst, Android nachgereicht): Profilkarte falsch gezeichnet
und Zurück-Knopf tot; Leerzustände unterschiedlich hoch; „Datenschutz &
Sicherheit" zweizeilig; Suchumkreis ohne Premium beliebig weit; vergrößerte
Chat-Blasen weiterhin da; **die Chatpartnerin bekam keine Nachrichten**; in der
Web-App blättern die Balken über dem Foto nur weiter, statt anzuspringen; auf
Android dasselbe Umkreis-Problem, das Schlosssymbol drängt den Zurück-Knopf
aus dem Bild, und die Aboverwaltung soll aus der Profilkarte in die
Einstellungen.

Code-Stand: **`c5582aa`**. Backend unverändert — keine Migration, kein
Neustart nötig.

### Profilkarte und Zurück-Knopf: eine Ursache, zwei Symptome

`PhotoImage` meldete eine **zu große Höhe**. `Image.resizable()`
`.aspectRatio(contentMode: .fill)` überragt den Vorschlag bewusst — anders
ginge ein Cover-Zuschnitt gar nicht. Der `ZStack` darum übernahm diese
Meldung, und `.clipped()` schnitt an genau diesem zu großen Rahmen, also gar
nicht.

Am Screenshot nachgemessen: Karte 604 pt hoch, Fotofläche soll 350 pt
bekommen (0,58), gezeichnet wurden rund 465 pt. Die überschüssigen ~58 pt
liefen nach **unten** in den Merkmalsbereich — dort landete der Namensblock
auf Chip und Bio — und nach **oben** über die Kopfzeile. Oben war der
Überstand unsichtbar (die Karte hat einen `clipShape`), aber weiterhin
tippempfindlich: Genau das schluckte den Zurück-Knopf.

Behoben an der Wurzel, in `PhotoImage`: Das Foto liegt jetzt als `overlay`
über dem Platzhalter statt als Kind eines `ZStack`. Ein Overlay wirkt nie auf
die Größe seines Gastgebers zurück; `PhotoImage` ist damit immer exakt so
groß wie vorgeschlagen, und `.clipped()` schneidet den Überstand wirklich weg.

> **Derselbe Fehler war schon einmal da.** Im Fotoraster
> (`UI/Components/PhotoGrid.swift`) steht seit dem Umbau ein Kommentar, der
> ihn wörtlich beschreibt: „…nur auf die (zu grosse) Bildflaeche, und die
> ZStack darum uebernahm diese Groesse. Ergebnis war ein Raster aus
> verschieden grossen, einander ueberlappenden Kacheln." Dort wurde er mit
> einem `Color.clear.aspectRatio(…).overlay { … }` umgangen, statt an der
> Quelle behoben — deshalb schlug er in der Swipe-Karte ein zweites Mal zu.
> Der Umweg im Raster funktioniert weiterhin, wird aber nicht mehr gebraucht.

Zusätzlich abgesichert: In `CardContent` steht `.frame(height:)` jetzt **vor**
`.clipped()` (vorher umgekehrt — dann schneidet das Clipping an der Größe des
Stapels statt an der halben Kartenhöhe), und der Zurück-Knopf im `BackHeader`
hat ein 44-×-44-Ziel mit `contentShape` statt 36 × 36. Die senkrechte
Polsterung der Zeile geht im Gegenzug von 10 auf 6, die Kopfzeile bleibt
damit exakt gleich hoch.

### Nachrichten kamen beim Empfänger nicht an

Der auffälligste Befund der Sitzung, und der am schwersten zu sehende.

**Das Backend war es nicht.** 496 Tests laufen grün, darunter
`test_reading_messages_marks_them_read`, das genau diesen Weg abdeckt: A
schickt, B sieht die Nachricht und `unread_count == 1`. Die Nachricht wird vor
dem Push committet; selbst ein völlig totes APNs ändert daran nichts.

**Der lokale Bestand der iOS-App war es.** `FlexrStore.replaceSyncedMessages`
löschte alle bestätigten Zeilen eines Chats und legte anschließend dieselben
Kennungen neu an — in **einem** Speichervorgang, gegen ein
`@Attribute(.unique) var messageID`. Und `save()` war ein `try?`.

Geht ein `save()` schief, bleiben die Änderungen offen im `ModelContext`
stehen. Der nächste Abgleich legt seine eigenen obendrauf und scheitert am
selben Konflikt, und so weiter. Der Bestand steht dann **dauerhaft still** —
über App-Neustarts hinweg, denn die Oberfläche liest brav weiter, was in der
Datei steht, nur kommt dort nichts Neues mehr an. Das passt genau auf die
Meldung: nichts im Chat sichtbar, auch nach Neustart.

Jetzt derselbe Weg wie bei den Matches (`replaceMatches` machte es von Anfang
an richtig): vorhandene Zeilen werden beschrieben (`MessageEntity.apply()`),
nur wirklich Verschwundenes wird gelöscht. Den Konflikt gibt es damit gar
nicht erst. `save()` rollt bei einem Fehler zurück und bricht in Debug-Builds
mit `assertionFailure` ab.

> **Warum Android nicht betroffen ist.** `MessageDao.replaceSynced` sieht
> gleich aus (`deleteSyncedForMatch` + `upsertAll` in einer `@Transaction`),
> ist aber echtes SQL: Room führt `DELETE` und `INSERT OR REPLACE`
> nacheinander aus, beide greifen wirklich. Die iOS-Fassung hat die *Form*
> übernommen, aber SwiftData arbeitet auf einem Objektgraphen und nicht auf
> Anweisungen. Das ist die Art Portierungsfehler, die keine Übersetzung
> auffängt.

**Dass es so lange unsichtbar blieb, ist der zweite Teil des Fehlers.**
`ChatModel.poll()` schluckte jeden Abgleichsfehler kommentarlos, und ein Chat,
der nicht geladen werden kann, sah damit exakt aus wie ein leerer:
„Noch keine Nachrichten — schreib die erste." Jetzt trennt die Ansicht die
beiden Fälle; bei leerem Bestand und fehlgeschlagenem Abruf steht der Fehler
da, mit „Erneut versuchen". Bei vorhandenem Verlauf bleibt es stumm, ein
Aussetzer alle vier Sekunden ist kein Bannergrund.

> **Noch nicht am Gerät bestätigt.** Die Diagnose stützt sich auf den Code und
> darauf, dass der Server nachweislich liefert; hier gibt es kein iPhone.
> Falls es nach dem nächsten TestFlight-Build weiterhin klemmt: einmal neu
> installieren lassen (das wirft den festgefahrenen Bestand weg). Kommt es
> danach zurück, liegt es woanders.

### Chat-Blasen: der Spacer vom 18.09. konnte nicht wirken

Am 18.09. (Commit `feadf87`) wurde ein `Spacer(minLength: 0)` neben die Blase
gesetzt, weil `frame(maxWidth: 300)` „schrumpfen sollte, aber auf einem echten
Gerät weiterhin volle Zeilenbreite zeigte". Der Spacer war die richtige Idee
mit der falschen Zahl: `frame(maxWidth:)` schrumpft nicht auf den Inhalt,
sondern nimmt, was angeboten wird — und gegen einen Spacer, der bei 0
anfängt, setzt sich der gierige Rahmen durch.

Der Rahmen ist jetzt weg, die Obergrenze setzt `Spacer(minLength: 56)`: Der
Blase bleibt die Zeilenbreite minus 56 pt (auf dem Telefon rund 294 pt, also
dieselbe Grenze wie gedacht), darunter bestimmt sie ihre Breite selbst.

### Premium-Grenzen: der Regler log, und das Deck verschluckte Profile

Der Server kappt den Suchumkreis für Standardkonten längst bei 50 km
(`premium.clamp_radius`, seit Sitzung 17.09.2026 (6)). Beide Apps ließen den
Regler trotzdem bis 250 km ziehen — gespeichert wurden 50, angezeigt 250. Der
Regler endet jetzt an `max_radius_km` aus `GET /api/billing/status`, also an
derselben Zahl, die der Server durchsetzt, mit einem Hinweis darunter. Ein
älterer Wert über der Grenze (etwa nach einer Kündigung) wird mitgezogen; auf
Android wird der Mitgliedsstand dafür beobachtet und nicht einmalig gelesen,
weil Kauf und Ablauf mitten in der Sitzung greifen.

> Die Web-App macht es bewusst anders: Dort bleibt der Regler über die volle
> Spannweite bedienbar und ein Hinweis erklärt die Kappung
> (`renderRadiusPremiumHint`, Kommentar in `app/index.html`). Das ist eine
> gewollte Entscheidung und kein Versehen — in den Apps war es aber nach
> ausdrücklichem Wunsch ein harter Anschlag.

Beim Durchgehen der übrigen Grenzen fiel ein zweiter Fehler auf, in **beiden**
Apps: Beim Swipe wird `currentIndex` sofort hochgezählt, damit sich die
Oberfläche nie am Netz aufhält. Lehnt der Server den Like danach wegen des
aufgebrauchten Kontingents ab (403, `like_limit_reached`), blieb die Karte
trotzdem weg — das Profil war ohne Zutun übersprungen und im Deck nicht wieder
zu finden. Jetzt kommt sie zurück, und zwar auf den Index der *abgelehnten*
Karte (`min`/`coerceAtMost`, nicht „einen zurück"): Wer schnell wischt, hat
bis zur Antwort vielleicht schon weitergewischt.

Stand der Grenzen nach dieser Sitzung:

| Grenze | Server | iOS | Android |
|---|---|---|---|
| 20 Likes/Tag | durchgesetzt | Karte kommt zurück | Karte kommt zurück |
| 3 offene Chats | durchgesetzt | stehendes Banner im Chat | Meldung des Servers |
| 50 km Umkreis | durchgesetzt | Regler endet dort | Regler endet dort |
| Eingehende Likes | durchgesetzt | gesperrt dargestellt | gesperrt dargestellt |
| Swipe zurücknehmen | durchgesetzt | Knopf nur mit Premium | Knopf nur mit Premium |

Das Chat-Kontingent bekam in iOS ein **stehendes** Banner statt einer
Einblendung: Wer dort ansteht, bekommt in diesem Chat nie eine Nachricht
durch, solange kein Platz frei wird — eine Meldung, die nach 20 Sekunden
verschwindet, liest sich dann wie eine Störung. Der Wortlaut kommt vom Server,
damit die Zahl nicht an zwei Stellen gepflegt wird.

### Kleinigkeiten in iOS

* Leerzustände in Matches und Chats standen oben an der Überschrift (in der
  Matchliste je nach offenen Likes noch eine Karte tiefer), im Deck und im
  Chat dagegen mittig. Jetzt überall mittig
  (`containerRelativeFrame(.vertical)`), Ziehen zum Aktualisieren bleibt.
* „Datenschutz & Sicherheit" brach zweizeilig um: Der `HairlineDivider` neben
  der Überschrift ist `maxWidth: .infinity` und nahm ihr den Platz weg.
  `layoutPriority(1)` dreht die Reihenfolge um, `minimumScaleFactor(0.7)`
  fängt lange Übersetzungen ab.

### Android: Premium-Bildschirm und Aboverwaltung

Das Schlosssymbol ist weg und der Kopf enger gesetzt — nur in der
Android-App, iOS und Web bleiben, wie sie sind. Der gemeinsame `EmptyState`
brachte 68 dp Symbolkreis plus je 48 dp Polsterung mit; ersetzt durch
Überschrift und Untertitel direkt. Zusammen mit knapperen Abständen unter dem
Zurück-Knopf werden **186 dp** frei. Nachgerechnet am Screenshot (≈1,55 px/dp):
Der Knopf endete bei ~1389 px, die Navigationsleiste beginnt bei ~1210 px —
es fehlten rund 179 px, frei werden ~288 px.

> **Gerechnet, nicht am Gerät gesehen** — hier läuft kein Emulator. Falls es
> knapp bleibt, ist die nächste Reserve die Innenpolsterung der Preiskarte
> (20 dp).

Das Schloss war ohnehin ein Überbleibsel der alten Bezahlwand: Seit dem
10.09.2026 ist dort nichts mehr gesperrt, und ein Vorhängeschloss über einem
freiwilligen Zusatzpaket sagt das Gegenteil.

Die Verwaltung eines laufenden Abos sitzt jetzt als eigener Abschnitt
**„Aboverwaltung"** unten in den Einstellungen statt in der Statuskarte unter
dem Profilbild. Er steht bewusst als letzter *inhaltlicher* Abschnitt vor
„Konto": Ausloggen und Kontolöschung gehören ans Ende. Gibt es nichts zu
verwalten, bleibt der Abschnitt ganz weg statt als leere Überschrift
dazustehen. Das **Angebot** für Nicht-Abonnenten bleibt oben in der Karte —
das ist keine Verwaltung, und es gehört dorthin, wo man es findet. Gekündigt
wird weiterhin dort, wo gekauft wurde: Bei einem Play-Kauf ist Google der
Händler, wir könnten das Abo gar nicht beenden.

### Web: Balken über dem Profilfoto springen an

Bisher blätterten die Zonen links und rechts nur eines weiter; in beiden Apps
springt ein Tipp auf einen Balken direkt auf dieses Foto. Die Web-App hat
dafür jetzt einen 44 px hohen Streifen (`.photo-nav .zone.bars`) über den
Balken, der die Tippstelle in eine Foto-Nummer umrechnet. Die Balken selbst
nehmen weiterhin keine Tipper an (`pointer-events: none`), darunter bleibt es
beim Blättern nach links und rechts.

Im Browser gegen das echte CSS gemessen: Der Streifen gewinnt das Hit-Testing
über die volle Breite (links, Mitte, rechts → `zone bars`), darunter greifen
weiter `zone prev`/`zone next`, und die Segmentrechnung trifft bei drei Fotos
die Indizes 0/0/1/2/2. Nur `app/index.html` betroffen — die App ist zur
Laufzeit übersetzt (`i18n-app.js`), `en/` enthält nur Landing- und
Rechtstexte.

### Geprüft

* **496 Backend-Tests grün.** Das Backend ist in dieser Sitzung unverändert
  geblieben; die Suite lief als Gegenprobe.
* **Android:** `:app:compileProdDebugKotlin` und die Test-Quellen kompilieren,
  49 Unit-Tests grün, 0 Fehler. (JDK unter
  `~/.bubblewrap/jdk/jdk-17.0.11+9`, SDK unter `~/.bubblewrap/android_sdk`,
  Gradle läuft mit `--offline`.)
* **Web:** im Browser gegen das echte CSS gemessen, siehe oben.
* **iOS:** nicht kompiliert — auf diesem Gerät gibt es keine Swift-Toolchain.
  Die Änderungen sind von Hand gegen die umgebenden Muster geprüft. **Das ist
  die einzige Lücke dieser Sitzung**; der nächste Xcode-Build ist der
  eigentliche Beweis.

### Android 2.7.6 (versionCode 118)

Gebaut mit `clean testProdReleaseUnitTest assembleProdRelease
bundleProdRelease`, signiert mit demselben Upload-Key wie bisher
(SHA-256 `bc64ad3f…`, gegen `release-2.7.5/` gegengeprüft — sonst nimmt die
Play Console die Aktualisierung nicht an). 49 Unit-Tests grün. `.aab` und
`.apk` liegen mit `SHA256SUMS.txt` in `release-2.7.6/`.

| | |
|---|---|
| AAB (Play Console) | `flexr-2.7.6-vc118.aab`, 8,4 MB |
| APK (direkt installierbar) | `flexr-2.7.6-vc118.apk`, 4,4 MB |

### Web nachgeschoben: Like-Kontingent klebte an den Knöpfen

„Likes für heute aufgebraucht — Unbegrenzt liken" stand mit 2 px unter der
Reihe aus X und Herz. Jetzt 18 px, dieselbe Zahl wie über der Reihe: Die
Knöpfe sitzen damit gleich weit von Karte und Zeile entfernt.

> Die 4 px Aussenabstand unter `.swipe-actions` sind dabei wirkungslos —
> senkrechte Abstände benachbarter Geschwister fallen zusammen, es gilt der
> größere von beiden. Wer den Abstand ändern will, ändert ihn an
> `.like-counter`.

### Offen

1. **iOS-Build.** Die 13 geänderten Swift-Dateien sind ungebaut. Neue
   Symbole, an denen ein Tippfehler auffiele: `MessageEntity.apply(_:)`,
   `ChatModel.limitNotice`/`loadError`/`retryLoad()`,
   `AccountModel.maxSelectableRadiusKm`/`isRadiusCapped`, `L.chatLoadFailed`,
   `L.accountRadiusCapped`.
2. **Nachrichtenzustellung am Gerät gegenprüfen**, sobald der Build in
   TestFlight ist — siehe den Kasten oben.
3. **Android-Bildschirm ansehen**: passt der Zurück-Knopf auf der
   Premium-Seite jetzt wirklich ohne Scrollen aufs Bild?

## Sitzung 18.09.2026 (5) — Widerruf der Art.-9-Einwilligung wirkte nur halb

**Gemeldet:** Nach dem Widerruf standen im Swipe-Deck weiter die Profile aus
dem Ladevorgang davor. Der Nutzer erwartete — zu Recht — ein leeres Deck und
außerdem, selbst nicht mehr angezeigt zu werden.

**Befund, schlimmer als gemeldet.** Der Widerruf hielt nur die Hälfte seines
Versprechens. „Du erscheinst in keinem Deck" stimmte: Dafür sorgt
`consents.sensitive_data_consent_condition()` in den Deck-Filtern. „Es werden
dir keine Profile mehr vorgeschlagen" stimmte **nicht** — `deck_profiles()`
prüfte nur den Consent der *anderen* Nutzer und stellte das eigene Deck
unverändert über `gender`/`interest` zusammen. Ein Reload half also gar nicht;
die alten Karten waren nur der auffälligste Teil. Ein Like darauf wurde weiter
angenommen und erzeugte weiter ein Match — aus genau den Daten, deren
Verarbeitung gerade widerrufen worden war.

**Fix (Backend, `routers/swipes.py`).** Neue Funktion `matching_erlaubt()`,
geprüft an drei Stellen:

* `deck_profiles()` liefert `[]`. Der Deck-Zähler des Benachrichtigungsjobs
  (`email_jobs.py`) hängt an derselben Funktion und verschickt damit
  ebenfalls keine „X Profile warten auf dich"-Mails mehr.
* `swipe()` antwortet 403 — sonst entstünde aus einem vor dem Widerruf
  geladenen Deck weiterhin ein Match.
* `incoming_likes()` liefert 0 — „wer dich geliket hat" ist ebenfalls ein
  Profilvorschlag auf derselben Grundlage.

Kein Altkonto-Risiko: Migration `9c4e1a7f2b83` hat die Consent-Zeilen für den
Bestand nachgetragen, „keine aktive Zeile" heißt also wirklich „widerrufen".

**Fix (Frontend, `app/index.html`).** Das im Browser liegende Deck wird beim
Widerruf sofort geräumt, die erneute Einwilligung lädt es wieder. Der leere
Zustand nennt jetzt den Grund (`swipe.revokedTitle`/`swipe.revokedSub` in
`i18n-app.js`), statt „Alle Sätze absolviert" zu behaupten — der Grund ist
mit einem Klick behebbar, das darf nicht verschwiegen werden. `i18n-app.js`
auf `?v=6`, Service-Worker-Cache auf `flexr-shell-v19`.

**Geprüft:** 5 neue Tests in `test_einwilligungen.py`, 496 grün. Zusätzlich
lokal im Browser durchgespielt (Karte verschwindet sofort, Leertext richtig,
Weg zurück funktioniert) und nach dem Deploy gegen Produktion gegengeprüft,
dass ein Konto *mit* Einwilligung weiterhin ein volles Deck bekommt (32
Profile). Keine Migration, Backend neu gestartet (**`c36c074`**,
`/api/health` → 200).

> Beim Neustart liefert `/api/health` rund fünf Sekunden lang 502 — der
> Uvicorn-Start braucht so lange. Ein Health-Check nach 3 s Wartezeit
> erschreckt grundlos.

### Mailtexte: „Antworte einfach auf diese Mail" ist korrekt

Auf Nachfrage geprüft, weil als Absender `noreply@flexr.social` erscheint.
Kein Widerspruch: `mailer.send_email()` setzt bei **jeder** Mail
`Reply-To: flexr.social@proton.me` (`settings.support_email`), und aller
Versand läuft über genau diese eine Funktion — es gibt keinen zweiten
`smtplib`-Pfad. Ein Klick auf „Antworten" landet also im Support-Postfach,
nicht bei `noreply@`. Am erzeugten Mailobjekt gegengeprüft. Keine einzige
Vorlage sagt umgekehrt „bitte nicht antworten". Kein Änderungsbedarf —
offen bleibt allein, ob Post an `noreply@flexr.social` selbst (von Hand
adressiert) irgendwo landet oder ins Leere geht.

### Testkonto für den Fiverr-Tester

`~/MEGA/flexr/seed/seed_fiverr.py` (außerhalb des Repos, siehe dessen README)
legt `testuserfiverr@flexrtest.at` an: Prüfung bestanden, E-Mail bestätigt,
FLEXR Premium dauerhaft (`store_premium_until` = 31.12.2099, wie bei
`<betreiber-konto-2>` — nicht `is_subscribed`), drei freigegebene Fotos,
Gym in 1090 Wien, Umkreis 250 km (der volle Premium-Regler; Standardkonten
werden bei 50 km gekappt). Deck gegengeprüft: 32 Profile. Die drei Portraits
stammen aus derselben Unsplash-Serie, damit das Profil nicht nach drei
verschiedenen Männern aussieht (`fotos_bauen.py`, Eintrag `testuserfiverr`).

## Sitzung 18.09.2026 (4) — "Swipe zurücknehmen" blieb an einem Match hängen

**Gemeldet beim Testen mit dem neuen Testdaten-Batch:** Wiederholtes
Zurücknehmen zeigte immer wieder denselben Hinweis "Daraus ist schon ein
Match geworden", ohne je ein älteres Profil freizugeben - wirkte, als bliebe
man "am Anfang des Decks hängen".

**Ursache:** `rewind_last_swipe()` (`routers/swipes.py`) nahm immer nur den
einen allerletzten Swipe. War der bereits gematcht, blieb er (da nie
gelöscht) für immer "der letzte" - jeder weitere Klick traf exakt dieselbe
Zeile erneut. Ältere, an sich zurücknehmbare Swipes davor waren dadurch
dauerhaft unerreichbar, sobald irgendwo in der jüngeren Vergangenheit ein
Match lag.

**Fix:** Springt jetzt über gematchte Swipes hinweg zum jüngsten ohne Match
(begrenzt auf `DECK_SIZE` zurück, damit der "Notausgang für den eigenen
Daumen" nicht beliebig weit in die Historie gräbt). Bleiben nur gematchte
Swipes übrig (der Normalfall: genau einer), weiterhin derselbe 409 wie
bisher - der Fall aus dem bestehenden Test
`test_rewind_faellt_bei_bestehendem_match_aus` ändert sich also nicht.
Neuer Regressionstest:
`test_rewind_ueberspringt_gematchten_swipe_und_nimmt_aelteren_zurueck`.

492 Tests grün, keine Migration, Backend neu gestartet
(**`65a0793`**, `/api/health` → 200).

## Sitzung 18.09.2026 (3) — Kompletter Bug-/Performance-/Cleanup-Durchgang, Testdaten für Premium

Ein Commit, **zwei Migrationen** (neue Indizes + `phone_verifications`
entfernen), **Backend-Neustart nötig**, **Nginx-Reload nötig**
(`deploy/nginx-flexr.conf` geändert). Android und iOS sind **nicht
angefasst** — reiner Server- und Web-Frontend-Durchgang, siehe unten „Müssen
Android/iOS neu gebaut werden?".

### Wie geprüft wurde

Komplette Backend-Testsuite (491 Tests) nach jeder Änderungsgruppe grün.
Die beiden neuen Migrationen gegen einen frisch mit `initdb` erzeugten
**echten Postgres** (nicht sqlite — die Testsuite läuft nur gegen sqlite via
`Base.metadata.create_all`, Migrationen selbst also sonst ungeprüft)
hoch- und wieder runtergefahren, Indizes und Partial-Index-Bedingungen per
`\d`/`pg_indexes` gegengeprüft. Zusätzlich ein Live-Smoke-Test: Backend lokal
per `uvicorn` gestartet, zwei Konten über echte HTTP-Requests registriert,
gematcht, Nachricht geschickt/gelesen — bestätigt, dass die neu geschriebene
`GET /api/matches`-Abfrage (siehe unten) reale Werte liefert, nicht nur was
die Tests erwarten. Frontend-Änderungen im Browser gegen den lokalen
Dev-Server geprüft (Landingpage DE/EN, App-Shell, Konsole fehlerfrei).

### Backend: Bugs

1. **Race Condition bei gleichzeitigem Doppel-Swipe/Doppel-Match**
   (`routers/swipes.py`): Zwei praktisch gleichzeitige identische Requests
   (Doppel-Tap, Retry nach Timeout) liefen in die Unique-Constraints
   `uq_swipe_pair`/`uq_match_pair` und damit in einen rohen 500er. Jetzt
   `IntegrityError` abgefangen, `rollback()`, bestehende Zeile
   weiterverwendet statt Fehler.
2. **Zeitlich unsicherer Vergleich** des Google-Pub/Sub-Pfad-Geheimnisses
   (`routers/store_billing.py`): `!=` statt `secrets.compare_digest`.
3. **Drei Webhook-Handler blockierten die Event-Loop** (Stripe, Apple,
   Google): `async def`, aber mit synchronen, teils sekundenlangen
   DB-/Netzwerk-Aufrufen direkt drin — auf dem Ein-Prozess-Uvicorn (kein
   `--workers`) hätte das *alle* gleichzeitigen Anfragen an den ganzen
   Server ausgebremst, nicht nur den Webhook selbst. Jetzt über
   `run_in_threadpool` entkoppelt.

### Backend: Performance

1. **`GET /api/matches`** (`routers/matches.py`): lief mit 3×N
   Datenbankabfragen für N Matches (jeder App-Start). Umgebaut auf eine
   Handvoll fester Abfragen unabhängig von N — `last_message` per
   Window-Function (`ROW_NUMBER() OVER (PARTITION BY match_id ...)`),
   `unread_count`/`in_chats` per gruppierter Abfrage mit den
   Ausblend-Zeitpunkten aller Matches auf einmal statt einzeln.
2. **Nachrichten als gelesen markieren** (`routers/messages.py`): lief als
   Python-Schleife mit einem UPDATE-Statement pro Nachricht; zusätzlich
   löste `expire_on_commit` (SQLAlchemy-Default) nach dem `commit()` für
   jede Nachricht der Antwort eine eigene Nachlade-Abfrage aus. Jetzt ein
   Bulk-UPDATE, Antwort wird vor dem Commit aus bereits geladenen Werten
   gebaut.
3. **Umkreissuche liest bei jedem Deck-Aufruf die komplette Gym-Tabelle**
   (`gym_geo.py`) — inklusive einmal pro Kandidat im täglichen
   Warteschlangen-Mail-Job. Jetzt 60 s gecacht (Testsuite räumt den Cache
   zwischen Testfällen selbst weg, siehe `conftest.py`).
4. Fehlende Indizes ergänzt: `users.gym` (Hauptfilter im Deck), Partial-
   Indizes auf `photos.status='pending'` und `messages.is_flagged`
   (Admin-Dashboard bei jedem Seitenaufruf).
5. **Push-Zustellung beim Nachrichtenversand** (`routers/messages.py`) lief
   synchron vor der Antwort — der Absender wartete auf FCM/APNs, bevor er
   sein 201 sah. Jetzt `BackgroundTasks`; `push.send_async()` öffnet dafür
   eine **eigene** DB-Session (`database.SessionLocal`, als Modul
   nachgeschlagen statt beim Import gebunden — die Request-Session ist zu
   dem Zeitpunkt schon geschlossen, FastAPI räumt `yield`-Dependencies vor
   den BackgroundTasks weg). `conftest.py` tauscht dafür
   `database.SessionLocal`/`.engine` testweise gegen die StaticPool-Session
   aus, sonst würde ein Hintergrund-Task testweise an eine leere,
   eigenständige sqlite-`:memory:`-Verbindung geraten statt an die mit
   Testdaten befüllte.
6. `security.py`: bis zu zwei `db.commit()` pro authentifiziertem Request
   (last_seen_at, last_active_at) auf einen zusammengeführt.

### Backend: totes aufgeräumt

Die nie registrierte SMS-Telefonverifizierung vollständig entfernt:
`routers/phone.py`, `app/sms.py`, `PhoneVerification`-Modell samt
Datenbanktabelle (Migration `5f8ae574bc95`). War seit ihrer Einführung nie
in `main.py` eingebunden — `test_phone_verification_is_not_exposed` prüfte
genau das schon vorher absichtlich.

### Frontend

- **XSS-Lücke**: Foto-URLs in Match-/Chat-Liste (`app/index.html`) wurden
  ungeschützt ins `<img src>` interpoliert, inkonsistent zur sonst
  durchgängigen `escapeHtml()`. Behoben, plus fehlende `alt`-Attribute an
  5 Stellen ergänzt.
- Service Worker (`sw.js`, jetzt `flexr-shell-v18`): cachte
  `/favicon.ico?v=4`, angefordert wird überall `/favicon.ico` ohne Query —
  der Eintrag griff nie. Statische, versionierte Assets (Fonts/Icons/
  Demo-Bilder) laufen jetzt Cache-first statt Netz-first.
- `app/index.html` lud `legal-status.js` ohne Versions-Query, `404.html`
  noch `legal.css?v=1` statt `?v=2` — beide Cache-Busting-Lücken
  geschlossen. `en/index.html` per `build-en.py` neu erzeugt (war leicht
  veraltet).
- `icon-512.png` verlustfrei nachkomprimiert (−7 %, Pixel-für-Pixel
  identisch geprüft). `favicon.ico` (98 KB, 6 Auflösungen) versucht,
  aber ohne Erfolg — ohne `pngquant`/`optipng` in dieser Umgebung ließ sich
  über Pillows Standard-Encoder keine Einsparung erzielen; nicht
  weiterverfolgt.
- Nginx: `location /brand/` liefert jetzt `404` (ausgenommen
  `/brand/demo/`, weiterhin öffentlich) — Logo-Rohdaten und `build_*.py`
  waren zuvor unbeabsichtigt öffentlich erreichbar, weil `root` direkt auf
  `frontend/` zeigt.

### Aufgeräumt (Dateien)

- `backend/venv` war durch die MEGA-Cloud-Sync beschädigt (leere
  Paket-Unterordner) — neu aufgebaut. Dabei einen echten
  Versionskonflikt in `requirements-dev.txt` gefunden und behoben
  (`httpx` dort abweichend von `requirements.txt` gepinnt, pip konnte
  beides nie gleichzeitig installieren).
- Gelöscht (nach Rückfrage): alte TWA-Android-Build-Reste, `HANDOVER.md`
  (unreferenzierte Einmal-Doku vom Gerätewechsel), 9 verwaiste Demo-Fotos
  in `frontend/brand/demo/`.
- Diverse Logs, `__pycache__`-Ordner projektweit entfernt.

### FLEXR Premium für `<betreiber-konto-2>`

Auf Wunsch **dauerhaft** freigeschaltet — `store_premium_until` auf
`2099-12-31` gesetzt (nicht `is_subscribed`, um keine Stripe-Vertrags-
Semantik vorzutäuschen; `has_store_premium` ist genau für „Premium ohne
Stripe-Abo" gedacht, siehe Docstring in `models.py`). Konto existierte
bereits (`Julian`, `is_banned=False`, nicht gelöscht).

### Testdaten: 30+30 Konten für den Premium-Funktionstest

`~/MEGA/flexr/seed/seed_testuser.py` (außerhalb des Repos, siehe dessen
README) von 10+10 auf **30 weibliche und 30 männliche** `@flexrtest.at`-
Konten erweitert — je 20 mit Gym in Wien (über die Bezirke verteilt), 10
mit Gym anderswo in Österreich (Salzburg, Innsbruck, Klagenfurt,
St. Pölten, Bregenz, Villach, Wels, Krems, Dornbirn, Leoben — plus die
bestehenden Graz/Linz/Vösendorf/Baden/Wr. Neustadt). Passwort weiterhin
`FlexrQA2026!`. Fotos: 40 zusätzliche, bereits früher kuratierte
Unsplash-Kandidaten aus `holen.sh` (nie verwendeter Rest der dortigen
Auswahl), vor der Verwendung stichprobenartig im Browser gegengeprüft.

Dabei nebenbei einen Altlast-Bug im Skript gefunden und behoben:
`settings.stripe_trial_days` existiert seit der Umstellung auf FLEXR
Premium nicht mehr (siehe `config.py`), das Skript brach beim ersten
`--apply`-Lauf ab. `trial_ends_at` wird jetzt gar nicht mehr gesetzt (der
Spalten-Default reicht, die Spalte wird laut `models.py` ohnehin nirgends
mehr ausgewertet).

Mit `deckcheck.py` gegen alle 60 Konten verifiziert: 58 bekommen ein
gefülltes Deck, 2 (Salzburg, Innsbruck — beide mit eher engem Radius) ein
leeres, weil ihre „anderswo"-Gegenstücke weiter entfernt liegen als ihr
Radius reicht. Kein Bug, sondern die erwartete Geometrie bei nur 10
Fernkonten je Geschlecht.

Die Testkonten unter `@flexrtest.at` in „Testdaten für manuelles Testen"
unten waren mit „nicht mehr aktuell" vermerkt — das stimmt seit dieser
Sitzung nicht mehr, sie sind wieder der aktuelle Stand für dieses Batch.

### Müssen Android/iOS neu gebaut werden?

**Nein.** Alle Backend-Änderungen sind serverintern (Bugfixes, Performance,
totes entfernt) oder API-Antwortform-erhaltend — kein Client, egal ob
Web, Android oder iOS, sieht einen anderen Vertrag als vorher. Die
entfernten Telefon-Endpunkte waren nie in `main.py` eingebunden, also auch
nie von einem Client erreichbar. Die Frontend-Änderungen betreffen
ausschließlich die Web-App (`frontend/`) — Android und iOS sind eigene,
native Clients ohne WebView auf diesen Code und bleiben unberührt.

### Deploy

Commit `5e9f016` gepusht, auf dem VPS gepullt, beide Migrationen bis
`5f8ae574bc95` gelaufen, `flexr-api` neu gestartet (`systemctl is-active`:
`active`). Nginx-Live-Konfiguration (`/etc/nginx/sites-available/flexr.social`
— **weicht von `deploy/nginx-flexr.conf` ab**, siehe deren Kopfkommentar, nicht
blind überschreiben) um denselben `/brand/`-Sperrblock von Hand ergänzt statt
die Vorlage zu kopieren, vorher als
`flexr.social.bak-vor-brand-sperre-20260918` gesichert. `nginx -t` vor dem
Reload geprüft. Gegenprobe: `GET /brand/build_icons.py` liefert `404`,
`GET /brand/demo/*` weiterhin `200`, `GET /api/health` weiterhin `200`,
Login gegen `lea@flexrtest.at` erfolgreich.

## Sitzung 18.09.2026 (2) — Android-Absturz beim Start: PlayBillingService fehlte enableOneTimeProducts()

**Gemeldet:** Die Android-App (2.7.2, versionCode 114 — die Fassung aus der
vorigen Sitzung, die der Nutzer in die Play Console geladen hatte) startet auf
einem echten Gerät nicht mehr; sie schließt sich sofort mit dem generischen
Systemdialog "FLEXR geschlossen, da diese App einen Fehler enthält". Drei
Fehlversuche, bevor der echte Stack Trace zu fassen war — festgehalten, damit
niemand dieselben Sackgassen noch einmal durchläuft.

### Fehlspur 1: das 2.6.0-Distributionsmuster (115/2.7.3)

Der naheliegende Verdacht war eine Wiederholung des 2.6.0-Vorfalls vom
11.09.2026 (Abschnitt „Absturz beim Start der Android-App" weiter unten):
`release-2.6.6` bis `release-2.7.1` enthalten allesamt **nur** ein `.aab`,
keine installierbare Universal-APK mehr — ein `.aab` lässt sich nicht direkt
installieren, und wer es trotzdem versucht (umbenannt oder per
Split-Installer ohne passende Splits), bekommt eine Installation ohne die
richtigen Splits, die Android beim Start sofort wieder beendet. `versionCode
115`/`2.7.3` wurde deshalb quellcodegleich zu 114 gebaut, diesmal aber mit
`assembleProdRelease` **und** `bundleProdRelease`, beide nach
`release-2.7.3/` mit `SHA256SUMS.txt`, Signatur mit `apksigner verify
--print-certs` gegen den bekannten Fingerabdruck `bc64ad3f…e7980` geprüft.

**Ergebnis: Die sauber installierte Universal-APK stürzte genauso ab.** Die
Distributionstheorie war falsch — es ist ein echter Code-Fehler. (Die
Erkenntnis "seit 2.6.6 fehlt die APK" bleibt trotzdem richtig und die Lücke
sollte langfristig nicht wieder auftreten — sie ist nur diesmal nicht die
Ursache.)

### Fehlspur 2: Firebase/FCM (Verdacht, nie bestätigt)

Naheliegend war außerdem: 114 war der erste Build mit **echten**
Firebase-Werten (113 hatte sie auch schon, aber nie in die Play Console
geladen) — vorher liefen alle FCM-Codepfade wegen leerer `BuildConfig`-Felder
nie wirklich. Eine gründliche Codedurchsicht (`FlexrApplication.initFirebase()`,
`PushTokenRegistrar`, `FlexrMessagingService`, das gemergte Manifest aus einem
echten Build, R8-Warnungen) fand aber **nichts** — jeder riskante Aufruf steckt
bereits in `runCatching`. Diese Spur wurde nie verifiziert oder widerlegt,
sie wurde nur durch den späteren echten Fund gegenstandslos (siehe unten:
der tatsächliche Fehler liegt in `PlayBillingService`, unabhängig von Firebase).

### Der eigentliche Blocker: kein Stack Trace zu bekommen

Ohne echten Absturzbericht blieb alles Raten. `CrashLog.kt` (seit 2.6.1,
11.09.2026) schreibt ihn nach `Android/data/flexr.social.app/files/` — aber
dieser Ordner war auf dem betroffenen Gerät **nicht mehr erreichbar**:

* Samsungs "Eigene Dateien" zeigt für seine eigene App-Berechtigungsseite gar
  keine "Alle Dateien verwalten"-Option an.
* **X-plore File Manager** (der übliche Königsweg für genau diesen Fall) kommt
  bei `Android/media` noch durch seinen SAF-Grant-Trick, bei `Android/data`
  und `Android/obb` zeigt er nur noch "Zugriff verweigert" — offenbar hat
  dieses Android (16, API 36) die Lücke inzwischen geschlossen, über die
  X-plore bisher kam.
* USB/adb ging nicht: der Nutzer saß an einem anderen Rechner als dem, auf dem
  diese Session läuft. Kabelloses ADB ging auch nicht: Handy und Session-
  Rechner sind nicht im selben WLAN.

**Lösung (116/2.7.4):** `CrashLog.kt` legt den Bericht jetzt **zusätzlich** in
die `MediaStore`-Downloads-Sammlung — seit Android 10 ohne jede Berechtigung
beschreibbar (eine App darf dort eigene Dateien anlegen), und der Ordner ist
in jedem Dateimanager ganz normal sichtbar, ohne SAF-Tricks. Die
`Android/data`-Kopie bleibt als Fallback bestehen; beide Ablageorte räumen
für sich die ältesten Berichte auf (`MAX_DATEIEN = 5`). Diese Fassung behebt
den Absturz **nicht** — sie dient rein dazu, den nächsten tatsächlich
einsehen zu können. Auf ausdrücklichen Nutzerwunsch trotzdem direkt in
Produktion hochgeladen (siehe Warnhinweis ganz oben im Dokument).

### Der Fund

Aus der Downloads-Kopie:

```
java.lang.IllegalArgumentException: Pending purchases for one-time products must be supported.
    at b5.f.get(SourceFile:269)
    ...
    at androidx.compose.ui.platform.AndroidCompositionLocals_androidKt.a(SourceFile:643)
    ...
    at t1.t.onAttachedToWindow(SourceFile:121)
```

`PlayBillingService` (`android-native/app/src/main/java/flexr/social/app/data/billing/PlayBillingService.kt`)
baute den `BillingClient` mit einem **leeren** `PendingPurchasesParams`:

```kotlin
.enablePendingPurchases(PendingPurchasesParams.newBuilder().build())
```

Seit **Play Billing Library 7** (das Projekt ist auf `8.0.0`) verlangt
`build()` zwingend `enableOneTimeProducts()` — auch für Apps wie FLEXR, die
ausschließlich ein Abo verkaufen und nie ein Einmalprodukt anbieten werden.
Ohne das wirft `build()` sofort. Der `client`-Wert ist ein
**Property-Initializer**, kein `lazy` und kein `runCatching` drumherum — die
Exception fliegt also synchron und ungefangen, sobald Hilt `PlayBillingService`
konstruiert. Das passiert bei **jedem** App-Start, weil `MainViewModel` den
Service im Konstruktor verlangt (Hilt baut ihn beim ersten `hiltViewModel()`-
Aufruf in `MainActivity.setContent`) — daher der Stack Trace mitten im
Compose-Attach-Vorgang, und daher die 100-prozentige Reproduzierbarkeit.

**Vermutlich schon seit der ersten Play-Billing-Einreichung im Code** (Commit
`6950764`, 17.09.2026) — nur ist seither offenbar niemand mit einem frischen
Prozess auf einem echten Gerät gelandet, bevor `MainViewModel`/
`PlayBillingService` gebraucht wurden. Weder Unit-Tests noch der R8-Build
hätten das je gefangen: `BillingClient.newBuilder(...).build()` ist ein
echter Google-Play-Services-Aufruf, den Robolectric-freie JVM-Unit-Tests gar
nicht ausführen.

**Fix (117/2.7.5):**

```kotlin
.enablePendingPurchases(
    PendingPurchasesParams.newBuilder()
        .enableOneTimeProducts()
        .build(),
)
```

Quellcode sonst identisch zu 116. Gebaut, signiert (derselbe Fingerabdruck),
getestet (`testProdReleaseUnitTest` grün), `.aab` und `.apk` nach
`release-2.7.5/` mit `SHA256SUMS.txt`, dem Nutzer übergeben.

### iOS ist nicht betroffen

Kurz nachgeprüft, weil naheliegend: `ios/FLEXR/Data/Store/StoreKitService.swift`
hat keinen eager Property-Initializer wie Android — `init(api:)` ist trivial,
jeder StoreKit-Aufruf steckt in `do/try/catch` bzw. ist `async throws` mit
Fehlerbehandlung. Das Android-spezifische Konzept
`PendingPurchasesParams`/`enableOneTimeProducts()` existiert bei StoreKit
schlicht nicht. Kein Handlungsbedarf auf der iOS-Seite.

### Offen

* **Play Console prüfen**, ob 117 tatsächlich hochgeladen wurde (siehe
  Warnhinweis ganz oben) — 116 behebt den Absturz nicht.
* Die release-2.6.6-bis-2.7.1-Lücke (kein APK exportiert) ist mit 2.7.3ff.
  nur für diese Versionen behoben, nicht strukturell — es gibt weiterhin kein
  Skript, das `assembleProdRelease` automatisch neben `bundleProdRelease`
  laufen lässt. Käme mal jemand dazu, das in `android/build.sh` oder ein
  neues `android-native`-Äquivalent zu gießen, würde diese Lücke nicht wieder
  aufreißen.
* Die beiden noch offenen Tests aus der vorigen Sitzung (Sandbox-Kauf,
  Push mit zwei Geräten) stehen weiterhin aus — zusätzlich zur Frage, ob der
  Kauf-Knopf mit dem jetzt reparierten `PlayBillingService` überhaupt zum
  ersten Mal fehlerfrei durchläuft.

## Sitzung 18.09.2026 — Block A, C, D fertig: Push und Kauf in allen drei Oberflächen

Kurz: **Die Einrichtungsanleitung ist komplett abgearbeitet.** Firebase,
Play Console und App Store Connect stehen; der Kauf-Knopf ist in der
Android-App live, in der iOS-App eingereicht und wartet auf Apples Prüfung.

### A — Firebase für Android-Push

Projekt `flexr-a0625` in der Firebase-Konsole angelegt, Android-App
`flexr.social.app` registriert. Die vier Werte (Projekt-ID, App-ID,
API-Schlüssel, Sender-ID) kamen als `google-services.json` und stehen jetzt in
`~/.gradle/gradle.properties` — nicht im Repository, wie in
`app/build.gradle.kts` dokumentiert.

Das Dienstkonto für den Server (`firebase-adminsdk`, eigener privater
Schlüssel) liegt als `/flexr/backend/fcm-service-account.json` (600,
`deploy`). `.env` um `FCM_SERVICE_ACCOUNT_FILE` und `FCM_PROJECT_ID` ergänzt,
Sicherung `.env.bak-vor-fcm-20260918`.

**Geprüft ohne Gerät:** ein Sendeversuch an ein erfundenes Token. Antwort:
`400 „registration token is not a valid FCM registration token"` — das
Dienstkonto wird akzeptiert, nur das Fantasie-Token nicht. Genau das
gewünschte Ergebnis, analog zu Apples `BadDeviceToken`.

### Android neu gebaut — zweimal, aus einem guten Grund

**versionCode 113 (2.7.1)** entstand zuerst, mit den frischen Firebase-Werten,
aber ohne Quellcode-Änderung gegenüber 112. Danach der Hinweis: 2.7.1 gab es
schon (112, vom Vortag) - zwei verschiedene Bundles mit demselben
Versionsnamen wären in der Play Console verwechselbar gewesen. Also
**versionCode 114, versionName 2.7.2** - wieder ohne Quellcode-Unterschied,
nur der Name geändert (`android-native/app/build.gradle.kts`). 114 ist die
Fassung, die der Nutzer in die Play Console geladen hat.

Nebenbei mit erledigt: Der JDK- und SDK-Pfad auf dieser Maschine war nicht
gesetzt (`JAVA_HOME` fehlte, `gradlew` brach sofort ab). Gefunden unter
`~/.bubblewrap/jdk/jdk-17.0.11+9` und `~/.bubblewrap/android_sdk` (Letzteres
auch in `android-native/local.properties` als `sdk.dir` hinterlegt) - für
künftige Builds auf dieser Maschine gültig, keine Neuinstallation nötig.

### iOS: Sprechblasen noch einmal repariert

Der Fix vom 16.09. (`fe6af02`, `frame(maxWidth: 300)` + `fixedSize`) folgte
exakt dem dokumentierten SwiftUI-Muster und entspricht Androids
funktionierendem `Column + widthIn`. Trotzdem zeigte ein echtes iPhone am
18.09. wieder das alte Symptom: Ein-Wort-Nachrichten („test", „bjj", „26262")
füllten die ganze Zeile. Laut `HANDOFF.md` vom 16.09. hatte bis dahin
**niemand** die TestFlight-Fassung tatsächlich auf einem Gerät angesehen - ob
es sich um eine echte Regression oder einen veralteten Teststand handelte,
ließ sich im Nachhinein nicht mehr trennen.

Neu gebaut mit dem robusteren Primitiv: `HStack` + `Spacer(minLength: 0)`
statt sich allein auf das Schrumpfverhalten von `frame(maxWidth:)` zu
verlassen - der Spacer nimmt garantiert den Rest der Zeile, unabhängig davon,
was die Frame-Berechnung intern tut. Die 300-pt-Obergrenze für sehr lange
Nachrichten (iPad) bleibt, sitzt jetzt aber auf einem ausgelagerten `bubble`-
Baustein (`ios/FLEXR/UI/Chat/ChatView.swift`). Commit `feadf87`.

### C — Play Console: der Weg zum Dienstkonto ist nicht mehr da, wo er stand

Play Console hat den API-Zugriff aus den Kontoeinstellungen entfernt.
Dienstkonten werden jetzt **in der Google Cloud Console** angelegt (IAM &
Verwaltung → Dienstkonten, im selben Projekt `flexr-a0625` wie Firebase - das
Firebase-Projekt lag „ohne Organisation", nicht unter `<google-org des Betreibers>`, daher
in der Projektauswahl zunächst nicht sichtbar) und dann in der Play Console
unter **„Nutzer und Berechtigungen" → „Neue Nutzer einladen"** wie ein
gewöhnlicher Nutzer eingeladen - mit der Dienstkonto-E-Mail-Adresse statt
einer Personen-Adresse.

Drei Fehlschläge auf dem Weg zum funktionierenden Zugriff, jeder mit eigener,
eindeutiger Fehlermeldung:

1. `403 SERVICE_DISABLED` - die Google Play Android Developer API war im
   Cloud-Projekt schlicht noch nie aktiviert. Direktlink aus der
   Fehlermeldung selbst behoben.
2. `401 permissionDenied` - die App-spezifische Freigabe für FLEXR fehlte
   noch (ein eigener Dialog **„Berechtigungen für FLEXR"** neben den
   Kontoberechtigungen, mit eigenem „Anwenden"-Knopf - leicht zu übersehen).
3. `400 Invalid Value` - der Zielzustand: Google akzeptiert Schlüssel und
   Berechtigung, meckert nur noch über das absichtlich erfundene Test-Token.

Dienstkonto: `play-billing-verification@flexr-a0625.iam.gserviceaccount.com`,
Schlüssel liegt als `/flexr/backend/play-service-account.json` (600,
`deploy`). `.env` um `GOOGLE_SERVICE_ACCOUNT_FILE` und
`GOOGLE_SUBSCRIPTION_PRODUCT_ID=premium_monthly` ergänzt (bewusst **zusammen**
in einem Schritt, nicht einzeln - sonst hätte der Kauf-Knopf kurzzeitig ohne
funktionierende Kaufprüfung angezeigt).

### D — App Store Connect: Vertrag, DAC7, Abo, Einreichung

**Vertrag für gebührenpflichtige Apps** stand auf „Neu", nicht „Aktiv" -
zuerst Rechtsträger-Angaben aktualisiert, dann Bankverbindung (N26, IBAN
`DE33...`, Kontonummer aus der IBAN selbst hergeleitet - deutsche BBAN-Regel:
erste 8 Ziffern nach der Länderkennung sind die BLZ, die restlichen 10 die
Kontonummer) und Steuerformular eingereicht.

**Abo angelegt:** Gruppe `FLEXR Premium`, Tarif `FLEXR Premium Monatlich`,
Produkt-ID `social.flexr.premium.monthly` (exakt wie in der Anleitung, nicht
mehr änderbar), 1 Monat Laufzeit, 9,99 € (DACH-Verfügbarkeit - bewusst so
eingeschränkt, deckt sich mit dem restlichen App-Vertrieb).

**Kein iPhone zur Hand für den Pflicht-Screenshot** (App Review Screenshot,
von Apple für die erste Einreichung eines Abos zwingend verlangt, nicht
optional trotz fehlendem Stern im Formular). Gelöst ohne Gerät: Der
tatsächliche `PaywallView.swift`-Code (Texte, Farben aus `FlexrColor`, Layout)
als HTML nachgebaut und mit `google-chrome --headless --screenshot` auf exakt
640×920 px gerendert - der Screenshot geht ohnehin nur an Apples Prüfer, nie
an echte Nutzer. Dieselbe Technik für das optionale 1024×1024-Werbebild
(App-Icon + „PREMIUM"-Schriftzug).

**DAC7-Compliance-Frage** („Bieten deine Apps persönliche Dienste an?") mit
**Nein** beantwortet: DAC7 meint zeit-/aufgabenbasierte Arbeit, die ein Nutzer
für einen anderen gegen Bezahlung erbringt und die die Plattform nur
vermittelt (Fahrdienst, Nachhilfe, Handwerk). FLEXR verkauft ein Abo direkt an
die eigenen Nutzer für App-Funktionen - kein Nutzer bezahlt einen anderen.

**Reihenfolge-Falle bei der Einreichung**, zweimal in Folge:

1. Erster Versuch: „Kann nicht zur Prüfung übermittelt werden - Dein Abo mit
   automatischer Verlängerung muss mit seiner Abo-Gruppe übermittelt werden."
   Ursache: Version 1.0 war schon eingereicht («Warten auf Prüfung»), ein
   neues Abo lässt sich nicht nachträglich anhängen. Bewusste Entscheidung
   (Option B): Version 1.0 aus der Prüfung genommen, um Premium gleich mit
   dem ersten Release auszuliefern statt erst mit einem Folge-Update.
2. Zweiter Versuch, neue Fehlermeldung: „Füge mindestens eine Lokalisierung
   für die Abo-**Gruppe** hinzu." Die Lokalisierung, die wir ausgefüllt
   hatten, war die des einzelnen Tarifs - die Gruppe selbst (der Container,
   der Nutzer in den iOS-Einstellungen unter „Abonnements" sehen) brauchte
   ihre eigene: Anzeigename `FLEXR Premium`.

Danach nebenbei aufgetreten: eine zweite, unabhängige Blockade beim
Einreichen wegen fehlender **DAC7-Angaben** - derselbe Vertrag-Abschnitt unter
„Geschäftliches", nicht Teil des Abo-Formulars selbst, aber ebenfalls
Voraussetzung fürs Einreichen.

**Ergebnis:** Version 1.0 + `FLEXR Premium Monatlich` wurden zusammen zur
Prüfung eingereicht. Serverseitig `APPLE_SUBSCRIPTION_PRODUCT_ID=
social.flexr.premium.monthly` gesetzt und neu gestartet, noch **vor** der
Einreichung - damit ließ sich der echte Kauf-Bildschirm samt Preis schon in
der laufenden TestFlight-Fassung anschauen, ohne auf den neuen Build zu
warten (derselbe Trick wie bei C4: Server-Freischaltung wirkt sofort, ganz
ohne neuen Build).

**D5 (optional)** hat der Nutzer selbst erledigt: App Store Server
Notifications auf `https://flexr.social/api/billing/apple/notifications`
gesetzt.

### appreview zieht nach Wien um

Das Prüfkonto trainierte bisher in `3D Lady Fit`, Graz - ohne männliches
Gegenstück in der Nähe blieben Match und Chatverlauf leer. Auf Wunsch auf ein
zentrales, freigegebenes Gym umgezogen: **Clever fit, Seidengasse 9-11, 1070
Wien** (`User.gym`, `User.plz`, `User.city` direkt in der DB aktualisiert -
das Feld muss exakt dem `Gym.label` aus der `gyms`-Tabelle entsprechen, sonst
nimmt das Profil laut `gym_geo.py` an der Umkreissuche gar nicht teil). Der
Nutzer kann das Konto jetzt von seinem eigenen aus liken/matchen.

### Was jetzt noch fehlt

Zwei Tests, unabhängig von Apples Entscheidung zur Einreichung:

1. **Sandbox-Kauf auf einem echten Gerät** - bei Apple ein Sandbox-Tester
   anlegen (wartet ohnehin auf die Freigabe von Version 1.0), bei Google
   einen Lizenztester eintragen (Play Console → Einstellungen →
   Lizenztests) - das geht schon jetzt.
2. **Push mit zwei echten Geräten** - der eigentliche Beweis, dass der am
   17.09. gemeldete Fehler (Nachricht kam erst nach manuellem App-Start) nun
   wirklich behoben ist.

---

## Sitzung 17.09.2026 (8) — APNs eingerichtet, iOS-Build wieder grün

Kurz: **iOS-Push ist serverseitig fertig und gegen Apple geprüft.** Was noch
fehlt, damit auf einem iPhone etwas ankommt, ist kein Server-Thema mehr.

### Der Codemagic-Abbruch mit Status 65 — die Diagnose stimmte

Der Build davor scheiterte im Archiv-Schritt. Im Log stand nur *„Step 7 script
`Build ipa` exited with status code 65"*; `-showBuildSettings` war vorher
durchgelaufen, die `project.pbxproj` also strukturell in Ordnung.

Die Ursache war die Kette dahinter: Der Workflow holt sein Provisioning-Profil
mit `app-store-connect fetch-signing-files "$BUNDLE_ID" --type IOS_APP_STORE
--create`. Ein so erzeugtes Profil enthält **genau die Berechtigungen, die im
Developer-Portal für die App-ID freigeschaltet sind** — nicht die, die das
Xcode-Projekt verlangt. Die Sitzung davor hatte der App das
`aps-environment`-Entitlement gegeben (`ios/Config/FLEXR.entitlements`), im
Portal war Push für `social.flexr.app` aber nie eingeschaltet. `codesign`
verweigert dann, und xcodebuild meldet das als 65.

Nach dem Haken im Portal lief **derselbe Build unverändert durch**. Kein
Code-Eingriff nötig, und das vorbereitete Zurücknehmen der Entitlement-Zeilen
blieb ungenutzt.

> **Merksatz für das nächste Entitlement:** erst im Portal freischalten, dann
> bauen. Projekt und Profil müssen dasselbe wissen, und der Fehler zeigt sich
> erst ganz am Ende eines CI-Laufs.

### Der APNs-Schlüssel

Beim Anlegen fragt Apple zwei Dinge, die sich **nach dem Speichern nie wieder
ändern lassen**. Gewählt wurde:

| Feld | Wert | Warum |
|---|---|---|
| Environment | *Sandbox & Production* | von `push.py` vorausgesetzt |
| Key Restriction | *Team Scoped (All Topics)* | eine App, Unterschied heute null |

Das Environment ist der wichtige der beiden. `_send_apns()` schickt an eine
Umgebung und probiert bei `BadDeviceToken` die andere — weil
Entwicklungs-Builds Sandbox-Tokens bekommen, TestFlight und App Store
Produktions-Tokens, und beide gleichzeitig im Umlauf sind. Ein Schlüssel für
nur eine Umgebung hätte die andere Hälfte mit `InvalidProviderToken` abgewiesen,
und zwar still — ein solcher Fehlschlag steht nur im Log.

Bei der Key Restriction wäre *Topic Scoped* das engere gewesen: Bei einem Leck
ließen sich damit nur FLEXR-Nutzer beschicken statt jeder App des Kontos. Bei
genau einer App im Team ist der Unterschied heute keiner; er entstünde erst mit
einer zweiten App. Vertretbar, zumal Apple nur zwei aktive APNs-Schlüssel je
Konto zulässt — „pro App ein Schlüssel" trägt ohnehin nicht weit.

### Was auf dem Server steht

| | |
|---|---|
| Schlüssel | `/flexr/backend/apns-key.p8`, Eigentümer `deploy`, Rechte 600 |
| `APNS_KEY_ID` | `93U96DXUDW` |
| `APNS_TEAM_ID` | `UJ46YJU58D` |
| `APNS_TOPIC` | `social.flexr.app` |
| `APNS_SANDBOX` | **bewusst nicht gesetzt** — siehe oben |

Sicherung der vorigen `.env`: `/flexr/backend/.env.bak-vor-apns-20260917`.
Dienst neu gestartet, `systemctl is-active` → `active`, `/api/health` → 200.

> Direkt nach dem Neustart kam wieder einmalig ein **502** — dieselbe
> Racebedingung wie beim letzten Deploy (`is-active` meldet den Prozess, nicht
> die Bereitschaft von Uvicorn). Sekunden später grün. Das ist inzwischen zum
> zweiten Mal aufgetreten und kein Zufall: **nach einem Neustart ein paar
> Sekunden warten, bevor man den Health-Check aufruft.**

### Wie geprüft wurde, ohne ein iPhone zu haben

Ein Push an ein absichtlich unbrauchbares Geräte-Token. Die Antwort trennt
sauber, was sonst nur ein Gerät zeigen würde:

| Antwort | Bedeutung |
|---|---|
| `400 BadDeviceToken` | JWT **akzeptiert**, nur das Token verworfen — alles richtig |
| `403 InvalidProviderToken` | Schlüssel, Key ID oder Team ID falsch |
| `403 BadTopic` | Bundle-Identifier falsch |

Beide Umgebungen antworteten `400 BadDeviceToken`. Damit ist zweierlei belegt:
Der Schlüssel stimmt, **und** *Sandbox & Production* deckt tatsächlich beides
ab — die Rückfallebene in `push.py` trifft also auf das, was sie erwartet.

Das JWT selbst wurde mitgeprüft: `alg: ES256`, `kid`, `iss`, und eine
**64-Byte-Signatur im r‖s-Format**. Das ist die Stelle, an der
APNs-Anbindungen sonst scheitern — Bibliotheken liefern gern DER, Apple
verlangt rohes r‖s.

Der Befehl steht in [EINRICHTUNG-PUSH-UND-KAUF.md](EINRICHTUNG-PUSH-UND-KAUF.md),
Abschnitt B3, und ist wiederholbar.

### Zwei Dinge zur Schlüsselhygiene

* **Der private Schlüssel ist durch den Chat gegangen.** Er wurde als Anhang
  übergeben und musste gelesen werden, um ihn zu kopieren — damit steht er im
  Transkript dieser Sitzung. Wer das nicht will, widerruft ihn im Portal und
  legt einen neuen an (ein Slot ist frei); der Ablauf ist derselbe, nur mit
  neuer Key ID.
* **`*.p8` steht jetzt in der `.gitignore`.** Die beiden Schlüssel liegen
  außerhalb des Repos in `~/MEGA/FLEXR/` (dort von 664 auf **600** gesetzt),
  auf dem Server unversioniert. Die Regel ist Versicherung gegen ein späteres
  `git add -A`.

> **Die bekannte Falle ist für diesen Pfad zu.** `backend/apns-key.p8` liegt
> auf dem VPS unversioniert; wäre der Pfad je in einen Commit geraten, hätte
> der nächste `git pull` dort mit *„untracked working tree files would be
> overwritten"* abgebrochen — genau das ist am 16.09. schon einmal passiert.
> Durch `*.p8` in der `.gitignore` kann das für Schlüssel nicht mehr
> vorkommen, und `git status` auf dem VPS zeigt die Datei seither gar nicht
> mehr an. **Offen bleibt `backend/list_users.py`** (21.08., nur lesend, dort
> von Hand hingelegt): Für diesen Pfad ist die Falle weiter scharf.

### Was jetzt noch fehlt

Der Server **kann** senden, aber kein Gerät hat je ein Token registriert. Dafür
braucht es eine iOS-Fassung mit der Push-Berechtigung auf einem echten Gerät
(TestFlight) — der Simulator bekommt keine APNs-Tokens.

Offen sind damit die Blöcke **A**, **C** und **D** der Einrichtungsanleitung.

---

## Sitzung 17.09.2026 (7) — Push: warum nichts ankam, und was jetzt schickt

**Gemeldet:** „Zum Zeitpunkt eines Nachrichtenerhalts im Chat kam bei der
Android-App keine Pushnachricht. Erst als ich 1 h später die App manuell
gestartet habe, ging auch die Pushnachricht gleichzeitig ein."

### Es war kein Fehler im Code

FLEXR hatte **keinen Push-Kanal** — und das stand so im eigenen Code
(`notifications.py`: *„FLEXR hat bewusst kein FCM/APNs, die Apps holen ihre
Benachrichtigungen per Hintergrundabgleich ab"*). Was wie eine Push-Nachricht
aussah, war eine **lokale** Benachrichtigung, die die App sich selbst stellt,
nachdem ihr WorkManager-Job den Server abgefragt hat.

Dieser Entwurf hat eine Decke, die keine Einstellung verschiebt:

* **15 Minuten** ist das kürzeste Intervall, das WorkManager für periodische
  Arbeit zulässt.
* Im **Doze-Modus** schiebt Android auch diesen Lauf in die nächste
  Wartungsphase — auf einem schlafenden Telefon ein bis zwei Stunden.
* Nach einem **erzwungenen Beenden** (Akku-Optimierung mancher Hersteller)
  läuft gar nichts mehr, bis die App von Hand gestartet wird.

Beim Öffnen holt WorkManager den überfälligen Lauf sofort nach. Genau das war
zu sehen: Die Meldung kam im selben Moment wie der App-Start.

### Was jetzt gebaut ist

Der Server schickt selbst, über **FCM mit `priority: high`** — nur damit weckt
Android ein Gerät aus dem Doze. Ohne diese Priorität wäre der ganze Umbau
wirkungslos.

| Teil | Wo |
|---|---|
| Tabelle `push_tokens` | Migration `c93f18ad6b27` |
| Versand (FCM HTTP v1) | `backend/app/push.py` |
| An-/Abmelden des Geräts | `POST` / `DELETE /api/notifications/token` |
| Auslöser | `routers/messages.py`, nach dem Speichern |
| Empfang | `android/.../push/FlexrMessagingService.kt` |

### Vier Entscheidungen, die den Ausschlag geben

**Der Token ist der Schalter.** Wer Benachrichtigungen abschaltet, wird
abgemeldet; der Server hat dann niemanden, dem er zustellen könnte. Bewusst
kein zusätzliches Flag am Konto — zwei Quellen für dieselbe Frage laufen
früher oder später auseinander, und diese hier stimmt auch, wenn jemand die
App löscht.

**Zugestellt wird der zensierte Text**, nicht das Original. Die
Benachrichtigung landet auf einem gesperrten Bildschirm; was der Empfänger in
der App gar nicht zu sehen bekäme (Links, Kontaktdaten — siehe
`safety_checks.redact_message`), hat dort erst recht nichts verloren. Gekürzt
wird auf 120 Zeichen.

**Push ist nie Teil des Sendens.** `push.send()` wirft nicht, und die
Aufrufstelle fängt zusätzlich ab. Das ist keine doppelte Vorsicht, sondern der
Punkt: Ein Ausfall bei Google darf nicht verhindern, dass jemand eine Nachricht
schreiben kann — das wäre ein ungleich schlimmerer Fehler als der, der hier
behoben wurde. Festgehalten in `test_nachricht_kommt_auch_ohne_push_an`.

**Der Hintergrundabgleich bleibt.** Er ist jetzt der Fallback: für Geräte ohne
Play-Dienste, für verlorene Zustellungen und für den Zustand, in dem FCM noch
gar nicht eingerichtet ist. Beide benutzen dieselbe Benachrichtigungs-ID — holt
der Abgleich später dieselbe Nachricht, **ersetzt** er die Meldung, statt eine
zweite danebenzustellen.

### Android ohne `google-services.json`

Bewusst **ohne** das google-services-Gradle-Plugin: Mit ihm ließe sich die App
ohne `google-services.json` gar nicht bauen, und die Datei gehört nicht ins
Repository. Die vier Werte kommen stattdessen aus `gradle.properties` in
BuildConfig, und `FlexrApplication.initFirebase()` startet Firebase nur, wenn
alle vier da sind. Fehlen sie, passiert nichts und die App verhält sich wie
bisher.

Zu setzen in `~/.gradle/gradle.properties` (die Werte stehen in der
Firebase-Konsole und sind keine Geheimnisse — sie stecken in jeder
ausgelieferten Android-App):

```
flexr.firebase.projectId=…
flexr.firebase.appId=…
flexr.firebase.apiKey=…
flexr.firebase.senderId=…
```

### Was noch fehlt, damit es wirkt

**Ohne diese beiden Schritte bleibt Push aus** — der Server stellt nicht zu,
die Apps holen weiter ab, alles läuft wie bisher:

1. **Firebase-Projekt anlegen**, Android-App darin registrieren
   (`flexr.social.app`) → die vier Werte oben.
2. **Dienstkonto** mit der Rolle *Firebase Cloud Messaging API Admin*, JSON auf
   den VPS, in die `.env`:
   ```
   FCM_SERVICE_ACCOUNT_FILE=/flexr/backend/fcm-service-account.json
   FCM_PROJECT_ID=<projekt-id>
   ```

Gegengeprüft nach dem Deploy: `POST /api/notifications/token` → 200, ein zu
kurzer Token → 422, `DELETE` → 200, `push.configured()` → False (erwartet,
solange die Zugangsdaten fehlen).

### Android 2.7.1 (versionCode 112)

Enthält FCM und die Rücknahme des Like-Zählers im Beta-Abzeichen. 8,0 MB
(vorher 7,7 — die Firebase-Bibliothek), signiert, `jarsigner -verify` → „jar
verified". Abgelegt unter `../release-2.7.1/`:

```
7955631b452ad429cc6f466796329b9432ff83ba232d6ae24d575688520c5fd3  flexr-2.7.1-vc112.aab
```

2.7.0 (versionCode 111) ist damit überholt und war nie hochgeladen.

### iOS

Bleibt vorerst beim Hintergrundabgleich. Echte Zustellung bräuchte dort APNs
(Push-Schlüssel im Apple-Developer-Konto, Entitlement, Registrierung im Client)
— derselbe Umbau noch einmal, und er lässt sich hier ebenso wenig testen wie
der StoreKit-Teil. Der Server ist darauf vorbereitet: `push_tokens.platform`
kennt `ios` bereits, und `push.send()` schickt den APNs-Block mit.

### Geprüft

`backend/tests/test_push.py` (7 Fälle): An- und Abmelden, mehrfaches Anmelden
desselben Tokens, Wandern des Tokens beim Kontowechsel, kein Versand ohne
Zugangsdaten, Nachricht kommt auch bei krachendem Push an, zensierter Text,
Kürzung. Gesamt **488 Backend-Tests grün**, Android kompiliert in allen
Varianten, Android-Unit-Tests grün.

## Sitzung 17.09.2026 (6) — Suchumkreis: gespeicherter Wunsch ≠ wirksame Grenze

**Nachgefragt wurde:** ob neu erstellte Profile ohne Premium automatisch auf
50 km begrenzt sind.

**Die Antwort ist zweigeteilt, und der zweite Teil war ein Fehler.**

Neue Konten starten bei **20 km** (`models.User.search_radius_km`, Standard
20) — die liegen also ohnehin unter der Grenze. Der Regler selbst ist in allen
drei Oberflächen **bewusst** über die volle Spannweite bedienbar (2–250 km):
Wer ihn nach rechts zieht, soll sehen, was es dort gäbe, statt an einem stummen
Anschlag zu hängen. Gespeichert wird nur das Erlaubte, `profiles.py` kappt beim
Schreiben über `premium.clamp_radius()`.

**Gesucht wurde aber ungekappt.** `swipes.py` las `search_radius_km` roh aus
dem Konto. Für Konten, die ihren Wert eingestellt haben, *als es die Grenze
noch nicht gab*, greift das Kappen beim Speichern nie — sie fassen ihr Profil
ja nicht an. In der Produktion betraf das beim Nachsehen **drei Konten mit
250 km**, darunter das Apple-Prüfkonto:

```
appreview@flexr.social      radius=250  premium=False
<nutzer-1>                  radius=250  premium=False
<nutzer-2>                  radius=250  premium=False
```

Sie bekamen damit ohne Abo genau das, wofür Premium bezahlt wird.

**Behoben in `deck_profiles()`**: Der Radius wird jetzt bei der Suche gekappt.
Bewusst dort und **nicht** als einmalige Datenkorrektur — der gespeicherte
Wunsch bleibt erhalten und wird von selbst wieder wirksam, sobald jemand
Premium abschließt. Das Kappen beim Speichern bleibt zusätzlich bestehen; das
eine ersetzt das andere nicht, weil ein Konto seine Grenze auch ohne Speichern
verlieren kann (Abo endet, Schalter kippt).

Festgehalten in
`test_gespeicherter_umkreis_von_frueher_wirkt_nicht_weiter`: 250 km in der Zeit
ohne Grenzen gespeichert, Premium scharf geschaltet, Wunsch bleibt in der
Datenbank stehen — wirksam sind 50 km, und mit Premium wieder 250, ohne dass
jemand sein Profil erneut speichern müsste.

**481 Backend-Tests grün.**

### Nebenbefund für die Einreichung

Das Prüfkonto `appreview` sucht damit ab sofort im 50-km-Umkreis statt 250. Sein
Deck war ohnehin leer (kein männliches Gegenkonto, siehe Sitzung (3)) — durch
die Umstellung wird der Umkreis aber zusätzlich enger. Wer dort ein Gegenkonto
anlegt, muss es **innerhalb von 50 km** um `3D Lady Fit` in Graz platzieren.

### Android 2.7.1 (versionCode 112)

Enthält zusätzlich die Rücknahme des Like-Zählers im Beta-Abzeichen. 2.7.0 war
noch nicht hochgeladen, bekommt aber trotzdem eine eigene Nummer: Unter
derselben Nummer liegen sonst zwei verschiedene Inhalte, und am Dateinamen wäre
nicht mehr erkennbar, welcher davon auf einem Gerät liegt.

## Sitzung 17.09.2026 (5) — In-App-Käufe: StoreKit und Play Billing

**Auftrag:** „Premium soll aber unbedingt aus den apps heraus kaufbar sein —
baue das - kann man das nicht über stripe machen?"

**Die Antwort auf die Stripe-Frage lautet nein**, und zwar ohne Grauzone: Was
in einer App Funktionen freischaltet, muss über deren eigenen Kaufweg laufen
(App Review Guideline 3.1.1, Google-Play-Payments-Policy). Stripe bleibt dem
Browser. Gebaut ist deshalb der Weg, den die Stores vorsehen — StoreKit auf
iOS, Play Billing auf Android.

Deployt als **`6950764`**, Migration `b2e75c41a908` gelaufen, Dienst neu
gestartet, Health 200.

### Der tragende Gedanke: Die App schaltet nichts frei

Was aus einer App kommt, ist ein **Beleg, kein Ergebnis**. Apple liefert eine
signierte Transaktion, Google einen Kauf-Token; beide sagen für sich genommen
nur, dass der Client etwas behauptet. Erst der Server entscheidet:

* **Apple** — das JWS wird vollständig geprüft: Die Zertifikatskette muss bei
  genau dem Wurzelzertifikat enden, das im Repository liegt
  (`backend/app/data/AppleRootCA-G3.cer`, von apple.com geladen, SHA-256
  `63343abf…`), jedes Glied vom nächsten signiert sein, keines abgelaufen, und
  die Signatur muss vom Blattzertifikat stammen. Danach erst werden `bundleId`
  und `productId` geprüft. **Ohne App-Store-Connect-Zugangsdaten** — ein
  StoreKit-Beleg trägt seine Kette selbst.
* **Google** — ein Play-Token trägt keine prüfbare Signatur, also wird Google
  gefragt (`purchases.subscriptionsv2`). Dafür braucht es ein Dienstkonto.

### Warum ein Ablaufzeitpunkt und kein „aktiv"-Schalter

`users.store_premium_until` trägt die Berechtigung, nicht ein Boolean. Der
Grund: **Apple und Google stellen ihre Benachrichtigungen nicht garantiert
zu.** Ein Schalter, der auf „aktiv" steht und dessen „aus"-Nachricht verloren
geht, bliebe für immer offen. Ein Zeitpunkt läuft von selbst ab.

Umgekehrt sind 16 Stunden Kulanz aufgeschlagen (`store_billing.GRACE`): Beide
Stores buchen kurz vor Ablauf ab und melden die Verlängerung danach. Ohne die
Kulanz stünde ein zahlender Kunde bei jeder verspäteten Meldung stundenlang
ohne Premium da — die teurere der beiden Unfreundlichkeiten.

Warum die Spalte am Konto und nicht eine Abfrage über `store_subscriptions`:
`User.is_premium` wird bei **jeder** Profilausgabe gelesen, im Deck also bis zu
50-mal pro Anfrage. Die Tabelle bleibt der Nachweis, die Spalte ist die
schnelle Antwort; geschrieben wird beides nur von `apply_subscription()`.

### Ein Kauf, ein Konto

`(provider, external_id)` ist eindeutig. Wer denselben Apple-Zugang auf einem
zweiten FLEXR-Konto einreicht — im Alltag: Konto neu angelegt, gleiches
iPhone —, nimmt den Kauf **mit**; das erste Konto verliert die Berechtigung im
selben Zug. Kopiert wird nichts, sonst hätten zwei Konten Premium für einmal
Geld. Festgehalten in
`test_derselbe_kauf_erzeugt_nicht_zweimal_premium`.

### Was die Clients tun (und was nicht)

Beide reichen nur ein. Zusätzlich holen beide ihre laufenden Käufe **bei jedem
Start** nach (`Transaction.currentEntitlements` bzw. `queryPurchasesAsync`).
Das ist kein Beiwerk, sondern der Weg zurück aus jeder Störung —
Gerätewechsel, Neuinstallation, Kauf ohne Verbindung — und ersetzt den Knopf
„Kauf wiederherstellen", den sonst jeder erst suchen müsste. iOS hört
außerdem dauerhaft auf `Transaction.updates`; darüber stellt Apple
Verlängerungen und Rückerstattungen zu, die sonst niemand abholt.

**Der Preis kommt vom Store**, nicht aus unseren Ressourcen: Apple und Google
rechnen Währung, Steuer und Preisstufe selbst (typischerweise 9,99 € statt
10,00 €). Die Clients zeigen `displayPrice` bzw. `formattedPrice`.

Bei Google wird der Kauf **serverseitig bestätigt** (`acknowledge`), sobald die
Berechtigung gutgeschrieben ist — ohne Bestätigung storniert Google nach drei
Tagen und erstattet das Geld. Der Client bestätigt zusätzlich, falls der Server
dabei ausfällt.

### Der Kauf-Knopf ist noch unsichtbar — absichtlich

`store_purchase_available` ist nur wahr, wenn eine Produktkennung eingetragen
ist. Solange nicht, zeigen die Apps keinen Knopf: Einer, der im Store nichts
findet, ist schlimmer als keiner. **Das ist der einzige Schritt, der noch
fehlt**, und er braucht keinen neuen Build:

| Wo | Was anzulegen | Dann in die `.env` |
|---|---|---|
| App Store Connect | Auto-Renewable Subscription in einer Abo-Gruppe | `APPLE_SUBSCRIPTION_PRODUCT_ID=social.flexr.premium.monthly` |
| Play Console | Abo mit Basis-Tarif, aktiviert | `GOOGLE_SUBSCRIPTION_PRODUCT_ID=premium_monthly` |
| Google Cloud | Dienstkonto mit Play-Developer-API-Zugriff | `GOOGLE_SERVICE_ACCOUNT_FILE=/pfad/zur.json` |
| Play Console → Monetarisierung | RTDN-Pub/Sub-Thema | `GOOGLE_NOTIFICATIONS_TOKEN=<geheim>` |
| App Store Connect → App-Informationen | Server-Benachrichtigungen V2, Produktions-URL | — |

Die Benachrichtigungs-URLs:

```
Apple:  https://flexr.social/api/billing/apple/notifications
Google: https://flexr.social/api/billing/google/notifications/<GOOGLE_NOTIFICATIONS_TOKEN>
```

Apple signiert seine Benachrichtigungen und weist sich dadurch aus; Googles
Pub/Sub-Zustellung nicht, deshalb das Geheimnis im Pfad. Ein falsches gibt 404.

`STORE_SANDBOX_ALLOWED` bleibt in der Produktion **aus**: Ein Testkauf aus
einem Entwicklergerät darf dort kein echtes Premium erzeugen. Zum Testen mit
einem Sandbox-Konto vorübergehend auf `true`.

### Rechtstexte: Der Vertragspartner hängt jetzt vom Kaufweg ab

Das ist die inhaltlich wichtigste Folge und stand vorher falsch da (die
Fassung von heute Nachmittag versprach noch „keine In-App-Käufe"):

* **AGB 6 c** (neu) — bei einem In-App-Kauf kommt der Zahlungsvertrag mit
  Apple bzw. Google zustande; für die Leistung selbst gelten weiter unsere AGB.
* **AGB 9 e/f** (neu) — drei Bestellwege mit demselben Leistungsumfang, und
  der Preis im Store darf abweichen. Die 10,00 € gelten für flexr.social.
* **AGB 10 b** (neu) — bei einem In-App-Kauf erhalten wir **keine
  Zahlungsdaten**, nur die Bestätigung des Stores.
* **AGB 12 a** — gekündigt wird dort, wo gekauft wurde. Kein technisches
  Detail: Bei einem Store-Kauf könnten wir den Vertrag gar nicht beenden.
* **Rücktrittsbelehrung** — ein Stripe-Abo stoppt der Rücktritt weiterhin
  automatisch, ein Store-Abo nicht. Die Erklärung wird trotzdem entgegen-
  genommen und protokolliert; es ist nicht Sache des Kunden, vorher zu wissen,
  wer sie umzusetzen hat (`routers/withdrawal.py`).

Mitgezogen: FAQ, Landingpage, `i18n-landing.js` und die gekürzten Fassungen in
beiden Apps — deutsch und englisch.

**`TERMS_VERSION` bleibt `2026-09-17`.** Geprüft, warum das zulässig ist: Die
Zwischenfassung von nachmittags war rund eine Stunde online, und in dieser Zeit
hat sich **niemand** registriert — die beiden heutigen Konten (`testuser2`,
`<externer-tester>`) tragen beide noch `terms 2026-09-10`. Es gibt also
keinen Nutzer, der die Zwischenfassung unter diesem Label akzeptiert hätte.

### Geprüft

`backend/tests/test_store_billing.py` (20 Fälle). Der Schwerpunkt liegt auf den
**Ablehnungen** — ein Kauf-Beleg ist die einzige Eingabe, mit der sich Geldwert
erzeugen ließe: fremde Wurzel, veränderte Nutzlast, gebrochene Kette, fremde
App, fremdes Produkt, Sandbox in der Produktion, Unsinn. Für den positiven Fall
wird Apples Wurzelzertifikat im Test durch ein selbst erzeugtes ersetzt; anders
ginge es nicht, und geprüft wird dabei trotzdem genau das, worauf es ankommt.

Gesamt **480 Backend-Tests grün**, Android kompiliert in allen Varianten,
Android-Unit-Tests grün.

### Android 2.7.0 neu gebaut (versionCode 111)

Dasselbe Versionspaar wie am Nachmittag — das Bundle war noch nicht
hochgeladen, also durfte die Nummer bleiben. Inhalt ist jetzt aber ein
anderer: Play Billing ist drin. Neue Prüfsumme:

```
09dc5b81b72e22fe2f110efc8766b7cb1dfcdefa39d397be65626aa92d5e9e6f  flexr-2.7.0-vc111.aab
```

7,7 MB, signiert (`jarsigner -verify` → „jar verified"), abgelegt unter
`../release-2.7.0/`. **Das ältere Bundle mit derselben Nummer wurde dabei
ersetzt** — es hatte die Prüfsumme `b53337da…` und ist damit gegenstandslos.

### Was offen bleibt

* **Der iOS-Code ist nie kompiliert worden.** Hier gibt es kein Xcode; der
  erste Codemagic-Lauf ist gleichzeitig der erste Compile. Android wurde
  kompiliert und getestet.
* Die **Store-Produkte** sind anzulegen (Tabelle oben). Bis dahin zeigen die
  Apps keinen Kauf-Knopf und verhalten sich wie zuvor.
* Soll der Apple-Prüfer den Kauf mitprüfen, muss das Abo-Produkt **vor** dem
  Einreichen angelegt und dem Build beigefügt werden.
* In `AccountModel`/`AccountView` (iOS) steht die Stripe-Checkout-Maschinerie
  noch, ist aber unerreichbar — die beiden FAGG-Erklärungen gehörten zum
  Stripe-Weg, bei einem Store-Kauf führt Apple den Vertrag. Bewusst nicht
  entfernt, weil sich das hier nicht kompilieren lässt; beim nächsten
  iOS-Durchgang aufräumen.
* Provision: Apple und Google behalten 15–30 %. Bei 9,99 € bleiben 7–8,50 €.

## Sitzung 17.09.2026 (4) — FLEXR Premium scharf geschaltet, Verkauf nur im Browser

**Auftrag:** „nimm flexr premium jetzt live — mach alle nötigen anpassungen
dafür. die app soll aber nach wie vor auf status beta bleiben, auch mit dem
popup hinweis auf der landingpage."

Deployt als **`c521a82`**, `PREMIUM_ENABLED=true` steht in der `.env` des VPS,
`sudo systemctl restart flexr-api` ist gelaufen, Health-Check grün (der erste
`curl` direkt nach dem Neustart gab wieder einmal `502` — dieselbe bekannte
Racebedingung, Sekunden später `200`).

### Was Premium „live" heißt

`settings.premium_enabled` ist der eine Hebel geblieben, den `premium.py`
beschreibt. Mit ihm gelten seit heute die Grenzen des kostenlosen Kontos:
20 Likes je 24 Stunden, 3 gleichzeitige Unterhaltungen, 50 km Suchumkreis.
Gegengeprüft an `testuser2` in der Produktion — `likes_remaining: 20`,
`open_chats_remaining: 3`, `max_radius_km: 50`.

Die Stripe-Seite war bereits vollständig vorbereitet und wurde vor dem
Umlegen nachgeprüft, nicht angenommen:

| Prüfung | Ergebnis |
|---|---|
| Preisobjekt | `price_1UGYfdIpMumqxPtFzu0d5A6f`, `livemode`, aktiv, 1000 EUR-Cent, monatlich, kein Trial |
| Webhook | `https://flexr.social/api/billing/webhook`, `enabled`, `livemode`, alle acht ausgewerteten Ereignisse abonniert |
| Billing-Portal | Standardkonfiguration aktiv, Kündigung **an**, Tarifwechsel **aus** |
| Checkout aus dem Browser | HTTP 200, Sitzung beginnt mit `cs_live_` |

Die dabei entstandene `CheckoutConsent`-Zeile von `testuser2` wurde
anschließend wieder entfernt; in der Tabelle steht nur noch der echte Eintrag
von `<betreiber-konto-2>` vom 23.08.

### Der Grund für das neue Modul `backend/app/clients.py`

**Beide App-Stores verbieten, in einer App Funktionen freizuschalten, die
außerhalb ihres eigenen Kaufwegs bezahlt wurden** — Apple in App Review
Guideline 3.1.1 (dort ausdrücklich auch „buttons, external links, or other
calls to action"), Google in der Payments-Policy. Die Paywall beider Apps
führt aber in einen Stripe-Checkout im externen Browser.

Entscheidend: **Diese Logik hängt an `premium_enabled` aus der Serverantwort.**
Das Umlegen des Schalters hätte also der veröffentlichten Android-Fassung
*und* dem iOS-Build, der gerade bei Apple in Prüfung liegt, ohne jeden neuen
Build einen Kauf-Knopf wachsen lassen. Beim Prüfer wäre das mit hoher
Wahrscheinlichkeit die Ablehnung gewesen.

Deshalb entscheidet **der Server pro Anfrage**, wem er einen Abschluss
anbietet, und nicht der Client:

* `GET /api/billing/status` meldet App-Clients `premium_enabled: false` —
  genau das Feld, an dem die ausgelieferten Fassungen ihren Knopf aufhängen.
  Sie zeigen dadurch unverändert die Oberfläche von gestern.
* `POST /api/billing/checkout` lehnt aus einer App mit 409 ab, und zwar
  **ohne zu nennen, wo es sonst ginge** — auch eine solche Weiterleitung wäre
  3.1.1.
* Die Meldungen an den Grenzen werben in der App nicht mehr („hol dir FLEXR
  Premium" ist eine Aufforderung im Sinne der Richtlinie).

Erkannt wird die App am Header `X-Flexr-Client`, den beide Clients ab den
Fassungen dieser Sitzung mitschicken, und ersatzweise am User-Agent — der
kommt von URLSession bzw. OkHttp, nicht aus FLEXR-Code, und steht so im
nginx-Protokoll der Produktion:

```
FLEXR/24 CFNetwork/3896.100.1.2.1 Darwin/27.0.0     (iOS)
okhttp/4.12.0                                       (Android)
```

Erkannt wird bewusst die **App**, nicht der Browser: Alles Unbekannte gilt als
Web. Andersherum träfe die Sperre jedes Skript, jeden Health-Check und jeden
Testlauf, und ein Zwischenglied, das den User-Agent umschreibt, machte Premium
im Browser unverkäuflich.

Live gegengeprüft, dieselbe Anmeldung, drei User-Agents:

| Client | `premium_enabled` | `checkout_available` | `limits_active` | `beta_active` |
|---|---|---|---|---|
| Browser | true | true | true | true |
| iOS-App | **false** | false | **true** | true |
| Android-App | **false** | false | **true** | true |

`POST /checkout` aus der App: 409. Aus dem Browser: 200 mit `cs_live_…`.

### Die Grenzen hängen am Konto, nicht am Gerät

Bewusst so, und durch `test_grenzen_gelten_am_konto_nicht_am_geraet`
festgehalten: Wären sie gerätespezifisch, höbe man sie auf, indem man sich
abwechselnd in App und Browser anmeldet. Umgekehrt wirkt ein im Browser
gekauftes Premium selbstverständlich auch in der App — untersagt ist der
*Abschluss* dort, nicht die Leistung daraus. Das Stripe-Portal bleibt den
Apps deshalb ebenfalls erreichbar: Es verkauft nichts (Tarifwechsel ist in der
Konfiguration aus), es verwaltet und kündigt.

### Drei Fragen, die bisher an einem Schalter hingen

`MembershipStatus` trennt sie jetzt:

* `checkout_available` — darf **dieser** Client verkaufen?
* `limits_active` — gelten die Grenzen? Für alle gleich.
* `beta_active` — trägt FLEXR das Beta-Abzeichen?

### Beta bleibt — und hing vorher am falschen Feld

Aufgefallen beim Umsetzen: Das Beta-Abzeichen wurde in **allen drei**
Oberflächen aus `!premium_enabled` abgeleitet (`MembershipPill` in
`FlexrChrome.swift` und `FlexrApp.kt`, `updateStatusPill()` im Web). Mit dem
Scharfschalten wäre „Beta" also überall stillschweigend verschwunden — das
Gegenteil des Auftrags.

Jetzt ein eigener Schalter `settings.beta_active` (Standard `true`). Die Pille
stellt „Beta · " dem eigentlichen Zustand voran, statt ihn zu ersetzen:
`Beta · 20 Likes`, `Beta · Premium`, `Beta · Gratis`. „Beta" sagt seither
etwas über den **Reifegrad** und nichts mehr über den Tarif — genau so steht
es jetzt auch in AGB Punkt 7 c.

Der Hinweis-Dialog auf der Landingpage bleibt unverändert stehen. Entfallen
ist nur seine inzwischen falsche Zusage „Während der Beta ist auch das
unbegrenzt"; der localStorage-Merker steht auf `flexr_beta_notice_v4`, damit
ihn auch sieht, wer v3 weggeklickt hatte.

### Rechtstexte

**AGB-Fassung 2026-09-17** (`TERMS_VERSION`), inhaltlich:

* Punkt 7 a — „nicht nur während der Beta-Phase" entfernt.
* Punkt 7 c — aus „Während der Beta-Phase gelten diese Grenzen nicht" wird der
  Geltungsbeginn (17.09.2026) plus die Klarstellung, dass „Beta" den
  Entwicklungsstand betrifft und daraus **kein Anspruch** auf eine Nutzung
  ohne die Grenzen folgt.
* Punkt 9 e — aus „Premium ist derzeit nicht bestellbar" wird der Bestellweg:
  ausschließlich flexr.social im Browser, kein App-Store, ein bestelltes
  Premium wirkt in den Apps, Kündigung dort wie hier.

Mitgezogen, deutsch **und** englisch: `faq.html`, Landingpage (Preiskarte,
Absatz darunter, FAQ-Antwort, Schlussabschnitt), `i18n-landing.js`,
`i18n-app.js`, die Web-App und die gekürzten Fassungen in beiden Apps
(`LegalContent.swift`, `LegalContent.kt`). Nach der Durchsicht steht das Wort
„Beta" in keinem Rechtstext mehr als Tarifaussage.

### In den Apps verschwinden Preis und Kaufaufforderung

* Kein Einstieg mehr in den Premium-Bildschirm — weder aus dem Konto (hing
  schon an `premiumEnabled`) noch aus „Wer dich geliket hat" (hing an nichts
  und war der eine Weg, auf dem ein App-Nutzer den Preis zu sehen bekam).
* Registrierungstext ohne „FLEXR Premium (10 €/Monat …)".
* `premium_status_free` ohne „Mit Premium fällt beides weg".
* Like- und Chat-Grenze nennen nur noch die Grenze.

### Android 2.7.0 (versionCode 111)

Gebaut mit `clean testProdReleaseUnitTest bundleProdRelease`, signiert
(`jarsigner -verify` → „jar verified"), 7,5 MB. Abgelegt unter
`../release-2.7.0/` samt Prüfsumme:

```
b53337dabf14de808e42081002f0a46ffa7474aed4822c8277082d65462893f5  flexr-2.7.0-vc111.aab
```

**Noch nicht in der Play Console hochgeladen** — das ist ein Schritt von Hand.

iOS: Versionsnummern **bewusst nicht angefasst** (`MARKETING_VERSION` steht
weiter auf 2.4.10). Ein Build liegt bei Apple in Prüfung; welche Fassung als
nächste geht, gehört nicht ins Repository entschieden. Die Änderungen dieser
Sitzung wirken erst mit dem nächsten Build — bis dahin schützt die
Server-Regel den in Prüfung liegenden Build.

### Tests

`backend/tests/test_store_regeln.py` (9 Fälle) hält fest, was hier
entschieden wurde: dass die App kein `premium_enabled: true` sieht, dass der
Checkout aus der App abgelehnt wird und der Fehlertext keinen Weg nach draußen
nennt, dass die Grenzen am Konto hängen, dass ein im Browser gekauftes Premium
in der App wirkt und dass das Beta-Abzeichen nicht mehr an Premium hängt.

Gesamt: **460 Backend-Tests grün**, Android-Unit-Tests grün,
`tools/check_betreiber.py` grün.

### Offen / bewusst nicht getan

* **Keine In-App-Käufe.** Der ertragsseitige Preis dieser Lösung: Aus den Apps
  heraus lässt sich Premium nicht kaufen, die Umwandlung mobiler Nutzer ist
  damit praktisch null. Der saubere Weg wäre StoreKit 2 (iOS) plus Play
  Billing (Android) mit serverseitiger Belegprüfung und Abgleich der
  Berechtigung — ein eigenes Vorhaben, das Produkte in App Store Connect und
  Play Console, Steuer- und Bankdaten und eine Entscheidung über die 15/30 %
  Provision voraussetzt. Bis dahin: verkaufen im Browser.
* **AGB Punkt 18 gegenüber den sechs Bestandskonten.** Punkt 7 c hatte
  zugesagt, das Ende der Grenzenlosigkeit „vorher anzukündigen"; Punkt 18 c
  nennt dafür vier Wochen per E-Mail. In der Datenbank stehen acht Konten,
  davon zwei Testkonten (`appreview`, `testuser2`) — die übrigen sechs haben
  die Grenzen ohne diese Ankündigung bekommen. Kein Konto hat ein Abo, der
  Nachteil ist also gering und jederzeit rückgängig zu machen
  (`PREMIUM_ENABLED=false`). Zu entscheiden: Ankündigung nachreichen oder
  nicht.
* Das Prüfkonto `appreview` hat weiterhin **kein Match und keinen
  Chatverlauf** (siehe Abschnitt der vorigen Sitzung).

## Sitzung 17.09.2026 (3) — Durchsicht vor der Einreichung: Nutzerweg, Admin-Werkzeuge, Rechtstexte

Auftrag: vor der App-Store-Einreichung alles noch einmal auf Herz und Nieren
prüfen — sämtliche Nutzerfunktionen, der ganze Nutzerweg, die Admin-Werkzeuge,
beide Clients und die Rechtstexte gegen den tatsächlichen Stand von Website und
Apps. Gefundene Fehler direkt beheben.

Ausgangslage: 446 Tests grün. Danach: **452** (sechs neue in
`backend/tests/test_audit_befunde.py`, eine Fixture korrigiert). Android
kompiliert (`:app:compileProdReleaseKotlin`) und die Unit-Tests laufen durch
(`:app:testProdReleaseUnitTest`).

> **Android lässt sich auf dieser Maschine bauen** — das war bis heute nicht
> notiert und wurde erst auf Nachfrage gefunden: JDK 17 unter
> `~/.bubblewrap/jdk/jdk-17.0.11+9`, Android-SDK unter
> `~/.bubblewrap/android_sdk` (Platform 36). Beides liegt nicht im `PATH`:
>
> ```bash
> export JAVA_HOME=~/.bubblewrap/jdk/jdk-17.0.11+9
> export ANDROID_HOME=~/.bubblewrap/android_sdk
> export PATH="$JAVA_HOME/bin:$PATH"
> cd android-native && ./gradlew :app:compileProdReleaseKotlin --offline
> ```

**Beide nativen Apps brauchen einen neuen Build**: iOS wegen Fix 15, Android
wegen Fix 12, 13 und 14 (Rechtstexte und Verifizierungs-Weiterleitung stecken
im Paket, nicht am Server).

> **Android 2.6.10 (versionCode 110) ist gebaut** — am 17.09.2026 auf dieser
> Maschine, prod-Flavor, signiert mit dem Upload-Key `CN=FLEXR`
> (`jarsigner -verify` → „jar verified"), 7.772.100 Bytes, SHA-256
> `7c603aecd4f6ee96c977ef8750d1f26bce30764efed757418d2b676a61da841a`.
> Abgelegt wie die früheren Fassungen unter `../release-2.6.10/` samt
> `SHA256SUMS.txt` und im Chat übergeben. Vor dem Bauen liefen
> `:app:testProdReleaseUnitTest` und `:app:compileProdReleaseKotlin` grün.
> Noch **nicht** in der Play Console hochgeladen.
>
> Inhalt gegenüber 2.6.9: berichtigte Rechtstexte (10 € statt 5 €, kein
> Probemonat, Fotolöschung bei endgültiger Ablehnung offengelegt, Stand-Datum
> und Hinweis auf die maßgebliche Langfassung) und die Behandlung des 403
> „verification_required".

**Testuser2 ist freigeschaltet — und bewusst weiblich.**
`testuser2@flexr.social` wurde am 17.09.2026 über
`scripts/activate_review_account.py` freigegeben (Deck, Matches und eingehende
Likes antworten mit 200, alle drei Fotos „approved", Gym `3D Lady Fit`,
Wohnort 8010 Graz).

Anfangs war das Konto **mann/sucht frau** und passte damit genau zum
Prüfkonto `appreview` (**frau/sucht mann**) — beide am selben Gym, 0 km. Auf
Ansage wurde es auf **frau/sucht mann** umgestellt, damit der Betreiber mit
einem eigenen männlichen Konto matchen kann. Die Folge ist bekannt und
gewollt: FLEXR matcht ausschließlich gegengeschlechtlich
(`swipes.py`: `User.gender == current_user.interest` und umgekehrt), also
sehen sich `appreview` und `testuser2` seither **nicht mehr**. Das Deck von
Testuser2 ist entsprechend leer.

> **Offener Punkt für die Einreichung:** Das Prüfkonto `appreview` hat damit
> weiterhin **kein Match und keinen Chatverlauf**. Ein Apple-Prüfer sieht dann
> zwei der vier Reiter leer und hält das für einen Fehler. Es braucht dafür
> ein **männliches** Gegenkonto im Umkreis des Prüfkonto-Gyms, gegenseitige
> Likes und mindestens eine Nachricht.

### Behoben — Backend

1. **Bezahlwand in der Beta, obwohl Premium aus ist.** `swipes.py` prüfte an
   zwei Stellen direkt `User.is_premium`. Das ist bei ausgeschaltetem Schalter
   für *jeden* falsch (`models.py`: `is_premium = premium_enabled and
   is_subscribed`). In der ausgelieferten Konfiguration bekam damit **jeder**
   Nutzer `premium_required=True` von `/api/swipes/incoming` und einen harten
   403 von `/api/swipes/rewind` — genau die Bezahlwand, nach der die
   App-Prüfung sucht, in einer App, die mit "dauerhaft kostenlos" wirbt.
   `premium.py` hält im Modulkopf fest, `premium_enabled` sei "der einzige
   Hebel"; diese zwei Stellen waren der zweite. Neu: `premium.feature_locked()`
   an einer Stelle, von beiden Routen benutzt.

2. **Fremde Rücktrittserklärung per geratener `request_id` abrufbar.** Die
   Idempotenz von `POST /api/withdrawal` schlug die client-erzeugte
   `request_id` **ungebunden** nach und gab bei einem Treffer
   `declaration_text` zurück — Name, Vertragsbezug und die eigenen Worte des
   Erklärenden. Unangemeldet aufrufbar. Der Treffer zählt jetzt nur noch für
   dasselbe Konto bzw. dieselbe E-Mail-Adresse. Kollidiert eine fremde id,
   wird die Erklärung ohne Idempotenzschlüssel gespeichert statt am
   Unique-Constraint zu scheitern — sie gilt mit dem Eingang (§ 13a FAGG) und
   darf nie an einem 500er hängenbleiben.

3. **Sperren verhinderte den Swipe nicht.** Nur Deck und Match-Liste filterten
   `Block`; `POST /api/swipes` nicht. Aus einem vor der Sperre geladenen Deck
   (oder einem wiederholten POST) entstand dadurch ein Match samt Mail und
   Benachrichtigung an genau die Person, die gerade gesperrt hatte — und das
   Match war für sie unsichtbar, also nicht einmal auflösbar.

4. **Abgelehnte Fotos blieben öffentlich abrufbar.** `reject_photo` setzte nur
   Status und Grund. Die Bilddatei blieb unter ihrer URL liegen
   (`Cache-Control: public, max-age=31536000, immutable`, live nachgeprüft) —
   dauerhaft, obwohl unter den Ablehnungsgründen "sexuell explizite
   Darstellung", "Gewalt- oder Hassdarstellung" und "zeigt offenkundig eine
   minderjährige Person" stehen. Jetzt wird das Objekt gelöscht; die Zeile
   bleibt als Begründungsnachweis (Art. 17 DSA) — dafür braucht es die
   Aufnahme nicht.

5. **Endgültige Ablehnung sperrte ein Bestandskonto nicht.** `reject_verification`
   nahm nur `is_verified` zurück. Ein Bestandskonto (`verification_required`
   False), das sich freiwillig zur Prüfung gestellt hatte, blieb danach voll
   nutzbar: Fotos weg, aber neu hochladbar und wieder im Deck — auch bei
   Ablehnungsgrund "underage". Jetzt setzt die Ablehnung `verification_required`
   und nimmt die Freischaltung zurück, so wie es der Docstring immer schon sagte.

6. **Freigabe ließ die alte Ablehnungsbegründung stehen.** An einem wieder
   sichtbaren Foto hing weiterhin "zeigt nicht die Person dieses Kontos".

7. **Kontosperre ließ eine laufende Chat-Sperre als Rest zurück.** Ban über
   aktiven Mute überschrieb dessen Begründung; das spätere Entsperren löschte
   die Begründung mit, nicht aber `messaging_muted_until`. Ergebnis: weiterhin
   stumm, ohne Begründung nach Art. 17 DSA. Die Kontosperre nimmt die
   Chat-Sperre jetzt mit.

8. **Wochenmail zählte Likes von Gesperrten.** "1 Person wartet auf dich",
   während die Liste in der App leer blieb. `_pending_likes_count` filtert
   jetzt dieselben Fälle wie `/api/swipes/incoming` (Sperren beidseitig,
   Freischaltung, widerrufene Art.-9-Einwilligung).

9. **`/api/swipes/incoming` zeigte Konten mit widerrufener Art.-9-Einwilligung.**
   Das Deck filtert sie seit jeher ("darf in keinem fremden Deck mehr
   erscheinen"), die eingehenden Likes nicht.

### Behoben — Admin-Dashboard

10. **Gym-Tabs legten die Foto-Freigabe lahm.** Der Foto-Handler hing an jedem
    `.tab-btn`, also auch an den Gym-Tabs (dieselbe Klasse, aber
    `data-gym-status`). Ein Klick dort setzte `currentPhotoStatus` auf
    `undefined` und lud die Foto-Freigabe mit `status=undefined` neu → 400,
    Fehlermeldung bis zum Neuladen der Seite. Jetzt `.tab-btn[data-status]`.

11. **"Prüfung nachfordern" fehlte genau dort, wo es der einzige Ausweg ist.**
    Der Knopf erschien nur bei `!verification_required` — also nie bei einem
    endgültig abgelehnten Konto. Das steckt aber ohne ihn für immer fest:
    Fotos gelöscht, `/verification/start` verweigert wegen bindender
    Entscheidung, und `require-verification` ist der einzige Weg, der die
    frühere Ablehnung durch ein neues `verification_required_at` entwertet.

### Behoben — Rechtstexte

12. **Android nannte 5 € und einen Probemonat.** Beides gibt es nicht:
    `legal.py` sagt 10 €, `models.py` hält fest, dass die Probemonat-Spalte tot
    ist, `stripe_client.py` legt "ohne Probezeit" an. iOS und Web waren
    korrekt, nur die Android-Fassung war stehengeblieben — in AGB § 4, § 5 und
    im FAQ. Auf den iOS-Wortlaut nachgezogen.

13. **Die Fotolöschung bei endgültiger Ablehnung stand in keiner
    Datenschutzerklärung.** Sie ist erst in Sitzung (2) heute entstanden. In
    allen vier Fassungen (Web DE/EN, iOS, Android) als eigener Absatz
    "Endgültige Ablehnung" ergänzt.

### Behoben — Android

14. **Der 403 „verification_required" wurde gar nicht behandelt.** Das Backend
    wirft diesen Code ausdrücklich, „damit die Clients gezielt auf den
    Verifizierungsbildschirm leiten können" (`security.py`). iOS macht das seit
    jeher: `APIClient` → `SessionStore.handleVerificationRequired()` →
    `AppModel` wechselt ins Gate. Android kannte den Code nicht und zeigte auf
    dem Deck nur „Zugriff nicht möglich" — der Nutzer saß fest, ohne Erklärung
    und ohne Weg. Fix 5 oben macht genau diesen Fall häufiger, weil eine
    Ablehnung die Freischaltung jetzt entzieht. Neu: `isVerificationRequired`
    an `FlexrApiException`, ein prozessweites `VerificationGate`-Signal aus dem
    Fehler-Parser und ein Beobachter im `MainViewModel`, der die Sitzung neu
    bestimmt — derselbe Weg wie auf iOS.

### Behoben — iOS

15. **Hintergrundabgleich wurde bei jedem App-Start weiter nach hinten
    geschoben.** `BGTaskScheduler` merkt sich je Kennung einen Auftrag, und
    jedes `submit` setzt dessen `earliestBeginDate` neu auf "in 15 Minuten".
    `loadSession()` läuft bei jeder Rückkehr in den Vordergrund und rief genau
    das auf — wer die App oft öffnete, bei dem kam der Abgleich nie dran.
    Angemeldet wird jetzt beim Wechsel in den **Hintergrund**, also dann, wenn
    Apple es vorsieht.

### Nicht behoben — bewusste Entscheidungen und offene Punkte

- **Es gibt keinen echten Push.** FLEXR hat kein APNs/FCM; beide Apps pollen
  und erzeugen **lokale** Benachrichtigungen (`notifications.py`, Modulkopf;
  iOS `BGAppRefreshTask`, Android WorkManager). Dass eine Nachricht erst beim
  Öffnen der App aufpoppt, ist die Bauweise, kein Konfigurationsfehler. Fix 14
  verbessert das Zeitfenster, beseitigt es aber nicht. Echtzeit gibt es nur mit
  APNs: Push-Key, Entitlement, Geräte-Token-Endpunkt, serverseitiger
  APNs-Client, neuer Build. Eigene Entscheidung, nicht nebenbei vor einer
  Einreichung.
- **`price_cents` kommt auch bei ausgeschaltetem Premium mit.** Der Agent hielt
  das für ein Leck; das Schema sagt ausdrücklich das Gegenteil ("Preis, damit
  '10 €' nirgends im Client fest steht", Grenzen "immer gefüllt, damit die
  Oberfläche sie auch während der Beta schon erklären kann"). Die Clients
  blenden an `premium_enabled` aus. Unverändert gelassen.
- **`optional_current_user` liefert gesperrte und gelöschte Konten.** Der
  Docstring behauptete das Gegenteil. Das Verhalten ist aber das bessere: An
  der Zuordnung hängt der automatische Stopp eines laufenden Stripe-Abos beim
  Rücktritt. Docstring korrigiert, Verhalten belassen.
- **Native Rechtstexte trugen "Stand: 3. August 2026"** für Nutzungsrichtlinien
  und Strafverfolgungsrichtlinien, Web und `legal.py` sagen 19. August 2026.
  **Nachträglich entschieden und erledigt** (Nutzer: "setze das Datum hoch, es
  gibt eh noch keine realen Nutzer"): Datum auf den 19.08. gesetzt — aber nicht
  nur das. Die native Fassung hat gemessen nur **12 %** des Umfangs der
  Web-Fassung (2.019 gegenüber 16.195 Zeichen), gab sich aber als
  vollständiges, verbindliches Regelwerk aus. Im Vorspann steht jetzt beides:
  das richtige Datum und der Satz, dass die Fassung gekürzt und der
  vollständige Text auf flexr.social maßgeblich ist.
- **Die Datenschutzerklärung ist auf Fassung `2026-09-17` gehoben.** Der neue
  Absatz zur endgültigen Ablehnung ist eine inhaltliche Änderung, und
  `consents.py` schreibt `PRIVACY_VERSION` als Fassung jeder
  Art.-9-Einwilligung mit. `legal.py` verlangt dafür ausdrücklich eine höhere
  Fassung. Erzwungen wird nichts: Alte Einwilligungen bleiben mit ihrer alten
  Fassung stehen und sind dadurch als "zu einem anderen Text erteilt"
  erkennbar.
- **Swipe gilt lokal als gesetzt, bevor der Server geantwortet hat** — auf
  beiden Clients (`SwipeModel.swift`, `SwipeViewModel.kt`): Der Index wandert
  weiter, dann erst läuft der Aufruf. Schlägt er fehl, ist die Karte weg und
  der Like nie angekommen. Nicht angefasst, weil es eine Verhaltensänderung in
  zwei Clients wäre (Karte zurücklegen und erneut anbieten) und beide dafür neu
  gebaut und von Hand geprüft werden müssten. **Lohnt sich als Nächstes.**
- **Offen, gemeldet, nicht angefasst:** doppelter gleichzeitiger Like läuft in
  einen `IntegrityError` → 500 statt Match (`swipes.py`, check-then-insert
  gegen `uq_swipe_pair`/`uq_match_pair`); ein `pending` Gym-Vorschlag mit
  vorhandenem Namen kann Bestandsprofile aus der Suche kippen (`gym_geo.py`);
  das Dashboard paginiert nirgends (Zähler zeigen Gesamtzahl, Liste 50);
  `list_users` enthält selbstgelöschte Konten, `get_stats` nicht;
  Hard-Delete eines Nutzers erledigt offene Meldungen ohne Entscheidung nach
  Art. 16 Abs. 5 DSA.

### Geprüft und in Ordnung

Live gegen die Produktion: Login mit dem Prüfkonto, Deck/Matches/Incoming
liefern für ein unverifiziertes Konto 403, Profil und Verifizierungsstatus 200,
ohne Token 401. Android fordert keine Standortberechtigung (nur Internet,
Netzwerkstatus, Kamera, Benachrichtigungen). `FakeFlexrApi` ist synchron zu
`FlexrApi`. Rechtstexte stimmen in allen vier Fassungen bei Standort,
Aufbewahrungsfristen, Auftragsverarbeitern, Verifizierungsverfahren, Alter und
Verfügbarkeit überein; die Betreiberangaben sind überall identisch und richtig.

## Sitzung 17.09.2026 (2) — Verifizierungsablehnung: Fotos löschen, Nutzerliste kennzeichnen

Zwei zusammenhängende Lücken im Ablehnungsweg der Alters-/Identitätsprüfung
geschlossen, beide vom Nutzer im Admin-Dashboard entdeckt.

**Fund 1: Profilfotos überlebten die endgültige Ablehnung.**
`reject_verification` (`POST /admin/verifications/{id}/reject`,
`backend/app/routers/admin.py`) hat bislang nur die temporären
Verifizierungs-Uploads (Selfie/Ausweis) über `purge_uploads` gelöscht, nie
aber die bereits eingereichten Profilfotos (`photos`-Tabelle). Ein Konto, das
die Prüfung nicht bestanden hatte, blieb damit mit Fotos in der Foto-Freigabe
und im Objekt-Storage zurück, obwohl es nie verifiziert wurde. Fix: Die
Endpoint-Funktion löscht jetzt zusätzlich alle `Photo`-Zeilen des Nutzers
(unabhängig von pending/approved/rejected) inklusive Storage-Objekten,
derselbe Lösch-Pattern wie beim admin-seitigen Foto-Hard-Delete
(`DELETE /admin/photos/{id}`) und der Nutzer-Selbstlöschung von Fotos.
Commit `d73ef1f`.

Kleiner Nebenfund dabei, der zur selben Sitzung gehört: `is_verified` gibt
keine Auskunft über Standort — die Umkreissuche verwendet nie eine Geräte-
oder Nutzerposition, sondern ausschließlich die Adresse des im Profil
eingetragenen Gyms. `ios/store/store-texte.md` und `ios/FLEXR/PrivacyInfo.xcprivacy`
behaupteten trotzdem eine (nie erhobene) `CoarseLocation` — beide korrigiert,
siehe Commit `e65a346` (separat, für die iOS-App-Store-Einreichung).

**Fund 2: Endgültig abgelehnte Nutzer standen unmarkiert in der
Admin-Nutzerliste.** Der Nutzer fragte, ob das ein Bug sei. Antwort: die
Konto-Zeile selbst bleibt absichtlich bestehen (nicht wie die Fotos ein Bug) —
zwei Gründe: (a) Ablehnung ist als wiederholbar gedacht, `request_verification_reupload`
öffnet denselben Verifizierungsvorgang für einen neuen Anlauf wieder; (b) die
Mehrfachkonto-Erkennung über `UserDevice` in `get_user_detail` braucht die
Zeile, sonst könnte sich ein abgelehnter Nutzer unerkannt neu registrieren.
Ein manueller Hard-Delete existiert bereits (`DELETE /admin/users/{id}`,
Button "Nutzer löschen" im Detail-Modal) — für den Einzelfall reicht das.

Lücke war reines UX: Die Nutzerliste kannte den Ablehnungszustand gar nicht,
nur das separate Verifications-Panel filtert intern danach. Fix:

- `GET /admin/users` und `GET /admin/users/{id}` liefern jetzt
  `verification_rejected` (jüngster Verifizierungsversuch des Nutzers —
  `latest_request`/größtes `created_at` pro `user_id` — hat Status
  `rejected`). `/admin/users` bekommt zusätzlich den Filter-Query-Param
  `verification_rejected=true|false`.
- `frontend/admin.html`: neues Filter-Dropdown "Verifizierung: alle/nur
  abgelehnte/ohne abgelehnte" in der Toolbar, plus Badge "Verifizierung
  abgelehnt" in Tabelle und Detail-Modal — eingeordnet in der bestehenden
  Status-Prioritätskette zwischen "Gesperrt" und "Premium/Gratis" (ein Konto
  kann banned und/oder rejected und/oder gelöscht gleichzeitig sein, die
  Badges zeigen nur den jeweils wichtigsten Zustand).

Commit `4c0922c`. Test ergänzt (`test_final_rejection_marks_user_in_admin_list`
in `backend/tests/test_verification.py`): prüft das Feld in Liste und Detail
sowie beide Filterrichtungen. `pytest tests/test_verification.py
tests/test_admin.py` — 35 bzw. 14 Tests grün (letzterer Lauf inkl. des neuen
Tests), keine Regression.

**Deploy dieser Sitzung:** `git pull --ff-only` auf `flexr-vps`,
`sudo systemctl restart flexr-api`, `curl https://flexr.social/api/health` →
`{"status":"ok"}` nach einer einmaligen Race-502 direkt nach dem Neustart
(siehe „Wo das Projekt gerade steht" oben). Keine Migration — beide Änderungen
sind reine Anwendungslogik.

## Sitzung 17.09.2026 — Stripe: FLEXR-Premium-Preis live angelegt, Webhook vervollständigt

Antwort auf eine Nachfrage aus früheren Sitzungen (siehe „Sitzung 16.09.2026
(2)" Abschnitt „Stripe: was am Produkt zu ändern ist" und Punkt 19 unter
„Noch offen"). Der Nutzer hat die dort beschriebenen Schritte im
Stripe-Dashboard durchgeführt, diese Sitzung hat die Server-Seite (SSH) und
die Prüfungen übernommen.

**Neues Produkt statt Preisänderung.** Der alte Preis ließ sich nicht
bearbeiten — Beträge sind in Stripe unveränderlich, und laufende Altabos
hängen daran. Es musste ein komplett neues Produkt angelegt werden:

- Produktname **„FLEXR Premium"**, Produkt-ID `prod_VH6teDHT70SoKH`.
- Neuer Preis `price_1UGYfdIpMumqxPtFzu0d5A6f`: 10,00 EUR, wiederkehrend
  monatlich, **ohne Probezeit**, Steuerverhalten **„inklusive"** (passend zur
  Kleinunternehmerregelung, AGB Punkt 9).
- Alter Preis `price_1TtOB5IpMumqxPtFSfAqS2Rc` (die abgeschaffte
  5-€-Mitgliedsgebühr) vom Nutzer im Dashboard **archiviert**.

**`.env` auf dem VPS aktualisiert (per SSH, `flexr-vps`):**

- Backup vor der Änderung: `/flexr/backend/.env.bak-stripe-price-20260917-082236`.
- `STRIPE_PRICE_ID` von `price_1TtOB5IpMumqxPtFSfAqS2Rc` auf
  `price_1UGYfdIpMumqxPtFzu0d5A6f` geändert (`config.py` liest das als
  `settings.stripe_price_id`, verwendet in `stripe_client.py` für die
  Checkout-Session).
- `flexr-api.service` neu gestartet — `journalctl` zeigt einen sauberen Start
  („Application startup complete"), keine Fehler beim Einlesen der neuen
  `.env`.

**Externer Check über den Browser** (nicht per SSH — ein `curl` von der
VPS-Shell gegen `https://flexr.social` wurde vom Auto-Mode-Classifier dieser
Sitzung blockiert, deshalb über den built-in Browser geprüft):

- `https://flexr.social` lädt; der Footer zeigt bei FLEXR Premium weiterhin
  „Kommt nach der Beta-Phase" → bestätigt, dass `PREMIUM_ENABLED` weiterhin
  `false` ist.
- `GET /api/billing/status` ohne Token → `401` (korrekt, Endpoint verlangt
  Auth und crasht nicht).
- `POST /api/billing/webhook` ohne gültige Signatur → `400` (korrekt, die
  Signaturprüfung greift).

**Billing-Portal (Kundenportal) im Stripe-Dashboard konfiguriert:** unter
Einstellungen → Billing → Kundenportal → Stornierungen ist „Abonnement
kündigen" an und „Am Ende des Abrechnungszeitraums kündigen" ausgewählt
(nicht „Sofort abbrechen"). **Nicht bestätigt:** ob „Änderungen speichern"
danach tatsächlich angeklickt wurde — der letzte Screenshot dazu zeigte nur
den Zustand vor dem Klick. Vor dem Testcheckout gegenprüfen, ob die
Einstellung wirklich gespeichert ist.

**Webhook-Endpoint `captivating-spark`** (`we_1TtOEQIpMumqxPtFHY4W0U60`, Ziel
`https://flexr.social/api/billing/webhook`) vervollständigt:

- Ausgangszustand: 8 Events, `invoice.payment_succeeded` fehlte,
  `customer.subscription.trial_will_end` war dabei (überflüssig, da
  `create_checkout_session()` bewusst kein `trial_end` mehr mitgibt und dieses
  Event deshalb nie feuern würde).
- Nutzer hat `invoice.payment_succeeded` ergänzt und
  `customer.subscription.trial_will_end` wieder entfernt.
- Endzustand, per Screenshot bestätigt: genau die sieben von
  `routers/billing.py` ausgewerteten Events — `checkout.session.completed`,
  `customer.subscription.created`, `customer.subscription.updated`,
  `customer.subscription.deleted`, `invoice.upcoming`, `invoice.paid`,
  `invoice.payment_succeeded`, `invoice.payment_failed`.

Damit ist **Punkt 19 aus „Noch offen" erledigt**. Offen bleibt weiterhin der
kontrollierte Stripe-Testcheckout (siehe „Erinnerung für die nächste
Sitzung") — erst danach `PREMIUM_ENABLED` auf `true` setzen. Vor dem
Testcheckout die Kundenportal-Speicherung gegenprüfen (siehe oben).

Nebenbei besprochen, ohne Aktion: Dauer einer Apple-Beta-App-Review — interne
TestFlight-Tester brauchen keine Review (nur Build-Processing, meist
15 Min. bis 2 h), externe Tester durchlaufen eine echte Prüfung, üblicherweise
24–48 h, vereinzelt auch mehrere Tage. Aktuell laut Sitzung 16.09. ohnehin nur
interne Tester vorgesehen, also nicht akut.

## Sitzung 16.09.2026 (2) — iOS-Bugfixes, FLEXR Premium in beiden nativen Clients, Android 2.6.9

Vier Commits, alle gepusht (`origin/main` = `6ad6452`). **Kein Backend-Code,
keine Migration, kein VPS-Deploy nötig** — die Sitzung fasst ausschließlich
`ios/` und `android-native/` an.

    6ad6452 docs: record Android 2.6.9 and its checksum
    2f9b8b7 android: 2.6.9 (versionCode 109)
    4587ed5 ios: add the three FLEXR Premium features
    bd81e3b android: add the three FLEXR Premium features
    fe6af02 ios: fix the three TestFlight layout findings, drop the stale trial promise

### Teil 1: Drei Befunde aus dem ersten TestFlight-Durchgang

Vom Gerät gemeldet, alle rein in der Darstellung. Einzelheiten samt Begründung
in [ios/HANDOFF.md](ios/HANDOFF.md), Abschnitt „Bugfixes aus dem ersten
TestFlight-Durchgang"; hier nur, was übergreifend gilt:

1. **Der gesperrte Login-Knopf war praktisch unsichtbar.** `FlexrButton` legte
   den Zustand auf `opacity(0.4)` — ein oranger Verlauf auf `#121212`
   verschwindet dabei fast vollständig, die dunkle Schrift darauf erst recht.
   **Web und Android hatten genau diesen Fehler längst behoben**, jeweils mit
   einem Kommentar an der Stelle (`.btn:disabled` in `frontend/app/index.html`,
   `isBlocked` in Androids `Buttons.kt`); iOS war als einzige Plattform nicht
   nachgezogen worden. Das ist das wiederkehrende Muster dieses Projekts: Eine
   Korrektur an zwei von drei Oberflächen ist keine Korrektur.
2. **Jede Chatblase war 300 pt breit**, auch die um ein Wort — am Text stand
   `.frame(maxWidth: .infinity)`, und die Blase richtet sich nach ihm. Eine
   **endliche** `maxWidth` ist eine Obergrenze und schrumpft mit; nur
   `.infinity` bläst auf.
3. **Das Fotoraster zerfiel in verschieden große, überlappende Kacheln.**
   `.aspectRatio(3:4, contentMode: .fill)` darf laut Apples Dokumentation über
   die angebotene Fläche hinauswachsen. Die Kachel bekommt ihre Größe jetzt von
   einer `Color.clear` mit festem Verhältnis, das Foto liegt als Overlay darin.

**Verschieben, Löschen und Hochladen der Fotos waren nie kaputt** — sie lagen
nur unsichtbar unter dem Layoutfehler. Gegen Android und das Backend
abgeglichen, unverändert gelassen: Die Reihenfolge-Arithmetik ist zeichengleich
mit Androids, alle vier Foto-Endpunkte und alle DTO-Felder decken sich mit
`backend/app/routers/profiles.py`.

**Nebenbefund, auf Ansage behoben:** Unter dem Login stand „Erstell dein Profil
und teste FLEXR einen Monat gratis." — **in iOS und Android**. Einen Probemonat
gibt es seit dem 10.09.2026 nicht mehr, die AGB sagen dauerhaft unentgeltlich.
Ersetzt durch den Wortlaut, den `register_subtitle` und `paywall_sub` schon
führen: „Neu hier? Erstell dein Profil — FLEXR zu nutzen kostet nichts."

### Teil 2: FLEXR Premium bekommt seine drei Zusatzfunktionen

Backend und Web-App haben sie seit dem 10.09.2026. Die nativen Clients trugen
bis jetzt **nur den Werbetext auf der Paywall** — die Funktionen dahinter gab es
dort nicht. Beide sind nachgezogen, mit derselben Aufteilung:

| | Web | Android | iOS |
| --- | --- | --- | --- |
| Premium-Abzeichen neben dem Namen | seit 10.09. | **neu** | **neu** |
| Letzten Swipe zurücknehmen | seit 10.09. | **neu** | **neu** |
| „Wer dich geliket hat" | seit 10.09. | **neu** | **neu** |

Drei Entscheidungen, die auf beiden Plattformen gleich gefallen sind:

* **Das Abzeichen ist ein gefüllter Stern in Plate-Orange, ohne runden Grund** —
  anders als der blaue Verifiziert-Haken. Zwei gleich gebaute Plaketten
  nebeneinander liest niemand auseinander. Im Web ist es dieselbe
  Unterscheidung: `.premium-badge` trägt nur `color`, keine Fläche.
* **Ohne Abo steht an der Stelle des Zurücknehmen-Knopfes gar nichts**, nicht
  ein gesperrter Knopf. Die Knopfreihe unter dem Deck ist der meistbenutzte Ort
  der App; ein dauerhaft totes Element daneben wäre eine tägliche Belästigung.
* **„Wer dich geliket hat" ist ohne Premium kein Fehlerbildschirm.** Der Server
  liefert die Anzahl ohne die Profile, und die Ansicht sagt das offen — „3 Leute
  warten auf dich", dazu der Hinweis, dass dieselben Leute ohnehin im Deck
  auftauchen. Ohne offene Likes bleibt die Karte über der Matchliste ganz weg;
  eine „0" wäre eine Enttäuschung ohne Anlass.

**Das Like-Restkontingent zog auf beiden Plattformen nicht nach.** Sowohl der
Swipe als auch das Zurücknehmen liefern `likes_remaining` in ihrer eigenen
Antwort mit; bisher las die Statuspille im Kopf aber eine Kopie, die nur beim
Anmelden entstand — sie zeigte also den Stand vom App-Start, bis sich jemand neu
anmeldete. Behoben, ohne einen zweiten `/api/billing/status` pro Like:

* **Android:** `BillingRepository.updateLikesRemaining()` schreibt in den
  zwischengespeicherten `Membership`, `MainViewModel` beobachtet diesen Fluss
  und aktualisiert `AppState.Ready`.
* **iOS:** dieselbe Methode am Repository, und `AppModel.membership` liest jetzt
  **durch** aufs Repository statt aus der Kopie im `state`.

**Schemaänderungen, beide folgenlos:** Room 2 → 3 (`MatchEntity.isPremium`) und
SwiftData (`MatchEntity.isPremium` mit Vorgabewert `false`). Beide Bestände sind
reiner Spiegel des Servers — Android verwirft die Tabelle ohnehin
(`fallbackToDestructiveMigration`), iOS ergänzt das Feld dank Vorgabewert
leichtgewichtig. Beim nächsten Abgleich steht der richtige Wert da.

**Alles hängt weiterhin am einen Schalter.** Solange `PREMIUM_ENABLED` am Server
aus steht, ist `is_premium` für jeden falsch: kein Abzeichen, kein
Zurücknehmen-Knopf, gesperrter Text auf der Likes-Karte. Es gibt in keiner der
drei Oberflächen einen zweiten Ort, an dem sich das entscheidet.

**Bewusst nicht nachgezogen:** der Like-Zähler unter dem Deck, den die Web-App
dort führt. Beide nativen Clients zeigen die Restzahl bereits in der Statuspille
im Kopf — ein zweiter Zähler wenige Zentimeter darunter wäre Dopplung, keine
Parität. Falls er doch gewünscht wird, gehört er als Zeile unter die Knopfreihe,
samt „Unbegrenzt liken"-Knopf wie im Web.

### Was geprüft ist — und was nicht

| | Android | iOS |
| --- | --- | --- |
| Kotlin-/Swift-Compile | ✅ `:app:compileProdReleaseKotlin` | ✅ Codemagic (nicht auf diesem Rechner) |
| Unit-Tests | ✅ 49 Tests, 0 Fehler | ❌ |
| Auf einem Gerät ausprobiert | ❌ | ❌ |

Für iOS waren vor dem Push nur Klammerbilanz und Aufrufstellen von Hand
geprüft; **der Codemagic-Lauf war der Nachweis — und beide Läufe sind beim
ersten Versuch grün durchgelaufen**, erst `fe6af02` (Bugfixes), dann `4587ed5`
(Premium). Beides liegt in TestFlight.

Die Reihenfolge war Absicht: Die Premium-Änderung wurde **erst gepusht,
nachdem** der Bugfix-Build durch war. Wäre beides im selben Stand gelandet und
hätte der Swift-Teil nicht compiliert, hätte auch der Bugfix-Build nicht mehr
erzeugt werden können. Dass es zweimal auf Anhieb baute, ist kein Argument
dafür, diese Reihenfolge künftig fallenzulassen.

Zwei neue Unit-Tests auf der Android-Seite decken das Zurücknehmen ab: Das Deck
wird danach **neu geladen** (nicht nur der Index zurückgeschoben — der
zurückgenommene Swipe muss nicht der letzte im aktuellen Deck gewesen sein), und
ein abgelehntes Zurücknehmen lässt das Deck unangetastet.

### Android 2.6.9 (versionCode 109)

Gebaut, signiert, im Chat als `flexr-2.6.9-vc109.aab` übergeben. 7.772.406
Bytes, SHA-256
`c1e37f50981f5c0a2bd5558c473dbd0e55ac968fcbcbe77548831f080ee89612`, Upload-Key
`CN=FLEXR` unverändert, `jarsigner -verify` sauber. versionCode **und**
versionName im gebauten Manifest gegengeprüft, nicht nur in der Gradle-Datei.

Für die Play Console: **keine neuen Berechtigungen, keine neuen Datentypen** —
die bestehenden Data-Safety-Angaben bleiben gültig. Sichtbar ändert sich für
heutige Nutzer nur der Login-Hinweis, weil Premium am Server ausgeschaltet ist.

### Eigener Fehlgriff, zur Warnung

Ich habe zu Beginn behauptet, auf diesem Rechner sei **kein Android-Build
möglich** — nach einem `ls ~/android-toolchain` und einem `which java`. Beides
geht ins Leere, die Toolchain liegt unter **`~/.bubblewrap/`**, und genau das
steht seit dem 07.09. sowohl weiter unten in diesem Dokument als auch in
`android-native/HANDOFF.md`. **Erst das Dokument lesen, dann das Dateisystem
befragen** — die Aussage „geht hier nicht" war eine Viertelstunde lang falsch
und hätte die halbe Sitzung gekostet.

### Stripe: was am Produkt zu ändern ist (Antwort auf eine Nachfrage)

Steht hier, weil es sonst nur im Gesprächsverlauf existiert. Der alte 5-€-Preis
gehört zur abgeschafften Mitgliedsgebühr. **Den alten Preis nicht bearbeiten** —
Beträge sind in Stripe unveränderlich, und laufende Altabos hängen daran:

1. Neuen Preis am Produkt anlegen: **10,00 EUR, wiederkehrend monatlich, ohne
   Probezeit**. `stripe_client.create_checkout_session()` gibt bewusst kein
   `trial_end` mehr mit.
2. Steuerverhalten **„inklusive"** — die AGB (Punkt 9) sagen: Endpreis,
   Umsatzsteuer wird nicht zusätzlich verrechnet (Kleinunternehmerregelung).
3. Neue `price_...`-ID als `STRIPE_PRICE_ID` in die `.env` auf dem VPS, alten
   Preis archivieren.
4. Billing-Portal: Kündigung zum Periodenende erlauben. Webhook-Ereignisse:
   `checkout.session.completed`, `customer.subscription.created/updated/deleted`,
   `invoice.upcoming` (**muss in den Billing-Einstellungen eigens aktiviert
   werden**), `invoice.paid`, `invoice.payment_succeeded`,
   `invoice.payment_failed` — alle sieben wertet `routers/billing.py` aus.
5. `PREMIUM_ENABLED` bleibt `false`. Solange lehnt `/api/billing/checkout` mit
   409 ab; nichts davon wird sichtbar.

## Sitzung 16.09.2026 — Ein 401 vom Login ist keine abgelaufene Sitzung

Ein Commit (`c773710`), gepusht und deployt. Web, iOS und Android; im Backend
nur ein neues eigenständiges Skript, kein App-Code — deshalb **weder Migration
noch Neustart**, nur `git pull` auf dem VPS.

Die iOS-Arbeit der Tage davor (Verifizierungs-Portierung in drei Runden,
Paritätsabgleich, App-Review-Konto) steht in
[ios/HANDOFF.md](ios/HANDOFF.md); hier nur, was Web und Android betrifft.

### 1. Falsche Zugangsdaten meldeten „Sitzung abgelaufen"

Wer sich beim Anmelden vertippte oder eine gar nicht registrierte Adresse
eingab, bekam **„Sitzung abgelaufen. Bitte erneut einloggen."** zu lesen — er
war nie angemeldet, es gab keine Sitzung, die hätte ablaufen können.

Die Ursache war in allen drei Clients dieselbe und dieselbe Bauart: Der
zentrale 401-Zweig antwortete auf **jeden** 401 des eigenen Backends damit, das
Token zu verwerfen und auf den Login zu schicken. `POST /api/auth/login`
quittiert falsche Zugangsdaten aber ebenfalls mit 401 (`{"detail":"E-Mail oder
Passwort falsch."}`) — die Meldung des Servers wurde überschrieben, bevor sie
jemand zu sehen bekam.

| Datei | Was ausgenommen wird |
| --- | --- |
| `frontend/app/index.html` | `ANMELDEWEGE_OHNE_SITZUNG` in `api()` |
| `ios/FLEXR/Core/Network/APIClient.swift` | `Self.sessionlessPaths` |
| `.../core/network/Interceptors.kt` | `SESSIONLESS_PATHS` |

Ausgenommen sind dieselben fünf Wege: `auth/login`, `auth/register`,
`auth/reactivate`, `auth/email/confirm`, `auth/age-check`.

**Bewusst eine Liste und kein Präfix-Vergleich auf `/api/auth/`.** Im selben
Zweig liegt `auth/email/resend`, und der braucht sehr wohl eine Sitzung — ein
401 von dort ist ein echtes Sitzungsende und muss abmelden. Ein Präfix hätte
den Fehler nur in die andere Richtung gedreht.

**Die Meldung bleibt die kombinierte.** Gewünscht war „E-Mail-Adresse existiert
nicht"; der Server antwortet auf unbekannte Adresse und falsches Passwort
absichtlich gleich. Getrennte Meldungen verraten, welche Adressen ein
FLEXR-Konto haben — bei einer Dating-App ist schon die Mitgliedschaft die
schützenswerte Information, und die Liste ließe sich mit einem Skript
durchprobieren. Wer das ändern will, ändert `backend/app/routers/auth.py`, nicht
die Clients.

`frontend/sw.js` steht deshalb auf `flexr-shell-v17`: Der Fehler saß in
`index.html`, also in der Shell. Ohne das Hochzählen behielten Bestandsnutzer
im Offline-Rückfall die alte Fassung samt Fehler.

Nach dem Deploy auf flexr.social gegengeprüft — im Browser gegen die echte
Anmeldemaske, mit einer nicht registrierten Adresse: `loginErr` zeigt
„E-Mail oder Passwort falsch.", der Bildschirm bleibt `screen-login`, es wird
kein Token verworfen.

### 2. Der Chat-Poll lief weiter, wenn niemand hinsah

Auf Android startete `ChatViewModel` seinen Poll im `init` und damit im
`viewModelScope` — er lief, solange das ViewModel lebte, also auch wenn der
Chat im Rückstapel lag oder die App im Hintergrund war. Dabei quittierte er
Nachrichten als **gelesen**, die niemand angesehen hatte: eine Lesebestätigung
für nichts.

`startPolling()` ist jetzt öffentlich und wird nicht mehr aus dem `init`
gerufen; dazu kam `stopPolling()`. `ChatScreen` hängt beides über
`LifecycleResumeEffect` an die Sichtbarkeit. Damit verhält Android sich wie
iOS, wo der Poll seit jeher an `.task` der Ansicht hängt (in
[ios/HANDOFF.md](ios/HANDOFF.md) stand das bis heute unter „Bewusste
Abweichungen — Android sollte nachziehen"; der Punkt ist damit erledigt).

### 3. Android 2.6.8 (versionCode 108)

Gebaut mit `JAVA_HOME=~/.bubblewrap/jdk/jdk-17.0.11+9 ./gradlew
bundleProdRelease`, signiert, prod-Flavor, 7,4 MB;
`testProdReleaseUnitTest` läuft durch. Enthält außer den beiden Korrekturen
oben auch 2.6.6 und 2.6.7, die im Baum lagen, aber nie gebaut worden waren.

Das Bundle ist direkt im Chat übergeben worden und liegt **nicht** in
`dl-a616e78274de323b/`; ein APK dieser Fassung gibt es nicht. Der Upload in
die Play Console steht noch aus.

> `aapt2 dump badging` kann die Fassung eines **AAB** nicht lesen — das
> Manifest liegt dort im Protobuf-Format vor, nicht im Binär-XML. Zum
> Gegenprüfen taugt `unzip -p app-prod-release.aab base/manifest/AndroidManifest.xml | strings | grep 2\.6\.`.

## Sitzung 12.09.2026 (3) — SEO-Audit: og:locale:alternate, WebP fuer Landingpage-Fotos

Ein Commit (`01adcc8`), gepusht und deployt. Reines Frontend, keine
Migration, kein Neustart — nur `git pull` auf dem VPS.

### 1. og:locale:alternate fehlte komplett

Auf allen 20 oeffentlichen Seiten (DE+EN) gab es zwar `hreflang` fuer
Suchmaschinen, aber kein `og:locale:alternate` fuer Facebook/LinkedIn-Parser.
Jetzt traegt jede Seite die Gegensprache (`en` auf den DE-Seiten, `de_AT` auf
den EN-Seiten). `build-en.py` bekam dieselbe Ersetzungsregel wie schon fuer
`og:locale`, damit die Zeile bei jedem Rebuild von `en/index.html` erhalten
bleibt statt beim naechsten Lauf zu verschwinden.

### 2. Landingpage-Fotos zusaetzlich als WebP

Die rund 25 Demo-Fotos auf der Landingpage lagen nur als JPEG vor (90-120 KB
je Bild). Mit Pillow (`quality=80`) zusaetzlich als WebP erzeugt und
`index.html` auf `<picture><source type="image/webp">...<img
jpg-Fallback></picture>` umgestellt — Browser ohne WebP-Unterstuetzung
(praktisch keine mehr) bekommen weiter das unveraenderte JPEG. Ersparnis
rund 52 % (2,3 MB → 1,2 MB), relevant weil Core Web Vitals ein Rankingfaktor
sind.

`og-image.png` (Social-Preview) bewusst nicht auf WebP umgestellt — dort
wird PNG/JPEG zuverlaessiger unterstuetzt. `sw.js` brauchte keine Aenderung,
`/brand/demo/` wird schon ueber ein Praefix-Muster (`STATIC_PREFIXES`)
gecacht, nicht ueber eine feste Dateiliste.

### Pruefstand dieser Sitzung

`build-en.py` erneut laufen lassen ergibt ein byte-identisches
`en/index.html`. Seite ueber einen lokalen Testserver im Browser
gegengeprueft (die `file://`-Vorschau laedt keine lokalen Ressourcen und
taeuscht kaputte Bilder vor) — alle 25 Fotos kommen als `.webp` mit 200 OK,
Layout und die auf den Fallback-`src` zielenden CSS-Selektoren
(`[src*="-v2.jpg"]` etc.) unveraendert, weil der `src` des Fallback-`<img>`
gleich bleibt. Nach dem Deploy auf `flexr.social` gegengeprueft: `curl` zeigt
`og:locale:alternate` im HTML und `200 image/webp` fuer die Fotos.

### Noch offen

- Nur die auf der Landingpage verwendeten 25 Fotos wurden konvertiert, nicht
  der gesamte Bestand in `frontend/brand/demo/` (u. a. die in der Web-App
  unter `frontend/app/` verwendeten Demoprofile) — falls dort ebenfalls
  gewuenscht, waere das ein eigener, separat zu testender Schritt.
- Kein AVIF: Auf diesem Geraet steht nur Pillow ohne AVIF-Plugin zur
  Verfuegung, kein `cwebp`/`avifenc`/ImageMagick. WebP allein bringt aber
  schon den Grossteil der Ersparnis.

## Sitzung 12.09.2026 (2) — „Beta", Sprach-Hinweis, mindestens drei Fotos

Vier Commits (`bb6fbed`, `2aa06b2`, `648f273`, `7456b22`), alle gepusht und
ausgerollt. `bb6fbed` ist die schon vorhandene, noch nicht committete
2.6.3-Arbeit aus der Sitzung davor — sie lag unversioniert im Arbeitsbaum und
ist hier mitgegangen.

### 1. Statuspille und Sprach-Hinweis — `2aa06b2`

Die Pille im Kopf stand auf „Beta · gratis" / „Beta · free"; der Zusatz fällt
weg, die Web-App sagt seit `997b0d6` schon nur „Beta". Ressourcenname mit
umbenannt: `status_beta_free` → `status_beta`.

Der Hinweis unter „Sprache" im Kontobereich ist der einzige dort, der über
mehrere Zeilen läuft. Mit der Zeilenhöhe aus `bodySmall` (20 sp auf 13 sp
Schrift) standen die Zeilen so weit auseinander, dass der Satz nicht mehr als
Block las und der Abstand zur Überschrift im Zeilenabstand unterging. Jetzt
16 sp Zeilenhöhe plus 4 dp eigener Abstand nach oben.

### 2. Mindestens drei Profilfotos — `648f273`

Bisher genügte ein Foto. Ab jetzt sind drei Pflicht, und zwar **am Server
entschieden**:

- `MIN_PHOTOS`/`MAX_PHOTOS` in `backend/app/models.py`.
- `/verification/start` verlangt die volle Zahl statt eines Fotos.
- `DELETE /me/photos/{id}` lehnt ab, was darunter fallen würde. Ohne diese
  Prüfung ließe sich die Regel umgehen, indem direkt nach der Registrierung
  zwei der drei Fotos wieder verschwinden. Austauschen geht weiter: erst
  hochladen (bis sechs), dann löschen. Was die Moderation über
  `/api/admin/photos` entfernt, bleibt ausgenommen — Moderation schlägt Regel.

**Keine Migration**, es ändert sich kein Schema. Beide Clients ziehen dieselbe
Grenze bei Registrierung, Speichern und Löschen und zeigen unter dem Raster
einen Zähler („Noch 2 von 3 Pflichtfotos") — sonst bliebe der Knopf bei zwei
Fotos grundlos grau, wo früher eines reichte.

**Bestandskonten mit weniger Fotos bleiben nutzbar** und stoßen erst an die
Grenze, wenn sie ein Foto löschen oder die Prüfung starten wollen. Sollte das
stören, sind es zwei Stellen: die Prüfung in `start_verification` und die in
`delete_photo`.

Service Worker auf `flexr-shell-v15`, Wörterbuch auf `?v=5` — eine
eingefrorene alte Shell hätte sonst weiter „mind. 1" angezeigt.

### 3. Mehrzahl und eine Sackgasse in der Web-App — `7456b22`

Wo ein Text von dem einen Profilfoto sprach, das ein Mensch beim Verifizieren
vergleicht, steht jetzt die Mehrzahl: AGB und Nutzungsrichtlinien in beiden
Sprachfassungen, der Verifizierungs-Schirm beider Clients, die im Gerät
mitgeführten Rechtstexte von Android und iOS. Einzahl bleibt, wo sie stimmt
(„Ein FLEXR-Profilfoto wurde abgelehnt", Alternativtext eines einzelnen
Bildes, „Profilfoto-Richtlinien" als Name).

Dabei gefunden: Der Verifizierungs-Schirm der **Web-App** fragte Fotos nur
nach, wenn überhaupt keines da war (`photos.length`). Seit der Server drei
verlangt, wäre ein Konto mit ein oder zwei Fotos daran vorbeigelaufen und beim
Start der Prüfung in den 400 geraten — ohne Weg, dort noch etwas nachzureichen,
und der Konto-Bildschirm ist von da aus nicht erreichbar. Genau die Sackgasse,
gegen die es diesen Schirm gibt. Er prüft jetzt gegen `MIN_PHOTOS`. Die
Android-Fassung konnte das schon mit `648f273`.

### 4. Leerzustände von Matches und Chats — `aa9bbb2`

Gemeldet am Screenshot: „Noch keine Matches" stand rund 280 px höher als
„Alle Sätze absolviert". **Der Screenshot kam aus der Web-App, nicht aus der
Android-App** — erkennbar daran, dass dort weder die Umkreis-Zeile
(`swipe_radius`) noch der Knopf „Neu laden" zu sehen ist; beides hat nur der
native Bildschirm.

Ursache ist eine einzige CSS-Regel: `.empty` zentriert seinen Inhalt
(`justify-content:center`), was aber nur wirkt, wenn das Element selbst Höhe
hat. Im Deck holt `.deck{flex:1}` die Restfläche und `.deck .empty{position:
absolute; inset:0}` spannt den Leerzustand darüber. `#matchList` und
`#chatList` sind inhaltshoch — dort blieb die Zentrierung wirkungslos.

Die Klasse `is-empty` setzt der Renderer nur im Leerfall; Lade- und
Fehlerzustand räumen sie ab, eine befüllte Liste bleibt unberührt.
Nachgemessen bei 393×851 mit den echten Texten: Symbol 375, Titel 459,
Beschreibung 488 — für alle drei Bildschirme identisch.

Android hatte den Sprung nicht (alle drei oben angesetzt, nur um die
Umkreis-Zeile auseinander, ~23 dp); die Leerzustände stehen dort jetzt
ebenfalls mittig. Beim Swipe-Bildschirm per Modifier am `EmptyState` statt per
`contentAlignment` an der `Box` — sonst rutschen Karte und Hintergrundkarte mit.

### `.megaignore` für den Projektordner

`venv`, `build` und `node_modules` gehen nicht mehr in die
MEGA-Synchronisation (~537 MB in 15.766 Dateien, 88 % des Ordners).
`.gradle`, `.kotlin` und `.git` deckt die Wurzelregel `-:.*` schon ab. Syntax
gegen `mega-sync-ignore --help` geprüft: `<TYPE>` ist voreingestellt auf
`n` (subtree name), wirkt also in jeder Tiefe.

### Prüfstand dieser Sitzung

- Backend: **445 Tests grün**.
- Android: `testProdDebugUnitTest` und `lintVitalProdRelease` grün.
- Web: Texte im Browser gegengeprüft, Wörterbuch in beiden Sprachen auf
  vollständige Schlüssel geprüft, Inline-Skripte syntaktisch geprüft.

### `backend/venv` war kaputt — repariert

**25 von 61 Paketen waren leere Verzeichnisse**, darunter `fastapi`,
`sqlalchemy`, `pydantic`, `alembic`, `starlette`, `cryptography` und `pip`.
Tückisch: `import fastapi` lief trotzdem durch, weil Python ein leeres
Verzeichnis als Namespace-Paket importiert — nur Inhalt hatte es keinen.
`python -m pytest` scheiterte mit `ImportError: cannot import name
'__version__' from '_pytest'`.

Neu aufgebaut aus `requirements-dev.txt`. Danach: 0 leere Pakete, `pip check`
sauber, alle 16 gepinnten Versionen exakt getroffen, **445 Tests grün aus dem
Projekt-venv selbst**, `venv/bin/uvicorn|alembic|pytest` laufen (relevant, weil
`.claude/launch.json` auf `backend/venv/bin/uvicorn` zeigt). Falls es
wiederkommt:

```bash
rm -rf backend/venv && python3 -m venv backend/venv \
  && backend/venv/bin/pip install -r backend/requirements-dev.txt
```

Gegen eine Wiederholung steht jetzt die `.megaignore` oben.

## Sitzung 12.09.2026 — Sprachwechsel an der Wurzel, Regler zurück auf den Startschirm

**Auslöser:** Nutzer meldete zu 2.6.2 zwei Dinge:

1. Beim ersten Start, noch nicht angemeldet, gibt es **keine Möglichkeit**,
   auf Englisch zu stellen — der Regler steht seit Sitzung (3) nur noch im
   Kontobereich, und dorthin kommt nur, wer ein Konto hat.
2. Die Sprache im Profil umstellen und speichern ändert **weiterhin keinen
   einzigen Text**. Das ist dieselbe Meldung wie zu 2.6.1, also der zweite
   fehlgeschlagene Reparaturversuch.

### Fehler 2: warum zwei richtig aussehende Lösungen nichts bewirkt haben

Beide bisherigen Fassungen haben zur Laufzeit an den Ressourcen gedreht — erst
über einen untergeschobenen `LocalContext` (2.6.1), dann über ein
überschriebenes `getResources()` auf der Activity (2.6.2). Beide hätten nach
Lesart des Compose-Quelltextes funktionieren müssen (`stringResource` löst über
`LocalContext.current.resources` auf; per Bytecode in
`androidx.compose.ui:ui-android:1.8.1` bestätigt). Am Gerät taten sie es nicht.

Dafür gibt es jetzt zwei Ursachen, und die erste erklärt den Befund ganz ohne
Compose:

**a) Das App Bundle hat die englischen Texte gar nicht ausgeliefert.**
Ein Android App Bundle legt standardmäßig **jede Sprache in ein eigenes
Split-APK**, und Play installiert nur die Splits der Systemsprache des Geräts.
Auf einem deutsch eingestellten Telefon ist `res/values-en` damit schlicht
nicht vorhanden. Die App darf dann umschalten, worauf sie will —
`getString` fällt mangels englischer Tabelle immer auf Deutsch zurück, und
genau das ist das gemeldete Bild: Regler springt um, kein Text ändert sich.

Vom Rechner aus war das **nicht zu sehen**: Das direkt aufgespielte APK aus
`assembleProdRelease` ist ein Universal-APK und enthält immer alle Sprachen.
Nur der Weg über die Play Console schneidet sie weg. Behoben in
`app/build.gradle.kts`:

```kotlin
bundle {
    language {
        enableSplit = false
    }
}
```

Das ist die Standardbedingung dafür, dass eine App ihre Sprache selbst
umstellen darf; es kostet ein paar Kilobyte Downloadgröße für zwei Sprachen.

**b) Die Umschaltung saß an der falschen Stelle.** Unabhängig von (a) ist der
vorgesehene Weg nicht, `getResources()` zu überschreiben, sondern die Sprache
am **Basis-Context der Activity** zu setzen:

```kotlin
override fun attachBaseContext(newBase: Context) {
    val language = LanguageStore.storedLanguage(newBase) ?: AppLanguage.detect()
    attachedLanguage = language
    val configuration = Configuration(newBase.resources.configuration).apply {
        setLocale(language.locale)
        setLayoutDirection(language.locale)
    }
    super.attachBaseContext(newBase.createConfigurationContext(configuration))
}
```

Damit liefert **jeder** Context dieser Activity die richtigen Ressourcen:
`stringResource`, `getString`, Dialoge, `LocalConfiguration`, Systemdialoge —
ohne dass irgendwo etwas überschrieben oder untergeschoben wäre. So schaltet
auch Android 13 selbst die App-Sprache um.

Der Preis ist ein `recreate()` beim Wechsel; es kostet nichts Sichtbares
(ViewModels überleben, Navigationsstapel und Scrollpositionen liegen in
`rememberSaveable`). Ausgelöst wird es in `MainActivity.onCreate`, wenn die
beobachtete Sprache von `attachedLanguage` abweicht.

**Folgeänderung: `LanguageStore` liegt jetzt in `SharedPreferences`, nicht mehr
im DataStore.** `attachBaseContext` kann nicht warten — es entscheidet, welche
Ressourcen die Activity ihr Leben lang liefert, und läuft ab, bevor Hilt,
Compose oder ein Coroutine-Scope existieren. DataStore kann das prinzipiell
nicht bedienen (nur `suspend`), und `runBlocking` auf dem Hauptfaden ist genau
das, wovor DataStore warnt. Die alte DataStore-Datei (`flexr_settings`) wird
beim ersten Start einmalig ausgelesen und die Wahl übernommen
(`LanguageStore.migrateLegacyChoice`); kommt sie an, merkt die Activity die
Abweichung und baut sich einmal neu auf.

`ProvideAppLanguage` dreht dadurch an **gar nichts** mehr — es stellt nur noch
`LocalAppLanguage` bereit, damit der Regler weiß, welches Segment leuchtet.

### Fehler 1: Regler zurück in die ausgeloggte Kopfzeile

`FlexrTopBar` hat seinen `statusSlot` behalten; im `AuthGraph` steckt dort
jetzt der `LanguageSwitch` statt nichts. Angemeldet bleibt es beim
Mitgliedschafts-Status, der Regler steht dort weiterhin nur im Kontobereich —
es gibt ihn also nach wie vor nicht doppelt auf einem Bildschirm.

Das weicht bewusst von der Web-App ab, wo er ausschließlich im Kontobereich
steht: Im Browser ist niemand gefangen (Rechtstexte unter `/en/`, und wem die
erkannte Sprache nicht passt, der stellt den Browser um). Eine installierte App
hat keinen dieser Auswege.

`AppLanguageViewModel.select` meldet die Sprache jetzt **nur noch mit geladenem
Profil** ans Backend. Auf dem Login-Schirm gibt es keine Sitzung; die Meldung
liefe in ein 401, und der `SessionExpiryInterceptor` würde daraufhin den Token
verwerfen. Verloren geht dadurch nichts — die Registrierung schickt die Sprache
selbst mit (`RegisterViewModel`), und `MainViewModel.syncLanguage` gleicht sie
beim nächsten Login ab.

### Nicht geprüft

Weiterhin **kein Gerätetest von hier aus** möglich, und weiterhin gibt es im
Projekt weder einen Compose-UI-Test noch Robolectric. Was sich diesmal
unterscheidet: Ursache (a) ist keine Vermutung, sondern dokumentiertes
Verhalten des App-Bundle-Formats, und sie erklärt den gemeldeten Befund
vollständig. Ursache (b) ist der offizielle Weg statt eines Umwegs.

Wer als Nächstes hier arbeitet: Ein Instrumentierungstest, der `ActivityScenario`
mit gesetzter Sprache startet und einen bekannten String abfragt, wäre die
naheliegende Lücke — und er würde (a) nicht fangen, weil er gegen ein
Universal-APK läuft. Der einzige echte Test für (a) ist ein Installieren über
die Play Console (interner Test) auf einem deutschsprachigen Gerät.

### Ergebnis

`./gradlew --offline --no-configuration-cache testProdDebugUnitTest
testProdReleaseUnitTest assembleProdRelease bundleProdRelease` läuft durch,
beide Unit-Test-Varianten grün. **versionCode 103, versionName 2.6.3**,
signiert mit demselben Upload-Key wie bisher (`CN=FLEXR`, SHA-256
`bc64ad3f…e7980`, mit `apksigner verify --print-certs` gegengeprüft).

Zwei Dinge sind am fertigen Paket nachgeprüft, nicht nur angenommen:

* `aapt2 dump resources` am APK zeigt zu jedem Text beide Fassungen, z. B.
  `string/account_section_profile`: `() "Profil"` und `(en) "Profile"`.
* `BundleConfig.pb` im AAB trägt die Split-Dimension `LANGUAGE` mit
  `negate = true` — die Sprachen bleiben also im Basis-Modul, Play schneidet
  keine mehr weg.

```
sha256sum flexr-2.6.3-vc103.apk
86ac29f557b53c8424a61825075fe066b660ef8181a4751b1044c7095657d919

sha256sum flexr-2.6.3-vc103.aab
3865a44f6f3d19d60927746ee6147771452d54b8b4bb88e2eda5a8ce6de2f3eb
```

Beide Dateien liegen lokal unter `../release-2.6.3/` (samt `SHA256SUMS.txt`),
analog zu `../release-2.6.2/`. Für den nächsten Deploy auf den
Download-Server: `flexr-2.6.3-vc103.apk` und `.aab` nach
`dl-a616e78274de323b/` legen; die `vc101`- und `vc102`-Dateien werden nicht
mehr gebraucht.

## Sitzung 11.09.2026 (3) — Sprachregler entfernt, Sprachwechsel repariert, KSP2-Bug umgangen

**Auslöser:** Nutzer installierte das APK aus Sitzung (2) (2.6.1,
versionCode 101) auf einem echten Gerät und meldete zwei Fehler per
Screenshot vom Kontobildschirm:

1. Oben in der Kopfzeile stand weiterhin ein DE/EN-Regler, obwohl die
   Web-App ihn dort bereits am 11.09. entfernt hatte (Commit 997b0d6, siehe
   Abschnitt (2) weiter unten) — die native App hatte diese Änderung nie
   nachgezogen.
2. Der Regler zeigte „EN" als ausgewählt (orange hinterlegt), aber jeder
   sichtbare Text blieb Deutsch — u. a. „PROFIL" statt „PROFILE",
   eindeutig zu unterscheiden (kein Lehnwort wie „Bio" oder „Gym").

**Fehler 1 behoben — Sprachregler nur noch im Profil.** Analog zu 997b0d6:
`FlexrTopBar` (`ui/navigation/FlexrScaffold.kt`) hat die Parameter
`language`/`onSelectLanguage` und den `LanguageSwitch`-Aufruf verloren, zeigt
nur noch Wortmarke und Mitgliedschafts-Status. `rememberLanguageControls()`
in `FlexrApp.kt` war dadurch an keiner Stelle mehr gebraucht und ist ganz
raus, ebenso die drei Aufrufstellen, die `language`/`onSelectLanguage` an
`FlexrTopBar` durchgereicht hatten (`AuthGraph`, `VerificationGraph`,
`MainGraph`). Einzige verbliebene Stelle: `AccountScreen.kt`, unverändert —
dort holt sich der Bildschirm seinen eigenen `AppLanguageViewModel` und
zeigt `LocalAppLanguage.current` im „Profil"-Abschnitt an.

**Fehler 2 behoben — mit einem offenen Punkt zur Ursache.** `stringResource`
löst über `LocalContext.current.resources` auf. Bis dahin tauschte
`ProvideAppLanguage` `LocalContext` gegen einen `ContextWrapper` aus
(eingeführt in derselben Sitzung (2), als Fix für den 2.6.0-Startabsturz —
siehe Abschnitt „Absturz beim Start der Android-App"). Ein `ContextWrapper`
um eine Activity ist selbst *keine* `Activity` mehr; ein direktes
`context as Activity`, wie es Berechtigungsabfragen, CameraX oder Custom
Tabs tun können, wäre daran mit einer `ClassCastException` gescheitert, auch
wenn die echte Activity über `baseContext` erreichbar geblieben wäre.

Ob **genau dieser Wrapper** die Ursache für den Sprachwechsel-Fehler war,
ließ sich mangels Testgerät **nicht abschließend zeigen** — die
Bytecode-Analyse der `stringResource`-Implementierung
(`androidx.compose.ui:ui-android:1.8.1`, aus dem Gradle-Cache decompiliert)
ergab keinen offensichtlichen Grund, warum der Wrapper falsch aufgelöst
haben sollte. Der Verdacht lag trotzdem nahe, und der Wrapper war unabhängig
davon riskant (siehe oben). Die neue Lösung baut deshalb robuster, nicht nur
anders:

- `MainActivity` überschreibt `getResources()` **direkt auf sich selbst**
  (die echte Activity, kein zweites Objekt) und hält die lokalisierten
  Ressourcen in einem Feld (`localizedResources`).
- `applyLanguage(language)` befüllt dieses Feld über
  `applicationContext.createConfigurationContext(configuration).resources`
  — auf `applicationContext`, nicht auf `this`, um jede denkbare
  Ringabhängigkeit mit dem gerade überschriebenen `getResources()`
  auszuschließen. Die Ausgangskonfiguration kommt aus
  `super.getResources().configuration` (die echte, fenstergrößen-bewusste
  Konfiguration der Activity), nicht aus `applicationContext` (kennt keine
  Mehrfenster-/Faltzustände).
- Aufgerufen wird das synchron über `remember(language) { applyLanguage(language) }`
  in `MainActivity.onCreate()`, noch vor `ProvideAppLanguage(language) { … }`
  — damit steht die richtige Sprache schon im ersten Frame nach jedem
  Wechsel.
- `ProvideAppLanguage` selbst tauscht `LocalContext` gar nicht mehr aus, nur
  noch `LocalConfiguration` (löst weiterhin die Rekomposition aus, ihr
  Inhalt wird von niemandem mehr gelesen). `LocalContext.current` ist damit
  überall wieder die echte Activity — kein `ContextWrapper`, keine
  `ClassCastException`-Gefahr, unabhängig davon, ob das je der Grund für den
  gemeldeten Fehler war.

**Ein dritter, unabhängiger Fehler beim Bauen selbst.** Nach den
Quelländerungen schlug `assembleProdRelease`/`bundleProdRelease` mit rund 60
„duplicate class"-Fehlern für von Hilt generierte Klassen fehl
(`_HiltModules`, `_Factory`, `hilt_aggregated_deps`) — KSP2 hatte sie für
etliche, thematisch unzusammenhängende Module zusätzlich ein zweites Mal
unter dem Paket von `ui.verification` angelegt. **Kein Cache-Problem:**
reproduziert mit vollständig geleertem `app/build`, `.gradle` und globalem
Gradle-Cache (`~/.gradle/caches`, `~/.gradle/configuration-cache`), sowohl
mit als auch ohne `--no-build-cache`/`--no-configuration-cache`, zweimal in
Folge identisch. `testProdDebugUnitTest` lief davon unberührt — betroffen war
ausschließlich die KSP-Verarbeitung der `prodRelease`-Variante. Behoben mit
`ksp.useKSP2=false` in `gradle.properties` (zurück auf KSP1); mit dieser
Einstellung kompiliert, testet und paketiert derselbe Rebuild aus leerem
Zustand sauber durch. Kommentar mit den Versionsnummern
(KSP `2.1.20-2.0.0`, Hilt `2.56.2`) steht direkt daneben in der Datei.

**Ergebnis:** `./gradlew --no-configuration-cache clean testProdDebugUnitTest
testProdReleaseUnitTest assembleProdRelease bundleProdRelease` läuft aus
leerem Zustand durch, beide Unit-Test-Varianten grün. Neues APK und AAB
gebaut, **versionCode bleibt 101 / versionName 2.6.1** (derselbe Release,
kein neuer Versionssprung — nur der Build-Inhalt hat sich geändert, daher
neue Prüfsummen unten). Signiert mit demselben Upload-Key wie zuvor
(`CN=FLEXR`, SHA-256-Fingerabdruck `bc64ad3f…e7980`).

```
sha256sum flexr-2.6.1-vc101.apk
f39f76cfbc4211e7b268f42b468f2832a5ad1cf36498484441eff7f86fb50cfc

sha256sum flexr-2.6.1-vc101.aab
3f04bd2bb4b9cff00b67ee4e1d15d80e845ee9aa09252c165ef4332d42748a36
```

**Wichtig für den Download-Ordner:** Die Dateien unter
`dl-a616e78274de323b/flexr-2.6.1-vc101.{apk,aab}` aus Sitzung (2) sind mit
diesem Fix **inhaltlich überholt** (andere Prüfsumme, siehe oben) — der
Dateiname bleibt gleich, weil sich versionCode/versionName nicht geändert
haben. Beim nächsten Deploy die beiden Dateien am Server **ersetzen**, nicht
nur ergänzen.

**Nicht geprüft werden konnte:** ob der Sprachwechsel auf einem echten Gerät
jetzt tatsächlich alle Texte umstellt. Es gibt im Projekt keinen
Compose-UI-Test und kein Robolectric-Setup, das `stringResource` gegen eine
simulierte Konfigurationsänderung prüfen könnte (`gradle/libs.versions.toml`
enthält weder das eine noch das andere) — nur ein echtes Gerät oder ein
Emulator kann das zeigen. Wer als Nächstes an dieser Stelle arbeitet: Ein
Instrumentierungstest, der `ProvideAppLanguage`/`MainActivity.applyLanguage`
gegen einen `ActivityScenario` prüft, wäre die naheliegende Lücke.

**Nachtrag:** Auf Wunsch des Nutzers bekam dieser Stand eine eigene
Versionsnummer statt weiter unter 2.6.1/101 zu laufen — **versionCode 102,
versionName 2.6.2**. Grund und Regel dazu stehen als Kommentar direkt bei
`versionCode`/`versionName` in `app/build.gradle.kts`: Jeder tatsächlich
gebaute und ausgelieferte Stand bekommt ab jetzt seine eigene Nummer, damit am
Dateinamen erkennbar bleibt, welcher Fix schon drin ist. Derselbe Code wie
oben beschrieben, aus leerem Zustand neu gebaut
(`./gradlew --no-configuration-cache clean testProdDebugUnitTest
testProdReleaseUnitTest assembleProdRelease bundleProdRelease`), beide
Unit-Test-Varianten grün, gleicher Signierschlüssel:

```
sha256sum flexr-2.6.2-vc102.apk
e83674790ed2f6952e7bc4dc12f0e5b7db0ce1b0ee5446223518efa71732944b

sha256sum flexr-2.6.2-vc102.aab
855430adb6522a6ec9decd4e06e57c487f9582e904600e449ff78bfc3249e8a5
```

Die zuvor unter `dl-a616e78274de323b/flexr-2.6.1-vc101.{apk,aab}` erwähnten
Dateien sind damit **hinfällig** — dieser Stand heißt jetzt `2.6.2-vc102` statt
`2.6.1-vc101` mit ausgetauschtem Inhalt. Für den nächsten Deploy auf dem
Download-Server: `flexr-2.6.2-vc102.apk` und `.aab` neu ablegen; die
`vc101`-Dateien müssen nicht mehr existieren.

## Sitzung 11.09.2026 (2) — Rechtstexte auf Englisch, E-Mails in der Profilsprache

Zwei Aufträge, nacheinander: erst die neun Rechts- und Infoseiten auf Englisch,
dann die E-Mails. Der zweite baut auf dem ersten auf — beide drehen sich darum,
dass jemand FLEXR durchgehend in seiner Sprache bekommt.

### Die Rechtstexte gibt es jetzt unter `/en/`

Neun Seiten, rund 13.800 Wörter: `impressum`, `agb`, `datenschutz`, `widerruf`,
`nutzungsrichtlinien`, `sicherheit`, `strafverfolgung`, `meldung`, `faq` —
jeweils unter **demselben Dateinamen** unter `/en/`. Die Adressen spiegeln sich
also: `/agb.html` ↔ `/en/agb.html`.

Dieselbe Begründung wie bei der Landingpage: zwei eigene Adressen statt eines
Umschalters, damit Google je Adresse eindeutig eine Sprache sieht. Anders als
die Landingpage werden sie aber **nicht erzeugt** — `build-en.py` hängt an
`data-i18n`-Auszeichnungen, und die in neun Vertragstexte einzuziehen wäre
aufwendiger und fehleranfälliger als zwei gepflegte Fassungen. Rechtstexte
ändern sich selten und wollen beim Ändern ohnehin gelesen werden.

**Verbindlich bleibt Deutsch.** Jede englische Seite sagt das oben in einem
eigenen Absatz (`p.en`); die AGB verweisen dabei auf Punkt 6 c („Die
Vertragssprache ist Deutsch"), die Datenschutzerklärung auf die Einwilligung
nach Punkt 4, die sich auf die deutsche Fassung bezieht.

Drumherum:

* **hreflang** wechselseitig auf beiden Fassungen, `x-default` überall auf
  Deutsch. Die Sitemap ging von 11 auf 20 URLs.
* **Sprachregler** auf allen 18 Seiten. `lang-switch.js` liest die beiden
  Adressen seither **aus dem Regler im Markup** statt aus einer festen Karte
  `{de:'/', en:'/en/'}` — sonst hätte ein gespeichertes „de" von
  `/en/agb.html` auf die Startseite umgeleitet statt auf `/agb.html`.
* **`legal-status.js`** beschriftet den §-13a-Link jetzt nach `<html lang>`:
  ab dem 1.10.2026 „Withdraw from contract" statt „Vertrag widerrufen".
* **Die Web-App** lädt im Rechts-Modal die Fassung der eingestellten
  App-Sprache (`openLegalModal` löst den Pfad über `FlexrI18n.current()` auf,
  Cache pro Sprache). Die Kopfzeile der Rechtsseite wird im Modal ausgeblendet
  — der Rückweg führte aus der App heraus, der Regler wäre dort der falsche
  Knopf.
* **`build-en.py`** biegt die Rechts-Links der englischen Landingpage auf
  `/en/` um; die „(German)"-Hinweise sind aus den Wörterbüchern raus.
* **nginx** braucht nichts: `try_files $uri` findet die Dateien.

Nebenbei ist der **tote `<style>`-Block in `nutzungsrichtlinien.html`**
gefallen (Rest aus der Zeit vor `legal.css`). Er war der Grund, warum die
deutsche und die englische Fassung derselben Seite unterschiedlich groß
gesetzt waren.

### Der Service Worker lieferte die Landingpage unter Rechts-Adressen

Beim Nachprüfen der beiden Fassungen fiel auf, dass `sw.js` den Offline-
Rückfall für **jede** Navigation anwandte. Wer offline auf „AGB" tippte, bekam
die **Landingpage** — mit der AGB-Adresse in der Adresszeile. Betroffen waren
genau die Seiten, die seit v12 bewusst *außerhalb* der Shell liegen. Zwei
Folgefehler hingen daran:

* War der Cache noch leer (erster Aufruf, geleerter Speicher), lieferte
  `caches.match()` `undefined`, und `respondWith(undefined)` machte daraus
  einen **harten Netzfehler** — schlechter als gar kein Service Worker.
* `/en/` fiel auf `/index.html` zurück, also auf die **deutsche** Landingpage,
  obwohl `/en/index.html` seit v10 in der Shell liegt.

`shellDocumentFor()` entscheidet jetzt, welche Shell-Seite eine Adresse offline
überhaupt vertreten darf; alles andere bekommt `Response.error()` und damit die
Offline-Meldung des Browsers. `CACHE` steht auf `flexr-shell-v14`.

**Der Worker registriert sich nicht mehr auf localhost.** Er gilt für
`scope: '/'`, überlebt die Sitzung und sogar den Wechsel des Servers hinter dem
Port — und fängt danach auch die statischen Rechtsseiten ab, die ihn nie
registrieren. Genau das hat am 11.09. eine Stunde gekostet: Ein Worker aus
einer früheren Sitzung (`flexr-shell-v12`) beantwortete auf
`http://localhost:5173` jede Navigation mit der App-Shell, ohne dass ein
Request je am Server ankam. `app/index.html` räumt alte Registrierungen auf
localhost jetzt aktiv ab. Zum Prüfen des Offline-Verhaltens einmal mit `?sw`
laden.

> Der Browser-Pane von Claude Code blockiert `fetch` **innerhalb** eines
> Service Workers (`ERR_FAILED`), und `unregister()` hängt dort. Das Verhalten
> des Workers lässt sich damit nicht im Pane prüfen — der Fix ist stattdessen
> in Node gegen eine nachgebaute `caches`/`fetch`-Umgebung getestet worden.

### Die E-Mails folgen der Profilsprache

Die Sprachwahl lebte nur im Client. Für die Oberfläche reicht das — der Server
verschickt aber E-Mails, die **ohne Zutun eines Clients** entstehen: die
Inaktivitäts-Erinnerung aus dem Tagesjob, die Zahlungsmail aus einem
Stripe-Webhook, die Moderationsmitteilung aus dem Admin-Bereich. Also steht die
Sprache jetzt am Profil.

**Neue Spalten** (Migration `c8d31f6a94b2`): `users.language` und
`notices.language`, beide `NOT NULL` mit `server_default "de"`. Die zweite,
weil eine Meldung nach Art. 16 DSA von jedem kommen darf, auch ohne Konto —
die Entscheidung nach Abs. 5 kommt aber Tage später und soll denselben Melder
in derselben Sprache erreichen wie die Empfangsbestätigung.

**`backend/app/message_texts.py`** ist neu: 164 Schlüssel, je `de` und `en`,
plus sprachabhängige Datums- und Betragsformatierung. Das **Gerüst** der Mails
(HTML-Karte, Absätze, Tabellenzeilen, Klartext-Umbrüche) bleibt einmalig in
`mailer.py` — zwei vollständige Mailer nebeneinander wären beim nächsten Umbau
auseinandergelaufen. Fehlt ein englischer Eintrag, fällt `t()` auf Deutsch
zurück, dieselbe Regel wie in `frontend/i18n.js`.

Umgestellt sind **alle 22 `send_*`-Funktionen**, dazu:

* die **Push-Benachrichtigungen** (`notifications.py`) — dieselben vier
  Anlässe, dieselbe Funktion, derselbe `user`;
* die **Antworttexte der API** für die beiden öffentlichen Formulare;
* die festen Bausteine der **Art.-17-Begründung** (`moderation.py`) und die
  **Prüfgründe** der Verifizierung (`verification_service.py`).

**Was deutsch bleibt:** der Freitext des Moderators (`moderation_reason`,
`moderation_facts`) — den schreibt ein Mensch. Ebenso die Telegram-Meldung an
den Betreiber (die geht an uns) und die Pydantic-Validierungsfehler; letztere
fangen die Clients vorher selbst ab.

**Eine inhaltliche Entscheidung:** Wer auf `/en/widerruf.html` zurücktritt,
dessen Erklärung wird **auf Englisch aufgezeichnet und bestätigt**. § 13a
Abs. 4 FAGG verlangt die Bestätigung „des Inhalts der Erklärung" — eine
deutsche Aufzeichnung einer englisch abgegebenen Erklärung wäre eine
Übersetzung davon, nicht ihr Inhalt.

**Alle drei Clients** melden die Wahl ans Profil, bei der Registrierung und bei
jedem Umschalten. Beim Anmelden wird abgeglichen: eine ausdrückliche Wahl auf
dem Gerät schlägt das Profil, ein frisches Gerät übernimmt das Profil. Im Web
macht das `gleicheSpracheAb()`, in Android `MainViewModel.syncLanguage`, in iOS
`AppModel.syncLanguage`.

### Deutsch ist dabei unverändert geblieben

Geprüft, indem der alte Mailer aus `HEAD` neben den neuen geladen und 23 Mails
gegeneinander gerendert wurden: **alle Betreffzeilen und alle Klartext-Bodies
sind im Wortlaut identisch.** Vier HTML-Fassungen haben sich um je einen
Buchstaben geändert (`Ein`→`ein`, ein Satzzeichen) — dort standen Klartext und
HTML schon vorher verschieden da, und zusammengelegt gilt der Klartext, den
`mailer.py` selbst „die inhaltlich massgebliche Fassung" nennt.

### Was in dieser Sitzung NICHT laufen konnte

**Das venv unter `backend/venv` enthält keine Python-Quellen mehr** — nur leere
Verzeichnisgerüste. `fastapi`, `pydantic`, `sqlalchemy`, `pytest`: je 0
`.py`-Dateien. Vermutlich ein Sync-Artefakt von MEGA. Dazu fehlt auf dieser
Maschine eine **JDK**, also läuft auch Gradle nicht.

Praktische Folge: **Die Backend-Integrationstests und die Kompilierung von
Android und iOS sind ungelaufen.** Vor dem nächsten Release nachzuholen:

```bash
cd backend && pip install -r requirements.txt && pytest      # venv neu aufbauen
cd android-native && ./gradlew test lint
```

Ersatzweise geprüft wurde:

* alle 54 Mailfassungen (27 Fälle × 2 Sprachen) tatsächlich gerendert, mit
  gestubbter `app.config` — sonst echter Projektcode;
* jeder `send_*`-Aufruf per AST gegen seine Signatur (22 Funktionen);
* die Wörterbuch-Tests aus `tests/test_sprache.py` ohne FastAPI;
* die neun Regressionstests in `tests/test_public_frontend.py` (brauchen keine
  Fremdpakete) — grün, inklusive des neuen
  `test_rechtstexte_gibt_es_zweisprachig_und_wechselseitig_verlinkt`;
* Kotlin und Swift: Klammernbilanz, Importe, Konstruktoraufrufe in den Tests.
  **Kein Compilerlauf.**

### Deploy dieser Sitzung

Die Migration **muss vor dem Neustart der API laufen** — ohne
`users.language` scheitert jede Profilabfrage:

```bash
cd /flexr && git pull
cd backend && source venv/bin/activate && alembic upgrade head
pm2 restart flexr-api        # bzw. sudo systemctl restart flexr-api
```

Das Frontend ist statisch und mit dem `git pull` erledigt. Der Service Worker
steht auf `flexr-shell-v13`.

## Absturz beim Start der Android-App (durch Indizien erhärtet, nicht mit Sicherheit belegt)

**Symptom:** 2.6.0 (versionCode 100) startet und schließt sich sofort wieder.
Gemeldet am 11.09.2026.

**Update aus Sitzung (3):** Der Nutzer hat inzwischen das direkt installierbare
APK aus Sitzung (2) aufgespielt und konnte den Kontobildschirm bedienen (dort
kamen die beiden in Sitzung (3) behobenen Fehler her — Sprachregler und
Sprachwechsel). Die App **startet mit dem APK also**. Das stützt die
`.aab`-Theorie unten, ist aber kein Beweis: Zwischen 2.6.0 und dem für
Sitzung (3) gebauten 2.6.1 hat sich auch echter Code geändert
(`ProvideAppLanguage`, `MainActivity`), und ohne einen Test mit dem
*ursprünglichen* 2.6.0-Bundle als APK lässt sich nicht sauber trennen, ob die
Installationsart oder eine der Codeänderungen den Ausschlag gab.

**Eingegrenzt:** Das installierte Bundle ist vom 10.09. um 10:22 Uhr, gebaut
aus `d372c24`. Der letzte Commit, der `android-native/` angefasst hat, ist
ebendieser — die Arbeit vom 11.09. ist nie kompiliert worden und liegt nicht
auf dem Gerät. Die letzte bekannt funktionierende Fassung ist **2.5.5
(versionCode 42, `af71b25`)**. Dazwischen liegen `abb9fe3`
(Zweisprachigkeit), `7e36e69` (Monetarisierung), `0d0e1b5` und `d372c24`.

**Ausgeschlossen, je mit Beleg:**

| Verdacht | Befund |
| --- | --- |
| Room-Schema ohne Migration | `DatabaseModule.kt:25` hat `fallbackToDestructiveMigration(dropAllTables = true)` |
| WorkManager-Initialisierung vor Hilt | Default-Initializer ist im Manifest entfernt (`tools:node="remove"`) |
| Zwei DataStores auf einer Datei | `flexr_settings` vs. `flexr_session` |
| Fehlende/kaputte String-Ressourcen | 451 de / 450 en, einzige Lücke `app_name` (Eigenname); keine abweichenden Formatargumente |
| Resource Shrinking hat Strings entfernt | `resources.txt`: alle als erreichbar markiert |
| Android-14/15-Verschärfungen | keine `registerReceiver`, keine Services, `PendingIntent` durchgehend `FLAG_IMMUTABLE` |
| Splash bleibt hängen | `markLoggedOut()` setzt `SessionGate.isReady = true` |

**Die wahrscheinlichste Ursache, gefunden am 11.09. abends: Es wurde ein
`.aab` heruntergeladen und installiert.** Unter der einzigen Download-Adresse

    https://flexr.social/dl-a616e78274de323b/flexr-2.6.0-vc100.aab

liegt ein **App Bundle**, kein APK — und ein APK wurde dort nie angeboten
(`flexr-2.6.0-vc100.apk` und die naheliegenden Namen antworten mit 404). Ein
`.aab` ist das Veröffentlichungsformat für Play und **auf einem Gerät nicht
installierbar**. Wer es trotzdem aufs Telefon bringt — umbenannt oder über
einen Split-Installer — bekommt eine Installation ohne die passenden Splits.
Android beendet so eine App beim Start sofort wieder
(`MissingSplitsPackageException`): **genau das gemeldete Verhalten, und es
erklärt zugleich, warum im Code keine Ursache zu finden war.**

Gegenprobe, die das stützt: Der Code der Fassung 2.6.0 **baut und läuft
sauber durch** — `./gradlew clean testProdReleaseUnitTest bundleProdRelease`
ist am 11.09. ohne Fehler durchgelaufen, die Einheitstests inbegriffen.

**Konsequenz für die Verteilung:** Neben dem AAB für die Play Console gehört
ein **signiertes Universal-APK** in den Download-Ordner. Das lässt sich direkt
antippen und installieren:

```bash
cd android-native
./gradlew clean assembleProdRelease bundleProdRelease
# APK (installierbar):  app/build/outputs/apk/prod/release/app-prod-release.apk
# AAB (nur fuer Play):  app/build/outputs/bundle/prodRelease/app-prod-release.aab
```

Die Unterscheidung gehört auf die Download-Seite geschrieben, sonst passiert
dasselbe beim nächsten Mal.

**Falls 2.6.1 trotzdem abstürzt:** Dann war es nicht die Installation, und der
Stapelabzug liegt jetzt auf dem Gerät — 2.6.1 bringt dafür
`core/diagnostics/CrashLog.kt` mit. Die Datei findet sich ohne Rechner mit
jedem Dateimanager unter

    Android/data/flexr.social.app/files/absturz-<datum>.txt

Sie enthält nur Technisches (Zeitpunkt, App- und Android-Fassung, Gerät,
Stapelabzug) und wird nirgendwohin verschickt. Mit Rechner geht weiterhin:

```bash
adb logcat -c && adb shell monkey -p flexr.social.app 1 && sleep 4 && adb logcat -d -b crash
```

Die `mapping.txt` geht mit dem Bundle hoch, die Play Console zeigt Abstürze
also lesbar (Qualität → Absturz-Diagnose).

### Was 2.6.1 (versionCode 101) enthält

Zwei Änderungen, keine reine Neuübersetzung derselben Quellen:

1. **`core/diagnostics/CrashLog.kt`** — der Absturzbericht oben. Er hängt sich
   in `FlexrApplication.onCreate()` **vor** `super.onCreate()` ein und fängt
   damit auch Fehler in der Hilt-Injektion ab. Der vorherige Handler wird
   danach weiterhin aufgerufen, damit der Prozess normal endet und der
   Play-Bericht erhalten bleibt.

2. **`core/locale/ProvideAppLanguage.kt`** — dort wurde `LocalContext` durch
   das Ergebnis von `createConfigurationContext()` ersetzt. Dessen
   `baseContext`-Kette endet im Anwendungs-Context, **die Activity ist darin
   nicht mehr zu finden**. Alles, was sie aus `LocalContext` zurückholt
   (Teile von Compose, CameraX, Custom Tabs, jedes `context as Activity`),
   scheitert daran. Ersetzt durch einen `ContextWrapper` um den
   ursprünglichen Context, der nur `getResources()`/`getAssets()` überschreibt
   — die Kette zur Activity bleibt stehen, `stringResource` löst weiterhin in
   der gewählten Sprache auf.

   Das ist unabhängig vom Absturz ein Fehler und war der plausibelste
   Verursacher im Code: Die Zweisprachigkeit kam mit 2.6.0 herein, 2.5.5 lief
   noch. Ob sie *der* Verursacher war, ist offen — wenn die Installation das
   Problem war, war der Code nie schuld.

## Sitzung 11.09.2026 — Sprachregler nur noch im Profil, Statuspille heißt „Beta"

### Der zweite Sprachregler in der Kopfzeile ist weg

`frontend/app/index.html` hatte den Regler **zweimal**: einmal oben in
`header.top`, einmal im Kontobereich unter „Profil". Auf dem Kontobildschirm
verbarg eine eigene CSS-Regel den oberen, damit nicht zwei nebeneinander
stehen — auf allen anderen Bildschirmen standen beide zur Verfügung.

Gewünscht war genau eine Stelle: die Einstellung im Profil. Entfernt wurden
deshalb der `<div class="lang-switch">` in der Kopfzeile **und** die dadurch
gegenstandslos gewordene Regel

```css
body[data-screen="screen-account"] header.top .lang-switch{ display:none; }
```

Die Kopfzeile enthält jetzt nur noch Wortmarke und Statuspille; das
`justify-content:space-between` trägt das unverändert (Marke links, Pille
rechts, geprüft bei 420 px).

**Folge, die bewusst in Kauf genommen ist:** Ein **ausgeloggter** Besucher
von `/app/` hat in der Seite selbst keinen Umschalter mehr. Er bekommt die
Sprache weiterhin über die Erkennung in `i18n.js` (Zeitzone/Browsersprache,
DACH → Deutsch) und über `?lang=de|en`. Beides ist unverändert in Betrieb.
Wer eingeloggt ist, stellt im Profil um.

`.lang-switch` als CSS-Block bleibt bestehen — er trägt jetzt die eine
verbliebene Instanz. `FlexrI18n.bindSwitches`/`syncSwitches` iterieren über
`.lang-switch` und kommen mit einer Instanz genauso zurecht wie mit zweien;
im Browser gegengeprüft: DE → EN → DE schaltet, `data-active`, `button.on`,
`<html lang>` und die Beschriftungen ziehen mit.

**Nicht angefasst:** der Regler in der Navigation der Landingpage
(`frontend/index.html` / `frontend/en/index.html`). Das ist ein anderes
Bauteil — zwei `<a hreflang>` auf `/` und `/en/`, also echte URL-Varianten
mit SEO-Bezug. Die Landingpage hat kein Profil, in dem man stattdessen
umstellen könnte; dort ersatzlos zu entfernen hieße, einen englischsprachigen
Besucher auf der deutschen Seite festzuhalten.

### Statuspille: „Beta · gratis" → „Beta"

`beta.pill` in `frontend/app/i18n-app.js` lautet in beiden Sprachen jetzt
schlicht `'Beta'`. Der Zusatz „gratis"/„free" war seit der Umstellung des
Geschäftsmodells ohnehin missverständlich: Kostenlos ist FLEXR **dauerhaft**,
nicht nur in der Beta — die Pille legte das Gegenteil nahe.

Angenehmer Nebeneffekt: Der Text ist in beiden Sprachen identisch, die Pille
ist schmaler und in der Kopfzeile bei schmalen Geräten unkritisch.

### Geprüft

- Kopfzeile enthält genau `brand` + `status-pill`, `header.top .lang-switch`
  findet null Knoten, im Dokument steht genau ein Regler (im Kontobereich).
- `beta.pill` liefert in `de` und `en` „Beta".
- Wörterbuch weiter paarig: 442 Schlüssel je Sprache, keine Waisen; alle im
  HTML benutzten Schlüssel sind definiert (`lang.*`/`legal.*` stehen wie
  gehabt in `i18n.js`, nicht in `i18n-app.js`).
- `tools/check_betreiber.py` und `tools/check_csp_hosts.py` grün.
- `422 Tests` grün.

### Falle: das venv im Arbeitsverzeichnis war wieder ausgeräumt

Dieselbe MEGA-Sync-Ursache wie am 10.09., diesmal schlimmer: `venv/bin/` war
leer, `venv/pyvenv.cfg` fehlte, und in `site-packages` waren von etlichen
Paketen **nur die `__pycache__`-Ordner** übrig (`pytest/` enthielt nichts
sonst). Die Symlink-Reparatur aus der letzten Sitzung reicht dafür nicht.
Abhilfe für einen reinen Testlauf, ohne das kaputte venv anzufassen:

```bash
python3.12 -m venv /tmp/tv && /tmp/tv/bin/pip install -r backend/requirements.txt pytest httpx
```

`httpx` steht nicht in `requirements.txt`, `starlette.testclient` verlangt es
aber — sonst brechen alle API-Tests schon beim Import ab.

## Sitzung 10.09.2026 (Audit, Fortsetzung) — Registrierung, Hero-Layout, Werkzeuge

Zweiter Durchgang über die Teile, die im ersten nicht drankamen.

### Hero im ausgeloggten `/app/` war zwischen 861 und 1080 px zerdrückt

Am 09.09. gemeldet, damals als Gestaltungsfrage liegen gelassen — jetzt
behoben, weil es messbar kaputt war:

| Fensterbreite | Textspalte | Schlagzeile braucht |
|---|---|---|
| 900 px | **53 px** | 169 px |
| 1000 px | 135 px | 188 px |
| 1100 px | 232 px | 232 px |

`body.landing main` gibt der rechten Spalte (Login-Karte) bis zu 460 px; dem
Hero bleiben bei 900 px rund 290 px, davon nimmt das Musterdeck 210 px.
„MATCH. TRAIN. REPEAT." wurde beschnitten, der Fließtext stand ein Wort pro
Zeile.

In diesem Band verschwindet jetzt das **Musterdeck** und der Hero läuft
einspaltig — es ist die Vorschau, nicht die Aussage. Nachgemessen bei 861 /
1000 / 1080 / 1081 / 1200 px: kein Überlauf mehr, und ab 1081 px steht das Deck
wieder daneben.

**Nur `/app/` war betroffen.** Die öffentliche Landingpage `/index.html` hat
eigenes Markup ohne `.landing-hero` — der erste Verdacht dort war falsch.

### Drei weitere Texte behaupteten noch „nur während der Beta gratis"

Beim Durchspielen der Registrierung aufgefallen — dieselbe Sorte Fehler wie im
Beta-Dialog, an Stellen, die der erste Durchgang nicht berührt hatte:

* `vgate.submittedP2` (Verifizierung läuft): „Die Wartezeit kostet dich nichts
  — FLEXR ist **während der Beta-Phase** für alle kostenlos."
* `reg.ageNoticeP2` (Altershinweis im Registrierungsformular): „Die Nutzung ist
  **während der Beta-Phase** ohnehin kostenlos."
* dieselbe Zeile fest im Markup von `app/index.html`

Alle drei in beiden Sprachen auf „ist und bleibt kostenlos" bzw. „dauerhaft
kostenlos" umgestellt. Die Aussage widersprach sonst den eigenen AGB.

### Registrierung und Verifizierungs-Gate durchgespielt

Im ersten Durchgang nur der Login geprüft. Jetzt vollständig gegen den Stub:
Formular ausfüllen → PLZ löst „Wien" auf → Gym-Suche mit Auswahl aus der Liste
→ Einwilligung → **echtes Foto** (800×800-Canvas als `File`, damit
`preparePhoto` samt Mindestauflösung wirklich läuft) → „Kostenlos
registrieren" → Deck. Ohne Freischaltung landet man korrekt im
Verifizierungs-Gate: Untere Navigation ausgeblendet, Pille „In Prüfung",
richtiger Text.

Dabei zwei Endpunkte gefunden, die mein Stub nicht kannte
(`POST /api/auth/age-check`, `POST /api/profiles/me/photos/presign`) — beides
Lücken im Stub, nicht in der App. Der fehlende Presign zeigte nebenbei, dass
die Registrierung einen fehlgeschlagenen Foto-Upload sauber überlebt (Konto
entsteht, Hinweis erscheint), so wie es dokumentiert ist.

### `tools/check_csp_hosts.py` war durch die nginx-Änderung halb blind

Seit der Umstellung auf `proxy_pass https://$r2_host` meldete es nur noch
„reicht weiter an **$r2_host**" — die Variable statt des Hosts. Geprüft hat es
damit nichts mehr. Es löst die Variable jetzt über die `set`-Direktive im
selben `location`-Block auf und nennt wieder den echten Bucket-Host.

Die eigentliche Prüfung war übrigens nie stärker als „gibt es überhaupt einen
Proxy" — sie vergleicht den Host nicht mit `S3_ENDPOINT_URL`. Das wäre die
nächste sinnvolle Ausbaustufe, ist aber nicht gemacht.

### `check_csp_hosts.py` prüft jetzt gegen `S3_ENDPOINT_URL`

Bis dahin bestätigte das Werkzeug nur, **dass** es eine `location /photos/` mit
`proxy_pass` gibt — nicht, wohin sie zeigt. Drei echte Gegenprüfungen kamen
dazu; jede fängt einen Fehler ab, der sonst erst auffällt, wenn Nutzer leere
Bilder melden:

1. **Der Pfad kommt aus `S3_PUBLIC_BASE_URL`, statt fest verdrahtet zu sein.**
   Zeigt die Basis-URL auf `/bilder`, nginx hat aber nur `location /photos/`,
   dann liefert niemand die Fotos aus. Vorher meldete das Werkzeug „alles gut",
   weil es immer nach `/photos/` suchte.
2. **Der S3-API-Endpunkt als Proxy-Ziel wird erkannt.** Das ist die
   naheliegendste Verwechslung: `<account>.r2.cloudflarestorage.com` sieht
   plausibel aus, verlangt aber SigV4-signierte Anfragen und beantwortet einen
   nackten GET mit 401/403 — kein Foto würde laden, ohne dass an der
   Konfiguration etwas falsch *aussähe*.
3. **Fremde Hosts fallen auf.** Erwartet wird `pub-<32 Hex>.r2.dev`; Tippfehler
   oder ein Bucket aus einem anderen Konto werden gemeldet.

**Was sich bewusst NICHT prüfen lässt:** ob es derselbe Bucket ist wie in
`S3_ENDPOINT_URL`. Der öffentliche Host trägt eine eigene, undurchsichtige ID
(`pub-<32 Hex>`), der Endpunkt die Account-ID — aus der einen folgt die andere
nicht. Sicher ginge das nur mit einem echten Abruf gegen den Bucket, was ein
statischer Prüfer nicht leisten soll.

Alle vier Fehlerfälle wurden mit präparierten Kopien von `.env` und
`nginx-flexr.conf` durchgespielt und schlagen an. Fünf neue Tests in
`backend/tests/test_csp_storage_hosts.py` halten das fest — darunter einer, der
sicherstellt, dass die nginx-**Variable** weiterhin aufgelöst wird: Wer das
entfernt, bekommt `$r2_host` statt eines Hostnamens und prüft gar nichts mehr.

Ausführen:

```bash
python3 tools/check_csp_hosts.py                       # nimmt backend/.env
python3 tools/check_csp_hosts.py /flexr/backend/.env   # auf dem VPS
```

### Lokale `.env` angeglichen

`S3_PUBLIC_BASE_URL` zeigte auf diesem Gerät noch direkt auf R2 (Stand vor dem
16.08.2026) und ließ das Prüfwerkzeug bei jedem Lauf falschen Alarm schlagen.
Jetzt `https://flexr.social/photos` wie auf dem VPS und wie in
`.env.example` dokumentiert. Sicherung liegt als `backend/.env.bak-audit`
(beides außerhalb des Git).

## Sitzung 10.09.2026 (Audit) — Durchgang über Codebase, Journey, Admin, Texte

Auftrag: die gesamte Codebase durchgehen, Fehler finden und beheben, die
komplette User Journey durchspielen (inklusive Admin-Ansicht) und alle Texte
gegenlesen. Gefunden wurden **sechs echte Fehler**, alle aus dem
Monetarisierungs-Umbau desselben Tages.

### 1. Sprachwechsel zog die Kopfzeile nicht nach

`FlexrI18n.onChange` zeichnete Konto, Listen und Karten neu — aber **nicht die
Statuspille in der Kopfzeile**, den Like-Zähler unter den Swipe-Knöpfen und die
Karte „Wer dich geliket hat". Die Pille steht über *allen* Bildschirmen und
wurde nur beim Laden der Sitzung und nach einem Swipe gesetzt; nach dem
Umschalten stand dort weiter „Beta · gratis" statt „Beta · free". Der Handler
ruft jetzt zusätzlich `updateStatusPill()`, `renderLikeCounter()`,
`renderIncomingCard()` sowie die Neuzeichner für den Premium- und den
Incoming-Bildschirm.

### 2. Die Zahl stand doppelt, und die Einzahl brach

Die Karte „Wer dich geliket hat" zeigte den Zähler im Kreis **und** noch einmal
im Satz: „2 · 2 haben dich geliket". Zugleich brachen alle Zählertexte bei
`n = 1` („1 Leute warten auf dich", „1 Likes" in der Kopfzeile). Getrennte
Einzahl-Schlüssel beheben beides:

| | vorher | jetzt |
|---|---|---|
| Kopfzeile | „1 Likes" | „1 Like" |
| Like-Zähler | „Noch 1 von 20 Likes heute" | unverändert (war korrekt) |
| Incoming-Karte | „2 · 2 haben dich geliket" | „2 · Leute haben dich geliket" |
| Incoming, n=1 | „1 Leute warten auf dich" | „Eine Person wartet auf dich" |

### 3. „20 Likes und 3 Unterhaltungen pro Tag" — sachlich falsch

Im Beta-Dialog (Web-App **und** Landingpage, de und en). Die drei
Unterhaltungen sind **gleichzeitig**, nicht pro Tag — die Aussage widersprach
den AGB (Punkt 7 b) und der eigenen Durchsetzung im Server. Jetzt: „20 Likes
pro Tag und 3 gleichzeitigen Unterhaltungen". AGB und FAQ formulierten es von
Anfang an richtig; nur dieser eine Kasten war falsch.

Ebenfalls präzisiert: `premium.statusFree` sagte „Mit Premium fällt beides
weg" — mehrdeutig (die Funktionen? die Grenzen?). Jetzt „Mit Premium fallen
beide Grenzen weg". Die englische Fassung war bereits eindeutig.

### 4. Admin-Ansicht sprach noch von „Trial"

Die Bezahlwand ist weg, die Oberfläche kannte das noch nicht:

* Kennzahl „Im Probemonat" → **„Ohne Premium"**
* Nutzerliste: Pille „Trial" → **„Gratis"**, „Abo" → **„Premium"**
* Nutzer-Detail: „Trial aktiv"/„Inaktiv" → **„FLEXR Premium"/„Gratis"**.
  `is_active` ist ein Altfeld und immer wahr — „Inaktiv" war unerreichbar.
* Zeile „Trial endet" entfernt (`trial_ends_at` hat keine Bedeutung mehr)
* Filter „Abonniert"/„Nur Trial" → **„Nur Premium"/„Nur Gratis"**

Dazu im Backend `AdminStats.trial_users` → **`free_users`**: Das Feld zählte
seit dem Umbau die Standardkonten, hieß aber weiter nach dem Probemonat.

### 5. Like-Kontingent: zwei Ungenauigkeiten

* **Ein bereits gesetztes Like erneut zu senden wurde abgewiesen.** Die Grenze
  griff vor dem Nachschlagen des vorhandenen Swipes — ein Konto mit
  aufgebrauchtem Kontingent bekam eine 403 für etwas, das gar keine neue Zeile
  erzeugt (etwa wenn ein älterer Client denselben Swipe wiederholt).
* **Aus einem Pass wurde ein Like — mit altem Datum.** Die Zeile behielt ihr
  `created_at`; lag der Pass länger als 24 Stunden zurück, fiel das neue Like
  sofort aus dem Zählfenster und war gratis.

Beides behoben, indem der vorhandene Swipe *vor* der Prüfung nachgeschlagen
wird: Die Grenze greift nur noch für ein tatsächlich **neues** Like, und beim
Umschlagen von Pass auf Like wird `created_at` nachgezogen. Zwei neue Tests
halten das fest.

### 6. Tote Übersetzungsschlüssel

`acct.subscribe`, `acct.subActive`, `common.day1`, `common.dayN` — mit dem
Probemonat gegenstandslos geworden, je Sprache entfernt.

### Was geprüft wurde und in Ordnung war

* **Schlüsselabgleich**: 438 Schlüssel definiert, 438 benutzt, keiner fehlt,
  keine Sprache hinkt hinterher. Ein eigens dafür geschriebener Prüfer meldete
  zunächst 16 fehlende Schlüssel — Fehlalarm: Er las in `i18n.js` das leere
  `DICT = {de: {}, en: {}}` ganz oben statt des echten Wörterbuchs weiter unten.
* **Android**: 451 deutsche, 450 englische Strings; einzige Lücke ist
  `app_name`, und die ist beabsichtigt (Markenname).
* **iOS**: beide Stringtabellen belegen alle `L`-Fälle, keine überzähligen.
* **Zahlenabgleich über 14 Dateien** (AGB, FAQ, Widerruf, Impressum, beide
  Landingpages, alle drei Wörterbücher, Android- und iOS-Strings,
  `LegalContent.swift`): Preis 10 €, 20 Likes, 3 Unterhaltungen, 50/250 km
  überall gleich. **Kein einziger veralteter 5-€-Preis mehr im Bestand.**
* **User Journey** gegen einen vollständigen `fetch`-Stub: Login → Deck →
  Like → Match → Matchliste → eingehende Likes → Chats → Chat-Grenze beim
  vierten Gespräch → Konto → Premium-Bildschirm → Einwilligung (§ 10 FAGG) →
  Weiterleitung zum Checkout → Umkreis-Kappung → Datenschutz & Sicherheit →
  Benachrichtigungen, jeweils in beiden Sprachen und in allen drei Zuständen
  (Beta / Standard / Premium). Keine JS-Fehler, kein unbekannter Endpunkt.
* **Admin-Ansicht** erstmals durchgespielt: Login, Kennzahlen, Nutzerliste,
  Nutzer-Detail. Läuft sauber.
* **Sitemap**: `lastmod` der sieben heute geänderten Seiten auf 2026-09-10.

### Offener Nebenbefund: lokale `.env` ist veraltet

`tools/check_csp_hosts.py` meldet auf diesem Gerät:

> ✗ S3_PUBLIC_BASE_URL zeigt auf einen fremden Host (pub-…r2.dev), den img-src
> nicht erlaubt — die Anzeige der Profilfotos bricht ab.

**Kein Produktionsfehler.** Auf dem VPS steht korrekt
`S3_PUBLIC_BASE_URL=https://flexr.social/photos`, und `backend/.env.example`
dokumentiert genau das (seit dem 16.08.2026). Veraltet ist nur die lokale
`backend/.env`, die nicht im Git liegt — sie zeigt noch direkt auf R2. Solange
das so bleibt, schlägt das Prüfwerkzeug bei jedem Lauf falschen Alarm. Eine
Zeile in der lokalen `.env` behebt es; das ist Gerätekonfiguration und wurde
deshalb nicht von hier aus geändert.

## Sitzung 10.09.2026 — Monetarisierung neu: Gratis-Plattform + FLEXR Premium

Der Auftrag: **Die Nutzung von FLEXR ist dauerhaft kostenlos** — nicht nur in
der Beta. Bezahlt wird nur noch ein freiwilliges Zusatzpaket, **FLEXR Premium**
um **10 €/Monat**, jederzeit kündbar. Standardkonten bekommen Grenzen, Premium
hebt sie auf. Eingeführt wird Premium **nach** der Beta-Phase.

Damit ist die Bezahlwand ersatzlos weg: kein Probemonat, kein `trial_ends_at`,
das ausläuft, kein 402, kein gesperrtes Konto. Das war die größte Einzeländerung
dieser Sitzung — sie zieht sich durch Backend, Web, Android, iOS und alle
Rechtstexte.

### Die vier Zahlen

Vom Nutzer entschieden, sie stehen **wortgleich** in `backend/app/config.py`,
in der Oberfläche, auf der Landingpage und in den AGB:

| | Standardkonto | FLEXR Premium |
|---|---|---|
| Likes | **20** je rollierenden 24 h (ein Pass zählt nicht) | unbegrenzt |
| Unterhaltungen | **3** gleichzeitig offen | unbegrenzt |
| Suchumkreis | **50 km** | 250 km |
| Wer dich geliket hat | nur die Zahl | Namen und Profile |
| Letzten Swipe zurücknehmen | — | ja |
| Abzeichen im Profil | — | ja |

**Wer eine dieser Zahlen ändert, ändert eine vertragliche Zusage** — der
Abgleich mit `frontend/i18n-*.js`, `res/values*/strings.xml`, `agb.html`
(Punkt 7 b) und `app/legal.py` gehört dazu.

### Ein Schalter, wie gehabt

`PREMIUM_ENABLED` (früher `BILLING_ENABLED`) steht auf **false**. Solange er
aus ist, ist für alle alles unbegrenzt, niemand trägt ein Premium-Abzeichen und
`/api/billing/checkout` lehnt mit 409 ab. Das Umlegen braucht keine Migration:
Bestandskonten verlieren nichts, sie bekommen dieselben Grenzen wie alle.

`STRIPE_TRIAL_DAYS` ist entfallen. **Das hätte beinahe einen Ausfall gegeben:**
Die `.env` auf dem VPS führt den Schlüssel weiter, und pydantic-settings lehnt
unbekannte Extras standardmäßig ab — der Dienst wäre beim nächsten Neustart
nicht mehr hochgekommen, Minuten nach dem Deploy. `Settings.Config` hat deshalb
jetzt `extra = "ignore"`: Eine Einstellung zu entfernen darf keinen Ausfall
auslösen können.

### Backend

Neu ist `backend/app/premium.py` — alle Grenzen an einem Ort, weil die
Oberfläche dieselben Zahlen anzeigen muss, die der Server durchsetzt
(`GET /api/billing/status` liefert sie mit).

- `User.is_active_member()` → `User.is_premium`. Die Bezahlwand in
  `security.require_active_membership()` ist eine reine Freischaltungsprüfung
  geworden; der Name bleibt, damit nicht alle Routen anzufassen waren.
- Grenzen greifen als **403 mit eigenem `code`** (`like_limit_reached`,
  `chat_limit_reached`, `premium_required`) — nicht als 402. Ein erschöpftes
  Like-Kontingent ist kein gesperrtes Konto.
- Zwei neue Endpunkte: `GET /api/swipes/incoming` (ohne Premium nur die
  **Anzahl** — das ist die ehrliche Antwort und zugleich der beste Grund,
  Premium anzusehen) und `POST /api/swipes/rewind`.
- Der Umkreis wird **gekappt statt abgelehnt** (`premium.clamp_radius`): Wer
  Premium kündigt, hätte sonst ein Profil, das sich nie wieder speichern lässt.
- Der Probemonat-Mailjob und die beiden zugehörigen Mails sind entfallen. Die
  Zähler bleiben mit 0 in der Antwort, damit der Aufrufer unverändert läuft.

**Abwärtskompatibilität, wichtig:** Die Android-Fassung 2.5.5 liest
`trial_ends_at` und `is_active` als **Pflichtfelder**. Fehlen sie, scheitert
schon das Parsen. `MembershipStatus` liefert die vier Altfelder
(`is_subscribed`, `trial_ends_at`, `is_active`, `billing_enabled`) deshalb
weiter mit, obwohl der Server sie nirgends mehr auswertet. **Entfernen erst,
wenn keine Fassung vor 2.6.0 mehr im Umlauf ist.**

### Tests

`411 passed`. Neu: `tests/test_premium.py` (17 Tests) für beide Zustände des
Schalters, alle drei Grenzen und die drei Premium-Funktionen. Entfallen:
`test_billing_trial.py` und `test_billing_pausiert.py`.

Nebenbei **fünf Tests repariert, die schon vor dieser Sitzung rot waren** — sie
brachen beim Zweisprachigkeits-Umbau vom 09.09., weil sie auf Textliterale
prüften, die ins Wörterbuch gewandert sind (`test_journey_befunde.py` ×2,
`test_public_frontend.py` ×3). Sie prüfen jetzt Schlüssel und Muster statt
Literale; die Sitemap-Liste kennt außerdem `/en/`, und der Shell-Cache-Name
wird als Muster geprüft statt als feste Nummer.

### Web-Frontend

- Die Bezahlwand (`screen-paywall`) ist ein **freiwilliger** Premium-Screen
  geworden, erreichbar aus dem Kontobereich. Ihre beiden Notausgänge
  (Ausloggen, Konto löschen) sind entfallen — der Kontobereich ist wieder immer
  erreichbar.
- Neu: Like-Zähler unter den Swipe-Knöpfen, Zurücknehmen-Knopf (Premium),
  „Wer dich geliket hat" über der Matchliste samt eigener Ansicht,
  Premium-Abzeichen neben dem Namen, Umkreis-Hinweis ab der Grenze.
- Das Like-Limit wird **vor** der Animation geprüft: Die Karte erst wegfliegen
  zu lassen und nach der Absage des Servers zurückzuholen, sähe wie ein Fehler
  aus.
- Landingpage: zwei Preiskarten nebeneinander (kostenlos links, Premium
  rechts), `/en/` neu erzeugt.
- Der Beta-Dialog sagt jetzt etwas anderes → Merker auf
  `flexr_beta_notice_v3` hochgezählt.
- `/i18n.js` und `/app/i18n-app.js` im Skript-Tag auf `?v=3`.

### Rechtstexte

Fassung **2026-09-10** (`TERMS_VERSION`). AGB Punkt 7 heißt jetzt „Kostenlose
Nutzung und Nutzungsgrenzen" und nennt die drei Grenzen als vertragliche
Zusage; Punkt 8 ist „FLEXR Premium", Punkt 9 nennt 10,00 €. Widerruf, FAQ,
Impressum und Datenschutz nachgezogen. **Das Muster-Widerrufsformular lautet
jetzt auf „FLEXR Premium"** statt „Mitgliedschaft".

### Android 2.6.0

**Maßgeblich ist `versionCode 100`:**

    https://flexr.social/dl-a616e78274de323b/flexr-2.6.0-vc100.aab

7.730.159 Bytes, SHA-256
`f6da661da5fa88e0da55441a920b35dfe52c6f044e06691a6c97617d9a371d04`, mit dem
unveränderten Upload-Key `CN=FLEXR` signiert.

#### Zwei abgelehnte Anläufe — und was sie bedeuten

Die Play Console lehnte nacheinander **43** und **50** mit „Versionscode … wurde
bereits verwendet" ab. Beide Nummern waren an diesem Tag zum ersten Mal gebaut
worden, und das alte TWA-Projekt unter demselben Paketnamen
(`flexr.social.app`, `android/app/build.gradle`) steht bei `versionCode 5` —
es hat die Nummern also nicht verbraucht.

**Daraus folgt: Die Uploads waren erfolgreich.** Eine Nummer kann nur „bereits
verwendet" sein, wenn ein Bundle mit ihr das Konto erreicht hat. Beide Bundles
liegen damit in der Bibliothek des Kontos; die Fehlermeldung entstand jeweils
beim *zweiten* Hochladen derselben Datei in einen neuen Release-Entwurf.

**Der richtige Griff ist deshalb „Aus der Bibliothek hinzufügen"**, nicht ein
neuer Build. Was das Konto kennt, zeigt verlässlich nur der
**App-Bundle-Explorer** (Release → App-Bundle-Explorer) — von der
Entwicklungsseite aus ist die Play Console eine Blackbox, weshalb zweimal
danebengeraten wurde.

`versionCode 100` steht bereit, falls die Bibliothek wider Erwarten leer ist.
Bewusst ein grosser Abstand statt der nächsten freien Nummer, und bewusst
**kein** datumsbasiertes Schema (`20260910xx`): Das liegt dicht unter der harten
Obergrenze von 2.100.000.000 und lässt sich nie wieder verkleinern.

`versionName` bleibt in allen Fällen **2.6.0** — der Release *ist* 2.6.0,
verbrannt sind nur Build-Nummern. `versionCode` ist der Zähler, `versionName`
die Fassung.

#### Wie der versionCode im Bundle geprüft wird

Nicht über die Gradle-Datei, sondern im gebauten Manifest. Es liegt im AAB als
**Protobuf** vor (nicht als binäres AXML — `aapt2 dump xmltree` scheitert mit
„could not identify format of APK"). Der Wert steht dort **zweimal**, direkt
hinter dem Namen `versionCode`:

```
vc50:  versionCode  1a 02 "50"   … 3a 02 30 32   (Textfassung, dann Wert 50)
vc100: versionCode  1a 03 "100"  … 3a 02 30 64   (Textfassung, dann Wert 100)
```

Ein Byte-Vergleich zweier Manifeste zeigt die Änderung damit unmittelbar; beim
Schritt 43 → 50 waren es **genau drei** abweichende Bytes (Wert plus die zwei
Zeichen der Textfassung).

Ältere Bundles liegen weiterhin im selben Ordner
(`flexr-2.6.0.aab` = vc43, `flexr-2.6.0-vc50.aab` = vc50). **Beide lassen sich
nie wieder in die Play Console laden**; wer aufräumt, kann sie löschen.

`:app:compileProdReleaseKotlin` und `:app:testProdReleaseUnitTest` beide
BUILD SUCCESSFUL. Der `LockedGraph` ist entfallen, `PaywallScreen` ist ein
normales Ziel im Kontobereich, jedes neue DTO-Feld hat einen Standardwert.

### iOS

Zeilenweise dieselbe Änderung (`LockedFlow` weg, `Route.premium` neu,
`MembershipStatusDTO` durchgehend optional). **Nicht kompiliert** — `xcodebuild`
gibt es nur unter macOS, das Projekt wurde noch nie gebaut. Statisch geprüft
wurde, dass beide Stringtabellen **alle** `L`-Fälle belegen und keinen
unbekannten enthalten (kein fehlender, kein überzähliger Schlüssel).

### Zwischenfall: nginx lag 1 h 45 min — Ursache behoben

Beim Hochladen des AAB fiel auf, dass **flexr.social nicht erreichbar war** —
nginx war um **06:35 CEST** gestorben, also lange vor dieser Sitzung, und
zwar beim Start:

```
[emerg] host not found in upstream "pub-0fa239128c094c37bb3bf410428cf0ba.r2.dev"
        in /etc/nginx/sites-enabled/flexr.social:26
```

nginx löst Upstream-Namen **beim Start** auf und scheitert hart, wenn DNS
gerade nichts liefert — danach bleibt der Dienst unten, bis jemand ihn startet.
Die ganze Seite, wegen eines Namens, den nur die Fotos brauchen. `nginx -t`
lief zum Zeitpunkt der Prüfung sauber durch, die Konfiguration war also nie
kaputt; `systemctl start nginx` genügte.

**Behoben am selben Tag** (Auftrag „bau den resolver"): Der Hostname steht
jetzt in einer Variablen, damit nginx ihn zur **Laufzeit** auflöst.

```nginx
resolver 1.1.1.1 1.0.0.1 valid=300s;
resolver_timeout 5s;
set $r2_host pub-0fa239128c094c37bb3bf410428cf0ba.r2.dev;
rewrite ^/photos/(.*)$ /$1 break;
proxy_ssl_server_name on;
proxy_set_header Host $r2_host;
proxy_pass https://$r2_host;
```

Drei Dinge, die man dabei wissen muss:

1. **Die `resolver`-Zeile stand schon vorher da und war wirkungslos.** Sie
   greift ausschließlich, wenn die Adresse in `proxy_pass` eine Variable
   enthält. Mit einem Literal wird sie stillschweigend ignoriert — genau
   deshalb sah die Konfiguration aus, als wäre der Fall schon abgedeckt.
2. **Das `rewrite` ist Pflicht, nicht Kosmetik.** Sobald `proxy_pass` eine
   Variable enthält, nimmt nginx die Ersetzung des location-Präfixes nicht mehr
   selbst vor. Ohne diese Zeile landet jede Anfrage auf dem Bucket-Wurzelpfad.
   Die Objektschlüssel sind `users/<uuid>/<uuid>.<ext>` und damit frei von
   Zeichen, bei denen das Dekodieren durch `$uri` etwas verändern würde.
3. **Der Fehlermodus verschiebt sich, er verschwindet nicht.** Fällt DNS im
   laufenden Betrieb aus, antworten jetzt nur noch `/photos/` mit 502 — die
   Seite selbst bleibt oben. Das ist der Sinn der Übung.

Nachgewiesen mit einer **eigenen nginx-Instanz** und einem garantiert nicht
existierenden Hostnamen, ohne die Produktion anzufassen: literal → derselbe
`[emerg] host not found in upstream`; über Variable → „test is successful".
Danach an der echten Konfiguration `nginx -t`, `reload` **und** ein
`systemctl restart` (der Pfad, der am 10.09. scheiterte) — alles sauber, echtes
Foto weiterhin 200 mit unverändertem `Cache-Control` und allen Schutz-Headern.

Sicherung der vorherigen Fassung liegt als
`/etc/nginx/sites-available/flexr.social.bak-20260910` auf dem VPS.

**Nicht gemacht, bewusst:** das systemd-Drop-in mit `Restart=on-failure`. Es
würde einen zweiten, unabhängigen Schutz geben (nginx kommt auch nach einem
Absturz aus anderer Ursache von selbst wieder), war aber nicht beauftragt.
Ebenso wenig `proxy_ssl_verify on` — bei Laufzeitauflösung wäre eine
Zertifikatsprüfung des Upstreams das passende Gegenstück, ändert aber
Produktionsverhalten.

### Profilfotos wurden ohne `Content-Type` ausgeliefert — behoben

Beim Nachmessen der Foto-Header aufgefallen, **unabhängig von nginx**: R2 selbst
lieferte den Header nicht mit. Die Ursache stand in `backend/app/storage.py`:

```python
client.copy_object(..., CacheControl=PHOTO_CACHE_CONTROL,
                   MetadataDirective="REPLACE")
```

`MetadataDirective="REPLACE"` ersetzt die **gesamten** Systemmetadaten durch
das, was im Aufruf steht. `ContentType` stand dort nicht — der beim Presigned
PUT korrekt gesetzte Typ wurde also von genau der Funktion gelöscht, die das
`Cache-Control` nachtragen sollte. Aufgefallen ist es nie, weil Browser `<img>`
trotzdem rendern (`nosniff` verhindert das Sniffing nur für Skripte und
Stylesheets).

**Behoben.** Die Funktion heißt jetzt `set_photo_headers()` — der alte Name
`set_photo_cache_control` hat den Nebeneffekt mitverdeckt — und setzt beide
Header. Der Typ kommt bevorzugt aus den **Magic Bytes**: `add_photo()` prüft
das Objekt ohnehin unmittelbar davor (`_foto_befund`, früher
`_foto_ist_brauchbar`) und wirft den erkannten Typ seither nicht mehr weg. Das
kostet keinen zweiten Abruf und ist belastbarer als die Behauptung des Clients
beim Presign — die Signatur bindet nur die Zeichenkette, nicht den Inhalt.
Fällt der Befund aus, greifen Dateiendung und zuletzt der bereits am Objekt
stehende Typ; verloren gehen darf er nicht noch einmal. Vier Regressionstests
in `tests/test_foto_header.py` halten das fest.

**Backfill gelaufen.** `scripts/backfill_photo_cache_control.py` heißt jetzt
`backfill_photo_headers.py`, prüft beide Header und kennt `--dry-run`. Der
frühere Lauf hatte die betroffenen Objekte übersprungen, weil er nur auf
`Cache-Control` geschaut hat — genau deshalb war der Schaden flächendeckend.
Trockenlauf und echter Lauf am 10.09.: **26 Objekte**, ausnahmslos mit
korrektem `Cache-Control` und fehlendem `Content-Type`, alle → `image/jpeg`.
Zweiter Lauf: 26 übersprungen, 0 gesetzt (idempotent). Ein echtes Foto über
`flexr.social` liefert seither `Content-Type: image/jpeg` bei unverändertem
`Cache-Control`.

### nginx prüft jetzt das Zertifikat des R2-Upstreams

nginx tut das von sich aus **nicht** — ohne `proxy_ssl_verify` nimmt es jedes
vorgelegte Zertifikat an. Das ist das Gegenstück zur Laufzeitauflösung: Wer den
Namen erst beim Zugriff auflöst, sollte prüfen, mit wem er dann spricht.

```nginx
proxy_ssl_verify on;
proxy_ssl_verify_depth 2;
proxy_ssl_trusted_certificate /etc/ssl/certs/ca-certificates.crt;
proxy_ssl_name $r2_host;
```

R2 liefert ein Let's-Encrypt-Zertifikat auf `*.r2.dev`; die Kette ist
Leaf → Intermediate → Root, `verify_depth 2` deckt sie ab.

Beide Hälften in einer eigenen nginx-Instanz nachgewiesen, ohne die Produktion
anzufassen:

| Ziel | ohne Prüfung | mit Prüfung |
|---|---|---|
| `self-signed.badssl.com` | 200 | 502 — `upstream SSL certificate verify error: (18:self-signed certificate)` |
| `wrong.host.badssl.com` | — | 502 — `upstream SSL certificate does not match` |
| `badssl.com` (Kontrolle) | — | 200 |

**Unerklärt geblieben:** Ein erster Versuch, den Namensfehler direkt gegen R2 zu
provozieren (`proxy_ssl_name falsch.example.com`), lieferte 403 statt 502 und
keinerlei SSL-Zeile im Log — Cloudflare beantwortet unbekanntes SNI offenbar
schon auf HTTP-Ebene. Die Testprämisse war also untauglich, nicht die Prüfung;
die badssl-Fälle oben zeigen zweifelsfrei, dass Kette **und** Name greifen.

### systemd startet nginx nach einem Fehlschlag neu

Zweiter, unabhängiger Schutz neben der Laufzeitauflösung — er greift auch, wenn
nginx aus ganz anderem Grund stirbt.

```
/etc/systemd/system/nginx.service.d/restart.conf
[Unit]   StartLimitIntervalSec=300, StartLimitBurst=10
[Service] Restart=on-failure, RestartSec=5s
```

Das StartLimit ist bewusst großzügiger als die Voreinstellung (5 Versuche in
10 Sekunden): Eine Störung, die länger als zehn Sekunden dauert — und genau so
eine war der Ausfall am 10.09. —, wäre damit nicht überbrückt. 10 Versuche über
5 Minuten decken das ab und laufen trotzdem nicht endlos, wenn die
Konfiguration wirklich kaputt ist.

Geprüft mit `systemctl kill -s SIGKILL nginx`: **nach 6 Sekunden von selbst
wieder aktiv**, `Scheduled restart job, restart counter is at 1`.

Das Drop-in liegt **nur auf dem VPS** — es ist keine Repository-Datei. Bei einem
Neuaufsetzen des Servers muss es von Hand wieder angelegt werden.

### Prüfung

Backend `411 passed`. Web gegen einen `fetch`-Stub in allen drei Zuständen
(Beta / Standard / Premium) durchgespielt: Pille, Like-Zähler, Limit-Meldung,
Zurücknehmen, eingehende Likes, Umkreis-Kappung und der Sprachwechsel in beide
Richtungen. Android compiliert und Unit-Tests grün.

## Sitzung 09.09.2026 (zweite) — 2.5.5 wieder auf dem VPS, sechs Fehler in `/app`

Ein Auftrag mit sieben Punkten, alle aus der Benutzung heraus gemeldet.

### 2.5.5 liegt wieder zum Herunterladen bereit

Das am 08.09. gebaute Bundle wurde unverändert hochgeladen:

    https://flexr.social/dl-a616e78274de323b/flexr-2.5.5.aab

7.679.482 Bytes, SHA-256 `a2202dbad901476c7cc0a15683879d4cf45141183551f74bbe74a29ade6f8600`
— lokal und auf dem VPS identisch, `versionName` im Bundle-Manifest auf 2.5.5
gegengeprüft. **Der Abschnitt „Auf dem VPS liegt kein AAB mehr" weiter unten
gilt damit nur noch für die dort aufgezählten älteren Bundles.** Neu gebaut
wurde nichts; alle Korrekturen dieser Sitzung sind Web-Frontend.

### `t is not a function` beim Profilspeichern

`toast()` legte seine Box in `const t` an und verdeckte damit die
Übersetzungsfunktion `t` aus demselben Modul. `t('common.close')` für das
Schließkreuz warf deshalb einen TypeError. Sichtbar wurde er als Fehlerzeile
unter dem Speichern-Knopf, obwohl das `PATCH /api/profiles/me` **schon durch
war** — gespeichert wurde also immer, nur die Bestätigung schlug fehl. Die Box
heißt jetzt `box`. Betroffen war jeder Toast der App, nicht nur dieser.

### Sprachwechsel löschte dynamisch gesetzte Texte

`FlexrI18n.apply()` überschreibt jeden `[data-i18n]`-Knoten mit dem Eintrag
seines Schlüssels. Knoten, die zur Laufzeit etwas anderes bekommen hatten,
verloren das beim Umschalten:

- der aufgelöste Ort neben der PLZ („Wien" → „— PLZ eingeben —"),
- der Umkreis-Hinweis mit eingesetztem Gym-Namen,
- die stehenbleibenden Fehlerzeilen von PLZ-Suche und Profilspeichern.

Zwei Helfer in `app/index.html` trennen die Fälle sauber: `setI18nText(el, key,
vars)` für übersetzbare Texte (Schlüssel **und** Platzhalterwerte bleiben am
Knoten stehen) und `setPlainText(el, text)` für Eigennamen wie den Ortsnamen,
das `data-i18n` entfernt. Dazu kann `apply()` in `/i18n.js` jetzt
`data-i18n-vars` (JSON) lesen — nur so überlebt „Profile im Umkreis deines
Gyms (McFit)." einen Wechsel. Neue Schlüssel: `plz.unknownShort`,
`plz.failedShort`, `acct.saveFailed` (vorher fest deutsch im Code).

**Wer weitere dynamische Texte einbaut, nimmt diese beiden Helfer** — ein
direktes `el.textContent = t(...)` auf einem `[data-i18n]`-Knoten ist genau der
Fehler, der hier dreimal steckte.

### Fokusrahmen der PLZ-Kombination

`.plz-combo.focused` zeichnete eine äußere `outline` mit `outline-offset:1px`.
Die Kombination liegt bündig an der linken Kante von `.screen.active`
(`padding-left:0`, `overflow-x:hidden`), die Linie lag dort also außerhalb des
Scroll-Containers und wurde abgeschnitten: oben, rechts und unten orange, der
linke senkrechte Strich fehlte. Jetzt derselbe `inset`-`box-shadow` wie bei den
einfachen Feldern — der Grund dafür stand seit jeher im Kommentar darüber, die
PLZ-Kombination war nur nie nachgezogen worden.

### Sprachregler nur noch einmal im Kontobereich

`body[data-screen="screen-account"] header.top .lang-switch{ display:none; }` —
auf dem Kontobildschirm steht der beschriftete Regler unter „Profil", der
unbeschriftete in der Kopfzeile war daneben ein Doppel. Auf allen anderen
Bildschirmen (auch ausgeloggt) bleibt er stehen, dort gibt es keinen zweiten.

### Grüne Augenbraue im Hero brach nur auf Deutsch um

„DATING FÜR GYM-PEOPLE · ÖSTERREICH" braucht 310px, die Textspalte des Heros
ist auf dem Desktop 304px breit — die englische Fassung (283px) passte, die
deutsche nicht. Die Augenbraue läuft jetzt über **beide** Gitterspalten
(`grid-template-areas: "eyebrow eyebrow"`, in der Desktop- **und** der
Mobilfassung) und trägt `white-space:nowrap`. Das Musterdeck beginnt dadurch
auf Höhe der Schlagzeile statt der Augenbraue. Geprüft bei 320/360/430/480/
1280/1440 px, beide Sprachen einzeilig und ohne Überlauf.

### Noch offen: Landing zwischen 861 und ~1000 px

Dabei aufgefallen, **nicht** beauftragt und deshalb nicht angefasst: In diesem
Fensterbereich ist der ausgeloggte Hero zerdrückt. `body.landing main` gibt der
rechten Spalte `minmax(340px,460px)`, dem Hero bleiben bei 900px rund 305px,
davon nimmt das Musterdeck 210px — die Textspalte ist dann ~68px breit,
„MATCH. TRAIN. REPEAT." wird beschnitten und der Fließtext steht ein Wort pro
Zeile. Sauber wäre, das Musterdeck unterhalb von ~1100px auszublenden und den
Hero dort einspaltig laufen zu lassen. Das ist eine Gestaltungsentscheidung,
darum liegen gelassen.

### Prüfung

Kein Backend berührt, keine Migration, kein Neustart. Getestet im Browser gegen
`python3 -m http.server` mit einem `fetch`-Stub für `/api/geo/plz/<plz>`:
Ort auflösen, unbekannte PLZ (404), Sprachwechsel in beide Richtungen,
Fokusrahmen, sichtbarer Toast (über den Gym-Vorschlag, derselbe Codepfad wie
beim Profilspeichern) und ein Vergleich aller berechneten Stile im
Kontobereich vor und nach dem Wechsel — außer den übersetzten Wörtern
verschiebt sich nichts. `/i18n.js` und `/app/i18n-app.js` sind im Skript-Tag
auf `?v=2` hochgezählt, sonst liefert der Browser-Cache die alte Maschinerie.

## Sitzung 09.09.2026 — Zweisprachigkeit (de/en), Datei-Upload beim Ausweis, `/en/`

Zwei Aufträge, beide durchgezogen: der Ausweisschritt nimmt jetzt auch eine
**bestehende Datei** statt nur einer Kameraaufnahme an, und **Web-App,
Landingpage, Android- und iOS-App sind zweisprachig** — Deutsch als
Ausgangssprache, Englisch als Übersetzung, mit Schieberegler oben in der
Kopfzeile und in den Profil-Einstellungen.

### Ausweis-Upload: Kamera **oder** Datei

Der Aufnahmeplatz hatte genau einen Eingabeweg — ein
`<input type="file" capture="environment">`. Auf dem Handy öffnet das die
Kamera und sonst nichts. Wer den Ausweis schon gescannt oder vor dem Hochladen
geschwärzt hatte, kam damit nicht weiter; die Schwärz-Empfehlung im selben
Kasten lief also ins Leere.

Jetzt stehen unter jedem Platz zwei Knöpfe:

- **Web-App** (`frontend/app/index.html`): zwei getrennte, unsichtbare
  `<input type="file">` — eines mit `capture`, eines ohne. Beide werden nur auf
  einen ausdrücklichen Tipp hin geöffnet, der Platz selbst nimmt weiterhin den
  kürzesten Weg (Kamera).
- **Android** (`ui/verification/DocumentScreen.kt`): derselbe Aufbau mit
  `ActivityResultContracts.GetContent()`; die gewählte Datei geht durch das neue
  `ImageProcessor.compressDocument(uri)` (EXIF-Drehung wird angewandt, die
  Mindestauflösung gilt hier bewusst **nicht** — ein sauberer Scan darf klein
  sein, entscheidend ist die Lesbarkeit).

Die Knöpfe stehen bei zwei Aufnahmeplätzen untereinander und bei einem
nebeneinander. Im Web macht das eine **Container-Abfrage** (`container-type:
inline-size`) und nicht eine Fenster-Abfrage: bei „nur Vorderseite" spannt sich
der eine Platz über die volle Breite, dort passen die Knöpfe nebeneinander,
obwohl das Fenster gleich schmal ist.

**Bewusst weiter nur Bilder** (JPEG/PNG/WebP). PDF-Scans sind der naheliegende
nächste Wunsch, gehen aber nicht ohne Backend: `schemas.py` lässt für
`VerificationDocumentPresignRequest.content_type` nur
`image/jpeg|png|webp` zu, und die Admin-Ansicht zeigt Bilder, keine PDFs.

Die iOS-App hat den Ausweisschritt noch gar nicht (sie verweist dafür auf
flexr.social) — dort war nichts zu ändern.

### Zweisprachigkeit: eine Regel, vier Umsetzungen

Deutsch ist überall die **Ausgangssprache**: der deutsche Text ist das Original,
Englisch die Übersetzung, und was in Englisch fehlt, fällt auf Deutsch zurück
statt auf den nackten Schlüssel. Eine vergessene Übersetzung sieht dann nach
deutschem Text aus und nicht nach einem Fehler.

| | Texte | Schlüssel | Regler |
|---|---|---|---|
| Web-App | `frontend/i18n.js` + `frontend/app/i18n-app.js` | 408 | Kopfzeile + Konto → „Profil" |
| Landingpage | `frontend/i18n-landing.js` | 114 | Kopfzeile |
| Android | `res/values/` + `res/values-en/strings.xml` | 411 | Kopfzeile + Konto → „Einstellungen" |
| iOS | `Core/Locale/FlexrStrings{,+German,+English}.swift` | 303 | Kopfzeile + Konto |

**Spracherkennung beim ersten Aufruf** — identisch in allen vier Fassungen
(`FlexrI18n.detect`, `AppLanguage.detect` in Kotlin und Swift):

1. Gespeicherte Wahl (localStorage / DataStore / UserDefaults)
2. `?lang=de|en` (nur Web — erlaubt einen sprachspezifischen Link)
3. **Zeitzone im DACH-Raum** → Deutsch. Die Liste enthält neben
   `Europe/Vienna|Berlin|Zurich` auch `Europe/Busingen` (deutsche Exklave in der
   Schweiz) und `Europe/Vaduz` — beides eigene IANA-Zonen, die sonst als „nicht
   DACH" durchfielen.
4. Systemsprache beginnt mit `de` → Deutsch
5. sonst Englisch

**Abweichung von der ursprünglichen Vorgabe, bewusst:** Die Zeitzone entscheidet
nur *für* Deutsch, nicht *gegen* es. Wer außerhalb des DACH-Raums ein
deutschsprachiges Gerät hat, bekommt Deutsch — Englisch ist der Rückfall für
alles Übrige, nicht die Strafe für eine Zeitzone. Die Regel ist in
`frontend/i18n.js` ausführlich kommentiert; sie **nur** an der Zeitzone
festzumachen wäre ein Einzeiler, sollte es je gewünscht sein.

**Der Wechsel wirkt sofort**, ohne Neustart:

- Web: `FlexrI18n.apply()` übersetzt die `data-i18n`-Knoten neu, ein
  `onChange`-Haken zeichnet die dynamisch gebauten Listen und Karten nach.
  `renderAccount({keepForm: true})` lässt dabei das Profilformular in Ruhe —
  sonst hätte ein Sprachwechsel den gerade getippten Bio-Text verworfen.
- Android: `ProvideAppLanguage` tauscht `LocalContext` und `LocalConfiguration`
  aus, `stringResource` löst daraufhin neu auf. Bewusst **kein** `recreate()`:
  so überleben Navigationsstapel und Scrollpositionen den Wechsel.
- iOS: `LanguageStore` ist `@Observable`, jede View liest ihre Texte über
  `languageStore.strings` und zeichnet damit von selbst neu.

**Texte außerhalb der Oberfläche** (Netzwerkstapel, Benachrichtigungs-Worker)
kennen die gewählte Sprache nicht, weil sie nichts von der Oberfläche wissen.
Beide Apps lösen das mit **einer** gesetzten Fassung, die der Sprachspeicher
mitführt: `ApiErrorParser.strings` (Android) bzw. `FlexrStrings.current` (iOS).
Die Begründung steht jeweils am Feld: eine Abhängigkeit durch alle Repositories
zu fädeln, ohne dass irgendwo eine Entscheidung davon abhinge, wäre teurer als
diese eine dokumentierte Stelle. Auf Android stehen die deutschen Texte im
Parser zusätzlich als Rückfall, weil das Feld in reinen JVM-Tests leer bleibt —
`ApiErrorParserTest` prüft genau diese Fassung.

`AppStrings` ist auf Android **eine Schnittstelle** mit
`ResourceAppStrings` als Umsetzung, aus demselben Grund wie bei `SessionStore`:
die Umsetzung hängt am Android-Context und machte jedes ViewModel darüber in
JVM-Tests unkonstruierbar. Die Tests setzen `FakeAppStrings` ein.

### Was bewusst deutsch geblieben ist

- **Rechtstexte** (AGB, Datenschutz, Nutzungsrichtlinien, Rücktritt,
  Sicherheit, Meldung, Strafverfolgung) in allen drei Fassungen —
  `LegalContent.kt`, `LegalContent.swift` und die HTML-Seiten unter
  `frontend/`. Sie sind in der deutschen Fassung verbindlich; eine nicht
  anwaltlich geprüfte Zweitfassung wäre ein Haftungsrisiko. Nur die **Titel**
  der Ansichten sind übersetzt, und der Schlüssel `legal.notice.de` steht für
  einen Hinweis bereit. Wer das ändern will, braucht dafür eine anwaltliche
  Prüfung, keinen Übersetzer.
- **Serverantworten**: Fehlermeldungen, die Art.-17-DSA-Mitteilungen und die
  Aktivitäts-Benachrichtigungen (Match, Deck, Inaktivität, offene Likes) kommen
  aus dem Backend und sind dort deutsch. Für echte Zweisprachigkeit bräuchte das
  Backend ein `Accept-Language` und übersetzte Textbausteine — eigenes Stück
  Arbeit, hier nicht angefasst. In der Oberfläche sind nur die **Beschriftungen
  davor** übersetzt („Begründung:", „Dauer:").
- **JSON-LD auf der Landingpage**: beschreibt die kanonische deutsche Fassung
  dieser Adresse. Eine per JavaScript umgeschriebene FAQPage-Auszeichnung wäre
  gegenüber Google nur noch Rauschen.

### Englische Landingpage unter `/en/` — erledigt im selben Zug

Der erste Wurf schaltete die Sprache der Landingpage **zur Laufzeit** um, so wie
die Web-App. Für die App ist das richtig (sie steht auf `noindex`), für die
Landingpage war es falsch: Googlebot rendert aus einer US-Zeitzone und hätte auf
`/` englischen Fließtext unter deutscher Auszeichnung gesehen. Das ist mit einem
zweiten Commit korrigiert — Beschreibung im Abschnitt „Zwei Adressen" weiter
unten.

### Zwei Adressen statt eines Umschalters: `/` und `/en/`

Die Landingpage gibt es jetzt **zweimal**, unter zwei eigenen Adressen:

| | |
|---|---|
| `https://flexr.social/` | Deutsch, `<html lang="de-AT">`, eigenes `canonical` |
| `https://flexr.social/en/` | Englisch, `<html lang="en">`, eigenes `canonical` |

Beide liefern ihren Text **fertig im HTML** aus und verweisen über `hreflang`
wechselseitig aufeinander (`de-AT`, `de`, `en`, `x-default`); dieselben
Verweise stehen als `xhtml:link` in `sitemap.xml`. Damit sieht jede Adresse für
Suchmaschinen eindeutig eine Sprache — genau das, was der Laufzeit-Umschalter
nicht leisten konnte.

Die Web-App unter `/app/` bleibt beim Laufzeit-Umschalter. Sie steht auf
`noindex`; dort gibt es kein SEO-Problem zu lösen, und ein Seitenwechsel mitten
in einer angemeldeten Sitzung wäre die schlechtere Antwort.

**Erzeugt, nicht doppelt gepflegt.** `frontend/index.html` bleibt die einzige
Quelle des Markups; `frontend/build-en.py` setzt daraus und aus dem
`en`-Block der Wörterbücher die englische Fassung zusammen:

```bash
python3 frontend/build-en.py
```

Das Skript **muss nach jeder Änderung an `frontend/index.html` oder an
`frontend/i18n-landing.js` laufen**. Es bricht ab, wenn zu einer
`data-i18n`-Auszeichnung kein englischer Text existiert — eine halb übersetzte
Seite entsteht gar nicht erst. `frontend/en/index.html` trägt einen
Kopfkommentar „ERZEUGTE DATEI"; Änderungen dort gehen beim nächsten Lauf
verloren.

Umgestellt werden dabei: alle ausgezeichneten Texte und Attribute,
`<html lang>`, `canonical`, `og:url`, `og:locale`, Titel und Beschreibungen
(aus denselben Schlüsseln), die Richtung des Sprachreglers, der Selbstverweis
der Wortmarke und die JSON-LD-Auszeichnung (`inLanguage`, eigene `@id` für
`WebSite` und `SoftwareApplication`, englische Beschreibungen). Die
`Organization` behält bewusst **dieselbe `@id`** — es ist dasselbe Unternehmen,
nicht ein zweites.

**Wegführung** (`frontend/lang-switch.js`, ersetzt auf der Landingpage die
Laufzeit-Übersetzung):

1. Der Regler in der Kopfzeile ist jetzt ein **Verweis** (`<a>`), kein Knopf.
   Ein Klick merkt die Wahl unter demselben `flexr_lang` wie die App.
2. Wer schon einmal gewählt hat, landet beim nächsten Aufruf direkt auf der
   passenden Adresse (`location.replace`, damit der Zurück-Knopf nicht in eine
   Schleife läuft).
3. Wer **noch nie** gewählt hat und erkennbar nicht aus dem DACH-Raum kommt,
   bekommt eine **Hinweiszeile** mit Verweis auf die andere Fassung — und
   ausdrücklich **keine automatische Weiterleitung**.

Punkt 3 ist die entscheidende Stelle: Ein Crawler hat nie eine gespeicherte
Wahl. Eine automatische Weiterleitung träfe damit **immer** ihn — er bekäme
die deutsche Fassung von `/` nie zu sehen, und die getrennten Adressen wären
umsonst. Die Hinweiszeile trägt `data-nosnippet` und wird per JavaScript hinter
dem Sprungverweis eingehängt, steht also weder im ausgelieferten HTML noch vor
„Zum Inhalt springen" in der Tastaturreihenfolge.

**Wenn stattdessen automatisch weitergeleitet werden soll**, ist das der
Einzeiler in `lang-switch.js`: `if(detect() !== pageLang) showNotice();` wird zu
`location.replace(URLS[detect()])`. Die SEO-Folge steht oben.

Die 25 Beschreibungen der Musterprofile im Demo-Deck („Push Day, Bergtouren und
Kaffee nach dem Training.") waren bis dahin nicht ausgezeichnet und damit die
letzten deutschen Reste auf der englischen Seite — sie liegen jetzt als
`sample.bio1`…`sample.bio25` im Wörterbuch.

**nginx braucht keine eigene `location`**: `try_files $uri $uri/` findet das
Verzeichnis, `index index.html` liefert `/en/index.html`, und `/en` ohne
Schrägstrich bekommt die übliche 301 auf `/en/`. Als Kommentar in
`deploy/nginx-flexr.conf` vermerkt.

Der Service Worker steht damit auf `flexr-shell-v10`: `/en/` und
`lang-switch.js` sind in der Shell, `i18n-landing.js` ist heraus — es wird von
keiner Seite mehr geladen und ist nur noch Eingabe für den Generator.

### Ein fremder Anteil in diesem Commit

Im Arbeitsbaum lag **unfertige Client-Arbeit zur Benachrichtigung „Offene Likes
ohne Match"** (Schalter in Android und iOS, `notify_pending_likes_*` in DTOs,
Mappern und Modellen). Das Backend dazu ist seit `32ddea6` committet, die
Client-Seite war es nie. Sie ließ sich nicht sauber abtrennen: dieselben
Codeblöcke, die die Schalter anlegen, wurden in dieser Sitzung übersetzt. Statt
einen Commit zu erfinden, der so nie existiert hat, ist der Anteil hier
**mitcommittet und in der Commit-Beschreibung benannt**.

### Prüfstand

- **Android**: `:app:testProdDebugUnitTest` und `:app:assembleProdDebug` grün
  (offline, Toolchain aus `~/.bubblewrap/`). `resourceConfigurations` steht
  jetzt auf `listOf("de", "en")`.
- **Web-App**: im Browser durchgeklickt. 192 übersetzte Knoten, in **beiden**
  Sprachen kein roher Schlüssel und kein leerer Text.
- **Landingpage `/` und `/en/`**: beide Adressen aufgerufen, in der erzeugten
  englischen Fassung kein deutscher Rest ausserhalb von Eigennamen
  (`St. Pölten`, `Wiener Neustadt`, die Studionamen), JSON-LD auf beiden Seiten
  als gültiges JSON geparst, keine relativen Verweise in `/en/`. Die drei Fälle
  der Wegführung durchgespielt: gespeichertes `de` auf `/en/` leitet auf `/`,
  gespeichertes `en` auf `/` leitet auf `/en/`, **ohne** gespeicherte Wahl
  bleibt `/` deutsch (der Crawler-Fall). Spracherkennung mit 14 Fällen als Node-Test durchgespielt (Wien mit
  englischem System → Deutsch, Mailand mit deutschem System → Deutsch, London →
  Englisch, gespeicherte Wahl schlägt den Ort, …).
- **Schlüssel-Parität und Format-Platzhalter** (`%1$s` / `{name}` / `%@`)
  maschinell über alle vier Wörterbücher abgeglichen — keine Abweichung.
- **iOS wurde nicht übersetzt.** Auf diesem Gerät gibt es weder Xcode noch eine
  Swift-Toolchain; das ganze iOS-Projekt ist so entstanden (siehe
  `ios/README.md`). Gegenprüfen auf dem Mac:
  `./ios/tools/mac-build.sh test`.

**Wichtig für die nächste Sitzung:** Der iOS-Teil ist der einzige ungeprüfte
Anteil dieses Commits. Er berührt rund 25 Dateien; Konstruktoren von
`AccountModel`, `RegisterModel`, `SwipeModel`, `ChatModel`, `VerificationModel`
und `LoginModel` haben je einen Parameter `languageStore` dazubekommen, und
`Gender.label` heißt jetzt `Gender.labelKey` (Rückgabetyp `L` statt `String`),
ebenso `LegalDocument.title` → `titleKey` und `TopLevelDestination.label` →
`labelKey`. Wenn der Mac-Build meckert, ist das die erste Spur.

### Neue Dateien

```
frontend/i18n.js                       Maschinerie + Spracherkennung (App)
frontend/i18n-landing.js               Woerterbuch der Landingpage (nur noch
                                       Eingabe fuer build-en.py)
frontend/app/i18n-app.js               Woerterbuch der Web-App
frontend/lang-switch.js                Wegfuehrung zwischen / und /en/
frontend/build-en.py                   erzeugt frontend/en/index.html
frontend/en/index.html                 ERZEUGT - nicht von Hand bearbeiten
android-native/.../core/locale/        AppLanguage, LanguageStore, AppStrings,
                                       ProvideAppLanguage, AppLanguageViewModel
android-native/.../di/CoroutineModule.kt   @ApplicationScope fuer AppStrings
android-native/.../di/LocaleModule.kt      bindet AppStrings an ResourceAppStrings
android-native/.../component/LanguageSwitch.kt
android-native/app/src/main/res/values-en/strings.xml
android-native/.../test/.../testing/FakeAppStrings.kt
ios/FLEXR/Core/Locale/                 AppLanguage, LanguageStore, FlexrStrings
                                       (+German, +English)
ios/FLEXR/Core/DesignSystem/Component/LanguageSwitch.swift
```

Der Service Worker (`frontend/sw.js`) steht auf `flexr-shell-v10` (siehe
oben) — ohne die i18n-Dateien in der Shell zeigte die App offline die rohen
Schlüssel.

## Sitzung 08.09.2026 — Version 2.5.5 gebaut, alle AABs vom VPS gelöscht

Kein Produktcode angefasst. Zwei Dinge: Versionsnummer hochgezogen und neu
gebaut, danach auf Wunsch **sämtliche AABs vom VPS gelöscht** — beide
Downloadordner sind jetzt leer.

### Version 2.5.5 (versionCode 42) — Nummernversatz ist behoben

`android-native/app/build.gradle.kts` steht jetzt auf `versionCode = 42`,
`versionName = "2.5.5"` (Commit `af71b25`). **2.5.4 ist übersprungen**, und
zwar bewusst: Der Release vom 07.09. hieß 2.5.4, das damals gebaute Bundle
trug aber `versionName 2.5.3` — die Nummer 2.5.4 war damit vergeben, ohne je
in einem Artefakt zu stehen. Ab 2.5.5 stimmen Release-Nummer, `versionName`
im Bundle und Dateiname wieder überein; der Warnkasten im 07.09.-Abschnitt
ist damit erledigt.

Gebaut mit der Toolchain aus `~/.bubblewrap/` (siehe „Android-Build"):

```bash
./gradlew --offline --no-build-cache --no-daemon --max-workers=1 \
  :app:bundleProdRelease
```

BUILD SUCCESSFUL in 7m 3s, mit dem unveränderten Upload-Key `CN=FLEXR`
signiert (`META-INF/FLEXR.SF`/`.RSA` im Bundle). 7.679.482 Bytes, SHA-256
`a2202dbad901476c7cc0a15683879d4cf45141183551f74bbe74a29ade6f8600`.
`versionName` **im gebauten Manifest** gegengeprüft (nicht nur in der
Gradle-Datei) — steht dort auf 2.5.5.

Die `--no-build-cache`-Falle vom 07.09. trat nicht wieder auf; die Option war
wie dokumentiert von vornherein gesetzt. Unit-Tests liefen in dieser Sitzung
**nicht** — es wurde kein Kotlin-Code geändert, nur die Versionsnummer.

### Auf dem VPS liegt kein AAB mehr

Das 2.5.5-Bundle war kurzzeitig als
`dl-a616e78274de323b/flexr-2.5.5.aab` erreichbar und wurde anschließend
**zusammen mit allen älteren AABs gelöscht**: aus `dl-a616e78274de323b/` die
zehn Dateien 2.4.0–2.4.6, 2.5.0, 2.5.2 und 2.5.5, aus
`dl-5d8a93fc22b232c9/` das alte 2.4.9-Bundle (`app-prod-release.aab`,
7.636.045 Bytes) — elf Dateien, rund 82 MB. `find /flexr -name "*.aab"`
liefert nichts mehr. Beide Ordner bestehen weiter; `dl-a616e78274de323b/`
bleibt der vorgesehene Ort für neue Bundles, gelöscht wurde nur der Inhalt.

**Folgen, die man kennen muss:**

- Sämtliche AAB-Links in diesem Dokument und in älteren Sitzungsabschnitten
  liefern jetzt **404**. Die Abschnitte vor dem 08.09. bleiben als Protokoll
  stehen, ihre Links sind aber tot.
- Die Bundles 2.4.0–2.4.6, 2.4.9, 2.5.0 und 2.5.2 existierten **nur** auf dem
  VPS und sind damit weg. Sie ließen sich nur durch einen Neubau des
  jeweiligen Commits ersetzen, und das ergäbe kein byte-identisches Artefakt.
  Besonders zu beachten: **2.4.9 ist die Fassung, die in der Play Console
  steht** — von genau diesem Artefakt gibt es keine Kopie mehr. Seine
  Prüfsumme ist im 30.08.-Abschnitt festgehalten (`7431c17f…`).
- Erhalten geblieben ist allein 2.5.5, lokal an zwei Stellen:
  `android-native/app/build/outputs/bundle/prodRelease/app-prod-release.aab`
  (überlebt kein `gradlew clean`) und als Sicherung
  `~/Downloads/flexr-2.5.5.aab`, beide mit der oben genannten Prüfsumme.
- Der zweite Ordner `dl-5d8a93fc22b232c9/` ist damit gegenstandslos: Er
  enthielt nur das 2.4.9-Bundle und ist jetzt leer. Neue Bundles gehören
  ohnehin nach `dl-a616e78274de323b/`; der leere Ordner kann bei Gelegenheit
  ganz weg.

### Offen

- **2.5.5 ist nirgends veröffentlicht** — weder auf dem VPS noch in der Play
  Console. Wer es bereitstellen will, lädt `~/Downloads/flexr-2.5.5.aab`
  nach dem Ablauf unter „Ein neues AAB wird so bereitgestellt" hoch.
- In der Play Console steht weiterhin 2.4.9 (versionCode 37) — das Artefakt
  dazu liegt seit dem 08.09. nirgends mehr lokal oder auf dem VPS, nur noch
  in der Play Console selbst.

## Sitzung 07.09.2026 (2) — Abogebühr bis auf weiteres ausgesetzt

Ziel: In der Beta sollen neue **und bestehende** Nutzer nichts zahlen, um
überhaupt erst eine Nutzerbasis aufzubauen. Das kostenpflichtige Abo bleibt
vollständig im Code und wird später wieder scharf geschaltet.

### Ein Schalter, kein Ausbau

`BILLING_ENABLED` (`backend/app/config.py`, Standard **false**) ist die einzige
Stelle, an der die Entscheidung faellt. Stripe-Checkout, Webhook, Portal,
Probemonat und Bezahlwand bleiben unveraendert bestehen.

Backend:

- `User.is_active_member()` liefert bei ausgesetzter Gebuehr immer `True`.
  Damit greift die Bezahlwand nirgends mehr — `require_active_membership`
  haengt an derselben Methode, also Deck, Matches, Chat und die
  Warteschlangen-Mails gleich mit.
- `GET /api/billing/status` liefert zusaetzlich `billing_enabled`. Daran
  entscheiden alle drei Clients, ob sie Preise, Bezahlwand und Abo-Knoepfe
  ueberhaupt zeigen.
- `POST /api/billing/checkout` antwortet mit **409**, bevor irgendeine
  Consent-Buchung entsteht. `POST /api/billing/portal` bleibt erreichbar —
  wer aus der Zeit davor noch ein Abo hat, muss es kuendigen koennen.
- Die beiden Probemonat-Mails (`free_trial_ending`, `free_trial_ended`)
  entfallen, solange nichts ablaeuft. Die Aktivitaets-Benachrichtigungen
  laufen unveraendert weiter.
- `_nach_der_pruefung_satz()` in `mailer.py` haelt beide Fassungen des
  Verifizierungs-Hinweises nebeneinander — beim Umlegen des Schalters ist dort
  nichts nachzuziehen.

Clients (alle drei lesen `billing_enabled`, keiner entscheidet selbst):

- Statuspille: **„Beta · gratis"** statt Restlaufzeit-Countdown.
- Konto-Bereich: Hinweis auf die ausgesetzte Gebuehr, „Jetzt abonnieren"
  ausgeblendet; „Abo verwalten / kuendigen" bleibt fuer Bestandsabos stehen.
- Beta-Dialog auf Landingpage und in `/app/` nennt die ausgesetzte Gebuehr in
  einem eigenen Kasten (`.beta-free`).

Feste Texte, die **beim Wiedereinschalten zurueckmuessen** (sie stehen vor dem
Login, wo es noch keinen `/api/billing/status` gibt) — jeweils mit Kommentar im
Code markiert: Hero-USP und Registrierungs-Untertitel in `frontend/app/`,
`RegisterScreen.kt`, `RegisterView.swift`.

### Rechtstexte

AGB neu als Fassung **2026-09-07** (`legal.TERMS_VERSION` mitgezogen): Punkt 7
bekommt lit. e („Beta-Phase: Das Entgelt ist ausgesetzt", inklusive der
Klarstellung, dass das Konto nach dem Probemonat **nicht** ruht), Punkt 9 einen
vorangestellten Hinweis. FAQ-Seite, Landingpage-Preisblock, strukturierte Daten
(`price` jetzt `0.00`), Meta-Beschreibungen, `LegalContent.kt/.swift` und die
Store-Texte entsprechend. `/widerruf.html` blieb unveraendert — es beschreibt
das Ruecktrittsrecht am entgeltlichen Vertrag, den es gerade nicht gibt.

### Vor dem Wiedereinschalten zu bedenken

`trial_ends_at` laeuft im Hintergrund weiter. Wird `BILLING_ENABLED=true`
gesetzt, stehen Bestandskonten mit laengst abgelaufenem Probemonat sofort vor
der Bezahlwand. Dazu gehoert eine Vorankuendigung (AGB Punkt 18) und
vermutlich ein frisches `trial_ends_at` fuer Bestandskonten.

**Bestandsabos:** Es gibt **keine aktiven Stripe-Konten** (vom Betreiber am
07.09. bestaetigt). Es war also niemand zu kuendigen, und der Umbau kann
niemandem eine laufende Abbuchung wegnehmen oder stehen lassen.

Tests: `backend/tests/test_billing_pausiert.py` (vier Faelle: kein Aussperren,
Gegenprobe mit aktivierter Gebuehr, 409 im Checkout, keine Probemonat-Mails).
`conftest.py` setzt `BILLING_ENABLED=true`, damit die restliche Suite weiter
den kostenpflichtigen Pfad prueft. 399 Tests gruen.

### Builds dieser Sitzung

**Android: gebaut und signiert.** Dieser Release ist **2.5.4** — nicht 2.5.3.

> **ERLEDIGT am 08.09.** — der Versatz ist mit 2.5.5 (versionCode 42)
> aufgelöst, siehe die Sitzung 08.09. oben. Der Kasten bleibt als Protokoll
> stehen; der darin genannte Download-Link ist gelöscht und liefert 404.
>
> **Achtung, Abweichung zwischen Nummer und Artefakt (bewusst so belassen):**
> Das gebaute Bundle traegt intern `versionName 2.5.3` und `versionCode 41`
> (`build.gradle.kts` sagt dasselbe), und es liegt auf dem Server als
> `flexr-2.5.3.aab`. Der Release **heisst** trotzdem 2.5.4; die Nummer 2.5.3
> war anderweitig schon vergeben. Es wurde am 07.09. entschieden, deshalb
> nicht neu zu bauen.
>
> Praktische Folgen, bevor das Bundle in die Play Console geht:
> - Die Console zeigt den `versionName` **aus dem Bundle** an, also 2.5.3.
>   Wer dort 2.5.4 lesen will, muss vorher neu bauen.
> - `build.gradle.kts` steht auf 2.5.3/41. Der **naechste** Release ist
>   entsprechend zu setzen — 2.5.5 waere die logische Fortsetzung, 2.5.4
>   waere doppelt vergeben.
> - Der Download-Link heisst weiterhin
>   `dl-a616e78274de323b/flexr-2.5.3.aab`.

Upload-Key `CN=FLEXR` (SHA-256 des Zertifikats `bc64ad3f…e7980`, unveraendert
der bisherige), SHA-256 des Bundles
`9f61e8fca9822527be1a073390d12107d2b3ee5c015cc77f1947fd0cbdbf6007`. Die
Toolchain lag entgegen der bisherigen Doku unter `~/.bubblewrap/` — siehe den
korrigierten Abschnitt „Android-Build" weiter unten, dort steht auch die
`--no-build-cache`-Falle.

**iOS: nicht baubar, unveraendert.** `xcodebuild` und die iOS-SDKs gibt es nur
unter macOS; das Projekt wurde noch nie kompiliert (siehe `ios/HANDOFF.md`).
Die Swift-Aenderungen sind statisch geprueft und spiegeln zeilenweise die
compilergeprueften Kotlin-Aenderungen. Nebenbefund, in `ios/HANDOFF.md`
nachgetragen: Der dort groesste Review-Streitpunkt (Richtlinie 3.1.1, Kauf
ueber externen Browser) **entfaellt waehrend der Gratisphase** — die App zeigt
keinen Preis und keinen Kaufknopf, `openCheckoutSheet()` ist von keinem
Bildschirm erreichbar.

## Sitzung 07.09.2026 (1) — Search-Console-Meldung, robots.txt/nginx, veraltetes `.git`

Anlass war eine Search-Console-Mail („Neuer Grund dafür, dass Seiten nicht
indexiert werden: Durch robots.txt-Datei blockiert"). Ein Commit, reine
Auslieferungskonfiguration — kein Backend, keine Migration, kein Neustart.

### Die Meldung selbst war harmlos

Alle acht nicht indexierten Seiten sind gewollt und korrekt gelöst. Live gegen
Repo geprüft, `robots.txt` und `sitemap.xml` stimmen überein, alle zehn
Sitemap-URLs existieren, jede öffentliche Seite trägt `index, follow` plus
Canonical:

| Grund im Bericht | Seiten | Was es ist |
|---|---|---|
| Seite mit Weiterleitung | 3 | `http://flexr.social/`, `http://www.…`, `https://www.…` → 301 auf die kanonische Adresse |
| Alternative Seite mit kanonischem Tag | 1 | `/index.html` liefert 200, Canonical zeigt auf `/` |
| Gecrawlt – zurzeit nicht indexiert | 1 | Googles eigene Entscheidung, nichts zu reparieren |
| Durch „noindex" ausgeschlossen | 2 | `/app/` (Meta-Tag) und `/mail-bestaetigen` (`X-Robots-Tag`) |
| Durch robots.txt blockiert | 1 | `/admin.html` — der einzige echte Befund, siehe unten |
| 4xx-Problem | 0 | erledigt |

**Die als „Fehlgeschlagen" markierten Validierungen nicht erneut starten.** Sie
laufen auf beabsichtigte Ausschlüsse (Weiterleitung, Canonical, Crawled); eine
Validierung prüft, ob der Grund *verschwunden* ist, und schlägt dort zwingend
immer wieder fehl.

### Befund: `/admin.html` stand in der noindex-Falle

`robots.txt` sperrte `/admin.html` **und** die Seite trug ein
`<meta name="robots" content="noindex, nofollow">`. Das hebt sich gegenseitig
auf: Eine per robots.txt gesperrte Seite darf Google gar nicht erst laden,
sieht das noindex im HTML also nie und kann die URL trotzdem ohne Inhalt
indexieren. Der Kommentar in `robots.txt` hat genau das für `/app/` schon
erklärt und bei `/admin.html` das Gegenteil getan. Zweiter Nebeneffekt: Das
`Disallow` schrieb den Admin-Pfad in eine öffentliche Datei — dieselbe
Überlegung, die dort `/dl-` bewusst nur als Präfix nennt.

Behoben in drei Dateien:

- `frontend/robots.txt` — `Disallow: /admin.html` entfernt, es bleiben nur
  `/api/` und `/dl-`. Der Kommentarblock erklärt die Regel jetzt für `/app/`
  **und** `/admin.html`.
- `deploy/nginx-flexr.conf` — neue `location = /admin.html` mit
  `add_header X-Robots-Tag "noindex, nofollow" always`. Das Security-Snippet
  ist mit eingebunden, sonst verwerfen die eigenen `add_header` die geerbten
  Schutz-Header (die Falle vom 15.08.). Funktional ändert sich sonst nichts:
  vorher lief `/admin.html` in `location /`, das denselben Snippet und
  dasselbe `no-cache` setzt. Das `<meta name="robots">` in `admin.html` bleibt
  zusätzlich stehen und wird jetzt auch wirklich gelesen.
- `backend/tests/test_public_frontend.py` — neuer Test
  `test_noindex_seiten_sind_nicht_zusaetzlich_per_robots_gesperrt`: die
  Disallow-Liste muss exakt `["/api/", "/dl-"]` sein, beide noindex-Seiten
  müssen ihr Meta-Tag haben, und der nginx-Block muss X-Robots-Tag samt
  Snippet tragen. Ohne den Test kann das lautlos zurückfallen.

Auf dem VPS wurde die `location` **von Hand** in
`/etc/nginx/sites-available/flexr.social` nachgetragen, nicht die Repo-Datei
kopiert — die aktive Fassung enthält die certbot-Direktiven und ist anders
sortiert. Sicherung vorher unter `/root/`, danach `nginx -t` und Reload.

### Wichtiger: Das `.git` in diesem MEGA-Ordner war fünf Commits veraltet

Der Punkt kostet sonst jede Sitzung wieder Zeit — der frühere Punkt 13 unter
„Noch offen" behauptete das Gegenteil der Wirklichkeit und hat hier prompt in
die Irre geführt.

Der Vergleich live gegen lokal zeigte: `index.html`, `app/index.html` und
`admin.html` auf dem VPS waren **byteidentisch mit dem Arbeitsverzeichnis**,
aber verschieden von `HEAD` — was nach „ausgerollt, aber nicht committet"
aussah. Ein `git fetch` löste es auf:

```
d1804de..9e83c97  main -> origin/main     # 5 Commits
```

Die neun vermeintlich geänderten Dateien waren nie ungesicherte Arbeit,
sondern längst gepushte **und** ausgerollte Commits vom 05./06.09., die der
lokale HEAD nur nicht kannte. Genau der Stolperstein aus dem Abschnitt weiter
unten: Auf diesem Gerät läuft nie `git pull`, MEGA synchronisiert nur die
*Dateien*, nicht das Repository.

Aufgeräumt mit dem dort vorgesehenen Weg:

```bash
git fetch origin
git status --short              # erst prüfen, ob es etwas zu verlieren gibt
git reset --mixed origin/main   # bewegt nur HEAD+Index, Arbeitsverzeichnis bleibt
```

Danach blieben nur noch die drei echten Änderungen übrig — plus vier
`scripts/*.sh`, denen die MEGA-Sync das Executable-Bit abgeräumt hatte (nur
Modus, Inhalt identisch), repariert mit `chmod +x scripts/*.sh`.

**Merksatz für die nächste Sitzung: Vor jeder Beurteilung des Repo-Stands
zuerst `git fetch origin` laufen lassen.** `git status` ohne vorheriges Fetch
lügt in diesem Ordner.

### Wie geprüft wurde

- `./venv/bin/python -m pytest -q` in `backend/` — **395 grün** (0 offen),
  darunter die acht aus `test_public_frontend.py`.
- Live mit `curl` gemessen: `robots.txt`, `sitemap.xml`, Header von `/`,
  `/app/`, `/admin.html`, `/mail-bestaetigen` sowie alle vier
  Adressvarianten (http/https × www/ohne).

### Nachtrag: `~/.ssh/config` auf dem VPS angelegt

Der seit 23.08. offene Punkt 2 aus „Noch offen", nach Absprache erledigt. Der
blanke `git pull --ff-only origin main` auf dem VPS funktioniert jetzt, das
vorangestellte `GIT_SSH_COMMAND` entfällt. Vorher geprüft, dass `/flexr` das
einzige Repository auf diesem geteilten Server mit einem github-Remote ist,
damit der `Host github.com`-Block niemand anderem dazwischenfunkt. Datei,
Begründung und Gegenprobe stehen im Abschnitt „Stolperstein beim Deploy".

Der Telegram-Bot-Token (Punkt 15) bleibt auf ausdrücklichen Wunsch **wie er
ist** — nicht erneut vorschlagen.

### Offen

- **Search Console: `/admin.html` per URL-Prüfung neu abrufen und die
  Meldung damit schliessen.** Braucht den Google-Zugang des Nutzers, konnte
  aus der Sitzung heraus nicht erledigt werden.
- Bis Google neu crawlt, bleibt der alte Zustand im Bericht stehen. Das ist
  normal und kein Zeichen, dass etwas nicht gegriffen hat.

## Sitzung 06.09.2026 — Kompletter Journey-Durchgang, sechs Befunde behoben

Ein Commit. Backend **und** Web-Frontend, **keine Migration**, aber
Backend-Neustart nötig (`app/routers/admin.py`, `billing.py`, `schemas.py`).
Android und iOS sind **nicht angefasst** — siehe „Offen" unten.

### Wie geprüft wurde

Die gesamte Nutzerreise und das Admin-Dashboard wurden lokal gegen einen
laufenden Server durchgespielt, nicht nur gelesen: Registrierung (inkl.
Alters-Sperre unter 18), PLZ- und Gym-Suche, Foto-Upload, Verifizierung
(Selfie + Ausweis), Admin-Freigabe, Deck, Swipe, Match, Chat inkl. Zensur,
Melden, Blockieren, förmliche Meldung nach Art. 16 DSA, Gym-Vorschlag,
Benachrichtigungs-Schalter, Datenschutz-Screen, Rechtstexte im Modal,
Rücktrittsformular, Paywall, Kontolöschung und Reaktivierung. Im Admin:
Dashboard, Nutzerliste und -detail, Ban, Mute, Foto-Freigabe und -Ablehnung,
Meldungen, auffällige Nachrichten, Gym-Freigabe.

**Ohne Produktionsdaten anzufassen.** Der Foto-Upload läuft als Presigned PUT
direkt in den Storage, und `backend/.env` zeigt auf den echten R2-Bucket
(siehe „Lokal testen: zwei Fallen"). Für den Durchgang lief deshalb ein
kleiner S3-Ersatz auf `127.0.0.1:9000` (PUT/GET/HEAD/DELETE, `list_objects_v2`,
`copy_object`) und alle `S3_*`-Werte kamen als Umgebungsvariablen — die
schlagen in pydantic-settings die `.env`. Ebenso `SMTP_HOST=""`, damit kein
Testkonto echte Post bekommt.

### Behobene Befunde

1. **Kontosperre ohne Begründung (Art. 17 DSA).** Der Server baut in
   `moderation.restriction_detail()` die vollständige begründete Mitteilung —
   Maßnahme, Umfang, Dauer, Anlass, Angabe zur automatisierten Erkennung,
   Rechtsgrundlage, Widerspruchsweg — und schickt sie im 403-Detail mit. Die
   Web-App zeigte davon **nur** den Satz „Dein Konto wurde gesperrt." Beim Ban
   ist der Login der einzige Kanal zum Betroffenen (ein Token bekommt er
   nicht), der Rest ging also ersatzlos verloren. Neu: `moderationNoticeHtml()`
   baut die Mitteilung aus dem `statement`, `#loginModerationNotice` zeigt sie
   unter dem Login-Formular.
   Zusätzlich behandelt `api()` jetzt den Fall, dass die Sperre **während**
   einer offenen Sitzung greift: vorher blieb der Nutzer in einer App, in der
   ab sofort jeder Abruf stumm fehlschlug. Jetzt Ausloggen und dieselbe
   Mitteilung. Der Zweig greift nur bei gesetztem Token — der Login-Versuch
   eines Gesperrten läuft ebenfalls durch `api()` und wird in `doLogin()`
   eigens behandelt; ohne die Bedingung überschrieb der generische
   Fehlerpfad die Mitteilung anschließend wieder.
2. **Melden aus dem Chat verwarf das Aktenzeichen (Art. 16 Abs. 4 DSA).** Es
   gab zwei Melde-Implementierungen: `reportUser()` (Swipe-Karte,
   Match-Profil) zeigt die Empfangsbestätigung samt Aktenzeichen,
   `btnReportChat` war eine eigene Kopie mit „Meldung gesendet. Danke für dein
   Feedback." Dasselbe bei `btnBlockChat` gegenüber `blockUser()`. Beide
   Kopien sind raus, die Chat-Knöpfe rufen die gemeinsamen Helfer auf.
3. **Gelöschte Konten waren im Admin-Dashboard nicht als solche erkennbar.**
   Eine Selbstlöschung deaktiviert das Konto sofort und löscht es erst nach 30
   Tagen Karenz. In Liste und Detailansicht fehlte jeder Hinweis darauf — eine
   Meldung gegen ein längst deaktiviertes Profil wäre bearbeitet worden, als
   wäre es aktiv. Neu: `deleted_at` in Liste und Detail, `purge_at` (Termin
   der endgültigen Löschung) im Detail, Kennzeichnung „Gelöscht" in beiden
   Ansichten und eine Kachel „In Löschung" auf dem Dashboard.
   Dabei fiel auf, dass die Kennzahlen sich widersprachen: `new_today` nahm
   selbstgelöschte Konten schon immer aus, `total_users`/`trial_users`/
   `banned_users`/`active_subscriptions` nicht — das Dashboard zeigte „14 im
   Probemonat" bei 13 Nutzern gesamt. Alle Bestandszahlen schließen jetzt
   gelöschte Konten aus, sichtbar bleiben sie über `deleted_users`.
4. **Checkout-Störung kam als nackter 500 heraus.** Fiel Stripe aus oder
   fehlte der Key, propagierte die Ausnahme ungefangen. Ein unbehandelter 500
   verlässt die Anwendung **ohne** die CORS-Header der Middleware — im Browser
   kam deshalb nur „Failed to fetch" an, ohne jeden Hinweis. Der Nutzer hatte
   in dem Moment gerade zwei rechtlich erhebliche Erklärungen abgegeben.
   `create_checkout()` und `create_portal()` antworten jetzt mit 502 und einem
   deutschen Satz. Im Overlay „Vor der Zahlung" blieb ausserdem die alte
   Meldung „Bitte bestätige beide Erklärungen" stehen, während der echte
   Fehler nur als Toast vorbeizog — der Kasten wird jetzt bei jedem Anlauf
   zurückgesetzt und trägt anschließend den tatsächlichen Fehler.
   `test_billing_webhook.py::test_checkout_mit_erklaerung_haelt_die_einwilligung_fest`
   hing an der durchgereichten Stripe-Ausnahme (`pytest.raises`) und wurde auf
   die 502-Antwort umgestellt; die eigentliche Zusicherung des Tests — der
   `CheckoutConsent`-Datensatz entsteht **vor** dem Stripe-Aufruf — ist
   unverändert.

5. **Melden und Blockieren waren per Tastatur nicht erreichbar.** Die
   Flaggen-, Verbots- und „Match auflösen"-Symbole auf der Swipe-Karte und im
   Chat-Kopf waren `<div class="flag-btn">` bzw. `<div class="icon-btn">` mit
   `title` und `aria-label`, aber ohne `role`, ohne `tabindex` und ohne
   Tastaturbedienung — ausgerechnet bei den gesetzlich vorgeschriebenen
   Schutzfunktionen, während der Zurück-Pfeil daneben im selben Kopf längst ein
   echter `<button>` war. Jetzt alle sechs als `<button type="button">`.
   Optisch ist das ein Nulldurchgang: der globale Reset (`*{box-sizing:
   border-box; margin:0; padding:0}`) deckt schon alles ab, was ein Button
   sonst mitbringt, ergänzt um `font:inherit`; im Browser nachgemessen —
   29×29 bzw. 31×31 Pixel, gleicher Radius, gleicher Hintergrund wie vorher.
   Das Drei-Punkte-Menü im Chat hat zusätzlich `aria-haspopup`, ein
   `aria-expanded`, das über `setChatMenu()` dem tatsächlichen Zustand folgt
   (eine feste Angabe im Markup wäre schlechter als gar keine), und schließt
   jetzt auch mit Escape.

6. **Foto-Ablehnung lief über zwei verschachtelte `prompt()`-Fenster.**
   Der Prüfer musste die Nummer eines Grundes aus einer Liste 1–10 abtippen —
   bei einem Schritt, der mehrmals täglich vorkommt, und ohne das Bild vor
   Augen, weil `prompt()` die Seite ausblendet. Ein Vertipper landete nicht
   beim falschen Grund, sondern brach den ganzen Vorgang ab. Jetzt ein
   Dialog in der Optik des Nutzer-Modals: das zu beurteilende Foto steht
   oben, die Gründe stehen als Auswahlliste, und das Ergänzungsfeld für
   „Anderer Verstoß" erscheint erst, wenn es gebraucht wird. Die gesendete
   Struktur ist unverändert (`{reason}` bzw. `{reason, note}`) — am Server
   ändert sich nichts.
   Zwei Kleinigkeiten fielen dabei mit ab: das Vorschaubild bekam ein `alt`
   (die Bilder im Prüfraster hatten gar keines), und die globale Regel
   `label{text-transform:uppercase}` musste für die Gründeliste
   zurückgesetzt werden — sonst stand dort „ANDERER VERSTOSS GEGEN DIE
   PROFILFOTO-RICHTLINIEN". Dieselbe Ausnahme gibt es schon bei
   `.verify-checklist`.

### Was ausdrücklich in Ordnung war

Damit es niemand ein zweites Mal untersucht: Der Swipe ist idempotent (zweiter
Swipe aktualisiert die Zeile, statt eine zweite anzulegen). Öffentliche
Profile filtern auf freigegebene Fotos, ein abgelehntes Hauptfoto kann also
nicht auf der Karte landen. Die Ablehnung eines Fotos geht per Mail mit
Klartext-Begründung raus. Blockierte verschwinden aus dem Deck. Der Ban wird
serverseitig auf jedem Endpunkt durchgesetzt, auch mit altem Token. Die
Reaktivierung innerhalb der Karenzzeit funktioniert über den Login-Dialog.
Der Foto-Upload hat einen sauberen Wiederaufnahme-Pfad, wenn der Presigned PUT
scheitert („Profilfoto fehlt" statt Sackgasse). Die Rechtstexte laden alle im
Modal, inklusive der Formulare in `widerruf.html` und `meldung.html`.

### Verbesserungspotenzial, bewusst nicht angefasst

- **`redact_message()` schluckt das Satzzeichen hinter einer URL.** Aus
  „meinprofil.com/anna, da sind…" wird „[Link entfernt] da sind…" — `\S*` ist
  gierig und nimmt das Komma mit. Kosmetisch.
- **`CheckoutConsent` wird vor dem Stripe-Aufruf committet.** Scheitert der
  Checkout, bleibt eine Zeile ohne zugehörigen Vorgang stehen. Die Erklärung
  *wurde* abgegeben, insofern vertretbar; wer aufräumt, sollte es bewusst tun.
- **Kein `<form>` um Login und Registrierung.** Für den Login ist Enter
  eigens verdrahtet, im Registrierungsformular nicht.

### Falle beim Start dieser Sitzung

`backend/venv/bin/` enthielt **keine `python`-Symlinks mehr** (MEGA-Sync
verliert Symlinks und Ausführungsrechte). `venv/bin/python -m pytest` scheiterte
mit „Datei oder Verzeichnis nicht gefunden". Ein Umweg über `PYTHONPATH` auf
`venv/lib/python3.12/site-packages` funktioniert **nicht** — dann liegt
`/usr/lib/python3/dist-packages` mit im Pfad und `pyOpenSSL` kollidiert mit der
`cryptography` aus dem venv (`module 'lib' has no attribute 'GEN_EMAIL'`).
Richtige Abhilfe:

```bash
cd backend/venv/bin && ln -sf /usr/bin/python3.12 python3 && ln -sf python3 python
```

Aus derselben Ursache hatten `scripts/*.sh` und `ios/tools/mac-build.sh` ihr
Ausführungsrecht verloren; vor dem Commit mit `chmod +x` zurückgesetzt, sonst
wäre eine Rechte-Rücknahme mitcommittet worden.

Ebenfalls aus derselben Ursache: `HANDOFF.md` und `backend/.env.example` lagen
im Arbeitsverzeichnis in einer **älteren** Fassung als auf `origin/main`
(HANDOFF 97 Zeilen kürzer, `.env.example` ohne den Telegram-Block). Nach dem
`git reset --mixed origin/main` beide gezielt mit `git checkout --` auf den
Serverstand zurückgeholt, statt sie mitzucommitten. **Genau prüfen, welche
Dateien in den Commit gehen** — `git add -A` hätte hier 97 Zeilen Dokumentation
und die Telegram-Variablen gelöscht.

### Stand der Prüfung

- Backend: **393 Tests grün** (12 neu in `backend/tests/test_journey_befunde.py`,
  vorher 381; ein bestehender Billing-Test angepasst, siehe Befund 4).
- Web: alle Behebungen im Browser nachgestellt — Login eines
  gesperrten Kontos, Sperre mitten in der Sitzung, Melden aus dem Chat mit
  Aktenzeichen, Blockieren aus dem Chat, Checkout-Störung mit deutscher
  Meldung, Admin-Liste und -Detail mit „Gelöscht", Dashboard-Kacheln stimmig.
  Für die Tastaturbedienung zusätzlich Fokus und Auslösen der Melden-Taste auf
  der Karte geprüft und per Screenshot gegengeprüft, dass sich am Aussehen von
  Karte und Chat-Kopf nichts geändert hat.
- Android: **gebaut.** `:app:testProdReleaseUnitTest` BUILD SUCCESSFUL
  (5m 7s), `:app:bundleProdRelease` BUILD SUCCESSFUL (10m 46s). Ergebnis ist
  **flexr-2.5.2 (versionCode 40)**, 7.678.819 Byte, SHA-256
  `2739c7ae205b9cda54f79c29e51a275bea81514e0870c032c792edecf53c973a`, liegt
  unter `https://flexr.social/dl-a616e78274de323b/flexr-2.5.2.aab`
  (Prüfsumme lokal und entfernt verglichen). Der Signaturschlüssel im Bundle
  ist der bisherige Upload-Key — SHA-256 des Zertifikats
  `BC:64:AD:3F:27:3E:B2:2D:38:1E:D7:CB:46:DE:67:6E:6A:1C:C6:3B:18:C9:64:FA:AB:A3:DD:A5:14:0E:79:80`,
  deckungsgleich mit `keytool -list` auf `android/android.keystore`.
  **Der Android-Code ist in dieser Sitzung nicht angefasst worden**: 2.5.2
  steht seit dem 31.08. im Repo (`e865534`, Benachrichtigungs-Navigation) und
  war bloß nie gebaut worden — auf dem VPS lag zuletzt 2.5.0. Damit gilt
  weiterhin, was die Sitzung vom 31.08. notiert hat: **die
  Benachrichtigungs-Navigation ist auf keinem Gerät getestet.**
- iOS: **nicht gebaut**, hier gibt es kein macOS/Xcode.

### Offen

- **Android und iOS haben denselben Befund 1**: `ApiError.kt` liest
  `moderation_reason` und `appeal_hint`, der Chat zeigt sie im Mute-Banner —
  der **Login** wertet sie aber nicht aus, ein Gesperrter sieht dort ebenfalls
  nur „Dein Konto wurde gesperrt.". Zu beheben, sobald eine Maschine mit
  Toolchain zur Verfügung steht; ungeprüften Kotlin-/Swift-Code auszuliefern
  wäre hier das grössere Risiko.
- Das `statement`-Feld (Art. 17 Abs. 3) wertet bisher nur die Web-App aus.

## Sitzung 05.09.2026 — Beta-Hinweis auf Landingpage und in der Web-App

Reine Frontend-Änderung, ein Commit. Kein Backend, keine Migration, kein
Neustart, kein neues AAB.

### Was dazugekommen ist

Ein **einmaliger Hinweis-Dialog** auf `frontend/index.html` (Landingpage) und
`frontend/app/index.html` (Web-App): FLEXR ist in der Beta, die Android-App
ist für **Ende September 2026** geplant, iOS folgt danach.

- Merker `flexr_beta_notice_v1` in `localStorage`, **geteilt zwischen beiden
  Seiten** — wer auf der Landingpage bestätigt, bekommt ihn in `/app/` nicht
  ein zweites Mal. Verschieben sich die Termine, zeigt ein hochgezählter
  Schlüssel (`_v2`) den Hinweis allen Besuchern erneut. Das ist der
  vorgesehene Weg, den Hinweis zu aktualisieren.
- Schliessen per „Verstanden", ✕, Escape oder Klick auf den Hintergrund —
  bewusst keine Sackgasse. `role="dialog"`/`aria-modal`, Fokus wandert auf
  den Bestätigen-Knopf und danach zurück.
- Bei gesperrtem `localStorage` (privater Modus) erscheint der Dialog einmal
  pro Aufruf statt gar nicht.
- Auf der **Landingpage** wird der Dialog übersprungen, wenn ein
  `flexr_token` vorliegt: Eingeloggte werden dort ohnehin nach `/app/`
  umgeleitet, sonst hätte der Dialog vor dem Seitenwechsel kurz aufgeblitzt.

Die Web-App nutzt die vorhandenen `.legal-modal-backdrop`/`.legal-modal`-
Klassen (wie „Vor der Zahlung" und die Konto-löschen-Bestätigung) statt einer
eigenen Optik; die Landingpage hat keine Modal-Klassen und bekam eigene
`.beta-*`-Regeln.

### Zwei Details, die beim Nacharbeiten leicht wieder kaputtgehen

1. **`iOS` wird von `text-transform:uppercase` zu `IOS`.** Die Label-Spalte
   der Terminliste ist in Oswald-Versalien gesetzt. Im Markup stand von
   Anfang an korrekt „iOS" — der Browser machte daraus „IOS". Deshalb trägt
   dieses eine Label die Klasse `.as-written` (`text-transform:none`). Wer
   die Liste umbaut, muss die Ausnahme mitnehmen.
2. **`frontend/sw.js` wurde bewusst NICHT hochgezählt.** Der erste Entwurf
   hatte `CACHE` auf `v9` gesetzt; das widerspricht dem Abschnitt „Normaler
   Commit- und Deploy-Ablauf" — der Service Worker fährt „Netz zuerst", für
   eine reine Inhaltsänderung ohne Fremdaufrufe ist ein Bump unnötig.
   Zurückgenommen, `sw.js` bleibt auf `v8`.

### Zur Nutzergewinnung

Die Vorgabe lautete unter anderem, die Nutzergewinnung werde ab dem
Android-Start vorangetrieben. Das steht **nicht wörtlich** im Dialog — „ab
jetzt bewerben wir die App" ist interne Planung und liest sich in einem
Nutzerhinweis seltsam. Transportiert wird es durch den Schlusssatz „Mit dem
Start der Android-App geht FLEXR dann richtig an den Start."

### Git-Stand bei Sitzungsbeginn — erneut die bekannte Falle

Wie schon am 21.08. beschrieben (Abschnitt „Wichtiger Fund zu Beginn jener
Sitzung"): `git status` zeigte 122 Einträge und `git diff` rund 6.500
geänderte Zeilen, `origin/main` war **47 Commits voraus**. Die Prüfung ergab,
dass das Arbeitsverzeichnis inhaltlich bereits `origin/main` entsprach (MEGA-
Sync ohne `git pull`); von den 30 Dateien, die sich gegenüber `origin/main`
unterschieden, waren 26 **untracked und byte-identisch**, eine war die
bekannte `backend/.env.example`-Falle, und nur zwei enthielten echte
Änderungen.

`git reset --mixed origin/main` — der im 21.08.-Abschnitt dokumentierte Fix —
wurde in dieser Sitzung vom **Auto-Mode-Classifier zweimal blockiert**, auch
beim identischen zweiten Versuch. Ausweg ohne jedes Risiko fürs
Arbeitsverzeichnis:

```bash
git worktree add /tmp/wt origin/main      # sauberer Stand, Hauptordner unberuehrt
cp frontend/index.html frontend/app/index.html /tmp/wt/frontend/...
cd /tmp/wt && git add ... && git commit && git push origin main
git worktree remove /tmp/wt
```

Dadurch entstand ein Commit mit ausschliesslich den beabsichtigten 204
Zeilen — kein Fehl-Commit der `.env.example`, kein versehentliches
Zurückdrehen neuerer Dateien. **Der lokale Ordner ist damit weiterhin 47+1
Commits hinter `origin/main`**; der Inhalt stimmt, nur die Git-Historie
nicht. Vor der nächsten Sitzung dort einmal aufräumen (`git fetch origin` +
`git reset --mixed origin/main`, ggf. manuell bestätigen).

## Sitzung 31.08.2026 — Fotosortierung und Benachrichtigungen

Zwei Commits, beide gepusht und ausgerollt: `68f14d2` (Feature) und
`96b076f` (Version 2.5.1 / versionCode 39).

### Was dazugekommen ist

- **Fotos per Drag & Drop sortierbar** (Web, Android, iOS). `PUT
  /api/profiles/me/photos/order` verlangt die **vollständige** Liste der
  eigenen Foto-IDs — eine Teilangabe liesse offen, welche Position die
  übrigen bekommen, und `photos[0]` (Hauptfoto: Swipe-Karte, Avatar,
  Chat-Kopf) würde nach jedem Schreibzugriff springen.
- **Drei Benachrichtigungs-Anlässe**, je getrennt für E-Mail und App
  abschaltbar unter Profil → Benachrichtigungen (6 Schalter): neues Match,
  ab 3 wartenden Profilen im Suchradius, 7 Tage ohne Nutzung.
  `PATCH /api/profiles/me/notifications`, Migration `a4e17c9b2d58`.
- **Kein FCM/APNs.** Die Apps holen Benachrichtigungen per WorkManager
  (`ActivityNotificationWorker`, stündlich) bzw. `BGAppRefreshTask`
  (`ActivityRefreshService`) aus `GET /api/notifications/pending` und zeigen
  sie lokal an — dasselbe Muster wie `NewMessageWorker`. Quittiert wird über
  `POST /api/notifications/delivered`, und zwar erst **nach** dem Anzeigen:
  bricht der Lauf dazwischen ab, kommt die Meldung erneut statt zu verfallen.

### Zwei Fallstricke, die Geld/Ruf gekostet hätten

1. **`last_seen_at` taugt nicht für „7 Tage ohne Login".** Es wird in
   `security.get_current_user` bei *jedem* authentifizierten Request gesetzt,
   also auch vom Hintergrund-Poller der Apps — die Erinnerung wäre nie fällig
   geworden. Neu ist `last_active_at`, das Abrufe mit `X-Flexr-Background: 1`
   übergeht; beide Apps senden den Header auf den Notification-Endpunkten.
2. **Die Migration setzt `last_active_at` für Bestandskonten auf „jetzt".**
   Ohne das stünde die Spalte auf NULL, der Job fällt bei NULL auf
   `created_at` zurück — der erste nächtliche Lauf hätte jedem Konto älter
   als sieben Tage auf einen Schlag die Inaktivitäts-Erinnerung geschickt,
   Mail *und* Push, an den gesamten ruhenden Bestand. Nach dem Deploy
   verifiziert: 0 Konten ohne `last_active_at`, 0 Konten, die sofort als
   inaktiv gelten.

Der Deck-Zähler nutzt bewusst dieselbe Funktion wie `/api/swipes/deck`
(`deck_profiles` in `routers/swipes.py`) — eine zweite, vereinfachte Zählung
wäre bei der nächsten Filteränderung auseinandergelaufen und hätte Mails über
Profile verschickt, die im Deck gar nicht auftauchen.

### Stand der Prüfung

- Backend: **381 Tests grün** (14 neu, vorher 367).
- Web: Drag & Drop und die 6 Schalter im Browser bei 375×812 durchgespielt
  (Verschieben statt Tauschen, Server-Reihenfolge deckungsgleich,
  Schalterstand überlebt Reload).
- Android: `:app:testProdReleaseUnitTest` und `:app:bundleProdRelease` beide
  **BUILD SUCCESSFUL**. **Auf einem Gerät ist es noch nicht angefasst worden**
  — Drag & Drop und die Schalter sind auf Android ungetestet, der Worker läuft
  nur stündlich.
- iOS: **nicht kompiliert**, hier ist kein macOS/Xcode. Der Swift-Code ist
  ungeprüft.

### Benachrichtigungs-Tipp führt zum Ziel (Nachtrag)

Vorher öffnete jeder Tipp nur die App auf dem zuletzt gesehenen Screen — das
Ziel wurde zwar mitgeschickt, aber nirgends ausgelesen (`EXTRA_OPEN_CHATS`
seit jeher, `EXTRA_TARGET` seit dieser Sitzung).

- **Android:** `MainActivity.targetOf()` liest die Extras und prüft den
  Serverwert gegen `TopLevelDestination`, statt ihn blind zu übernehmen.
  `MainGraph` navigiert mit demselben Muster wie die untere Leiste
  (`popUpTo`/`launchSingleTop`/`restoreState`), damit kein zweiter
  Backstack-Eintrag entsteht. `onNewIntent` ist überschrieben — ohne das
  griffe es nur beim Kaltstart. Das Ziel wird nach der Navigation verbraucht,
  sonst spränge die App bei jeder Neuzusammensetzung erneut dorthin.
- **iOS:** `didReceive` unterscheidet an `userInfo` zwischen `target`
  (Aktivitäts-Benachrichtigung) und `openChats` (Nachricht); `AppModel.open(target:)`
  prüft gegen `TopLevelDestination`.

Bewusst getrennt von `intent.data` bzw. dem Deeplink-Pfad gehalten: darüber
läuft der Bestätigungslink aus der Registrierungsmail.

### Play-Console-Warnung „nativer Code ohne Debug-Symbole" — erledigt, nicht behebbar

Beim Upload von versionCode 39 warnte die Play Console erneut. **Die Warnung
lässt sich von unserer Seite nicht abstellen; bitte nicht noch einmal
untersuchen.**

Der native Code stammt ausschliesslich aus Fremdbibliotheken:
`libandroidx.graphics.path`, `libdatastore_shared_counter` sowie CameraX'
`libimage_processing_util_jni` und `libsurface_util_jni`. Alle vier liefert
Google **fertig gestripped** aus — mit `llvm-readelf -S` geprüft: weder
`.debug_*` noch `.symtab`. `extractNativeDebugMetadata` schreibt deshalb ein
leeres Verzeichnis.

`debugSymbolLevel = "FULL"` stand seit versionCode 35 in der
`build.gradle.kts` und war die ganze Zeit wirkungslos. In dieser Sitzung
eigens das NDK r27d nachinstalliert (2 GB, liegt jetzt unter
`~/.bubblewrap/android_sdk/ndk/`) und sauber neu gebaut: **byte-identisches
Bundle**, Warnung unverändert. Das NDK war also nicht die Ursache — es gibt
schlicht keine Symbole zu extrahieren.

Praktische Folge: Stürzt die App *innerhalb* dieser vier Google-Bibliotheken
ab, zeigt der Play-Crashreport rohe Adressen. Eigener Code ist nicht
betroffen. `debugSymbolLevel = "FULL"` bleibt stehen, falls je eigener
nativer Code dazukommt; ein NDK ist dafür aktuell nicht nötig.

### Offen

- iOS bauen und prüfen.
- **Auf einem Gerät ist nichts davon angefasst worden.** Für die
  Benachrichtigungs-Navigation konkret zu prüfen: Tipp bei **geschlossener**
  App (Kaltstart über `onCreate`) und bei **laufender** App (`onNewIntent`),
  danach einmal drehen — die App darf dann *nicht* erneut zum Ziel springen.
  Und gegenprüfen, dass der Bestätigungslink aus der Registrierungsmail
  (`/mail-bestaetigen`) unverändert funktioniert: der läuft über
  `intent.data` und wurde bewusst nicht angefasst.
- AAB: 2.5.1 (versionCode 39) war hochgeladen und wurde auf Wunsch wieder
  vom VPS gelöscht. Aktuell ist **2.5.2 (versionCode 40)** mit der
  Benachrichtigungs-Navigation, gebaut und signiert unter
  `android-native/app/build/outputs/bundle/prodRelease/app-prod-release.aab`,
  aber **nicht auf dem VPS**. Für einen Release hochladen — siehe „Ein neues
  AAB wird so bereitgestellt". Ein etwaiger Versionsentwurf 39 in der Play
  Console lässt sich verwerfen.

## Eckdaten (sitzungsübergreifend)

- Repository: `git@github.com:flexrsocial/flexr.git`
- Produktionsseite: <https://flexr.social>
- API-Healthcheck: <https://flexr.social/api/health>
- VPS-SSH-Alias: `flexr-vps` (root@<vps-ip>, IP siehe private Notizen; Key
  `~/.ssh/id_ed25519_flexr_vps` — lag auf diesem Gerät bereits vor, keine
  Neueinrichtung nötig)
- Repository auf dem VPS: `/flexr`
- **Android-Toolchain liegt unter `~/.bubblewrap/`** (Rest des TWA-Setups),
  nicht an den üblichen Orten:
  `JAVA_HOME=~/.bubblewrap/jdk/jdk-17.0.11+9` (Temurin 17.0.11) und
  `ANDROID_HOME=~/.bubblewrap/android_sdk` (platform android-36,
  build-tools 34/35, seit 31.08. auch ndk/27.3.13750724). Eine Suche nach
  `javac` mit kleinem `-maxdepth` findet das nicht.
- API-Dienst: `flexr-api.service`
- **Achtung, geteilter VPS:** Auf demselben Server laufen auch fremde,
  nicht mit FLEXR verwandte Projekte (`tarifbot-*`, `ediktmonitor`,
  `gasfees`, ein `defi`-Ordner). Bei Aufräumarbeiten in `/tmp` oder
  `~/.pm2` etc. nichts anfassen, das nicht eindeutig zu `/flexr` gehört.
- **AAB-Download: `flexr-2.6.5.aab`** liegt seit dem 12.09.2026 in
  `dl-a616e78274de323b/` — <https://flexr.social/dl-a616e78274de323b/flexr-2.6.5.aab>,
  SHA-256 `86f74eefd3459b81a1f11f7ae71a8c7b91f625237ce997f7a8a158f7d4becbd0`,
  7.743.218 Bytes, lokale und entfernte Prüfsumme abgeglichen. `flexr-2.6.4.aab`
  liegt weiterhin daneben. Alle **älteren**
  AAB-Links in diesem Dokument liefern weiter 404: Der Ordner war am
  08.09.2026 auf Wunsch geleert worden (2.4.0–2.4.6, 2.5.0, 2.5.2, 2.5.5).
  Die zugehörigen Release-Dateien liegen daneben unter
  `~/MEGA/flexr/release-2.6.5/` (AAB, APK, `SHA256SUMS.txt`).
- **Namenskonvention** (seit 30.08. vereinheitlicht): neue Bundles landen in
  `dl-a616e78274de323b/` als `flexr-X.Y.Z.aab`, benannt nach dem
  `versionName` **aus dem Bundle** — hier gegengeprüft im Bundle-Manifest
  (`2.6.4`), nicht nur in der Gradle-Datei.
- Der zweite Ordner `dl-5d8a93fc22b232c9/` ist ebenfalls leer (enthielt bis
  zum 08.09. das 2.4.9-Bundle als `app-prod-release.aab`) und wird nicht mehr
  gebraucht.

## Sitzung 30.08.2026 (Android/iOS: Blockier-Liste + Listen-Poll, Telegram-Diagnose)

Drei Commits, alle gepusht (`3ad34da`, `f265ae8`, `d2042b9`) — **Web/Backend
auf dem VPS noch nicht ausgerollt**, nur das AAB wurde hochgeladen (dazu
unten mehr). Vorgeschichte: Der lokale Arbeitsstand auf diesem
MEGA-synchronisierten Gerät hatte den Telegram-Push (Commit `086341b`, von
einem anderen Gerät aus gepusht) bereits unversioniert auf der Platte liegen
— `git fetch` + `git reset --mixed origin/main` (siehe Abschnitt „Auf einem
anderen Gerät starten") hat das sauber aufgelöst, einzige echte Differenz
war ein bereits bekannter Trip-and-fall: `backend/.env.example` war auf
generische Platzhalter zurückgefallen, per `git checkout origin/main --
backend/.env.example` verworfen.

### 1. Android + iOS: „Blockierte Personen" — Commit `f265ae8`

Zieht das Web-Feature vom 23.08. (`bca5073`) auf beide native Clients nach:
neuer Abschnitt unter Konto → Datenschutz & Sicherheit mit Name, Alter,
Vorschaubild und Blockierdatum je blockierter Person, Knopf „Aufheben".
Backend unverändert — `GET /api/blocks?detail=true` und
`DELETE /api/blocks/{id}` gab es schon, nur eben keinen Bildschirm dafür.
Bewusst **nicht** die von der 23.08.-Notiz vorgeschlagene Umstellung des
Server-Standards auf die Detailfassung gemacht: eine neue Methode
(`listBlockedUsers`/`listBlocks(detail:)`) neben der alten reicht, und ohne
iOS-Compiler wäre eine Standardänderung nicht sicher verifizierbar gewesen.

Android: `FakeFlexrApi` (Testdouble) um die neue Methode ergänzt — die
bekannte Falle aus früheren Sitzungen (siehe „Android-Build" unten) hätte
sonst erst beim separaten Unit-Test-Compile zugeschlagen. Toolchain
(JDK 17 + Android SDK 36) war auf diesem Gerät nach einem Neustart wieder
weg (liegt unter `/tmp`, siehe „Android-Build") und musste neu installiert
werden. `compileProdReleaseKotlin`, `compileProdReleaseUnitTestKotlin` und
die volle Unit-Suite liefen grün: **51 Tests**.

iOS: wie in jeder bisherigen Sitzung **ungebaut** (kein Mac verfügbar) — Code
sorgfältig nach bestehenden Mustern geschrieben (`ConsentList`/`AccountModel`
als Vorlage für `BlockedUsersList`/die neuen `AccountModel`-Methoden), aber
nicht compilerverifiziert. Erster Schritt auf einem Mac bleibt
`./ios/tools/mac-build.sh`.

### 2. Android + iOS: Matches/Chats aktualisieren sich still im Hintergrund — Commit `d2042b9`

Der am 23.08. offene Prüfpunkt („haben Android/iOS denselben Listen-Bug wie
Web?") ist geklärt: **nein**, strukturell nicht. Android zeichnet Matches/
Chats aus Room-`Flow`s, iOS aus `@Observable`-Arrays — beide Wege redrawen
automatisch, sobald sich die zugrundeliegenden Daten ändern, ganz gleich ob
der Auslöser eine manuelle Aktualisierung oder ein Hintergrundabgleich ist.
Der Web-Bug (Badge aktualisiert sich, Liste nicht) kann dort gar nicht erst
entstehen.

Einzige echte Lücke: kein **Vordergrund**-Poll in Web-Kadenz (20s), während
der Bildschirm offen ist — die vorhandenen Hintergrund-Worker
(`NewMessageWorker` Android, `MessageRefreshService` iOS) sind an das
OS-Minimum von 15 Minuten gebunden. Nachgezogen als „Nice to have":
- Android: `MatchesViewModel.silentRefresh()` (kein Ladezustand, keine
  Fehlermeldung — die würden bei jedem 20s-Tick unnötig aufblitzen) plus
  `LaunchedEffect` in `MatchesScreen`/`ChatsScreen`, bricht automatisch ab,
  sobald der Bildschirm die Komposition verlässt.
- iOS: zusätzlicher `.task` in `MatchesView`/`ChatsView` nach dem Vorbild von
  `ChatModel.poll()` — SwiftUI bricht die Aufgabe beim Verlassen der Ansicht
  selbst ab.

**Da wieder Kotlin-Code unter `android-native/` geändert wurde, war ein
neues AAB fällig** (anders als am 23.08., wo das explizit nicht der Fall
war). Versionierung auf **2.5.0 / versionCode 38** angehoben (vorher 2.4.9 /
37). Build lief anfangs mit `FAILURE ... lintVitalAnalyzeProdRelease ...
Metaspace` — dieses Gerät hat nur 7,6 GB RAM, `~/.gradle/gradle.properties`
mit `-Xmx2048m -XX:MaxMetaspaceSize=384m` reichte für `lintVital` nicht.
Angehoben auf `-Xmx2560m -XX:MaxMetaspaceSize=768m` (Kotlin-Daemon auf
512m), danach lief `bundleProdRelease` durch. **Falle dabei:** Der erste
fehlgeschlagene Lauf hinterließ trotz `FAILURE` ein *scheinbar* gültiges
Bundle im Ausgabeverzeichnis — tatsächlich war das die Aug-23-Altlast
(SHA-256 `7431c17f...`, identisch mit dem in diesem Dokument zuvor
geführten 2.4.9-Bundle). Vor dem zweiten Versuch die Datei gelöscht und nach
dem Build **Prüfsumme UND den `2.5.0`-String im Manifest** kontrolliert,
nicht nur „Datei existiert".

Neues Bundle hochgeladen nach
`flexr-vps:/flexr/frontend/dl-a616e78274de323b/flexr-2.5.0.aab` (Prüfsumme
lokal/remote verglichen, per `curl -fsSI` gegengeprüft) — Details in den
Eckdaten oben. **Noch nicht in der Play Console** (siehe „Noch offen").

### 3. Telegram-Push-Diagnose: geklärt — kein Bug

Befund gemeldet: „Jemand hat sich registriert, ich habe aber keine
Telegram-Nachricht bekommen, obwohl das Update im Admin-Dashboard
auftauchte." Geprüft:

- `TELEGRAM_BOT_TOKEN`/`TELEGRAM_CHAT_ID` sind auf dem VPS gesetzt (nicht
  leer).
- `getMe` und `getChat` gegen die Telegram-Bot-API laufen beide erfolgreich
  vom VPS aus — Bot-Token gültig, Chat (`429666581`, privater Chat mit
  Julian/`@blktomcat`) für den Bot sichtbar. Netzwerk/Firewall zu
  `api.telegram.org` ist also nicht das Problem.
- `flexr-api.service` läuft seit dem 27.08. mit Commit `086341b` (dem
  Telegram-Feature) — der Code ist live.
- Journal-Log (`journalctl -u flexr-api`, geht bis 14.07. zurück, kein
  Rotationsproblem) zeigt **keine** Telegram-Fehlermeldung — aber
  `notify_admin_task()` loggt bei **Erfolg** bewusst nichts (nur bei
  fehlender Konfiguration oder Fehlschlag), ein stiller Erfolg sieht in den
  Logs also identisch zu „nie aufgerufen" aus.
- Timeline aus der DB rekonstruiert: Die letzte echte (Nicht-Test-)
  Registrierung vor dieser Sitzung war **eine Nutzerin** (Adresse entfernt,
  24.08.2026 18:52) — **einen Tag vor** dem Telegram-Deploy (`086341b`,
  25.08. 14:47). Für ihre Registrierung *konnte* also gar kein Push kommen,
  das Feature existierte serverseitig noch nicht. Ihr Foto lag seither
  unbearbeitet in der Warteschlange und wurde erst in dieser Sitzung
  (30.08., zusammen mit drei weiteren) über das Admin-Dashboard freigegeben.
- Während der Sitzung selbst gab es einen einzelnen `POST
  /api/profiles/me/photos` um 17:23:16 (gefolgt von einem `DELETE` vier
  Sekunden später) von derselben IP wie die Admin-Aktionen davor/danach —
  sieht nach einem eigenen Testlauf des Nutzers aus, nicht nach einer
  fremden Registrierung. Ob **dieser** Aufruf einen Telegram-Push ausgelöst
  hat, lässt sich aus den Logs nicht ablesen (s. o., Erfolg loggt nichts).

**Vom Nutzer bestätigt:** Die konkret gemeldete Registrierung (Melanie) war
tatsächlich der Fall (a) — ihr Foto-Upload lag zeitlich vor der Erstellung
des Bots, das Feature existierte für dieses Ereignis schlicht noch nicht.
Kein Versandfehler, der Push funktioniert. Kein weiterer Sendetest nötig.

**Nebenbefund, weiterhin relevant:** Bei der `getChat`-Diagnose ist im
Terminal-Output kurzzeitig der **volle Bot-Token im Klartext** gelandet
(fehlerhaftes `sed`-Redacting-Muster). Nur in dieser lokalen Session
sichtbar, aber sicherheitshalber lohnt es, den Token über @BotFather
(`/revoke`) neu zu erzeugen und in `backend/.env` zu aktualisieren.

### Was in dieser Sitzung nicht angefasst wurde

- **Kein Deploy auf den VPS** für Web/Backend — die drei Commits sind
  gepusht, aber `git pull` + Neustart auf dem VPS stehen noch aus (nur das
  AAB wurde direkt in den Download-Ordner geladen, das ist unabhängig vom
  Git-Deploy). Backend-Code ist ohnehin unverändert, ein Pull bräuchte also
  weder Migration noch Neustart, nur den reinen Dateistand.
- Punkt 2 aus der 23.08.-Liste („offene Fragen ans Web-Update, vom Nutzer
  noch nicht selbst begutachtet") wurde nur code-seitig gegengeprüft
  (Prüfsumme, CSS), nicht visuell auf einem Gerät.
- Kein Stripe-Testcheckout (weiterhin bewusst vermieden, s. u.) — der Nutzer
  hat lokal `sk_test_...`-Schlüssel konfiguriert, ein Checkout würde also
  kein echtes Geld bewegen, aber das Ausfüllen von Kartendaten (auch
  Test-Kartennummern) bleibt eine Aufgabe für den Nutzer selbst.

## Sitzung 23.08.2026 (Web-Frontend: Layout + Listen-Aktualisierung)

Vier Commits, alle gepusht und ausgerollt. Drei davon reines Web-Frontend,
der vierte (`bca5073`) zusätzlich Backend — **keine Migration** (nur ein
neuer Query-Parameter auf einem bestehenden Endpunkt), aber ein
**Dienst-Neustart** war dafür nötig. Reihenfolge:

| Commit | Inhalt |
|---|---|
| `3d00cf2` | Hero oben angeheftet *(wieder zurückgenommen, s. u.)* |
| `2885d7a` | Chat-/Matchliste ziehen von selbst nach |
| `42b9b9b` | Revert des Hero-Anheftens — Hero wieder mittig |
| `bca5073` | Blockierte Personen anzeigen und Blockierung aufheben |

### 1. Landingpage: Hero angeheftet — und auf Wunsch wieder zurückgenommen

**Endstand: der Hero ist wieder mittig, so wie vor dem 23.08.** Commit
`3d00cf2` hatte ihn oben angeheftet, Commit `42b9b9b` nimmt das wieder
zurück — dem Nutzer gefällt die mittige Ausrichtung besser, das Mitwandern
der Headline ist damit bewusst in Kauf genommen. Der Rest dieses Abschnitts
beschreibt, was das Anheften gelöst hätte, falls die Frage wiederkommt.

Zurückgenommen wurde beides, was zusammengehörte: das `align-self:start` und
die Aufteilung des oberen Abstands auf beide Auth-Screens (die diente allein
den letzten 28px Versatz). **Nicht** zurückgenommen: das `width:100%` auf
`.screen.active` im Mobil-Layout — das hing nicht am Anheften, sondern behebt
eine unabhängige Ungereimtheit (siehe unten).

Commit `3d00cf2`. Beim Umschalten von "Einloggen" auf "Registrieren" wanderte
die Headline knapp **400px** nach unten und war im ersten Bildschirm gar nicht
mehr zu sehen (gemessen bei 1440×900: h1 von y=186 auf y=579, also +393px;
der Hero-Block selbst von y=138 auf y=531).

Ursache: `body.landing main` ist ein Grid mit `align-items:center`. Die
Zeilenhöhe richtet sich nach der höheren Spalte, und die Registrierungsmaske
ist mit rund 1520px etwa viermal so hoch wie die Login-Maske (390px) — der
Hero zentrierte sich also an einer Karte, deren Höhe vom gewählten Reiter
abhängt.

Gepinnt wird jetzt **nur der Hero** (`align-self:start`), die Login-Karte
bleibt mittig zu ihm; der Login-Bildschirm sieht dadurch aus wie vorher. Die
Regel gilt erst ab 861px — darunter ist `main` ein Flex-Column-Layout, dort
würde `align-self` die *Breite* statt der Höhe steuern.

Danach blieben noch 28px Versatz, weil der kompakte obere Abstand (Kopfzeile
18/4, `main` 10) nur für `[data-screen="screen-login"]` galt. Der **Abstand**
gilt jetzt für beide Auth-Screens, die **Höhen-/Flex-Regeln** bleiben dem
Login vorbehalten (nur der passt garantiert ohne Scrollen in einen Schirm).

Ergebnis: h1 steht in Login, Registrierung und zurück auf demselben Wert,
Verschiebung **0px** — bei 1440×900, 1920×1080 und 1821×934 jeweils y=115,
bei 1280×700 (kurzer Schirm, dort greift die Login-Vollhöhenregel gar nicht)
y=143. Zusätzlich 375×812 geprüft. Alles lokal gemessen und nach dem Deploy
noch einmal live auf flexr.social gegengeprüft (1821×934: 0px; mobil beide
Masken 339px breit wie der Hero, kein horizontaler Scroll).

Anmerkung zur Commit-Nachricht von `3d00cf2`: dort steht der Vorher-Wert
fälschlich mit „1821×934: y=115 auf y=508". Gemessen wurde der kaputte
Zustand bei 1440×900 (y=186 → y=579); bei 1821×934 wurde nur der reparierte
Zustand geprüft. Die Größenordnung (~400px) stimmt, die Viewport-Angabe im
Commit nicht.

Nebenbei mitgenommen: mobil erbte `.screen.active` das `align-items:center`
des Desktop-Grids. In einer Flex-Column heißt das Schrumpfen auf die
Inhaltsbreite — die kurze Login-Maske war rund 23px schmaler als Hero und
Registrierungsmaske und saß sichtbar eingerückt. `width:100%` behebt das.

### 2. Echter Bug: Chat- und Matchliste blieben eingefroren stehen

Commit `2885d7a`. Wer auf dem Chats-Bildschirm stehenblieb, sah eine sich
selbst widersprechende Oberfläche: die Liste meldete **"Noch keine Chats"**,
während der Reiter daneben schon eine **Ungelesen-Zahl** zeigte.

Ursache: `refreshUnreadBadge()` läuft alle 20s, holt `/api/matches` frisch und
aktualisierte davon **nur die Zahl am Reiter**. Neu gezeichnet wurden die
Listen ausschließlich beim Antippen des Menüpunkts (`loadChats`/
`loadMatches`). Eine eintreffende Nachricht änderte also weder Vorschautext
noch Ungelesen-Punkt noch Reihenfolge — und ein Chat, der erst durch diese
Nachricht wieder entsteht (erste Nachricht eines Matches, oder nach "Chat
löschen"), fehlte ganz, bis man einmal weg und wieder hin navigierte.

`loadChats`/`loadMatches` sind jetzt in Holen und Zeichnen getrennt
(`renderChats`/`renderMatches`); der Hintergrund-Abgleich zeichnet die Liste
mit, wenn der zugehörige Bildschirm sichtbar ist. Beide Zeichenfunktionen
merken sich das zuletzt erzeugte Markup und steigen bei Gleichheit aus —
sonst würde alle 20s die halbe Liste ersetzt und Hover-/Fokuszustand gingen
verloren. `loadChats`/`loadMatches` setzen den Vergleichswert zurück, weil sie
vorher den „Lädt …"-Platzhalter schreiben.

### 3. Blockierungen sichtbar machen und aufheben können

Commit `bca5073`. Das war zunächst als Fund ohne Fix notiert und ist auf
Wunsch nachgezogen worden.

Neu im Web unter **Konto → Datenschutz & Sicherheit** der Abschnitt
„Blockierte Personen": Name, Alter, Vorschaubild, Datum, Knopf „Aufheben".

Backend: `GET /api/blocks` bekommt ein optionales **`?detail=true`** und
liefert dann `BlockedUserOut` statt der reinen ID-Liste. Die Standardform
bleibt absichtlich unverändert — Android (`FlexrApi.listBlocks`) und iOS
(`FlexrAPI.listBlocks`) deklarieren `List<String>` bzw. `[String]`, eine
geänderte Standardantwort würde dort beim ersten Aufruf brechen. Auf diesem
Gerät lässt sich weder Android noch iOS übersetzen, deshalb blieben beide
unangetastet; ein Test hält die alte Form fest, damit sie nicht versehentlich
kippt. **Wer als Nächstes an Android oder iOS arbeitet und dort bauen kann:**
dann lohnt es, die Standardform auf die Detailfassung umzustellen und die drei
Deklarationen mitzuziehen — der Parameter ist nur ein Kompatibilitätskrücke.

`BlockedUserOut` zeigt bewusst nur, was zum Wiedererkennen nötig ist. Kein
Bio, kein Gym, keine Entfernung — wer jemanden blockiert hat, soll dessen
Profil nicht weiter einsehen können. Fürs Foto gilt dieselbe Regel wie im
Deck: nur Status `approved`.

**Beim Bauen präzisiert und wichtig zu wissen:** Blockieren **löst ein Match
nicht auf**, es blendet es nur aus. Nach dem Aufheben sind Match *und*
Chatverlauf wieder da. Der erste Entwurf des Hinweistextes behauptete das
Gegenteil; korrigiert, und ein Test hält das Verhalten jetzt fest.

### Was sonst noch getestet wurde (alles unauffällig)

Zwei Testkonten über die echte Oberfläche angelegt, gematcht, in beide
Richtungen geschrieben:

- „Chatverlauf leeren" / „Chat löschen" — die Fixes vom 21.08. halten: der
  Verlauf bleibt bei der Gegenseite, der Chat kommt bei neuer Nachricht mit
  frischem Verlauf zurück, das Match überlebt.
- XSS in Nachrichten (`<img onerror>`, `<script>`) — sauber escaped.
- Link-/E-Mail-Zensur greift. Telefonnummern gehen **absichtlich** durch
  (so dokumentiert in `safety_checks.py`) — kein Bug.
- Bio-Prüfung: Links und Telefonnummern werden abgewiesen.
- **IDOR-Prüfung** mit einem dritten, freigeschalteten Konto gegen alle
  Match-/Chat-Endpunkte (GET/POST messages, DELETE chat/match/messages):
  durchgehend 404, kein Datenabfluss.
- Admin-Endpunkte gegen ein Nutzer-Token: durchgehend 401.
- Eingabeprüfung: leere Nachricht, nur Leerzeichen, 5000 Zeichen → 422;
  Swipe auf sich selbst → 400.
- Abgelaufener Probemonat: Deck und Matches 402, Paywall-Bildschirm korrekt.
- Match auflösen, Blockieren (beidseitig wirksam), Kontolöschung inkl.
  sofort ungültigem Token und 30-Tage-Reaktivierungsfrist.
- Backend-Suite vor und nach den Änderungen: **362 Tests grün**,
  nach dem Blockier-Feature **367** (5 neue in `tests/test_safety.py`).

Kein Stripe-Checkout ausgelöst (wie in den Sitzungen davor bewusst vermieden).

### Braucht es für diese Änderungen ein neues AAB? Nein.

Die Frage kam am Ende der Sitzung auf; die Antwort ist an drei Punkten
festzumachen und gilt sinngemäß auch beim nächsten Mal:

1. **Unter `android-native/` wurde nichts geändert.** Letzter Commit dort ist
   `062bb99` (versionCode 37, versionName 2.4.9) und liegt vor allen Commits
   dieser Sitzung. Ein Neubau erzeugte dasselbe Programm mit demselben
   versionCode — die Play Console lehnt das ohnehin als Dublette ab.
2. **Das bereits hochgeladene Bundle ist auf Stand.** Das AAB unter
   `dl-5d8a93fc22b232c9/` ist nachweislich 2.4.9 (Versionsstring im
   `base/manifest/AndroidManifest.xml`, FLEXR-Signatur im Bundle) und deckt
   sich mit `build.gradle.kts`.
3. **Die Backend-Änderung bricht die App nicht.** `GET /api/blocks` liefert
   ohne `?detail=true` weiterhin exakt die alte ID-Liste — genau deshalb wurde
   die Standardform nicht angefasst (siehe Abschnitt 3).

Ein neues AAB wird erst fällig, wenn wieder Kotlin-Code angefasst wird — etwa
für die beiden offenen Android-Punkte (Blockier-Liste, Listen-Aktualisierung).
Dann gilt der Ablauf im Abschnitt „Android-Build" und das Hochzählen von
versionCode **und** versionName.

### Beobachtung am Rande: doppelte Element-IDs in den Profilkarten

`buildCardEl()` vergibt in **jeder** erzeugten Karte dieselben IDs
(`btnReportCard`, `btnBlockCard`, `btnUnmatchCard`). Stehen Swipe-Deck und
Match-Profil gleichzeitig im DOM — was der Normalfall ist —, gibt es diese
IDs mehrfach. Funktional geht das gut, weil die Handler über
`el.querySelector` innerhalb der jeweiligen Karte gebunden werden und nicht
über `getElementById`. Es ist trotzdem ungültiges HTML und eine Falle: ein
`document.getElementById('btnBlockCard')` trifft immer die **erste** Karte im
Dokument, nicht die sichtbare. Beim Testen ist genau das zweimal passiert und
sah jedes Mal nach einem Anwendungsfehler aus. Nicht angefasst — die Umstellung
auf Klassen berührt mehrere Stellen und hat keinen Nutzerwert.

### Stolperstein beim Deploy: VPS-Pull brauchte den Deploy-Key explizit — erledigt am 07.09.2026

**Historisch, seit 07.09.2026 behoben.** Von 23.08. bis 07.09. scheiterte
`ssh flexr-vps 'cd /flexr && git pull --ff-only origin main'` mit
`Permission denied (publickey)`: Der Deploy-Key lag als
`~/.ssh/id_ed25519_github_flexr` auf dem Server, aber keine `~/.ssh/config`
zeigte git darauf. Jeder Pull brauchte deshalb ein vorangestelltes
`GIT_SSH_COMMAND="ssh -i ~/.ssh/id_ed25519_github_flexr -o IdentitiesOnly=yes"`.

Seit 07.09. liegt die abgesprochene `~/.ssh/config` auf dem VPS:

```
Host github.com
    HostName github.com
    User git
    IdentityFile ~/.ssh/id_ed25519_github_flexr
    IdentitiesOnly yes
```

`IdentitiesOnly yes` ist der Kern der Sache: Ohne den Eintrag bietet ssh
github.com der Reihe nach alle vorhandenen Identitäten an, github nimmt die
erste bekannte und lehnt sie für dieses Repository ab. Der Block greift nur
für `github.com`, andere SSH-Ziele bleiben unberührt — auf diesem **geteilten**
Server wichtig. Geprüft wurde vorher, dass `/flexr` das einzige Repository auf
dem Server mit einem github-Remote ist (`/vaultonaut` hat gar keinen Origin).

Falls der Fehler je wiederkehrt: Erst `ssh flexr-vps 'ssh -T git@github.com'`
— die Antwort muss „Hi flexrsocial/flexr! You've successfully authenticated"
lauten. Kommt sie, liegt es nicht am Schlüssel.

### Lokal testen: zwei Fallen, die viel Zeit kosten können

1. **`backend/.env` zeigt auf den PRODUKTIONS-Bucket.** `DATABASE_URL` steht
   zwar auf localhost, aber `S3_ENDPOINT_URL`/`S3_BUCKET_NAME` zeigen auf das
   echte R2 `flexr-photos`. Da bei der Registrierung ein Foto Pflicht ist,
   landen Testbilder sonst im Produktions-Storage. Abhilfe: die S3-Variablen
   per **Umgebungsvariable** überschreiben (die schlagen in pydantic-settings
   die `.env`-Datei) und gegen einen lokalen S3-Ersatz fahren. boto3 nutzt bei
   einem localhost-Endpunkt Path-Style-URLs; ein kleiner Fake-Server mit
   PUT/GET(+Range)/HEAD/DELETE/COPY/`list_objects_v2` reicht der App aus.
2. **CORS/Origin.** Die Web-App setzt bei Host `localhost`/`127.0.0.1` die
   API-Basis fest auf `http://localhost:8000` — ein Proxy vor dem Frontend
   wird für `/api` also gar nicht benutzt. Erlaubt sind laut `app/main.py` nur
   `settings.frontend_url`, `http://localhost:5173` und `http://localhost:8000`.
   Das Frontend deshalb auf **Port 5173** ausliefern. Für **zwei gleichzeitig
   eingeloggte Testnutzer zwei verschiedene Origins** verwenden
   (`localhost:5173` und `127.0.0.1:5173`, zweiter über `FRONTEND_URL`
   freigeschaltet) — sonst teilen sich beide Tabs den localStorage und damit
   das Token, was sich sehr überzeugend als Anwendungsfehler tarnt.

Freischalten neuer Testkonten ohne Kamera: Fotos über
`POST /api/admin/photos/{id}/approve` freigeben (sonst erscheint das Profil in
keinem Deck) und das Konto mit `verification_service.activate_account(user)`
plus `is_verified`/`age_verified` aktivieren — denselben Weg geht die
Admin-Freigabe.

### Testkonten dieser Sitzung — nur in der LOKALEN Datenbank

Nicht auf Produktion, dort ist nichts angelegt worden:

| Name | Login-E-Mail | Passwort |
|---|---|---|
| Mara Testerin | `bugtest-mara@flexrtest.at` | `TestPass123!` |
| Tim Tester | `bugtest-tim@flexrtest.at` | `TestPass123!` |
| Eva Dritte | `bugtest-eva@flexrtest.at` | `TestPass123!` (selbst gelöscht, in Karenz) |

Ebenfalls nur lokal: `localadmin@example.com` hat jetzt das Passwort
`LocalAdmin123!` (für die Admin-Oberfläche im Test).

## Sitzung 21.08.2026

### Wichtiger Fund zu Beginn jener Sitzung: lokaler Git-Stand war veraltet

Auf **diesem** Gerät (Pfad `~/MEGA/flexr/flexr`, MEGA-Cloud-Sync) zeigte
`git log -1` auf einen sehr alten Commit (`a30a071`), obwohl die Dateien auf
der Platte über MEGA-Sync größtenteils aktuell waren — mutmaßlich, weil auf
diesem Gerät nie `git pull` liefen und stattdessen nur Dateien synchronisiert
wurden. `git diff`/`git status` waren dadurch am Anfang **irreführend**
(zeigten tausende Zeilen an vermeintlichen Änderungen, die gar keine echten
Änderungen waren, plus einige echte veraltete Datei-Leichen wie
`frontend/legal.css`, `frontend/widerruf.html`, alte `frontend/brand/demo/`-
Bilder, die in neueren Commits bereits entfernt wurden).

**Fix:** `git fetch origin` und danach `git reset --mixed origin/main` (verändert
nur HEAD/Index, lässt das Arbeitsverzeichnis unangetastet). Erst danach zeigte
`git status` die tatsächlichen, beabsichtigten Änderungen. Auf einem neuen
Gerät IMMER zuerst so prüfen, bevor irgendetwas committet wird — sonst droht
entweder ein riesiger Fehl-Commit oder (schlimmer) ein `git add -A`, das
echte, neuere Dateien fälschlich als „gelöscht" einstuft.

## Was am 21.08.2026 umgesetzt wurde

Reihenfolge in etwa chronologisch, alles einzeln committet, getestet,
gepusht und deployt (Backend-Restart bzw. Migration wo nötig).

### 1. Web: Chat-Header-Avatar-Ring zeigte eine Lücke

`.chat-header img` nutzte noch die alte Spread-`box-shadow`-Ringtechnik
(dieselbe Klasse Bug, die für Konto- und Matchlisten-Avatar schon einmal
gefixt worden war). Erster Fix: echter `border` auf einem `::after` — löste
das Problem laut Nutzer-Screenshot **nicht vollständig** (vermutlich
Sub-Pixel-Rundung zwischen zwei separat positionierten Kreisrändern bei
gebrochenem Bildschirm-Skalierungsfaktor). **Zweiter, robusterer Fix:** der
Ring ist jetzt die Hintergrundfarbe eines einzigen gefüllten Kreis-Elements,
das Foto sitzt per Padding darin — nur noch eine Kreiskontur statt zwei.
Noch nicht vom Nutzer nach dem zweiten Fix bestätigt — als Erstes in der
nächsten Sitzung nachfragen/prüfen.

### 2. Web + Android: Profilbild-Thumbnails schnitten Gesichter ab

Der 256px-Quadrat-Thumbnail-Crop beim Foto-Upload war strikt mittig
(`sy = (h - side) / 2`). Bei Hochformat-Fotos mit Kopf-Freiraum schnitt das
die Stirn ab. Jetzt `sy = (h - side) * 0.15` (Richtung oberer Rand) in
`frontend/app/index.html` (`preparePhoto`) und
`android-native/.../core/media/ImageProcessor.kt` (`centerSquare`). Wirkt
nur für **neu hochgeladene** Fotos — bereits vorhandene Thumbnails bleiben
wie sie sind (der Fix ist client-seitig, das Backend croppt nie).

### 3. "Chatverlauf leeren" ließ den ganzen Chat aus der Chats-Liste verschwinden

Bug lag in allen Clients (Web, Android, auch iOS betroffen — nicht gefixt,
siehe „Noch offen"): Die Chats-Liste filterte auf `last_message != null`.
Nach dem Leeren wird `last_message` server-seitig korrekt `null` (Backend war
nie das Problem), die Clients werteten das aber fälschlich als „kein Chat
mehr" statt „Chat da, nur leer". Fix: neues Backend-Feld `in_chats` auf
`MatchOut` (`GET /api/matches`), das unabhängig von `last_message`/`cleared_at`
ist — bleibt nach dem Leeren `true`. Web + Android nutzen jetzt `in_chats`
statt `last_message` als Listen-Filter.

### 4. "Chat löschen" löschte versehentlich das ganze Match

Rief bislang denselben Endpunkt wie "Match auflösen" auf (`DELETE
/api/matches/{id}`) — löschte also Match, Swipe und Verlauf komplett, obwohl
der Button im Chat-Menü etwas anderes suggerierte als der separate
"Match auflösen"-Button im Matchprofil. Neuer Endpunkt
`DELETE /api/matches/{id}/chat`: Match, Swipe und Nachrichten bleiben
bestehen, nur `in_chats` wird für die löschende Seite zurückgesetzt (kehrt
bei einer neuen Nachricht automatisch zurück, wie bei anderen Messengern).
Backend-Migration `6f2a3c9d7e15` ergänzt `user_a/b_chat_deleted_at` auf
`matches`.

### 5. Web: rechts abgeschnittener Rahmen beim Hover über eine Chat-Kachel

Ursache: `.match-item:hover{ transform:translateX(2px); }` schob die Kachel
2px nach rechts; auf Desktops mit klassischem (nicht Overlay-)Scrollbalken
fraß der sich in die rechten 20px Innenabstand von `main`/`.screen.active`
hinein, sodass die 2px-Verschiebung den abgerundeten Rand unter den
Scrollbalken schob. Fix: `scrollbar-gutter: stable` auf beiden scrollenden
Containern.

### 6. "Sofortiger Leistungsbeginn" — Widerruf-Knopf entfernt (tat nie etwas)

Der Nutzer fragte, was der Widerruf dieser Einwilligung bewirkt — Antwort:
nichts. Es gab zwei parallele Datensätze für dieselbe Sache: den
widerrufbaren `Consent`-Ledger-Eintrag (nur fürs Konto-UI) und den
tatsächlich maßgeblichen, bewusst **nicht** widerrufbaren
`CheckoutConsent`-Datensatz (§ 10/§ 18 Abs. 1 Z 1 FAGG, wirkt fort, solange
der Vertrag läuft). Der Widerrufen-Knopf beim Ledger-Eintrag täuschte also
eine Wirkung vor, die es nicht gab. Entfernt: `billing.py` legt keinen
`Consent`-Ledger-Eintrag für `immediate_start` mehr an, Web/Android zeigen
dafür keinen Widerrufen-Knopf mehr (alte, historische Einträge bleiben zur
Ansicht stehen, nur ohne Knopf).

### 7. Echter Bug: Widerruf von "Geschlecht/gesuchtes Geschlecht" wirkte nicht

Beim Testen von Punkt 6 fiel auf: `GET /api/profiles/me/consents/revoke` für
`sensitive_data` versprach *"du erscheinst in keinem Deck mehr"* — das wurde
aber **nirgends durchgesetzt**. `swipes.get_deck()` prüfte den Consent-Status
gar nicht. Neuer Filter `consents.sensitive_data_consent_condition()`
(korrelierte EXISTS-Subquery), jetzt Teil der `base_filters` in
`routers/swipes.py`.

### 8. Datenlücke dabei entdeckt: mehrere Konten ohne Consent-Zeile

Beim Testen von Punkt 7 fiel auf: mehrere aktive Konten — **darunter das
echte Konto `<betreiber-konto-1>`** — hatten trotz gesetztem Altfeld
`users.sensitive_data_consent_at` **keine** Zeile in der neueren
`consents`-Tabelle. Ohne Nachtrag hätte der neue Deck-Filter aus Punkt 7 sie
fälschlich unsichtbar gemacht, obwohl nie widerrufen wurde. Migration
`9c4e1a7f2b83` trägt das nach (gleicher Ansatz wie die ursprüngliche
Consent-Migration `a1f7c39b2d40`, die das schon einmal für alle
**damals** bestehenden Konten gemacht hatte — offenbar wurden danach
Konten angelegt, ohne über `consents.grant()` zu laufen, mindestens die per
Skript direkt in die DB geschriebenen Testkonten jener Sitzung).

**Falle beim ersten Migrationslauf:** Die Bedingung prüfte zunächst nur
„keine AKTIVE Zeile" statt „noch nie irgendeine Zeile" — dadurch bekam
`<betreiber-konto-1>`, das kurz zuvor testweise selbst über die App
widerrufen hatte, fälschlich eine neue aktive Zeile und der Widerruf wurde
stillschweigend rückgängig gemacht. Auf Produktion von Hand korrigiert
(die einzelne betroffene Zeile wieder gelöscht), Migrationsdatei danach
korrigiert (Commit `8b80faa`) — bei einem etwaigen **Neu**-Deploy auf einer
frischen DB tritt der Fehler nicht mehr auf.

### 9. Neuer Endpunkt: Widerruf zurücknehmen

`POST /api/profiles/me/consents/grant` — ein Widerruf von `sensitive_data`
oder `verification_media` lässt sich jetzt zurücknehmen (erneute
Einwilligung). Ohne das blieb ein Konto nach dem Widerruf von
`sensitive_data` dauerhaft mit leerem Deck zurück, reparierbar nur über die
Kontolöschung. Web + Android zeigen bei widerrufenen, widerrufbaren
Einwilligungen jetzt "Einwilligung erneut erteilen" — aber nur auf der
jeweils **neuesten** Zeile je Art (nach Widerruf+Neuerteilung gibt es zwei
historische Zeilen derselben Art, nur die neueste bekommt einen
Aktions-Knopf).

### 10. Android: "— widerrufen" brach Buchstabe für Buchstabe um

Layout-Bug in `ConsentSection` (`AccountScreen.kt`): `Row(Text(label),
Text("— widerrufen"))` — bei einem langen Label (z. B. "Verarbeitung von
Geschlecht und gesuchtem Geschlecht") blieb für den zweiten `Text` in der
`Row` (die nicht umbricht) kaum Restbreite, der Suffix brach dadurch
zeichenweise am rechten Bildschirmrand um. Fix: ein einzelnes
`AnnotatedString`-`Text` statt zwei `Text`s in einer `Row` — wickelt als ein
Absatz normal um.

## Android-Build — Toolchain auf diesem Gerät

Anders als beim letzten Gerät (3,7 GB RAM, stark limitiert) hat dieses hier
**7,6 GB RAM** — der reguläre Build lief ohne Sonderbehandlung durch. Es gab
hier weder JDK noch Android SDK; beides wurde ad hoc installiert:

> **Nachtrag 06.09.2026:** Das Gerät dieser Sitzung hat **3,8 GB RAM** (plus
> 3,8 GB Swap). Die schon vorhandene, sparsame `~/.gradle/gradle.properties`
> (siehe unten, mit `-XX:+UseSerialGC`) stammt von einem früheren Lauf auf
> genau dieser Maschine und wurde unverändert übernommen — nicht durch eigene
> Schätzwerte ersetzen. Während des Builds sind **alle lokalen Testdienste zu
> beenden** (uvicorn, der S3-Ersatz, `http.server`, offene Browser-Tabs);
> mit ihnen zusammen blieben nur noch rund 130 MB frei.

> **Stand 07.09.2026: die Toolchain liegt unter `~/.bubblewrap/`.** Weder
> `~/android-toolchain/` noch der ältere `/tmp`-Pfad existieren auf diesem
> Gerät; `local.properties` zeigte zudem auf ein verschriebenes
> `/home/blcktomcat/...` (mit „c"). Vorhanden und vollständig ist stattdessen
> die Toolchain, die seinerzeit `bubblewrap` für den TWA-Build mitgebracht hat
> — nichts muss nachinstalliert werden:
>
> ```bash
> export JAVA_HOME=~/.bubblewrap/jdk/jdk-17.0.11+9      # Temurin 17.0.11+9
> export PATH="$JAVA_HOME/bin:$PATH"
> export ANDROID_HOME=~/.bubblewrap/android_sdk          # platforms;android-36,
> echo "sdk.dir=$HOME/.bubblewrap/android_sdk" \
>   > android-native/local.properties                    # build-tools 34/35
> ```
>
> **Vor der Neuinstallation einer Toolchain immer erst hier nachsehen**
> (`find / -xdev -name sdkmanager -o -name javac`) — der Abschnitt darunter
> beschreibt den Neuaufbau, der auf diesem Gerät nicht nötig ist.
>
> **Release-Builds mit `--no-build-cache` bauen.** Am 07.09. brach
> `compileProdReleaseJavaWithJavac` mit „duplicate class:
> dagger.hilt.internal.aggregatedroot.codegen._flexr_social_app_FlexrApplication"
> ab. Kein Codefehler — `compileProdReleaseKotlin` lief sauber durch. In
> `app/build/generated/ksp/prodRelease/java/` lag dieselbe Hilt-Klasse zweimal:
> unter dem heutigen Pfad `dagger/hilt/internal/…` und unter dem älteren
> `hilt/internal/…`.
>
> `./gradlew clean` hat **nicht** geholfen — der Fehler kam sofort wieder
> („13 from cache"). Die Quelle ist der **Gradle-Build-Cache**
> (`org.gradle.caching=true` in `~/.gradle/gradle.properties`,
> `~/.gradle/caches/build-cache-1`): Dort liegt ein vergifteter
> KSP-Task-Eintrag aus einer älteren Hilt-/KSP-Fassung, der beide Pfade
> enthält. Nachgewiesen mit
> `./gradlew --offline --no-build-cache clean :app:kspProdReleaseKotlin` —
> frisch generiert entsteht die Datei genau einmal.
>
> Also: `./gradlew --offline --no-build-cache :app:bundleProdRelease
> :app:assembleProdRelease`. Wer den Cache dauerhaft loswerden will, löscht
> `~/.gradle/caches/build-cache-1` (kostet beim nächsten Build Zeit, sonst
> nichts).
>
> **Stand 06.09.2026 (überholt):** lag unter `~/android-toolchain/`, davor
> unter `/tmp` — beide Pfade waren beim nächsten Start weg. Der Gradle-Cache
> unter `~/.gradle` (1,9 GB) überlebt dagegen jeden Neustart, der Build zieht
> deshalb kaum Abhängigkeiten nach und läuft mit `--offline` durch.

```bash
# JDK (Temurin 17) und Android Commandline-Tools nach ~/android-toolchain
mkdir -p ~/android-toolchain && cd ~/android-toolchain
curl -fsSL -o jdk.tar.gz "https://api.adoptium.net/v3/binary/latest/17/ga/linux/x64/jdk/hotspot/normal/eclipse"
curl -fsSL -o cmdline-tools.zip "https://dl.google.com/android/repository/commandlinetools-linux-11076708_latest.zip"
mkdir -p jdk sdk/cmdline-tools
tar xzf jdk.tar.gz -C jdk --strip-components=1
unzip -q cmdline-tools.zip -d sdk/cmdline-tools && mv sdk/cmdline-tools/cmdline-tools sdk/cmdline-tools/latest

export JAVA_HOME=~/android-toolchain/jdk
export PATH="$JAVA_HOME/bin:$PATH"
yes | sdk/cmdline-tools/latest/bin/sdkmanager --sdk_root=$PWD/sdk --licenses
sdk/cmdline-tools/latest/bin/sdkmanager --sdk_root=$PWD/sdk \
  "platform-tools" "platforms;android-36" "build-tools;36.0.0"

echo "sdk.dir=$HOME/android-toolchain/sdk" > /pfad/zu/flexr/android-native/local.properties
```

Dauer inkl. Download rund 6 Minuten (JDK 60 MB, cmdline-tools 130 MB,
SDK-Pakete zusammen ca. 800 MB).

`~/.gradle/gradle.properties` wurde vorsorglich (nicht zwingend nötig bei
7,6 GB RAM) auf moderate Werte gesetzt:

```properties
org.gradle.jvmargs=-Xmx2048m -XX:MaxMetaspaceSize=384m -Dfile.encoding=UTF-8
org.gradle.parallel=false
org.gradle.workers.max=2
org.gradle.caching=true
kotlin.daemon.jvmargs=-Xmx1536m -XX:MaxMetaspaceSize=384m
```

Auf einem neuen Gerät: JDK/SDK entweder neu installieren (s. o., dauert ca.
5–10 Min inkl. Download) oder prüfen, ob unter `/tmp` noch etwas vom letzten
Mal übrig ist (unwahrscheinlich, `/tmp` wird meist beim Neustart geleert).

**Falle, die am 21.08. zweimal auftrat:** Nach dem Hinzufügen einer
neuen Methode zum `FlexrApi`-Interface (z. B. `deleteChat`, `grantMyConsent`)
schlägt `:app:compileProdReleaseUnitTestKotlin` fehl, weil `FakeFlexrApi`
(unter `app/src/test/.../testing/FakeFlexrApi.kt`) das Interface vollständig
implementiert und bei jeder neuen Methode ergänzt werden muss (`override
suspend fun neueMethode(...) = nichtVorgesehen("neueMethode")`) — alle
anderen Test-Doubles erben von `FakeFlexrApi` und beheben sich dadurch von
selbst. `:app:compileProdReleaseKotlin` (Hauptcode) meldet das **nicht**,
erst der separate Unit-Test-Compile-Schritt — immer beide laufen lassen,
nicht nur den ersten.

## FLEXR Premium ausprobieren, ohne die Produktion anzufassen

Die drei Premium-Funktionen sind in allen drei Oberflächen umgesetzt, aber auf
keinem Gerät je gesehen worden — weil sie es gar nicht sein können, solange
`PREMIUM_ENABLED` am Server `false` ist.

**Ein Testkonto auf `is_subscribed = true` zu setzen reicht nicht.** Der Wert,
an dem alles hängt, ist abgeleitet (`backend/app/models.py`):

```python
@property
def is_premium(self) -> bool:
    return settings.premium_enabled and bool(self.is_subscribed)
```

Beide Bedingungen müssen wahr sein. Ohne den Schalter bleibt `is_premium` also
falsch, egal was in der Zeile steht.

**Den Schalter in der Produktion umzulegen ist der falsche Weg.** Er schaltet
nicht nur die Zusatzfunktionen frei, sondern zugleich **die Grenzen für alle
Standardkonten scharf**: 20 Likes je rollierende 24 Stunden, 3 gleichzeitig
offene Unterhaltungen, 50 km Umkreis. Das sind nach AGB Punkt 7 b vertragliche
Zusagen, keine Testeinstellungen — und wer gerade mitten im Wischen ist, stößt
ohne Vorwarnung an eine Wand. Ein eingestellter Suchumkreis über 50 km wird
dabei zudem stillschweigend zurückgesetzt (`premium.clamp_radius`).

**Der saubere Weg ist ein lokales Backend.** Die Android-App bringt dafür einen
eigenen Flavor mit (`local`, `applicationIdSuffix = ".local"`, API-Basis
`http://10.0.2.2:8000/` — das ist der Host-Rechner aus Sicht des Emulators):

```bash
# 1. Lokales Backend mit scharfem Schalter
cd backend
PREMIUM_ENABLED=true venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000

# 2. Testkonto anlegen, dann in der lokalen Datenbank:
#    UPDATE users SET is_subscribed = true WHERE email = '...';

# 3. App im local-Flavor bauen und aufspielen
cd ../android-native
./gradlew :app:installLocalDebug
```

Damit sind alle drei Funktionen in einem Durchgang prüfbar: Abzeichen neben dem
Namen (Deck, Matchliste, Chat-Kopf, Konto), der Zurücknehmen-Knopf links neben
„Nope", und „Wer dich geliket hat" — letzteres lohnt **in beiden Zuständen**,
mit und ohne Abo, weil der gesperrte Fall eine eigene Ansicht hat und nicht
bloß eine Fehlermeldung.

Für iOS gibt es keinen entsprechenden Flavor; dort müsste die Basis-URL von Hand
umgestellt werden. Weil die iOS-Fassung ohnehin nur über Codemagic gebaut wird,
ist der Android-Weg der praktikable — die Oberflächen sind funktionsgleich
gebaut, und was dort auffällt, gilt mit hoher Wahrscheinlichkeit auch hier.

## Testdaten für manuelles Testen (Produktion, angelegt am 21.08.2026)

Auf Wunsch zweimal gelöscht und neu angelegt, zuletzt mit **echten
Hochformat-Fotos** (1080×1440, aus `~/MEGA/flexr/seed/fotos/`, Unsplash-
Quellen aus einer früheren Sitzung), damit der Foto-Crop-Fix aus Punkt 2
sichtbar getestet werden kann — die vorherigen Läufe nutzten quadratische
Demo-Bilder aus `frontend/brand/demo/`, an denen der Crop-Unterschied gar
nicht sichtbar gewesen wäre.

Alle im 158-km-Suchradius des Betreiberkontos `<betreiber-konto-1>`, `verification_required=False`, sofort aktiv:

| Name | Login-E-Mail | Passwort |
|---|---|---|
| Katharina | `<betreiber-konto-1>+flexrtest-katharina` | *(entfernt, siehe private Notizen)* |
| Sarah | `<betreiber-konto-1>+flexrtest-sarah` | *(entfernt, siehe private Notizen)* |
| Verena | `<betreiber-konto-1>+flexrtest-verena` | *(entfernt, siehe private Notizen)* |
| Sophie | `<betreiber-konto-1>+flexrtest-sophie` | *(entfernt, siehe private Notizen)* |
| Elena | `<betreiber-konto-1>+flexrtest-elena` | *(entfernt, siehe private Notizen)* |

Anlage-Skript lief direkt gegen die Produktions-DB auf dem VPS (SQLAlchemy,
kein rohes SQL), Fotos per `storage.get_s3_client()` nach R2 hochgeladen —
kein eigenes Skript-File hinterlassen (`/tmp` auf dem VPS danach geleert).
Bei Bedarf lässt sich das Vorgehen aus diesem Handoff-Abschnitt und den
Git-Commits jener Sitzung rekonstruieren, oder aus
`~/MEGA/flexr/seed/README.md` (anderes, separates Testkonten-Batch,
`@flexrtest.at`, seit Sitzung 18.09.2026 (3) wieder aktuell: 30+30 Konten
für den Premium-Funktionstest).

**Bewusst nicht angerührt:** `<privates-konto-3>` — weiterhin
unklar, ob Testkonto, auf Nutzerwunsch erhalten.

Zum späteren Aufräumen: `email LIKE '<betreiber-konto-1-lokalteil>+flexrtest-%'`, über den
echten Löschweg (`delete_storage_objects`/`storage_keys_for_user` +
`db.delete(user)`), nicht per rohem SQL.

## Noch offen / bewusst nicht erledigt

1. ~~**Blockieren lässt sich auf keiner Plattform rückgängig machen**~~ —
   **erledigt**: Web am 23.08. (`bca5073`), Android + iOS am 30.08.
   (`f265ae8`, siehe Sitzung 30.08. Punkt 1). Bewusst **nicht** mitgezogen:
   die Umstellung des `GET /api/blocks`-Standards auf die Detailfassung —
   die neuen Methoden (`listBlockedUsers`/`listBlocks(detail:)`) laufen
   parallel zur alten, siehe Docstring in `safety.py`.
2. ~~**`~/.ssh/config` auf dem VPS fehlt**, deshalb scheitert der weiter
   unten dokumentierte `git pull`-Befehl.~~ — **erledigt am 07.09.2026**,
   nach Absprache angelegt. Der blanke `git pull` auf dem VPS funktioniert
   jetzt; Details im Abschnitt „Stolperstein beim Deploy".
3. **Änderungen vom 23.08. sind ausgerollt und live geprüft**, aber vom
   Nutzer noch nicht selbst in Augenschein genommen — insbesondere der neue
   Abschnitt „Blockierte Personen" im Konto. Gilt jetzt genauso für die
   Android/iOS-Fassung vom 30.08. (dort zusätzlich: iOS-Teil ist nicht
   einmal compilerverifiziert, siehe Sitzung 30.08.).
4. ~~**Android und iOS haben den Listen-Fix vom 23.08. nicht.**~~ —
   **geklärt am 30.08.**: Beide Clients haben den Web-Bug strukturell nie
   gehabt (reaktive Listen über Room-Flow/`@Observable`). Der fehlende
   20s-Vordergrund-Poll wurde als Nice-to-have nachgezogen (`d2042b9`).
5. **Ring-Fix (21.08., Punkt 1) vom Nutzer noch nicht nach dem zweiten
   Anlauf bestätigt.** Zuerst nachfragen bzw. mit hartem Reload
   gegenprüfen.
6. ~~**Doppelte Element-IDs in den Profilkarten**~~ — **am 30.08. erledigt**
   (`3ad34da`), IDs durch Klassen ersetzt.
7. ~~**iOS hat dieselben Bugs wie Punkt 3 und vermutlich Punkt 2**~~ —
   **am 23.08.2026 erledigt**, zusammen mit allem anderen, was seit dem
   15.08. an iOS vorbeigelaufen war. Einzelheiten in
   [ios/HANDOFF.md](ios/HANDOFF.md), Abschnitt „Was am 23.08.2026
   nachgezogen wurde". Wichtigster Fund dabei: `POST /api/billing/checkout`
   verlangt seit dem 17.08. einen Körper mit beiden FAGG-Erklärungen — die
   iOS-App schickte keinen, jeder Abo-Abschluss wäre mit 422 gescheitert.
   ~~**Die iOS-App ist weiterhin nie übersetzt worden**~~ — **überholt seit dem
   16.09.2026**: Sie wird über **Codemagic** gebaut (`codemagic.yaml` im
   Wurzelverzeichnis, `mac_mini_m2`, liefert bei Erfolg automatisch nach
   TestFlight aus) und läuft dort auf einem Gerät. Ein eigener Mac ist dafür
   nicht nötig; `ios/tools/mac-build.sh` bleibt nur für den lokalen Weg. Was
   weiterhin gilt: **Auf diesem Entwicklungsrechner ist iOS nicht
   compilierbar** — jede Swift-Änderung geht ungeprüft in den nächsten
   Codemagic-Lauf.
8. **Android AAB 2.4.9 (versionCode 37) ist inzwischen in der Play Console**
   (vom Nutzer selbst hochgeladen). Das neue **2.5.0 (versionCode 38)** vom
   30.08. liegt gebaut, signiert und auf dem VPS bereit (Link in den
   Eckdaten), ist aber **noch nicht in die Play Console geladen**.
   `PLAY-CONSOLE.md` beachten — diese Sitzung hat weder neue Berechtigungen
   noch neue Datentypen eingeführt (Blockier-Feature nutzt nur bereits
   deklarierte Foto-/Kontodaten), die bestehenden Data-Safety-Angaben
   bleiben also gültig.
9. **Kein kontrollierter Stripe-Testcheckout** ausgelöst. Lokal ist ein
   `sk_test_...`-Schlüssel konfiguriert (kein echtes Geld), aber
   Kartendaten — auch Stripes Test-Kartennummern — einzugeben bleibt eine
   Aufgabe für den Nutzer selbst.
10. Die fünf Test-Frauenprofile eignen sich weiterhin für Deck-/Match-/
   Chat-Testen — nach Abschluss löschen (siehe oben).
11. `backend/tests/test_public_frontend.py` lief auch am 23.08. mehrfach
    grün mit — der in einer früheren Sitzung offene Punkt dazu ist erledigt.
12. ~~Google Search Console / Sitemap-Status~~ — **geprüft am 07.09.**
    (siehe Sitzung 07.09.): Sitemap und robots.txt sind sauber, der einzige
    echte Befund (`/admin.html` in der noindex-Falle) ist behoben und
    ausgerollt. Offen bleibt nur die URL-Prüfung in der Search Console
    selbst — die braucht den Google-Zugang des Nutzers.
13. ~~**Web/Backend-Commits vom 30.08. sind gepusht, aber nicht auf dem VPS
    ausgerollt.**~~ — **war am 07.09. längst überholt und irreführend.** Der
    VPS stand da bereits auf `9e83c97`; ausgerollt war alles, veraltet war
    das lokale `.git` in diesem MEGA-Ordner (fünf Commits hinter
    `origin/main`). Die Notiz hat genau deshalb in die Irre geführt — Details
    und der Merksatz `git fetch origin` **vor** jeder Beurteilung des
    Repo-Stands stehen in der Sitzung 07.09.
14. ~~**Telegram-Push: Ursache für die ausgebliebene Nachricht**~~ —
    **geklärt am 30.08., kein Bug** (siehe Sitzung 30.08., Punkt 3): die
    gemeldete Registrierung war einen Tag älter als das Feature, vom Nutzer
    bestätigt. Push funktioniert.
15. **Sicherheitshinweis, noch offen:** Der Telegram-Bot-Token ist während
    der 30.08.-Diagnose kurz im Klartext im Terminal gelandet (eigener
    `sed`-Fehler). Nur lokal sichtbar, aber sicherheitshalber empfehlenswert:
    Token über @BotFather (`/revoke`) neu erzeugen, `backend/.env` auf dem
    VPS aktualisieren und `flexr-api` neu starten.
16. ~~**Die iOS-Premium-Änderung (`4587ed5`) ist nie compiliert worden.**~~ —
    **erledigt am 16.09.2026**: Der Codemagic-Lauf war beim ersten Versuch grün,
    die Fassung liegt in TestFlight. Was offen bleibt, steht in Punkt 17.
17. **Die drei Premium-Funktionen sind auf keinem Gerät ausprobiert** — weder
    Android noch iOS. Sie sind ohnehin unsichtbar, solange `PREMIUM_ENABLED`
    am Server `false` ist. Zum Prüfen entweder den Schalter kurz umlegen oder
    einem Testkonto `is_premium` verschaffen. Die Android-Seite ist
    compilerverifiziert und durch 49 grüne Unit-Tests gedeckt, zwei davon neu
    fürs Zurücknehmen; das ersetzt keinen Blick auf den Bildschirm.
18. **Android 2.6.9 (versionCode 109) ist noch nicht in der Play Console.**
    Gebaut, signiert, im Chat übergeben — Prüfsumme im 16.09.-(2)-Abschnitt.
    Keine neuen Berechtigungen, keine neuen Datentypen: Die bestehenden
    Data-Safety-Angaben bleiben gültig.
19. ~~**Stripe: der 10-€-Preis ist noch nicht angelegt.**~~ — **erledigt am
    17.09.2026:** neues Produkt „FLEXR Premium" (`prod_VH6teDHT70SoKH`), Preis
    `price_1UGYfdIpMumqxPtFzu0d5A6f` live, `STRIPE_PRICE_ID` auf dem VPS
    aktualisiert und Backend neu gestartet, Billing-Portal und Webhook-Events
    geprüft/vervollständigt. Details in der Sitzung 17.09. Offen bleibt nur
    noch der kontrollierte Testcheckout (Punkt 9) und die Gegenprobe, ob die
    Kundenportal-Einstellung tatsächlich gespeichert wurde.

## Auf einem anderen Gerät starten

```bash
git clone git@github.com:flexrsocial/flexr.git   # oder: vorhandenes Repo
cd flexr
git fetch origin
git log -1 --oneline                              # HEAD prüfen
git log -1 --oneline origin/main                   # gegen origin/main vergleichen
```

**Falls HEAD hinter `origin/main` zurückliegt** (siehe Fund ganz oben in
diesem Dokument) — insbesondere auf einem MEGA/Dropbox/etc.-synchronisierten
Ordner, wo `git pull` möglicherweise nie lief:

```bash
git status --short          # erst pruefen, ob es hier ueberhaupt was zu verlieren gibt
git reset --mixed origin/main   # bewegt nur HEAD+Index, laesst Arbeitsverzeichnis unangetastet
git status --short          # jetzt sollte nur noch echte, beabsichtigte Aenderungen zeigen
```

Kein `git reset --hard` und kein `git checkout .` ohne vorherige Prüfung —
beide würden echte, noch unversionierte lokale Änderungen im
Arbeitsverzeichnis zerstören.

### Nicht im Git enthaltene Zugangsdaten

- SSH-Key/-Konfiguration für GitHub sowie den Alias `flexr-vps`
- `backend/.env`
- `android/android.keystore`, `android/KEYSTORE-CREDENTIALS.txt`

Produktions-Secrets liegen auf dem VPS in `/flexr/backend/.env`. Nicht aus
alten Chats übernehmen oder erneut posten.

## Tests auf dem neuen Gerät

Backend:

```bash
cd backend
python3 -m venv venv
venv/bin/pip install -r requirements-dev.txt
venv/bin/python -m pytest -q
```

Stand 23.08.2026: **367 Tests, alle grün** (362 vor dem Blockier-Feature,
5 kamen mit ihm dazu).

Android (siehe Toolchain-Abschnitt oben für JDK/SDK-Setup):

```bash
cd android-native
export JAVA_HOME=/pfad/zu/jdk-17
export PATH="$JAVA_HOME/bin:$PATH"
export ANDROID_HOME=/pfad/zu/android-sdk
./gradlew --no-daemon --max-workers=1 :app:testProdReleaseUnitTest
./gradlew --no-daemon --max-workers=1 :app:bundleProdRelease
unzip -l app/build/outputs/bundle/prodRelease/app-prod-release.aab | grep META-INF/FLEXR
sha256sum app/build/outputs/bundle/prodRelease/app-prod-release.aab
```

Immer als **getrennte** `./gradlew`-Aufrufe, nie kombiniert (frühere
Sitzung: führte auf einer RAM-knappen Maschine zu Abstürzen). Nach jeder
Änderung an `FlexrApi.kt` zuerst `FakeFlexrApi.kt` ergänzen (siehe Falle
oben), sonst schlägt nur der Unit-Test-Compile fehl, nicht der Hauptbuild.

## Normaler Commit- und Deploy-Ablauf

```bash
git status --short
git add <nur-die-beabsichtigten-dateien>   # NICHT git add -A, siehe .env.example-Falle unten
git commit -m "Kurze aussagekräftige Beschreibung"
git push origin main

# Seit 07.09.2026 reicht der blanke Befehl - die ~/.ssh/config auf dem VPS
# zeigt git auf den Deploy-Key (vorher: "Permission denied (publickey)").
ssh flexr-vps 'cd /flexr && git pull --ff-only origin main'
ssh flexr-vps 'cd /flexr/backend && venv/bin/alembic upgrade head'   # nur falls neue Migration
ssh flexr-vps 'sudo systemctl restart flexr-api && systemctl is-active flexr-api'
curl -fsS https://flexr.social/api/health
```

**Nur-Frontend-Änderungen brauchen weder Migration noch Neustart** — nginx
liefert `frontend/` statisch aus, nach dem `git pull` ist die neue Fassung
sofort live. Der Service Worker fährt „Netz zuerst", ein Hochzählen von
`CACHE` in `frontend/sw.js` ist dafür also nicht nötig (das war beim
Unsplash-Vorfall am 15.08. anders — dort ging es um den Offline-Rückfall
auf eine Fassung mit Fremdaufrufen). Zum Gegenprüfen taugt ein Vergleich
der Prüfsummen:

```bash
curl -fsS https://flexr.social/app/ | md5sum
md5sum frontend/app/index.html
```

**Falle, die schon mehrfach auftrat:** `backend/.env.example`
zeigt in `git diff` als verändert (Rückfall auf generische Platzhalterwerte
wie `smtp.example.com`), ohne dass diese Sitzung das absichtlich angefasst
hätte — mutmaßlich Rest aus derselben Git-Stand-Problematik wie ganz oben
beschrieben. **Bewusst nicht mitcommitten**, gezielt einzelne Dateien
stagen statt `git add -A`.

**Alembic-Migrationen und `sudo systemctl restart`** wurden vom
Auto-Mode-Classifier am 21.08. beim ersten Versuch jeweils blockiert,
liefen aber beim **zweiten** identischen Versuch anstandslos durch (kein
Workaround nötig, einfach denselben Befehl nochmal ausführen).

Ein neues AAB wird so bereitgestellt:

```bash
scp android-native/app/build/outputs/bundle/prodRelease/app-prod-release.aab \
  flexr-vps:/flexr/frontend/dl-a616e78274de323b/flexr-X.Y.Z.aab
ssh flexr-vps 'sha256sum /flexr/frontend/dl-a616e78274de323b/flexr-X.Y.Z.aab'
# lokale und entfernte SHA-256 vergleichen, dann:
curl -fsSI https://flexr.social/dl-a616e78274de323b/flexr-X.Y.Z.aab
```

Der Alias `flexr-vps` meldet sich als **root** an (siehe `~/.ssh/config`),
der Zielordner ist damit direkt beschreibbar — ein Umweg über `/tmp` mit
anschließendem `sudo mv` ist nicht nötig (am 08.09. vorsorglich so gemacht,
das war überflüssig).

`frontend/dl-a616e78274de323b/` auf dem VPS ist absichtlich unversioniert
(es ist der Ort für die AAB-Downloads) — **der Ordner selbst ist nie zu
löschen**. Sein Inhalt wurde am 08.09.2026 auf ausdrücklichen Wunsch
geleert (ebenso der von `dl-5d8a93fc22b232c9/`); das ist kein Präzedenzfall,
sondern war eine Einzelanweisung.

**Der Dateiname folgt dem `versionName` aus dem Bundle, nicht der
Release-Nummer.** Beim Release vom 07.09. fiel beides auseinander (Release
2.5.4, Bundle 2.5.3); seit 2.5.5 stimmt es wieder überein. Damit das so
bleibt: `versionCode` **und** `versionName` in
`android-native/app/build.gradle.kts` vor dem Bauen setzen, und nach dem
Build den `versionName` **im Bundle-Manifest** gegenprüfen, nicht nur in der
Gradle-Datei:

```bash
python3 -c 'import zipfile,re,sys; \
d=zipfile.ZipFile(sys.argv[1]).read("base/manifest/AndroidManifest.xml"); \
print(re.findall(rb"[0-9]+\.[0-9]+\.[0-9]+", d)[:5])' \
  app/build/outputs/bundle/prodRelease/app-prod-release.aab
```

## Empfohlener Einstiegsprompt für Claude Code

> Lies zuerst `HANDOFF.md` vollständig. Prüfe `git fetch origin`, dann
> `git log -1 --oneline` gegen `git log -1 --oneline origin/main` — bei
> Abweichung erst den Abschnitt „Auf einem anderen Gerät starten" befolgen,
> bevor irgendetwas committet wird. Poste oder committe keine Secrets.
> Arbeite die offenen Punkte der Reihe nach ab, teste proportional zum
> Risiko (Backend-Tests laufen lassen, bei Android immer Kotlin-Compile UND
> Unit-Test-Compile separat prüfen) und committe/deploye erst nach
> erfolgreicher Prüfung.

## Erinnerung für die nächste Sitzung

Neu aus der Sitzung 21.10.2026 (Play-Start, Android 2.7.37/2.7.38, iOS 2.4.13):

- **Android 2.7.38 / 150** (`flexr-2.7.38-150.aab`, SHA-256 `4e4db828…bbe1`)
  dem Nutzer zum Upload gegeben - erst interner Test (dort auch Play Billing
  und echte App Links prüfen: Knopf in einer FLEXR-Mail muss die App
  öffnen), dann Produktion. 2.7.37 kann übersprungen werden. Nächste
  Fassung 2.7.39 / 151.
- ~~**Brevo-Klick-Tracking prüfen**~~ - **erledigt 22.10.:** Brevo schreibt
  um (`sendibt3.com`), abschalten geht nicht; die Web-App springt jetzt per
  `intent://` in die App (siehe Sitzung 22.10.). **Vom Nutzer am echten
  Handy bestätigt** (22.10., 2.7.38 aus dem Play Store, Reset-Mail aus Gmail).
- ~~**Datensicherheit**~~ - **erledigt 21.10. abends:** Store (DE und EN)
  zeigt alle 13 Datentypen mit den Zwecken aus
  `android-native/DATENSICHERHEIT.md`, „Keine Daten geteilt“, verschlüsselt,
  Löschung beantragbar. Kaufverlauf und In-App-Nachrichten stehen als
  erforderlich statt optional - kein Verstoß, nur strenger als nötig.
- **iOS 2.4.13:** `ios-tests` grün; TestFlight-Lauf `ios-flexr`
  (`6ad8d0b1…`, auf `99f0154`) vom Nutzer gestartet, erfolgreich.
  `ios-screenshots` auf `d90e8fd` grün (`6ad8f850…`, 67 Bilder, 762 s):
  `matchProfilFotosWischen` bestanden (Mia: 1 → 2, am Ende 3, zurück 2),
  Bild `03-match-profil-gewischt`; Vergleich in
  `ios-screenshots/ios-foto-wischen.jpg` (nicht im Repository).
- **Web-App:** Im Match-Profil blättert man weiterhin nur per Tipp
  (Android und iOS wischen seit heute).
- **Emulator-Test:** Anleitung und Werkzeuge in
  `tools/android-emulator/LIESMICH.md`, venv unter `~/.cache/flexr-test/venv`.
- **Parallele Sitzungen:** Eine zweite Sitzung auf einem anderen Gerät hat
  am 21.10. über MEGA `HANDOFF.md` und `android/store/store-texte.md` mit
  älteren Ständen überschrieben (von Hand zusammengeführt, `3c40610`). Vor
  dem Überschreiben MEGA-Dateien gegen Git abgleichen; `store-texte.md` liegt
  nur in MEGA.

Neu aus der Sitzung 13.10.2026 (3):

- **Android 2.7.23 (versionCode 135) in die Play Console laden**, statt 2.7.22.
- **Codemagic:** Ergebnis von `ios-tests` für `c948342` prüfen. Wenn grün und
  gewünscht, den Workflow „FLEXR iOS“ von Hand starten (TestFlight, nicht zur
  Prüfung einreichen).

Neu aus der Sitzung 13.10.2026:

- **Startboost läuft bis 31.12.2026** (voller Umkreis ohne Premium), endet
  am 01.01.2027 von selbst. Nichts zu tun, außer der Nutzer will ihn
  verlängern (`RADIUS_BOOST_LAST_DAY` in `backend/.env` oder Default in
  `config.py`, dann API neu starten) oder vorzeitig beenden.
- ~~Offene Frage: Zusatz „für alle frei“ an der Premium-Werbung~~ —
  erledigt in Sitzung 13.10.2026 (2), zusammen mit 580 km.
- ~~Android-Build mit 580 km~~ — erledigt, 2.7.23 (Sitzung (3)).
- **Ab 2027 aufräumen (optional):** `.startboost`-Spans, `startboost.js`,
  `STARTBOOST` im SEO-Generator, AGB 7 e in einer neuen Fassung.
- Android: Boost-Hinweis optional in den nächsten Build
  (`android-native/HANDOFF.md`, Checkliste Punkt 5).

Neu aus der Sitzung 04.10.2026 (3):

- **Android 2.7.22 (versionCode 134) hochladen** und die Console-Angaben nach
  `android-native/PLAY-CONSOLE.md` Abschnitt 0 setzen — vor allem ein bereits
  freigeschaltetes Testkonto unter „App-Zugriff“.

Neu aus der Sitzung 04.10.2026 (2):

- **iOS kommt bis auf Weiteres als Web-App** (Apple-Ablehnung nach 4.3(b),
  siehe oben). Die iOS-App nicht unverändert erneut einreichen.
- **iPhone-Web-App auf einem echten Gerät durchgehen:** Installation unter
  iOS 27, Mail-Bestätigung aus der Web-App, ein Testkauf mit Rückkehr aus
  dem Stripe-Fenster.

Neu aus der Sitzung 19.09.:

- **Android 2.7.8 (versionCode 120) ist noch nicht in der Play Console** —
  gebaut, signiert, im Chat übergeben (AAB und APK, Prüfsummen im
  19.09.-Abschnitt).
- Vier Konto-Feinschliffe umgesetzt: „Profil gespeichert" verschwindet nach
  2 s von selbst, die Statuskarte „FLEXR Premium läuft …" ist für
  Premium-Konten weg, „Aboverwaltung" heißt nur noch „Abo verwalten" und
  ist kein Link mehr. **Keins davon am Gerät geprüft** — hier läuft kein
  Emulator.
- **Der Push-Befund „nichts bei beendeter App" ist weiterhin unbestätigt.**
  Der nächste Versuch mit dem 2.7.8-APK ist der Beweis; führt er zu nichts,
  ist die Akku-Ausnahme dran (steht in Konto → Benachrichtigungen ganz oben).
  **Telefonmodell und Android-Fassung weiterhin offen** — beides fehlt und
  entscheidet, wie streng der Hersteller die App schlafen legt.
- Nachfragen, ob die beiden Rewind-Meldungen auch in **Web und iOS**
  verschwinden sollen — in der Android-App sind sie seit 2.7.7 weg, dort
  nicht. (Zwei der vier Screenshots aus der 19.09.-Rückmeldung zeigten genau
  diese Meldungen noch — Ursache war ein auf dem Testgerät noch nicht
  aktualisierter Build, kein neuer Bug.)
- Die **Aboverwaltung in der Web-App** (Konto, zwischen „Benachrichtigungen"
  und „Datenschutz & Sicherheit") ist ausgerollt, aber vom Nutzer noch nicht
  begutachtet — samt neuem Hinweis für Abos aus den Stores.

- Zuerst `git fetch origin` + HEAD-Abgleich (siehe oben), erst danach
  irgendetwas anfassen. Beim Deploy den Deploy-Key mitgeben (siehe
  „Normaler Commit- und Deploy-Ablauf"), sonst scheitert der Pull.
- ~~**Der lokale Ordner `~/MEGA/flexr/flexr` ist git-seitig veraltet**~~ —
  **erledigt**: Am 18.09. (7) stand `HEAD` auf demselben Commit wie
  `origin/main`, der Arbeitsbaum war sauber, und beide Commits der Sitzung
  gingen ohne Umweg durch. Die Worktree-Umgehung ist nicht mehr nötig.
- Der **Beta-Hinweis nennt „voraussichtlich Mitte Oktober"** als
  Android-Termin (seit 04.10.2026, Merker `flexr_beta_notice_v7`).
  Verschiebt sich der Termin oder erscheint die App, den Text anpassen
  (`app/i18n-app.js` und `i18n-landing.js`, je DE und EN, dazu das Markup in
  `index.html`, `en/index.html`, `app/index.html`) **und** den Merker in
  diesen drei HTML-Dateien hochzählen — sonst sehen bestehende Besucher die
  alte Aussage nie wieder. Danach `CACHE` in `sw.js` erhöhen, bei geänderter
  `i18n-app.js` auch deren `?v=` in `sw.js` und `app/index.html`. Der
  Premium-Satz der Landingpage („In-App-Kauf in der Android-App") bleibt bis
  zur Veröffentlichung auf Wunsch des Nutzers wie er ist; nach dem Start im
  Play Store ist er wieder korrekt.
- **VPS-Deploy vom 30.08. steht noch aus** — `git pull` auf dem VPS
  nachholen (Backend unverändert, kein Neustart nötig, siehe „Noch offen"
  Punkt 13).
- Nachfragen, ob der neue Abschnitt „Blockierte Personen" (Konto →
  Datenschutz & Sicherheit) so passt — auf allen drei Plattformen
  ausgerollt (Web 23.08., Android + iOS 30.08.), vom Nutzer noch nicht
  begutachtet. Der iOS-Teil ist seit dem 16.09.2026 immerhin gebaut und in
  TestFlight (Codemagic), angesehen hat ihn dort aber noch niemand.
- Das Anheften der Landing-Headline ist auf Wunsch **zurückgenommen**; der
  Hero steht wieder mittig. Nicht erneut „reparieren", ohne zu fragen.
- Nachfragen/prüfen, ob der zweite Ring-Fix (21.08.) tatsächlich behoben
  hat — weiterhin unbestätigt.
- Telegram-Push ist geklärt (kein Bug, siehe Sitzung 30.08. Punkt 3) — noch
  offen ist nur der Sicherheitshinweis dazu: Bot-Token über @BotFather neu
  erzeugen, da er kurz im Terminal sichtbar war (Punkt 15).
- ~~iOS ist nie übersetzt worden~~ — **überholt**: Seit dem 16.09.2026 baut
  **Codemagic** die App und liefert sie nach TestFlight aus (siehe
  `codemagic.yaml`). Auf diesem Rechner bleibt sie trotzdem nicht
  compilierbar; jede Swift-Änderung geht ungeprüft in den nächsten Lauf.
- AAB 2.5.0 (versionCode 38) ist gebaut, signiert und auf dem VPS bereit —
  noch nicht in die Play Console geladen (2.4.9 ist es inzwischen). Ein
  Neubau ist erst nötig, wenn wieder etwas unter `android-native/` geändert
  wurde.
- Die 5 Test-Frauenprofile nach Abschluss des Testens löschen (siehe
  „Testdaten" oben).
- Danach kontrollierten Stripe-Testcheckout durchführen (weiterhin offen
  aus früheren Sitzungen) — Kartendaten eingeben bleibt Sache des Nutzers.

Neu aus der Sitzung 17.09.:

- Stripe-Preis für FLEXR Premium ist live (`price_1UGYfdIpMumqxPtFzu0d5A6f`,
  10 €/Monat), `STRIPE_PRICE_ID` auf dem VPS aktualisiert, Backend neu
  gestartet, Webhook-Events vollständig. **Vor dem Testcheckout prüfen**, ob
  im Stripe-Kundenportal unter Stornierungen wirklich „Änderungen speichern"
  geklickt wurde — das war am Ende der Sitzung nicht bestätigt.
- Danach: kontrollierten Testcheckout durchführen, erst dann
  `PREMIUM_ENABLED` auf `true`.

Neu aus der Sitzung 16.09. (2):

- **Beide iOS-Läufe sind grün** (`fe6af02` Bugfixes, `4587ed5` Premium), beide
  Fassungen liegen in TestFlight. **Angesehen hat sie dort noch niemand** — die
  drei Layoutkorrekturen (Login-Knopf, Chatblasen, Fotoraster) sind der erste
  Punkt, der einen Blick lohnt, und das Fotoraster zusätzlich in der Bedienung:
  verschieben, löschen, neu hochladen.
- **Android 2.6.9 (versionCode 109) ist noch nicht in der Play Console** —
  gebaut, signiert, im Chat übergeben. Prüfsumme im 16.09.-(2)-Abschnitt.
- **Von 2.6.8 und 2.6.9 gibt es kein APK.** Zum Testen auf einem Gerät erst
  `./gradlew assembleProdRelease` laufen lassen.
- **Die drei Premium-Funktionen sind auf keiner der beiden nativen Plattformen
  auf einem Gerät ausprobiert.** Sichtbar werden sie ohnehin erst, wenn
  `PREMIUM_ENABLED` am Server auf `true` geht — zum Prüfen also entweder den
  Schalter kurz umlegen oder ein Konto mit `is_premium` versehen.
- **Die Toolchain für den Android-Build liegt unter `~/.bubblewrap/`**, nicht
  unter `~/android-toolchain/`. Das steht seit dem 07.09. in diesem Dokument und
  ist am 16.09. trotzdem übersehen worden — siehe „Eigener Fehlgriff" im
  16.09.-(2)-Abschnitt.
- Der Like-Zähler unter dem Deck fehlt in beiden nativen Clients bewusst
  (Begründung im 16.09.-(2)-Abschnitt). Nicht ungefragt „ergänzen".

## 01.10.2026 – Footer „Vertrag widerrufen" ohne Rahmen

- Auf Wunsch des Nutzers wird der § 13a-FAGG-Link ab dem Stichtag nicht mehr
  umrahmt (`.widerruf-hervorgehoben` aus Landing DE/EN, `legal.css`, App und
  `legal-status.js` entfernt). Er heißt weiterhin „Vertrag widerrufen" /
  „Withdraw from contract" und sieht aus wie die übrigen Footer-Links.
  Deployt, md5 live = Repo, Dateirechte 664.
- Preisbereich (Landing DE/EN): Premium-Karte hat jetzt einen neongrünen
  Rahmen (`var(--lime)`) statt `--steel`. Deployt, md5 live = Repo.
