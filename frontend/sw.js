// FLEXR Service Worker - bewusst minimal gehalten.
// Strategie: Netz zuerst (damit nie eine veraltete App-Version hängen bleibt),
// Cache nur als Offline-Fallback für die App-Shell. API-Requests werden nie
// gecacht.
// Bei jedem Icon-Wechsel gemeinsam hochzaehlen: hier, in index.html und in
// manifest.json - sonst bleibt das alte Icon im Browser-Cache haengen.
// v7 am 15.08.2026: Zwischen zwei Deploys desselben Tages lag eine Fassung von
// /app/index.html mit dem Unsplash-Demo-Deck im Cache. "Netz zuerst" holt zwar
// bei jedem Online-Aufruf frisch, aber der Offline-Rueckfall haette die alte
// Fassung noch ausgeliefert - mitsamt Fremdaufrufen, die die CSP dann
// blockiert. Ein Hochzaehlen loescht alle alten Caches im activate-Schritt.
// v8: Runtime-Cache auf die tatsaechliche Shell und oeffentliche statische
// Assets begrenzt. Nutzerfotos, Downloads und beliebige GET-Antworten gehoeren
// weder aus Datenschutz- noch aus Speichergruenden in diesen Cache.
// v9: Die Zweisprachigkeit kam dazu. /i18n.js und /app/i18n-app.js gehoeren in
// die Shell - ohne sie zeigt die App offline die rohen Uebersetzungsschluessel.
// v10: Die Landingpage gibt es jetzt zweisprachig unter zwei Adressen (/ und
// /en/). Beide gehoeren in die Shell, dazu lang-switch.js; i18n-landing.js ist
// dagegen raus - es ist nur noch Eingabe fuer build-en.py und wird von keiner
// Seite mehr geladen.
// v12: Auch die Rechtstexte gibt es jetzt unter /en/. lang-switch.js liest die
// beiden Adressen einer Seite seither aus dem Regler im Markup und laeuft
// deshalb auch dort; legal.css und legal-status.js haben sich mitgeaendert.
// Die Rechtstexte selbst bleiben bewusst AUSSERHALB der Shell: sie sind viele
// und selten gebraucht, und eine im Cache eingefrorene alte Fassung eines
// Vertragstextes waere das falsche Offline-Verhalten. "Netz zuerst" holt sie
// bei jedem Online-Aufruf frisch.
// v13: Die Sprachwahl geht jetzt ans Profil (PATCH /api/profiles/me), damit der
// Server seine E-Mails in derselben Sprache schreibt. Betrifft /app/index.html
// und die beiden oeffentlichen Formulare - eine offline eingefrorene alte
// Fassung wuerde die Sprache nie melden.
// v14: Der Offline-Rueckfall galt fuer jede Navigation und hat damit die
// Landingpage unter die Adresse jedes Vertragstextes gelegt - also genau die
// Seiten, die seit v12 bewusst ausserhalb der Shell liegen. War der Cache noch
// leer, lieferte caches.match() undefined und respondWith() machte daraus einen
// harten Netzfehler. Der Rueckfall greift jetzt nur noch fuer Adressen, die die
// Shell wirklich abdeckt; /en/ landet dabei auf der englischen Fassung und
// nicht mehr auf der deutschen.
// v15: Mindestens drei Profilfotos beim Anlegen eines Kontos. Die App und
// das Woerterbuch haben dafuer neue Texte bekommen; eine eingefrorene alte
// Shell wuerde weiter "mind. 1" anzeigen und die Registrierung schon bei
// einem Foto durchwinken - abgelehnt wird sie dann erst vom Server.
// v16: Der Leerzustand des Chatverlaufs sitzt jetzt auf derselben Hoehe wie
// "Alle Saetze absolviert"; die Regel dafuer steckt im Stil der App.
// v17: Ein 401 vom Login gilt nicht mehr als abgelaufene Sitzung. Eine
// eingefrorene alte Shell wuerde weiter "Sitzung abgelaufen" zeigen, wo
// "E-Mail oder Passwort falsch" stehen muss - der Fehler steckt in index.html,
// also genau in der Shell.
// v18: favicon.ico stand hier mit "?v=4" in der Shell, angefordert wird es von
// jeder Seite aber ohne Query (siehe app/index.html) - der Eintrag traf also
// nie zu und cachte eine URL, die niemand abruft. Ausserdem: STATIC_PREFIXES
// (Fonts, Icons, Demo-Bilder) sind ueber "?v=" schon eindeutig benannt und
// damit unveraenderlich - "Netz zuerst" ergab dort nie einen Frische-Vorteil,
// nur einen unnoetigen Roundtrip bei jedem Laden. Diese Gruppe ist jetzt
// Cache zuerst; fuer die Shell-Dokumente selbst gilt weiter "Netz zuerst".
// v20: Karenz zwischen zwei Gym-Wechseln (alle 3 Monate) mit erklaerendem "i"
// und Sperrhinweis am Gym-Feld. Neue Texte im Woerterbuch, /app/i18n-app.js
// zieht mit.
// v21: Erklaertext zum Gym-Wechsel gekuerzt (kein Bezug mehr auf FLEXR
// Premium) - wieder nur der Woerterbuch-Text, /app/i18n-app.js zieht mit.
// v22: Die Shell lud /app/i18n-app.js?v=11 und /i18n.js?v=4 vor, die App
// fordert seit einigen Fassungen ?v=15 bzw. ?v=5 an - vorgeladen wurden also
// Dateien, die niemand mehr abruft. Jetzt wieder deckungsgleich (i18n-app.js
// auf ?v=16: Online-Hinweise, Selfie-Schritt und "Mail erneut senden" waren
// fest auf Deutsch). Dazu Datumsangaben im Chat.
// v23: Web Push (push/notificationclick unten) und die Web-App fuers iPhone:
// Installationshinweis, Mitteilungs-Schalter, Startbilder. Neue Texte,
// i18n-app.js auf ?v=17.
// v24: Schrittanzeige Registrierung -> Freischaltung, eigener
// Bestaetigungsdialog statt confirm(); neue Texte, i18n-app.js auf ?v=18.
// v25: Installationsanleitung fuers iPhone (/app/?ios=installieren), Link
// darauf im Beta-Hinweis; neue Texte, i18n-app.js auf ?v=19.
// v26: Knopf "Fuer iPhone - App installieren" im Hero, kuerzerer QR-Text;
// i18n-app.js auf ?v=20.
// v27: QR-Text nur noch "Scanne den Code mit der iPhone-Kamera."; i18n-app.js auf ?v=21.
// v28: QR-Satz in der Installationsanleitung zentriert (nur Stil in index.html).
// v29: Einstieg per #registrieren/#login/#premium, Demo-Deck als WebP und erst
// bei Bedarf geladen, Texte (Android-Zeile, Premium-Satz); i18n-app.js auf ?v=22.
// v30: Muster-Deck der Landingpage laedt nur die obersten Karten, Platzhalter
// fuer nicht ladbare Profilfotos, Chat-Abfrage pausiert im Hintergrund.
// v31: Beta-Leiste statt Dialog, Landingpage-Reihenfolge, schlankere
// Schrittanzeige, Feld-Markierung bei der Registrierung, Gespraechseinstiege
// im leeren Chat; i18n-app.js auf ?v=23.
// v32: Chat laedt nur die juengsten Nachrichten ("Aeltere anzeigen"), i18n-app.js?v=24.
// v33: Beta-Leiste nur noch auf der Startseite, nicht nach dem Einloggen.
// v34: Android-Zeile im Beta-Hinweis nennt den voraussichtlichen Start (Mitte
// Oktober) statt "bald"; i18n-app.js auf ?v=25.
// v35: Beta-Merker auf flexr_beta_notice_v7 (Landingpage DE/EN, App), damit die
// neue Android-Zeile auch bei Besuchern ankommt, die den Hinweis weggeklickt hatten.
// v36: iPhone-Web-App: Anleitung und Hinweise nennen ••• (ab iOS 26) und das
// erneute Anmelden in der Web-App, TikTok & Co. als In-App-Browser erkannt,
// Freischaltung und Premium aktualisieren sich beim Zurueckkommen;
// i18n-app.js auf ?v=26.
// v37: Anleitung nach Apples Fassung fuer iOS 27 ("Seitenmenue", "Zu
// Home-Bildschirm hinzufuegen"), Rueckmeldung nach dem Stripe-Checkout
// (?checkout=success/cancelled), iPad-Startbilder; i18n-app.js auf ?v=27.
// v38: Startboost - Hinweis unter dem Umkreis-Regler, solange der volle
// Umkreis bis 31.12.2026 auch ohne Premium gilt; i18n-app.js auf ?v=28.
// v39: Suchumkreis bis 580 km (Regler quadratisch), Premium-Vorteil mit
// Startboost-Zusatz; Landingpage laedt /startboost.js im <head> (in der Shell,
// damit es offline nicht fehlt); i18n-app.js auf ?v=29.
// v40: Prüfrunde 13.10.2026 - Textkorrekturen DE/EN, Knopf "Abo verwalten /
// kündigen" wie in AGB und FAQ; i18n-app.js auf ?v=30.
// v41: Prüfrunde 14.10.2026 - Statuspille "Nicht freigeschaltet" vor der
// Einreichung, Dialogknöpfe brechen am Handy um; i18n-app.js auf ?v=31.
// v42: Löschdialog sagt bei laufendem Premium, was mit dem Abo passiert;
// i18n-app.js auf ?v=32.
// v43: Abgelehnte Fotos zaehlen nicht mehr zur Pflichtzahl (Pruefbildschirm,
// Konto-Hinweis); i18n-app.js auf ?v=33.
// v44: Registrierung in drei Schritten (Konto, Profil, Fotos);
// i18n-app.js auf ?v=34.
// v45: QR-Code "am Handy weitermachen" im Pruefbildschirm; i18n-app.js auf ?v=35.
// v46: Fotoraster (Austauschen statt totem ✕, Profil wird neu geholt) und
// Hinweis "in der Suche nicht sichtbar" ueber dem Deck; i18n-app.js auf ?v=36.
// v47: Hinweis ueber dem Deck kompakt; i18n-app.js auf ?v=37.
// v48: Ins Deck erst mit 3 freigegebenen Fotos - Hinweistexte; i18n-app.js ?v=38.
// v49: Leeres Deck auf niedrigen Viewports - Ueberschrift nicht mehr unter der
// Kopfleiste, Leerzustand am Handy scrollbar.
// v50: Kartenfoto oben ausgerichtet (Kopf sichtbar) mit Verlauf fuer Name/Ort,
// Umriss bei Profilen ohne Foto, Gym-Suche mit naechstgelegenen Studios zuerst.
// v51: Konto-Einstellungen und "Rechtliches" als Liste statt unterstrichener
// Links, Kompaktknoepfe in den Einwilligungskarten; i18n-app.js ?v=39.
// v52: Optik-Runde - Kartenfoto fuellt die Karte, Tagestrenner im Chat,
// Uhrzeit in der Chatliste; i18n-app.js ?v=40.
// v53: UX-Runde - Scrollbereich bis an die Navigationsleiste (keine harte
// Kante mehr darueber), Pfeiltasten im Deck, Chat-Entwuerfe, "Hallo sagen",
// Profil-Speichern-Zustand, gestapelte Meldungen; i18n-app.js ?v=41.
// v54: Knopf "Fuer Android - Bei Google Play" neben dem iPhone-Knopf,
// Beta-Hinweis Android "in den naechsten Tagen"; i18n-app.js ?v=42.
// v55: Android-App ist bei Google Play erschienen - Beta-Hinweis verlinkt
// den Store-Eintrag (Merker flexr_beta_notice_v8); i18n-app.js ?v=43.
// v56: Mail-Links auf Android - Leiste "In der App oeffnen", weil Brevo
// die Links umschreibt und der App Link nicht greift; i18n-app.js ?v=44.
// v57: Match-Profil blaettert per Wisch durch die Fotos wie Android/iOS;
// offene Likes oeffnen das Profil mit X und Herz, Meldebestaetigung als
// Hinweis, Mehrfachauswahl der Fotos; i18n-app.js ?v=45.
// v58: Kinderschutz-Standards in Fussleiste und Konto, Lade-Ringe bei der
// Mehrfachauswahl der Fotos, "Freunde einladen" im leeren Deck; legal.css
// ?v=3 (Tabellen brechen nur an Wortgrenzen), i18n.js ?v=6, i18n-app.js ?v=46.
// v59: Passwort-Link am iPhone - Leiste "In der App oeffnen" ueber flexr://.
// v60: Startboost-Skript inline im <head>, /startboost.js entfaellt;
// Musterprofile per srcset in 360/540/720 px.
// v61: Deutschland - PLZ mit vier oder fuenf Ziffern, Texte "Oesterreich und
// Deutschland", Link "Vertraege hier kuendigen"; i18n.js ?v=7, i18n-app.js ?v=47.
// v62: Suchumkreis bis 1100 km, unbefristet fuer alle frei (radius_free_for_all),
// Startboost-Zusaetze ohne Datum und ohne Ausblend-Skript; i18n-app.js ?v=48.
// v63: Beta beendet - Beta-Leiste und -Dialog auf Landingpage und in der App aus.
// v64: Website-Overhaul - stehende Kopfzeile mit Registrieren-Knopf, Merkmal-
// Karten, Fusszeile mit allen Stadtseiten, Wortmarke im Kopf der Unterseiten;
// legal.css ?v=4.
// v65: Design-Runde 24.11.2026 - Schritte mit Kontur-Ziffern, Gym-Karte mit
// Stammstudio, Sicherheit als grosser Satz, ohne Leuchteffekte; groessere
// Tippflaechen, Abschluss-Kasten auf den Such-Einstiegsseiten.
// v66: Web-App-Login - Herz im Beispiel-Deck flach, Beispielprofil-Hinweis leiser.
// v67: Web-App-Review - Hero ohne Slogan und Vorzeile, keine Leuchteffekte,
// Work Sans statt Mono, mind. 12 px, groessere Symbolknoepfe; i18n-app.js ?v=49.
// v68: Registrierungshinweis "das dauert zusammen etwa 5 Minuten"; i18n-app.js ?v=50.
// v69: Preis als Plakat + Vergleichstabelle, Musterkarten-Hinweis ohne
// Pfeiltasten am Handy; Web-App ohne letzte Verlaeufe, Hover nur mit Maus,
// groessere Tippflaechen, Startbereich wie flexr.social; i18n-app.js ?v=51.
// v70: FAQ als Register (Themen, nummeriert), Lifestyle-Satz gross, Staedte-
// Reihe, Preis-Fussnote; Web-App ohne Leucht-Schatten; legal.css ?v=5
// (Zwischenueberschriften in Oswald).
// v71: Hero Entwurf B - Kurzfakten statt Aufzaehlung, Studio-Schild an der Karte.
// v72: Web-App-Startbereich mit derselben Faktenzeile; i18n-app.js ?v=52;
// Landing-Karte ohne Studio-Schild, Studio wieder unten ("Wien · Fitinn").
// v74: Premium-Aktion (acct.promoUntil), i18n-app.js?v=54.
// v75: Siegel mit Livezaehler der Premium-Aktion (/promo-seal.js?v=1).
// v76: Siegel flach statt Verlauf (/promo-seal.js?v=2).
// v77: Siegel orange, Landing ueber den Karten, Web-App in der Textspalte.
// v78: Siegel neu: Lime-Stempel auf dunkler Karte (/promo-seal.js?v=4).
// v79: Klick aufs Siegel oeffnet in der Web-App den Reiter Registrieren.
// v81: Gliederung der Rechtsseiten - der Hinweiskasten vor dem ersten <h2>
// (kuendigen, meldung, widerruf, je DE/EN) trug ein <h3>, die Seite sprang
// also von h1 auf h3. Jetzt <h2>, mit eigener Regel in legal.css, damit das
// Aussehen eines Kastentitels bleibt; legal.css deshalb auf ?v=6.
// Dazu /promo-seal.js?v=6: die Zahlen aus GET /api/billing/promo gehen jetzt
// als Number() ins Markup, und ist die Aktion vorbei, fragt auch das
// Zurueckkommen auf den Tab nicht mehr nach.
// Und in /app/index.html: Die Foto-URL im Fotoraster ging als Einzige
// unescaped ins Markup, waehrend alle anderen servergelieferten Bildadressen
// in derselben Datei durch escapeHtml() laufen.
// v82: Der 1.10.2026 (§ 13a FAGG) ist vorbei - das Markup trug aber weiter
// den VOR-Stichtag-Zustand als Rueckfall, den legal-status.js nur bei
// erreichbarer API korrigiert. Ein API-Ausfall haette die Pflichtangaben
// ausgeblendet. Jetzt steht der Nach-Stichtag-Zustand im Markup
// (/legal-status.js?v=3, Rechtstexte und App).
// Dazu ein globaler unhandledrejection-Handler in /app/index.html mit einem
// neuen Text (common.unexpected) - i18n-app.js auf ?v=54.
// 28.12.2026: Das Projekt hat jetzt einen ESLint-Lauf in der CI (package.json,
// eslint.config.mjs). Hier kam dabei nur eine Vereinfachung heraus (siehe
// `daten` im push-Listener). CACHE bleibt deshalb auf v82: An den Shell-
// Dateien haben sich nur Kommentare geaendert, und ein Hochzaehlen wuerde
// allen Besuchern ohne Not den Offline-Bestand loeschen.
// v83: legal.css ?v=7 (Tippflaechen 44px, Kontraste, dunkle Formularfelder),
// lang-switch.js ?v=3 (Sprungmarke bleibt beim Umleiten erhalten),
// promo-seal.js ?v=7 (:hover nur mit Zeiger).
// v84: Web-App-Durchgang: Start ohne Netz meldet nicht mehr ab, Sitzungsreste
// (Passwortfeld, QR-Code, Listen) werden beim Ausloggen geleert, Dialoge,
// Gym-Suche, Listen und Fotos mit der Tastatur bedienbar; i18n-app.js ?v=55.
// v85: Zurueck-Taste wechselt in der Web-App den Bildschirm, statt sie zu
//      verlassen.
// v86: Kontosperre nennt, was mit dem Premium-Abo passiert.
const CACHE = 'flexr-shell-v86';
// Seit dem 15.08.2026 liegt die App unter /app/, an der Wurzel steht die
// oeffentliche Landingpage. Beide gehoeren in die Shell: die Landingpage,
// weil sie der Einstieg ist, die App, weil sie offline funktionieren soll.
const SHELL = ['/', '/index.html', '/en/', '/en/index.html',
               '/app/', '/app/index.html',
               '/lang-switch.js?v=3', '/i18n.js?v=7', '/app/i18n-app.js?v=55', '/promo-seal.js?v=7',
               '/manifest.json', '/favicon.ico', '/legal.css?v=7',
               '/fonts/work-sans.woff2?v=1', '/fonts/oswald.woff2?v=1',
               '/icons/icon-192.png?v=4', '/icons/icon-512.png?v=4'];
const SHELL_PATHS = new Set(SHELL.map((path) => new URL(path, self.location.origin).pathname));
const STATIC_PREFIXES = ['/fonts/', '/icons/', '/brand/demo/'];

// Welche Shell-Seite vertritt diese Adresse offline? null heisst: keine - dann
// bleibt es beim Netzfehler des Browsers.
function shellDocumentFor(pathname) {
  // Wer in der App oder im Aktivierungslink war, soll offline die App sehen,
  // nicht die Marketingseite.
  if (pathname.startsWith('/app') || pathname === '/mail-bestaetigen') return '/app/index.html';
  if (pathname === '/en/' || pathname === '/en/index.html') return '/en/index.html';
  if (pathname === '/' || pathname === '/index.html') return '/index.html';
  return null;
}

self.addEventListener('install', (event) => {
  event.waitUntil(caches.open(CACHE).then((c) => c.addAll(SHELL)));
  self.skipWaiting();
});

self.addEventListener('activate', (event) => {
  event.waitUntil(
    caches.keys().then((keys) =>
      Promise.all(keys.filter((k) => k !== CACHE).map((k) => caches.delete(k)))
    )
  );
  self.clients.claim();
});

self.addEventListener('fetch', (event) => {
  const url = new URL(event.request.url);
  // API, Fremd-Origins und alles Nicht-GET: immer direkt zum Netz, kein Cache.
  // /photos/ und /dl-* bleiben ebenfalls bewusst ausserhalb: keine
  // Nutzerbilder und keine mehrmegabytegrossen AAB-Dateien im Shell-Cache.
  if (event.request.method !== 'GET' || url.origin !== self.location.origin ||
      url.pathname.startsWith('/api/') || url.pathname.startsWith('/photos/') ||
      url.pathname.startsWith('/dl-')) return;

  const isNavigation = event.request.mode === 'navigate';
  const isStaticAsset = STATIC_PREFIXES.some((prefix) => url.pathname.startsWith(prefix));
  const isShellAsset = SHELL_PATHS.has(url.pathname);

  // Andere Unterressourcen laufen normal ueber den Browser. So wird aus einem
  // fehlenden Bild offline nicht versehentlich die HTML-Landingpage.
  if (!isNavigation && !isStaticAsset && !isShellAsset) return;

  // STATIC_PREFIXES sind ueber "?v=" schon eindeutig benannt - ein Treffer im
  // Cache ist garantiert aktuell, ein Netz-Roundtrip davor waere reine
  // Wartezeit. Nur bei einem Cache-Miss (erster Aufruf, neue Version) wird
  // tatsaechlich geladen.
  if (isStaticAsset) {
    event.respondWith(
      caches.match(event.request).then((hit) => {
        if (hit) return hit;
        return fetch(event.request)
          .then((resp) => {
            if (resp.ok) {
              const copy = resp.clone();
              caches.open(CACHE).then((c) => c.put(event.request, copy));
            }
            return resp;
          })
          .catch(() => Response.error());
      })
    );
    return;
  }

  event.respondWith(
    fetch(event.request)
      .then((resp) => {
        // Nur explizit freigegebene, nicht-personenbezogene Assets speichern.
        if (resp.ok && isShellAsset) {
          const copy = resp.clone();
          caches.open(CACHE).then((c) => c.put(event.request, copy));
        }
        return resp;
      })
      .catch(() => caches.match(event.request).then(async (hit) => {
        if (hit) return hit;
        if (!isNavigation) return Response.error();
        // Nur Adressen, die die Shell abdeckt, bekommen einen Rueckfall. Fuer
        // alles andere - vor allem die Rechtstexte - ist die Offline-Meldung
        // des Browsers die ehrlichere Auskunft als die Landingpage unter der
        // Adresse eines Vertragstextes.
        const fallback = shellDocumentFor(url.pathname);
        if (!fallback) return Response.error();
        // Ohne das Oder waere die Antwort undefined, sobald der Cache leer ist
        // (erster Aufruf, geleerter Speicher); respondWith() macht daraus einen
        // harten Netzfehler statt einer Offline-Seite.
        return (await caches.match(fallback)) || Response.error();
      }))
  );
});

// ---------- Web Push ----------
// Benachrichtigungen fuer die Web-App - vor allem auf dem iPhone, wo FLEXR
// (noch) ueber den Home-Bildschirm statt ueber den App Store kommt. iOS stellt
// Web Push ab 16.4 zu, allerdings nur an eine installierte Web-App.
// Der Server schickt {title, body, target}; target ist einer der Reiter
// ("chats", "matches", "swipe") und entscheidet, wo ein Tipp landet.
self.addEventListener('push', (event) => {
  // Kein Startwert: Beide Zweige des try/catch setzen `daten` ohnehin, ein
  // vorangestelltes {} waere immer sofort wieder ueberschrieben (ESLint,
  // no-useless-assignment).
  let daten;
  try { daten = event.data ? event.data.json() : {}; } catch (e) { daten = {}; }
  const title = daten.title || 'FLEXR';
  event.waitUntil(self.registration.showNotification(title, {
    body: daten.body || '',
    icon: '/icons/icon-192.png?v=4',
    badge: '/icons/icon-192.png?v=4',
    // Pro Reiter nur eine sichtbare Meldung: Fuenf Chatnachrichten in Folge
    // ersetzen einander, statt die Mitteilungszentrale zu fuellen.
    tag: 'flexr-' + (daten.target || 'allgemein'),
    renotify: true,
    data: {target: daten.target || ''},
  }));
});

self.addEventListener('notificationclick', (event) => {
  event.notification.close();
  const target = (event.notification.data && event.notification.data.target) || '';
  const ziel = '/app/' + (target ? '?open=' + encodeURIComponent(target) : '');
  event.waitUntil((async () => {
    const fenster = await self.clients.matchAll({type: 'window', includeUncontrolled: true});
    // Ist die App schon offen, dorthin wechseln statt ein zweites Fenster
    // aufzumachen - die App springt selbst auf den richtigen Reiter.
    const app = fenster.find((c) => new URL(c.url).pathname.startsWith('/app'));
    if (app) {
      app.postMessage({type: 'flexr-open', target});
      return app.focus();
    }
    return self.clients.openWindow(ziel);
  })());
});
