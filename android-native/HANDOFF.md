# HANDOFF — native Android-App

Stand: **21.12.2026**, Version 2.7.51 / versionCode 164. Der jüngste
Abschnitt steht oben, ältere folgen darunter. Fassungen zwischen dem
16.09. und dem 04.10. sowie 2.7.29 bis 2.7.34 sind nur im Kommentar am
`versionCode` in `app/build.gradle.kts` und in der Haupt-`HANDOFF.md`
beschrieben.
Für Aufbau, Build-Befehle und die Migrationstabelle siehe [README.md](README.md) —
hier steht nur, was daraus *nicht* hervorgeht.

---

## Push, 21.12.2026 (2.7.51 / 164)

* Alles, was ohne sichtbare App abfragt, muss `X-Flexr-Background: 1` senden
  (`refresh(background = true)`) oder an `RESUMED` hängen (`ListPolling` in
  `MatchesScreen.kt`). Sonst gilt der Nutzer als aktiv und der Server hält
  Matches und Erinnerungen für gesehen.
* `push/ChatNotifications.kt`: Meldungen liegen unter Tag `chat:<matchId>`, id 0
  (wie das Firebase-SDK sie selbst zeichnet). Damit räumt der Chat sie weg, und
  `NewMessageWorker` meldet nichts doppelt.
* Berechtigungsfrage in `FlexrApp.kt` (`NotificationPermissionPrompt`), einmalig
  nach dem Einloggen.
* Worker im Test erzwingen: `adb shell cmd jobscheduler run -f -n
  androidx.work.systemjobscheduler <paket> <id>`, vorher die Uhr vorstellen
  (`cmd alarm set-time <ms>`), sonst verschiebt WorkManager den Lauf nur.

## Siegel Premium-Aktion, 12.12.2026 (2.7.50 / 163)

* Design wie im Web: Lime-Stempel (Canvas, gewellter Rand, umlaufende
  Schrift per `drawTextOnPath`, dreht in 40 s) auf dunkler Karte, große
  Restzahl, 20 Striche. 162 (oranges Siegel) blieb unveröffentlicht.
* `ui/components/PromoSeal.kt`: Siegel mit Livezähler aus
  `GET /api/billing/promo` (`FlexrApi.getPromoStatus`, `PromoStatusDto`,
  `PromoStatus`, `BillingRepository.promoStatus`, `PromoSealViewModel`).
  Auf `RegisterScreen` unter der `JourneyBar` und auf
  `VerificationGateScreen` (nicht freigeschaltet). `repeatOnLifecycle(RESUMED)`
  fragt jede Minute; ohne laufende Aktion zeichnet es nichts.
* Strings `promo_seal_*` (Plurals für „1 Platz“), Test `PromoSealMappingTest`.

## Deck-Kopf wie im Web, 22.10.2026 (2.7.41)

**Version 2.7.41 / 153** - ersetzt 2.7.40 / 152 (die ging dem Nutzer schon
zum Hochladen; 153 passt, egal ob 152 hochgeladen war). Inhaltlich 2.7.40 plus
`swipe_eyebrow`/`swipe_title` „Heutige Sätze“ / „Wer trainiert, wo du bist“
(EN „Today's sets“ / „Who trains where you are“) wie in der Web-App.
AAB-Angaben unten im 2.7.40-Abschnitt sind damit überholt, siehe hier:

* **AAB** `android-native/release-2.7.41/flexr-2.7.41-153.aab` (gitignored),
  Prüfsumme in der Haupt-`HANDOFF.md`. Die nächste Fassung ist 2.7.42 / 154.

## Kinderschutz, Freunde einladen, Gym-Suche im Konto, 22.10.2026 (2.7.40)

**Version 2.7.40 / 152.** Letzter Durchgang vor dem Marketing (Übersicht in
der Haupt-`HANDOFF.md`, Sitzung 22.10.2026 (4)); auf Wunsch des Nutzers alle
Fixes und Verbesserungen dieses Durchgangs in dieser Fassung.

* **Kinderschutz-Standards (CSAE)** als eigener Rechtstext:
  `LegalDocument.KINDERSCHUTZ` (nach den Nutzungsrichtlinien, damit im Dialog
  „Hilfe & Rechtliches“), Inhalt in `LegalContent.kinderschutz` - gekürzt aus
  `frontend/kinderschutz.html`, beide zusammen pflegen. Titel
  `legal_kinderschutz` DE „Kinderschutz“, EN „Child safety“. Abschnitt 7 der
  nativen Nutzungsrichtlinien verweist darauf.
* **„Freunde einladen“** im leeren Deck (`SwipeScreen`, `ACTION_SEND` mit
  Chooser, Text `swipe_invite_text`), über „Neu laden“.
* **Tastatur zu nach der Gym-Auswahl** (`GymPicker`: `focusManager.clearFocus()`
  vor `onSelect`).
* **Fehler: Gym-Suche im Konto ohne sichtbare Treffer bei offener Tastatur.**
  Der Scaffold-Inhalt hat unten schon den Abstand der Tab-Leiste,
  `AccountScreen` legte mit `imePadding()` die volle Tastaturhöhe obendrauf -
  über der Tastatur blieb ein leerer Streifen, die Treffer lagen dahinter.
  Jetzt `Modifier.consumeWindowInsets(padding)` am Konto-Ziel in `FlexrApp`
  (neuer Parameter `modifier` an `AccountScreen`); andere Ziele unverändert
  (der Chat rechnet selbst mit `ime.exclude(navigationBars)`). Dazu holt
  `GymPicker` die Liste bei jedem neuen Ergebnis und beim Öffnen der Tastatur
  ins Bild, nicht nur bei geänderter Trefferzahl (von „Ironclub“ zu „Plates“
  blieb sie 1). Im Emulator: Treffer über der Tastatur, nach der Auswahl
  Tastatur zu.
* **Entfernung im Profil aus „Wer dich geliked hat“** - liefert jetzt der
  Server, die `SwipeableCard` zeigt sie ohne Änderung an.
* **Geprüft im Emulator** (`localDebug`, Backend mit `PREMIUM_ENABLED=true` wie
  in der Produktion): offene Likes gesperrt („Eine Person wartet auf dich“,
  ohne Kaufknopf - kein Play Billing im Image); mit Premium aus: Miriam über
  offene Likes abgelehnt → aus dem Deck; Chat mit der Web-App in beide
  Richtungen; Bio gespeichert (Server bestätigt); Neuregistrierung mit drei
  Fotos in einem Picker-Durchgang → Gate „Schritt 3 von 5“; Kinderschutz-Seite
  bis zum Ansprechpartner; „Freunde einladen“ öffnet das Teilen-Menü mit dem
  Text; Profil aus offenen Likes mit „< 1 KM“. 88 Unit-Tests grün, Lint 0
  Fehler (134 Warnungen wie bisher).
* **AAB** `android-native/release-2.7.40/flexr-2.7.40-152.aab` (gitignored),
  SHA-256 `386564b3…38ee`, 8.648.838 Bytes, Upload-Key `BC:64:AD…79:80`.
  Versionshinweise 2.7.40 DE/EN in `android/store/store-texte.md` (Langfassung
  2.7.37-2.7.40, falls 2.7.39 nicht in der Produktion ist). Die nächste
  Fassung ist 2.7.41 / 153.

## Durchgang mit Emulator: drei Fehler, neun Verbesserungen, 22.10.2026 (2.7.39)

**Version 2.7.39 / 151.** Gefunden beim Emulator-Durchgang, danach auf Wunsch
alle Vorschläge umgesetzt (Übersicht für alle Plattformen in der
Haupt-`HANDOFF.md`, Sitzung 22.10.2026 (2)).

* **Offene Likes** (`ui/incoming/`): Zeile antippen → `IncomingProfile` mit
  derselben `SwipeableCard` wie im Match-Profil (`draggable = false`) und
  `RoundActionButton` X/Herz darunter (jetzt `internal` in `SwipeScreen.kt`).
  `IncomingViewModel` schickt Like/Pass über `SwipeRepository`, nimmt die
  Person aus der Liste, zeigt bei Match das `MatchOverlay`; „Nachricht
  schreiben“ navigiert mit `popUpTo(INCOMING)` in den Chat. Melden/Blockieren
  auf der Karte. Zurück schließt zuerst das Profil (`BackHandler`).
* **Melden im Deck** überspringt die Karte (`SwipeViewModel.report`, wie
  `block`); der Server lässt Gemeldete ohnehin aus jedem neuen Deck weg.
* **Meldebestätigung** als `InfoDialog` (neu in `Dialogs.kt`) statt
  stehender Snackbar: `showStickyMessage` in `FlexrApp` setzt nur noch
  `meldungsBestaetigung`; alle drei Meldestellen (Deck, Chat, Match-Profil,
  dazu offene Likes) laufen darüber.
* **Mehrfachauswahl** bei der Registrierung: `PhotoGridEditor(onPhotosPicked =)`
  nimmt ab zwei freien Feldern `PickMultipleVisualMedia(maxItems = frei)`;
  `RegisterViewModel.onPhotosPicked` verarbeitet nacheinander in einer
  Coroutine (Reihenfolge bleibt). Konto und Gate bleiben bei einem Foto.
* `distanceLabel` (`SwipeCard.kt`, Test `EntfernungTest`): „< 1 km“ statt
  „0 km“, auch in der Matchliste. Foto-Striche Weiß 55 % + `shadow(2.dp)`.
  „Neue Nachrichten“ mit Untertitel (`account_messages_switch_hint`).
  `delete_confirm` „Konto löschen“. 409 bei der Registrierung →
  `errorField = EMAIL`.
* **Deck räumt auf:** Wer unter „offene Likes“ zurückgeliked, abgelehnt,
  gemeldet oder blockiert wird, steht womöglich noch im schon geladenen Deck
  (ein zweiter Like zeigte erneut „Match!“, ein Pass überschriebe den Like).
  `SwipeRepository.anderswoErledigt` (StateFlow), `SwipeViewModel` nimmt diese
  Personen ab der aktuellen Karte heraus.
* **Geprüft im Emulator** (`localDebug` gegen lokales Backend): offene Likes →
  Hannah → Like → Match-Overlay → Chat → Zurück in die Matches (Hannah neu,
  noch 1 offener Like); Sofia oben im Deck, über offene Likes geliked → Deck
  zeigt Emi; Melden im Deck → Dialog „Meldung eingegangen“ mit OK, Karte
  übersprungen; „< 1 KM“; „Neue Nachrichten“ mit Untertitel; Löschdialog
  „Konto löschen“; Registrierung: drei Fotos in einem Picker-Durchgang
  („Add (3)“), Reihenfolge wie gewählt; Formular übersteht Zurück und
  Reiterwechsel. **Nicht im Emulator:** die 409-Meldung am E-Mail-Feld.
* **AAB** `android-native/release-2.7.39/flexr-2.7.39-151.aab` (gitignored),
  SHA-256 `4d985b60…f603`, 8.642.482 Bytes, Upload-Key `BC:64:AD…79:80`.
  88 Unit-Tests grün, Lint 0 Fehler. Versionshinweise 2.7.39 DE/EN in
  `android/store/store-texte.md`. Die nächste Fassung ist 2.7.40 / 152.

* **Registrierung:** `REGISTER` ist ein eigenes Ziel über `LOGIN`. Zurück-
  Geste und Reiter „Einloggen“ (`popBackStack(LOGIN)`) nahmen es vom Stapel,
  mit ihm das `RegisterViewModel` - E-Mail, Name, Geburtsdatum, gewählte
  Fotos waren weg. Jetzt `hiltViewModel(navController.getBackStackEntry(LOGIN))`
  in `FlexrApp.kt`. `LOGIN` ist Startziel und liegt immer darunter; nach der
  Anmeldung ersetzt der Verifizierungs- bzw. Hauptgraph den ganzen
  ausgeloggten Graphen. Das ViewModel hat weder `init` noch `onCleared`.
* **Blockierte Personen:** `refreshBlockedUsers()` lief nur im `init` des
  `AccountViewModel`, das über Tab-Wechsel lebt. Jetzt zusätzlich beim
  Aufklappen (`AccountScreen.kt`), wie „Meine Meldungen“ seit 2.7.32.
* **Geprüft im Emulator** (`flexr_test`, 1080x1920, `localDebug`): Formular
  mit E-Mail, Name und einem Foto → Zurück → „Registrieren“: alles da, Zähler
  „2 von 10“; ebenso über den Reiter. Als Lukas: Liste aufgeklappt (Sofia),
  im Deck Anna blockiert, Liste wieder aufgeklappt → Anna und Sofia; Aufheben
  → nur Sofia, Server bestätigt. 86 Unit-Tests grün.
* **Emulator auf dem Rechner `B360`** (15 GB): Emulator und Gradle laufen
  nebeneinander (`--max-workers=2`, Build 3:38 min). JDK 17 unter
  `~/.bubblewrap/jdk/jdk-17.0.11+9`. MEGA hat die Ausführrechte von
  `tools/android-emulator/*.sh` verloren - mit `bash run-s3.sh` starten.
  Die AVD hat hier 1080x1920; die Tastatur verdeckt „Einloggen“, Enter im
  Passwortfeld meldet an (ESC schließt sie hier nicht).

## Mail-Knöpfe öffnen die App (App Links), Passwort-Reset in der App, 21.10.2026 (2.7.38)

Wunsch des Betreibers: Wer die Android-App installiert hat, soll beim Tipp
auf den Knopf in einer FLEXR-Mail in der App landen, nicht in der Web-App.

**Bestandsaufnahme der Mails** (`backend/app/mailer.py`):

| Mail | Link | Ziel |
|---|---|---|
| Registrierung / neue Adresse bestätigen | `/mail-bestaetigen?token=` | App Link schon seit 2.7.x |
| Neues Match | `/app/open/matches` | **neu App Link** (vorher `/app/?open=matches`) |
| Neue Profile, offene Likes, lange nicht gesehen | `/app/open/swipe` | **neu App Link** |
| Freischaltung | `/app/open/swipe` | **neu App Link** (vorher `/app/`) |
| Neue Aufnahme nötig (Nachbesserung) | `/app/open/` | **neu App Link**, App zeigt dort das Gate |
| Passwort zurücksetzen | `/app/open/?reset=` | **neu App Link** + Dialog „Neues Passwort festlegen“ (vorher `/app/?reset=`, nur Browser) |
| Rücktritt, Rechnungen, Rechtstexte | `/widerruf.html`, Stripe | bleibt Browser |

* **Warum ein neuer Pfad:** Ein Intent-Filter unterscheidet keine Abfrage
  (`?open=`); `/app/` als App Link hätte auch den Reset-Link, den
  Stripe-Rücksprung und den Geräte-QR (`/app/#weiter=`) in die App gezogen,
  die damit nichts anfangen kann. nginx liefert unter jedem `/app/…`-Pfad
  die Web-App aus (`try_files … /app/index.html`, live geprüft), die Web-App
  liest `/app/open/<reiter>` in `zielAusAdresse` und setzt die Adresse auf
  `/app/` zurück. Alte Mails mit `?open=` funktionieren weiter.
* **Android:** zweiter `autoVerify`-Filter mit `pathPrefix="/app/open/"`
  (gleiche Domain, die `assetlinks.json` mit Play-Signierschlüssel
  `3B:2B…` und Upload-Key gilt mit; Google liest sie, per
  Digital-Asset-Links-API geprüft). `MainActivity.targetOf` nimmt als vierte
  Quelle `intent.data` → `appLinkTarget()` (`ui/navigation/AppLinks.kt`,
  getestet in `AppLinkZielTest`) → derselbe Weg wie ein Push-Ziel, auch über
  den Login hinweg. Unbekanntes Ziel: App öffnet einfach.
* **Passwort-Reset in der App** (Wunsch des Betreibers): Der Reset-Link liegt
  jetzt unter `/app/open/?reset=<token>`. `FlexrApp` liest den Token aus
  `intentData` und zeigt `ResetPasswordDialog` (`ui/auth/`) - Länge ≥ 8 und
  Wiederholung wie im Konto, dann `POST /api/auth/password/reset`
  (`AuthRepository.resetPassword`, Server meldet gleich an; ein anderes
  angemeldetes Konto wird vorher lokal verworfen und vom Push abgemeldet).
  Serverfehler (Link abgelaufen/benutzt) erscheinen im Dialog. Die Web-App
  liest `?reset=` unverändert aus der Abfrage, unter `/app/open/` genauso.
  Texte „Passwort vergessen“ ohne „im Browser“.
* **Link bei laufender App:** `MainActivity` ist `singleTop`; ein Link bei
  laufender App kommt über `onNewIntent`. `setContent` las bis 2.7.37 nur
  `intent?.data` vom Kaltstart, der Link verpuffte (betraf auch den
  Bestätigungslink). Jetzt `linkData` als Compose-Zustand.
* Der Reset-Dialog schließt bei einem Tipp daneben nicht (`dismissOnClickOutside
  = false`): Mit offener Tastatur rückt er nach oben, ein knapp verfehltes
  zweites Feld verwarf im Emulator alles Eingetippte. Je Link ein frischer
  Dialog (`key(token)`); derselbe Link ein zweites Mal öffnet ihn wieder
  (`linkCount` in `MainActivity`, `intentId` an `FlexrApp`).
* **Geprüft im Emulator** (`localDebug` 2.7.38 gegen lokales Backend, Lukas):
  `/app/open/matches` bei laufender App im Hintergrund → „Deine Matches“,
  nach `force-stop` (Kaltstart) → „Deine Matches“, `/app/open/swipe` → Deck.
  Reset ausgeloggt und bei laufender App: Dialog erscheint; zu kurz und
  ungleich → Meldungen im Dialog; ersetzter Link → „ungültig oder bereits
  benutzt“; über 60 Minuten alter Link → „abgelaufen“; gültiger Link →
  angemeldet im Deck, Login mit neuem Passwort 200, mit altem 401; derselbe
  benutzte Link noch einmal → Dialog wieder da, Meldung „bereits benutzt“.
  Kein Absturz. Die Domain-Prüfung selbst (`pm get-app-links`) scheitert bei
  der Testvariante erwartungsgemäß (Debug-Signatur, anderes Paket); mit der
  Play-Signatur greift sie wie beim Bestätigungslink.
* **AAB** `android-native/release-2.7.38/flexr-2.7.38-150.aab` (gitignored),
  SHA-256 `4e4db828…bbe1`, 8.612.158 Bytes, Upload-Key `BC:64:AD…79:80`.
  86 Unit-Tests grün; Lint lief auf dem Stand vor dem Reset-Dialog lokal mit
  0 Fehlern, danach in der GitHub-CI. Enthält 2.7.37. Die nächste Fassung ist
  2.7.39 / 151.
* **Emulator-Werkzeuge** (Seed, Backend/Moto-Skripte, adb-Helfer) liegen
  jetzt in `tools/android-emulator/` mit Anleitung `LIESMICH.md`.
* ~~**Voraussetzung:** Brevo darf die Links nicht umschreiben~~ - **tut es
  aber** (22.10.2026, Nutzer mit 2.7.38 aus dem Play Store): Der Knopf zeigt
  auf `https://….sendibt3.com/tr/cl/…`, Android kennt dafür keine App und
  öffnet den Browser, der nach Brevos Weiterleitung auf der Web-App landet.
  Abschalten lässt Brevo das Klick-Tracking bei Transaktions-Mails nur
  Enterprise-Kunden auf Anfrage (Community-Forum, Brevo-Mitarbeiter
  10/2024); ein Header oder Link-Attribut dafür gibt es nicht. **Lösung in
  der Web-App** (`frontend/app/index.html`, Block direkt hinter `<body>`):
  Kommt `/app/open/…` auf Android im Browser an, springt die Seite selbst per
  `intent://flexr.social/app/open/…#Intent;scheme=https;package=flexr.social.app;
  S.browser_fallback_url=…#web;end` in die App (nur Chromium-UA, nicht in
  WebViews `; wv)`), dazu Leiste „In der App öffnen“ (Intent ohne Rückfall,
  ohne App → Store-Eintrag). Ohne App lädt Chrome den Rückfall mit `#web`:
  Web-App wie bisher, kein zweiter Versuch. Der Sprung bricht das Laden der
  Seite ab - bleibt man im Browser, lädt sie nach 2 s mit `#web` neu.
  `/mail-bestaetigen` bekommt nur die Leiste, mit `/app/open/` ohne Token
  (die Web-App löst ihn sofort selbst ein). **Keine neue App-Fassung nötig**,
  2.7.38 kann das schon (der Intent geht an denselben App-Link-Filter).
  **Geprüft im Emulator** (Chrome 2.7.38-local-debug, Paketname per
  Testserver eingesetzt, 302 wie Brevo davor): Chrome-Tab und Custom Tab
  (wie Gmail) → App mit „Choose a new password“, Chrome schließt den Tab
  dabei selbst; ohne App → Web-Formular mit Leiste.
  **Am echten Handy vom Nutzer bestätigt** (22.10.2026, 2.7.38 aus dem Play
  Store, Reset-Mail in Gmail): Der Knopf öffnet die App mit dem Dialog.
  Deployt mit `40631a9`.
* iOS: keine Universal Links (App nicht im Store); am iPhone öffnet der Link
  wie bisher die Web-App.

## Fotos im Match-Profil per Wischen, 21.10.2026 (2.7.37)

**Version 2.7.37 / 149.** Zuerst als 2.7.36/148 neu gebaut - der Nutzer hatte
148 da aber schon ausgerollt (das AAB vom 17.10., ohne diesen Fix), deshalb
der eigene Versionssprung.
Anlass: Rückmeldung des Nutzers am Tag des Produktionsstarts von 2.7.35 -
im Profil eines Matches ließ sich nicht durch die Fotos wischen, nur ein Tipp
öffnete die Vollbildansicht, erst dort ging es.

* **Ursache:** `SwipeCard.kt`, `CardContent`: Auf der Fotofläche lag nur
  `detectTapGestures` (Vollbild) und oben der Strichstreifen (Tipp wählt das
  Foto). Im Deck gehört das waagrechte Wischen dem Like/Pass
  (`detectDragGestures` auf der Karte), im Match-Profil (`draggable = false`)
  nahm es niemand an.
* **Jetzt:** `CardContent` bekommt `swipePhotos` (`SwipeableCard` setzt
  `!draggable`, `BackgroundCard` `false`). Dann hängt an der Fotofläche
  zusätzlich `detectHorizontalDragGestures`: nach links das nächste, nach
  rechts das vorige Foto, ab 40 dp Weg (`PHOTO_SWIPE_THRESHOLD_DP`), an den
  Enden bleibt es stehen. Die Entscheidung steckt in `photoIndexAfterSwipe`
  (getestet in `FotoWischenTest`). Die Geste verbraucht die Bewegung, ein
  Wisch öffnet also nicht nebenbei die Vollbildansicht. Im Deck unverändert.
* **Mitbehoben:** Der Tipp auf das Foto übergab der Vollbildansicht den
  `photoIndex` vom ersten Aufbau der Karte (`pointerInput` startet nur bei
  geänderten Schlüsseln neu, der Lambda hielt den alten Wert). Nach einem
  Wechsel über die Striche öffnete sie deshalb beim ersten statt beim
  angezeigten Foto. Jetzt über `rememberUpdatedState`.
* **Geprüft im Emulator** (21.10., `flexr_test`, API 35 google_apis,
  Pixel 5 1080x2340, `-gpu host`; `localDebug` 2.7.37 gegen lokales Backend
  mit SQLite + Moto, Demo-Konten aus `seed_store.py`, angemeldet als Lukas):
  Match-Profil Laura (3 Fotos), Striche per Pixelauswertung: Start 1, links
  → 2, links → 3, links am Ende bleibt 3, rechts → 2, kurzer Wisch (40 px ≈
  15 dp) bleibt und öffnet nicht die Vollbildansicht. Tipp öffnet die
  Vollbildansicht bei „2 / 3“; dort weitergewischt auf 3, nach dem Schließen
  zeigt die Karte 3; Tipp auf Strich 1 → 1, danach Tipp → „1 / 3“. Melden-
  Dialog, Chat senden (am Server angekommen), Deck: kurzer Zug federt zurück
  ohne Fotowechsel, Like auf Miriam → Match-Overlay, schnelle Wische (350/250/
  200 ms) passen. Matches, Konto. Kein Absturz, kein ANR, ein Prozess über
  die ganze Runde. Ein einzelner schneller Wisch direkt nach dem Tab-Wechsel
  löste nichts aus, nicht wiederholbar. Bildfolge
  `release-2.7.37/emulator-foto-wischen.jpg` (gitignored).
  **Nicht geprüft:** die minifizierte Variante im Emulator (der
  `assembleLocalRelease`-Lauf wurde beim R8-Schritt vom OOM-Killer beendet,
  8 GB RAM reichen nicht für R8 + Browser + Desktop-App), Play Billing.
* **Emulator auf diesem Rechner** (seit 21.10.): `~/.bubblewrap/android_sdk/emulator`,
  AVD `flexr_test` mit 2 GB RAM. Gradle mit `--max-workers=1
  -Dorg.gradle.jvmargs=-Xmx2560m -Pkotlin.compiler.execution.strategy=in-process`
  und den Emulator nie gleichzeitig mit Gradle laufen lassen.
* **Web und iOS** haben dieselbe Lücke (Web: Tippzonen links/rechts, iOS:
  nur Tipp und Striche). Nicht angefasst.
* **AAB** `android-native/release-2.7.37/flexr-2.7.37-149.aab` (gitignored),
  SHA-256 `17ae45f3…e0db`, 8.600.721 Bytes, Upload-Key `BC:64:AD…79:80`.
  `release-2.7.36/` enthält wieder das ausgerollte AAB vom 17.10.
  (`cca70261…`). Versionshinweise 2.7.37 DE/EN in `android/store/store-texte.md`.
  Die nächste Fassung ist 2.7.38 / 150.
* Geprüft: 83 Unit-Tests (+4), Lint 0 Fehler. Gebaut auf dem Rechner mit
  JDK 21 (`~/.bubblewrap/jdk/jdk-21.0.12.1+1`, ein JDK 17 liegt dort nicht mehr)
  aus einem frischen Klon; `local.properties` mit dem SDK-Pfad dieses Rechners,
  Keystore und `KEYSTORE-CREDENTIALS.txt` per Symlink aus dem MEGA-Ordner.

## Bio im Deck über X/Herz, übersetzbare Texte, 17.10.2026 (2.7.36)

**In 2.7.36 enthalten** (2.7.36 war noch nicht hochgeladen, daher kein eigener
Versionssprung). Entstanden auf Branch `claude/android-deck-bio-texte`
(aufgesetzt auf `claude/android-agp9-r8`), am 17.10. in
`claude/android-agp9-r8` gemergt; das AAB im Abschnitt darunter enthält beides.
Anlass: drei Funde beim Aufnehmen der Store-Bilder
(`android/store/neu-2026-10-17/`).

* **Bio lief im Deck unter X und Herz.** `SwipeCard.kt`, `CardContent`: Der
  Abstand zu den Knöpfen (`DECK_BUTTONS_INSET`, 88 dp) war Innenabstand im
  Scrollbereich und zählte zur 42-%-Grenze. Brauchten Gym-Chip (zweizeilig bei
  langer Adresse), Online-Chip und Bio mehr, wurde gekappt: Der sichtbare Text
  reichte bis zum Kartenrand, der Abstand lag unsichtbar am Ende des
  Scrollinhalts. Jetzt liegt er außerhalb (`padding(bottom)` vor
  `heightIn`/`verticalScroll`), und die 42 % gelten für die Karte ohne den
  Knopfbereich: `(maxHeight - bottomInset) * 0.42f`, wie im Web, wo die Knöpfe
  unter der Karte stehen. Bei 411x731 dp (Karte 434 dp hoch) bekommt eine
  lange Bio 145 dp, das Foto behält 201 dp. Mit „42 % der ganzen Karte nur
  für den Text“ blieben dem Foto 164 dp. Die Hintergrundkarte nutzt dieselbe
  Funktion mit demselben Abstand, die Aufteilung bleibt also gleich.
* **Login-Reiter:** `AuthTabs.kt` hatte „Einloggen“/„Registrieren“ fest im
  Code. Jetzt `login_submit` (wie iOS `loginSubmit`) und neu
  `auth_tab_register` („Sign up“ wie Web und iOS).
* **Weitere fest eingetragene Texte** (Suche nach Umlauten und großgeschriebenen
  Wörtern in Kotlin-Literalen):
  * `ChatScreen.kt`, Senden-Knopf für TalkBack → `chat_send`.
  * `PhotoGrid.kt`, „Profilfoto“ → `common_profile_photo`.
  * `PostalCodeField.kt`: Registrierung und Konto nutzen die
    Standard-Beschriftung, die fest „Postleitzahl“ war → `plz_label`.
  * `AccountViewModel.kt`: Eine unbekannte PLZ zeigte im Konto den deutschen
    Text der Exception (die Registrierung nahm schon
    `error_postal_code_unknown`), der Dank nach einem Gym-Vorschlag war fest
    deutsch → `gym_suggest_thanks` wie in der Registrierung.
  * `PlayBillingService.kt`: fünf Meldungen, die die Paywall anzeigt →
    `purchase_*`, über `AppStrings` in der gewählten Sprache. Ist Googles
    `debugMessage` nicht leer, hat sie weiter Vorrang (englischer
    Entwicklertext, unverändert übernommen).
  * `SwipeCard.kt`, „Online“ → `common_online` (gleiches Wort, damit der Test
    keine Ausnahme braucht).
  * Bewusst geblieben: `LegalContent.kt` (Rechtstexte gelten auf Deutsch),
    die technischen Exception-Texte in `ImageProcessor`/`PlzRepository`
    (laut Kommentar nur für Protokolle) und die Ersatztexte in `ApiError`
    (`text(R.string.…, "…")`).
* **X, Herz und Zurücknehmen ohne Beschriftung am Knopf** (Fund an den
  Tablet-Bildern): Im uiautomator-Dump waren die runden Knöpfe unter der Karte
  `clickable="true"` mit `content-desc=""`. Die Texte (`swipe_pass`,
  `swipe_like`, `swipe_rewind`) hingen nur am Symbol darin. Jetzt stehen sie
  per `semantics` am anklickbaren Knopf selbst (`SwipeScreen.kt`,
  `RoundActionButton`, mit `Role.Button`), das Symbol hat keine eigene
  Beschreibung mehr. Gleiches Muster bei Melden/Blockieren/Match auflösen auf
  der Karte (`SwipeCard.kt`, `CardActionButton`): Die tippen über
  `pointerInput` und hatten im Accessibility-Baum weder Rolle noch
  Klick-Aktion. Jetzt `role`, `contentDescription` und `onClick` per
  `semantics`. iOS ist hier in Ordnung: `RoundActionButton` und
  `CardActionButton` setzen `.accessibilityLabel` am `Button`.
* **`StringRessourcenTest`:** zwei neue Tests. Jeder Schlüssel aus `values/`
  braucht eine englische Fassung (außer `translatable="false"`), und in
  Oberflächen-Aufrufen (`text =`, `contentDescription =`, `label =`,
  `Text("…")`, `Message("…")`, `?: "…"`, `if (…) "…" else "…"`,
  `ifBlank { "…" }`) darf kein fester Text mit Wörtern stehen. Gegen den Stand davor
  nachgerechnet: Alle zwölf Stellen oben wären gemeldet worden. Gegenprobe mit
  wieder eingesetztem „Senden“: rot.
* **Web und iOS (nur geprüft):** Web hat das Deck-Problem nicht
  (`.swipe-actions` steht unter `.deck`). **iOS hat denselben Fehler:**
  `SwipeCard.swift`, `detailContent` trägt `.padding(.bottom, textBottomInset)`
  innerhalb des `ScrollView`, und `PhotoOverDetailLayout(maxDetailShare: 0.42)`
  zählt den Abstand mit. Dort ist auch „Online“ fest im Code (`onlineChip`).

Geprüft im Emulator (`flexr_test`, API 35, 1080x1920, 420 dpi = 411x731 dp,
`-gpu host`, `localDebug` gegen lokales Backend mit SQLite + Moto, Demo-Konten
aus `android/store/neu-2026-10-17/werkzeug/seed_store.py`, Miriam am „Plate
Club — Landstraßer Hauptstraße 50, 1030 Wien“):

* Miriam auf DE und EN mit zweizeiligem Gym-Chip, Online und zweizeiliger Bio:
  alles über den Knöpfen.
* Lange Bio: Textbereich 380 px, Foto 528 px, der Text endet über den Knöpfen
  und scrollt bis zum letzten Satz.
* Hintergrundkarte beim Ziehen gegen dieselbe Karte vorn: mittlere
  Pixelabweichung 0,27 von 255 (nur der Kartenrand), das Foto springt nicht.
* Login EN „Log in“/„Sign up“, Senden-Knopf DE „Senden“ / EN „Send“, Konto EN
  „POSTAL CODE“, Fotoraster „Profile photo“.
* uiautomator-Dump des Decks: X und Herz sind jetzt `Button`, `clickable="true"`
  mit `content-desc` „Ablehnen“/„Gefällt mir“ (EN „Pass“/„Like“) über die
  ganze Knopffläche (56 bzw. 64 dp), ebenso Melden/Blockieren
  („Report“/„Block“). Per Touch unverändert (Melden öffnet den Dialog, X lehnt
  ab), die Knöpfe sind pixelgleich mit vorher. Mit TalkBack selbst nicht
  durchgehört.
* 79 Unit-Tests grün, Lint 0 Fehler (97 Warnungen; Lauf mit `--offline`,
  dabei entfallen die Versionsprüfungen wie `GradleDependency`, die übrigen
  Kategorien wie bisher).

Hinweise zur Maschine: `testProdDebugUnitTest` und `lintProdRelease` in einem
Aufruf brachen mit `OutOfMemoryError` im Kotlin-Compiler ab (Debug und Release
kompilieren parallel, daneben liefen zwei Emulatoren). Nacheinander mit
`--max-workers=2` ging es. Für den Emulator zeigte `local` vorübergehend auf
Port 8200, weil 8000 der Store-Sitzung gehörte (nicht committet). Der Emulator
stürzte einmal beim Neustart der App mit `-gpu host` ab (gfxstream „null ctx“);
nach einem Neustart lief er weiter.

---

## R8-Ressourcenentfernung und AGP 9, 17.10.2026 (2.7.36)

**Erst nach 2.7.35 hochladen.** 2.7.35 liegt seit dem 17.10. bei Google zur
Prüfung für die Produktion und bleibt unverändert; 2.7.36 ist die nächste
Fassung (enthält 2.7.35). Anlass: Empfehlung der Play Console im
Release-Dashboard zu 2.7.35, „Mit der R8-Optimierung kannst du den
Arbeitsspeicher und die Leistung deiner App verbessern“: optimierte
Entfernung von Ressourcen nicht aktiviert, Android-Gradle-Plugin unter 9.0.
Branch `claude/android-agp9-r8`.

* **Schritt 1, noch mit AGP 8.10.1:** `android.r8.optimizedResourceShrinking=true`
  in `gradle.properties`. Ergebnis gegen 2.7.35: dieselben 1561 Ressourcen,
  dieselben Dateien, nur `classes.dex` 52 Bytes kleiner. Unter AGP 8.10 also
  praktisch ohne Wirkung.
* **Schritt 2, AGP 9.4.1** (aktuelle stabile 9.x laut Release Notes; verlangt
  Gradle ab 9.6.0, Build-Tools 36.0.0, JDK 17):
  * Gradle-Wrapper 9.8.1 (aktuell stabil, mit `distributionSha256Sum`).
  * Eingebautes Kotlin: Plugin `org.jetbrains.kotlin.android` aus Katalog
    und Build-Skripten entfernt, ebenso `kotlin { compilerOptions { jvmTarget } }`
    (folgt jetzt `targetCompatibility` = 17).
  * Kotlin 2.1.20 → **2.2.10**: Diese KGP-Version bringt AGP 9.4.1 mit, und
    Compose- und Serialization-Plugin müssen dieselbe Version haben.
  * KSP 2.1.20-2.0.0 → **2.3.12**, Hilt 2.56.2 → **2.60.1** (das
    Hilt-Gradle-Plugin läuft erst ab 2.59 mit AGP 9).
  * **KSP2 statt KSP1:** `ksp.useKSP2=false` ist raus. KSP 2.3.12 bricht dabei
    mit „KSP1 is no longer available“ ab. Der Hilt/KSP2-Fehler vom 11.09.
    (doppelt erzeugte Hilt-Klassen nur in `prodRelease`) trat mit KSP 2.3.12
    und Hilt 2.60.1 nicht mehr auf. Geprüft mit einem Release-Build aus leerem
    Build-Verzeichnis. Kommentar dazu in `gradle.properties`.
  * `defaultConfig.resourceConfigurations` (in AGP 9 veraltet) →
    `androidResources.localeFilters`; `android.defaults.buildfeatures.buildconfig`
    (in AGP 9 entfernt, Warnung beim Konfigurieren) gestrichen.
  * Build-Tools 36.0.0 hat AGP beim ersten Build selbst nach
    `~/.bubblewrap/android_sdk` geladen. JDK 17 reicht weiter.
* **Wirkung:** R8 entfernt jetzt 405 Ressourcen (1561 → 1156), fast alle aus
  Bibliotheken (AppCompat-Layouts, Benachrichtigungs-Vorlagen von
  NotificationCompat, Splash-Layout von core-splashscreen, Tooltips), dazu fünf
  unbenutzte eigene Strings (`account_subscribe`, `error_postal_code_invalid`,
  `notification_new_messages_title`, `paywall_feature_chat`,
  `paywall_feature_unlimited`). Das APK ist rund 120 KB kleiner. Das Manifest
  ist inhaltlich gleich (nur andere Attribut-Reihenfolge). Im APK fehlen
  `kotlin-tooling-metadata.json` (kam vom alten Kotlin-Plugin) und eine
  OSGi-Manifestdatei; die `META-INF/services`-Dateien heißen anders, weil R8
  die Schnittstellen anders benennt.
* **Fund: per Name geladene Ressource.** Der erste AGP-9-Build warf
  `string/fcm_fallback_notification_channel_label` hinaus. Firebase Messaging
  lädt den Text per `getIdentifier` (Ersatzkanal, falls weder der Kanal aus
  der Nutzlast noch der aus dem Manifest existiert). Jetzt gehalten über
  `res/raw/keep.xml`. Alle neun `getIdentifier`-Aufrufe im Release-Dex sind
  durchgesehen. Die übrigen laden Namen aus der FCM-Nutzlast (Icon, Ton,
  `*_loc_key`, schickt unser Backend nicht), Ressourcen der Play-Dienste oder
  `android.resource`-URIs, die die App nicht nutzt.
* **Neue AGP-9-Standards, die hier greifen:** `strictFullModeForKeepRules`
  (`-keep class X` hält den Konstruktor nicht mehr mit; die Regeln von Room,
  WorkManager, Firebase und Startup nennen ihn ausdrücklich, die eigenen
  `{ *; }`). `onlyEnableUnitTestForTheTestedBuildType`: Unit-Tests gibt es nur
  noch für `debug`, also `testProdDebugUnitTest`; `testProdReleaseUnitTest`
  existiert nicht mehr. **Die GitHub-CI** (`.github/workflows/ci.yml`) rief
  genau diese Aufgabe auf und wäre mit AGP 9 gescheitert, sie läuft jetzt mit
  `:app:testProdDebugUnitTest :app:lintProdRelease` (wie `PLAY-CONSOLE.md`
  Abschnitt 6). Der Befehl lief lokal mit `--no-daemon` grün. Der erste
  Versuch brach mit `OutOfMemoryError` im Kotlin-Daemon ab: Den teilen sich
  alle Gradle-Builds auf dem Rechner, `~/.gradle/gradle.properties` gibt ihm
  nur 1,5 GB, und eine andere Sitzung kompilierte gleichzeitig. Auf dem
  CI-Runner läuft er allein mit 3 GB (erbt `org.gradle.jvmargs`).
* **Kotlin 2.2:** 13 neue Warnungen „annotation is currently applied to the
  value parameter only, but in the future it will also be applied to
  field/property“: Hilt-Qualifier (`@ApplicationContext`, `@ApplicationScope`)
  an `private val`-Konstruktorparametern und `@StringRes` an Enum-Parametern.
  Behoben mit ausdrücklichem `@param:` (z. B. `@param:ApplicationContext`). Das
  schreibt das heutige Verhalten fest, ein späteres Kotlin mit neuem
  Standard-Zielort ändert also nichts. Die Klassen mit `@param:` sind
  byte-gleich; neu kompiliert wurden nur 19 Compose-Klassen, die die Enums
  benutzen, weil der Compose-Compiler Zeichenpositionen der Quelldatei in
  Gruppenschlüssel und `sourceInformation` schreibt (gleiche Befehlsfolge, nur
  verschobene Konstanten). Das APK ist deshalb nicht byte-gleich mit dem
  ersten 2.7.36-Build; die Artefakte unten sind neu gebaut.

Geprüft im Emulator (API 35) mit der minifizierten Variante `localRelease`
(gleiche R8-Regeln, mit dem Upload-Key signiert) gegen eine eigene lokale
Umgebung (SQLite + Moto auf Port 8100/5155, die Ports 8000/5055 belegte die
Store-Sitzung; im Emulator `adb root` und
`iptables -t nat -A OUTPUT -p tcp -d 10.0.2.2 --dport 8000 -j DNAT --to-destination 10.0.2.2:8100`,
dazu `adb reverse tcp:5155 tcp:5155`): Login, Deck mit Fotos, Like → Match,
Chat senden und empfangen, Chatliste, Konto, Sprache DE ↔ EN.
Firebase holte ein echtes FCM-Token und meldete es an. Eingehende
FCM-Nachrichten wurden per Broadcast an `FirebaseInstanceIdReceiver` (als
root) nachgestellt: im Hintergrund zeigt Firebase sie im Kanal
`flexr_messages` mit Hantel-Icon und Markenfarbe, ein Tippen öffnet die Chats.
Im Vordergrund baut `FlexrMessagingService` (Hilt) die Benachrichtigung.
Kein Absturz, der App-Prozess lief die ganze Runde durch. (Der Emulator-Test
lief mit dem Stand vor den `@param:`-Änderungen; die ändern nur
Compose-Gruppenschlüssel, siehe oben.)
**Nicht prüfbar:** Play Billing (das Emulator-Image hat keinen Play Store:
`BILLING_UNAVAILABLE`, die Klassen laden aber fehlerfrei). Vor der Freigabe
deshalb einmal über den internen Test-Track mit echtem Gerät.

* 77 Unit-Tests grün, Lint 0 Fehler (132 Warnungen; +10 gegenüber 2.7.35 sind
  Versionshinweise des neueren Lint, u. a. „API 37 verfügbar“).

| 2.7.36 / 148 | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `cca702618f8779183396dbf8c730a6cf7e31593879eb8fd27353ce6c5aac261c` | 8.593.656 Bytes |
| APK (Testgerät) | `ac955ac432420c91e31c32323bc7ce9df1abed284333717dc5bd0a16e23fe622` | 4.337.619 Bytes |

aapt2: 148 / 2.7.36, targetSdk 36; Signer SHA-256 `BC:64:AD…79:80`
(Upload-Key) für AAB und APK geprüft. Liegt in `release-2.7.36/` (gitignored)
mit `SHA256SUMS.txt`. **Dieses AAB enthält auch den Abschnitt darüber**
(Bio im Deck, übersetzbare Texte, Beschriftung der Deck-Knöpfe; Merge von
`claude/android-deck-bio-texte` bis `54bed5c`):
79 Unit-Tests grün, Lint 0 Fehler (132 Warnungen), 1166 Ressourcen (zehn neue
Strings). Gegenüber 2.7.35: APK 121.659 Bytes, AAB 11.647 Bytes kleiner.
Ersetzt sind die früheren 2.7.36-Builds (AAB `43943429…7642`,
`1243e13a…6ccf` und `d6a55fa9…6f98`), alle ohne den vollständigen Merge.

---

## Play-Console-Hinweise: Edge-to-Edge und große Displays, 16.10.2026 (2.7.35)

**2.7.35 statt 2.7.34 hochladen** (enthält 2.7.34). Anlass: die Hinweise
„Für deinen nächsten Release“ der Play Console zu 2.7.34 und der
Richtlinienstatus „App muss auf API-Level 36 ausgerichtet sein“.

* **API 36:** Die native App zielt seit der ersten Fassung auf API 36. Die
  Meldung kommt von der alten TWA 1.0.4 (versionCode 5, API 35) in Produktion
  und erledigt sich mit der ersten nativen Produktionsversion.
* **Randlose Anzeige / eingestellte APIs:** Der Release-Dex von 2.7.34 zeigte
  (dexdump plus R8-Mapping), dass `Window.setStatusBarColor`,
  `setNavigationBarColor` und der Cutout-Modus `SHORT_EDGES` nur aus
  `enableEdgeToEdge()` von androidx.activity kamen (`EdgeToEdgeApi26/28/29/30`).
  Ein Update hilft nicht, 1.13.0 enthält sie auch noch. Jetzt
  `MainActivity.drawBehindSystemBars()`: `setDecorFitsSystemWindows(false)`,
  kein Kontrastschleier, helle Symbole. Durchsichtig sind die Leisten bis
  Android 14 über das Theme. Im Dex von 2.7.35 sind die drei Aufrufe weg;
  `setDecorFitsSystemWindows` bleibt (nicht eingestellt, nutzt auch Compose
  für jeden Dialog, `DialogWrapper`).
* **Ausrichtung:** `screenOrientation="portrait"` ist aus dem Manifest
  entfernt. `MainActivity.lockPortraitOnPhones()` setzt das Hochformat zur
  Laufzeit nur bei kleinster Breite unter 600 dp. Ändert sich die kleinste
  Breite (Foldable auf-/zuklappen), baut Android die Activity neu auf
  (`smallestScreenSize` fehlt bewusst in `configChanges`).
* **Tablets:** `AppFrame` in `FlexrApp.kt` hält die Oberfläche in höchstens
  600 dp Breite mittig, der Hintergrund läuft über die ganze Fläche, dazu
  der seitliche Rand der Kamera-Aussparung (ab Android 15 auch im Querformat
  im Fenster). Unter 600 dp ändert sich nichts.

Geprüft im Emulator (API 35, lokales Backend gegen eine SQLite-Kopie):
Handy bleibt bei gedrehtem Gerät im Hochformat, Optik unverändert
(Statusleiste, Gestenleiste, 3-Tasten-Navigation). Tablet (`wm size
1600x2560`, `wm density 320`, sw 800 dp) hoch und quer: Login, Verifizierungs-
Gate, Deck mit Karte, Matches, Chats, Chat mit Tastatur, Konto mit Tastatur.
Entwürfe (Bio, Chat) überstehen das Drehen und den Wechsel Tablet → Handy.
Die 3-Tasten-Symbole sind im Emulator dunkelgrau auf dunklem Grund, im
alten Stand mit `enableEdgeToEdge()` genauso (A/B-Build, gleiche Pixelwerte),
also keine Folge dieser Änderung. Android 8 bis 14 nicht im Emulator geprüft
(nur das API-35-Image vorhanden).

* 77 Unit-Tests grün, Lint 0 Fehler (122 Warnungen, keine in den geänderten
  Dateien).

| 2.7.35 / 147 | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `18dfa18b4902b09ac24f6c7f3dfbbb0d35cc19060f45578d452ec50ab7fc6a3f` | 8.605.303 Bytes |
| APK (Testgerät) | `5c892bf4f7f87b56091bd3a890923af696ca14fab02069ce475e70e0c38bd4ed` | 4.459.278 Bytes |

aapt2: 147 / 2.7.35, targetSdk 36, keine Ausrichtungs- oder Größensperre im
Manifest; Signer SHA-256 `BC:64:AD…79:80` (Upload-Key) für AAB und APK
geprüft. Liegt in `release-2.7.35/` (gitignored), dort auch
`tablet-uebersicht-2.7.35.png`.

---

## Datenschutz-Kurzfassung Fassung 2026-10-14, 14.10.2026 (2.7.28)

**2.7.28 statt 2.7.27 hochladen** (enthält 2.7.27). Die Datenschutzerklärung
hat eine neue Fassung 2026-10-14: Eine automatisch markierte Nachricht bleibt
nach dem Auflösen des Matches bis zur Prüfung stehen, höchstens 30 Tage nach
dem Senden (Haupt-`HANDOFF.md`, Sitzung 14.10.2026 (11)/(12)).

* `LegalContent.kt`: „Stand: 14. Oktober 2026“, neuer Punkt unter
  „5. Speicherdauer“. Sonst keine Änderung.
* Play Console: keine neue Datenart, nur Speicherdauer (`PLAY-CONSOLE.md`).
* 63 Unit-Tests grün, Lint 0 Fehler (109 Warnungen, wie bisher).

| 2.7.28 / 140 | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `1ad509c8fd8223dad03928987b344bb0542648223fca9e337ef0b4bd25e50693` | 8.537.117 Bytes |
| APK (Testgerät) | `b26847e6eaac4df1b2d57876a5ed18932e914475cd5350ec23badde2b9818a6a` | 4.421.198 Bytes |

aapt2: 140 / 2.7.28, targetSdk 36; Signer SHA-256 `BC:64:AD…79:80`
(Upload-Key) für AAB und APK geprüft. Liegt in `release-2.7.28/` (gitignored).

---

## Ausweis-Einreichung übersteht eine verlorene Antwort, 14.10.2026 (2.7.27)

**2.7.27 statt 2.7.26 hochladen.** Bugfix-Runde 5 (Haupt-`HANDOFF.md`,
Sitzung 14.10.2026 (10)): Am 13.10. kam beim Einreichen eines Ausweises (Web)
ein 504, der Server hatte aber eingereicht. Jeder weitere Versuch scheiterte
schon beim Presign („Für diesen Schritt läuft keine offene Verifizierung.“).
Auf dem Handy reicht dafür ein Funkloch im falschen Moment.

* `VerificationRepository.submitDocument` fragt bei jedem Fehler (Upload,
  Presign, Einreichen) `GET /verification/status` nach; steht dort
  `submitted`, gilt die Einreichung als gelungen, sonst kommt der
  ursprüngliche Fehler. `CancellationException` geht unverändert durch.
* Drei neue Tests in `VerificationRepositoryTest` (verlorene Antwort,
  zweiter Versuch nach Einreichung, echter Fehler bleibt Fehler); 63
  Unit-Tests grün, Lint 0 Fehler (109 Warnungen, wie bisher). Gerätetest
  steht aus.

| 2.7.27 / 139 | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `501b6bdb6adf08591dc3b5480ce96c16082626006b815c70da09a0af7fc081ea` | 8.537.013 Bytes |
| APK (Testgerät) | `f6407d8da551833b8443be1bab32b70e7eb713c3a7448b2601c88bfc537e141a` | 4.421.202 Bytes |

aapt2: 139 / 2.7.27, targetSdk 36; Signer SHA-256 `BC:64:AD…79:80`
(Upload-Key) für AAB und APK geprüft. Liegt in `release-2.7.27/` (gitignored).

---

## Abgelehnte Fotos zählen nicht zur Pflichtzahl, 14.10.2026 (2.7.26)

**2.7.26 statt 2.7.25 hochladen.** Der Server verlangt für
`/verification/start` seit `d0a2c4e` drei **gültige** Fotos (abgelehnte zählen
nicht mehr). Der Prüfbildschirm bis 2.7.25 zählte alle Fotos, bot dann keinen
Ersatz-Upload an und lief beim Start in den 400 - mit 2.7.26 nicht mehr.

* `VerificationGateUiState.photoCount` zählt nur Fotos mit Status ≠ REJECTED,
  neu `hasRejectedPhoto`. `MissingPhotoContent` zeigt dann
  `vgate_photo_body2_rejected` („Ein Foto wurde von der Moderation abgelehnt
  …“) statt „Beim Anlegen deines Profils hat der Upload nicht geklappt“.
* Neuer Test `abgelehntes Foto zaehlt nicht und wird benannt`; 60 Unit-Tests
  grün, Lint 0 Fehler (109 Warnungen, wie bisher). Gerätetest steht aus.

| 2.7.26 / 138 | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `ba674d70e08ab16d4e1af21a2f083290d987731f1f0a06b2d2240558ce1e467b` | 8.536.811 Bytes |
| APK (Testgerät) | `51c9358eb28b5d7e18f8d9f08773cb9bd9f7b50ffdf5b374333cd2cca967b8f3` | 4.421.198 Bytes |

aapt2: 138 / 2.7.26, targetSdk 36; Signer SHA-256 `BC:64:AD…79:80`
(Upload-Key) für AAB und APK geprüft. Liegt in `release-2.7.26/` (gitignored).

---

## Löschdialog nennt das Abo, 14.10.2026 (2.7.25)

**2.7.25 statt 2.7.24 hochladen.** Bugfix-Runde 3 (Haupt-`HANDOFF.md`,
Sitzung 14.10.2026 (7)): Eine Kontolöschung beendete ein laufendes Abo nicht.
Ein Stripe-Abo beendet der Server seither selbst zum Periodenende, ein
Play-/App-Store-Abo kann er nicht kündigen.

* `DeleteAccountDialog` bekommt `aboHinweis` (Standard `null`, der Aufruf aus
  dem Verifizierungs-Gate bleibt unverändert). `AccountScreen` setzt ihn bei
  laufendem Premium: `delete_sub_stripe` mit Stripe-Abo („endet damit zum Ende
  des bezahlten Zeitraums“), sonst `delete_sub_store` („Die Löschung beendet es
  nicht – kündige es bitte dort“). Halbfett unter dem Erklärtext, DE/EN.
* 59 Unit-Tests grün, Lint 0 Fehler (109 Warnungen, wie bisher). Gerätetest
  steht weiter aus.

| 2.7.25 / 137 | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `4f5127a83010836ea23d2ee9a23180d2e42e7acbf891b762360c74fe05b16688` | 8.536.989 Bytes |
| APK (Testgerät) | `b278a49dae617ade48a4df7a259854a23a7b58bc1587902465d1d6ede5fb0875` | 4.420.814 Bytes |

aapt2: 137 / 2.7.25, targetSdk 36; Signer SHA-256 `BC:64:AD…79:80`
(Upload-Key) für AAB und APK geprüft. Liegt in `release-2.7.25/` (gitignored).

---

## Prüfrunde, 13.10.2026 (2.7.24)

Reine Textkorrekturen, kein Verhalten geändert. **2.7.24 statt 2.7.23 hochladen.**

* Der Knopf im Konto heißt jetzt **„Abo verwalten / kündigen“** (EN „Manage /
  cancel subscription“). AGB 9 a, FAQ und Rücktrittsseite nennen ihn seit
  jeher so („Der Knopf ‚Abo verwalten / kündigen‘ in der App führt dich direkt
  dorthin“), in der App hieß er nur „Abo verwalten“. Die Web-App zieht mit.
* `verify_privacy_note`: Das Selfie wird mit Profilfotos **und Ausweis**
  verglichen (stand „nur mit deinen Profilfotos“, EN „with your profile photos
  only“).
* Gedankenstriche statt Bindestrich in `register_err_consent` und
  `startup_offline_text`; deutsche Anführungszeichen „…“ in der
  AGB-/Richtlinien-Kurzfassung (`LegalContent.kt`, vorher „…\").
* 59 Unit-Tests grün, Lint 0 Fehler (109 Warnungen). Gerätetest steht weiter aus.

| 2.7.24 / 136 | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `061a5510bdbd16bd0f179aed841f45dfa47b7a77215e1a9c77b6ded10d47d2d2` | 8.535.946 Bytes |
| APK (Testgerät) | `1a1099a1e60be5f95e09243d0a4edc53e9c0a33eecc4c310d44a3a40eaa0e9c8` | 4.420.114 Bytes |

aapt2: 136 / 2.7.24, targetSdk 36; Signer SHA-256 `BC:64:AD…79:80`
(Upload-Key) für AAB und APK geprüft. Liegt in `release-2.7.24/` (gitignored).

---

## Suchumkreis bis 580 km und Startboost, 13.10.2026 (2.7.23)

Zieht nach, was Web und Backend am selben Tag bekamen (Haupt-`HANDOFF.md`,
Sitzungen 13.10.2026): Der Server erlaubt bis 580 km statt 250, und bis
31.12.2026 hat jedes Konto den vollen Umkreis, auch ohne Premium.

* `AccountViewModel.MAX_RADIUS_KM = 580`. Der Regler läuft **quadratisch**
  (`radiusAusStellung`/`stellungAusRadius` im `companion`, km = 2 + (max−2)·p²,
  dieselbe Skala wie Web und iOS). Linear lägen 50 km bei 8 % der Schiene. Der
  Zustand bleibt in km, nur der `Slider` läuft in 0..1. Die Ansage für
  Screenreader kommt per `stateDescription` in km. Der Regler endet wie bisher
  bei `maxSelectableRadiusKm` (nach dem Boost ohne Premium: 50).
* Startboost: `radius_boost_last_day` → `MembershipStatusDto.radiusBoostLastDay`
  → `Membership.radiusBoostLastDay` (`LocalDate?`, Standard `null`) →
  `AccountUiState.radiusBoostLastDay`. Steht ein Datum, zeigt `AccountScreen`
  unter dem Regler den limettengrünen Hinweis (`account_radius_boost`), und die
  Paywall zeigt „Voller Suchumkreis bis 580 km – bis 31.12.2026 für alle frei“
  (`premium_feature_radius_boost`). Ab Neujahr liefert der Server `null`, beides
  entfällt von selbst.
* Texte: `premium_feature_radius` jetzt 580 km. AGB-Kurzfassung
  (`LegalContent.agb`): Premium bis 580 km und die Startaktion (AGB-Fassung
  2026-10-13, Punkt 7 e).
* Tests: neu `ui/account/RadiusSkalaTest` (Enden, Anteil bei 20/50 km, jeder
  Wert 2..580 und 2..50 übersteht den Weg über die Stellung, Kappen). 59 Tests
  grün, Lint 0 Fehler (109 Warnungen).
* **Build auf diesem Rechner geht doch:** JDK 17 und Android-SDK liegen unter
  `~/.bubblewrap/` (`jdk/jdk-17.0.11+9`, `android_sdk` mit `android-36`).
  `local.properties` → `sdk.dir=/home/blktomcat/.bubblewrap/android_sdk`
  (zeigte auf `/home/blacktomcat88/…`). Aufruf:
  `JAVA_HOME=~/.bubblewrap/jdk/jdk-17.0.11+9 ./gradlew --no-daemon
  :app:bundleProdRelease :app:assembleProdRelease`. Der Keystore wird aus
  `../android/` gelesen.

| 2.7.23 / 135 | SHA-256 | Größe |
|---|---|---|
| AAB (Play Console) | `3676e235ac8d93046ea6f3d2d12c46fb1ae5ab8f00352ac6cf9c43b1b5e6669e` | 8.535.850 Bytes |
| APK (Testgerät) | `089fcf505f9a5030668e403e09f03d75837562640afeab5a78e76e82d87de1df` | 4.420.054 Bytes |

aapt2: 135 / 2.7.23, targetSdk 36; Signer SHA-256 `BC:64:AD…79:80`
(Upload-Key), für AAB und APK geprüft. Liegt in `release-2.7.23/`
(gitignored). **2.7.23 statt 2.7.22 hochladen.** Am Gerät noch nicht
geprüft, hier gibt es keinen Emulator.

---

## Durchsicht vor der Veröffentlichung, 04.10.2026 (2.7.22)

Die Play-Store-Veröffentlichung ist für Mitte Oktober 2026 geplant. Geprüft:

* **Play-Anforderungen erfüllt:** Ziel-SDK 36, Play Billing 8, alle 16 nativen
  Bibliotheken im Bundle mit 16-KB-Seitenausrichtung (ELF-`p_align` 16384,
  gemessen an 2.7.21), Edge-to-Edge, vorausschauende Zurück-Geste.
  `assetlinks.json` führt Play-Signing- und Upload-Key.
* **Gleichstand mit dem Web:** Der Freischaltungs-Schirm lädt bei jeder Rückkehr
  in die App neu (`LifecycleEventEffect(ON_RESUME)`), der Mail-Link öffnet die
  App als App Link. Die Lücken, die die Web-App vom iPhone-Home-Bildschirm am
  04.10. hatte, gibt es hier nicht. Play-Käufe werden bestätigt (Server, mit
  Rückfall in der App), ausstehende Zahlungen abgewartet, frühere Käufe
  automatisch wiederhergestellt.
* **Nachgezogen:** Die Datenschutz-Kurzfassung (`LegalContent.datenschutz`)
  hinkte der Web-Fassung hinterher — die verschlüsselten Sicherungskopien
  (Fassung 2026-10-02) und Google Play als Empfänger bei Käufen in der App
  (Web seit 21.09.) fehlten. Ergänzt, dazu ein Vorspann mit Stand und dem
  Hinweis, dass der vollständige Text auf flexr.social maßgeblich ist (wie bei
  Nutzungs- und Strafverfolgungsrichtlinien).
* **`PLAY-CONSOLE.md` neu gefasst:** stand auf 2.4.1 und behauptete u. a., es
  gebe keinen Push-Dienst. Abschnitt 0 sammelt, was seither in der Console
  anzugeben ist (FCM-Token, Kaufverlauf, Geräte-ID, sexuelle Orientierung,
  Prüfzugang mit freigeschaltetem Testkonto, Web-Adresse zur Kontolöschung).
* `local.properties` zeigte wieder auf `/home/blktomcat/…` — korrigiert
  (Datei ist nicht im Git).

---

## FLEXR Premium: die drei Zusatzfunktionen, 16.09.2026

Backend und Web-App haben sie seit dem 10.09.2026, die nativen Clients hatten
bis jetzt nur den Werbetext auf der Paywall. Nachgezogen sind alle drei:

1. **Premium-Abzeichen** — ein gefüllter Stern in Plate-Orange neben dem Namen,
   in Swipe-Karte, Match-/Chatliste, Chat-Kopfzeile und Kontobereich.
   `PremiumBadge` steht bewusst **ohne** runden Grund neben dem blauen
   Verifiziert-Haken: zwei gleich gebaute Plaketten nebeneinander liest niemand
   auseinander (im Web dieselbe Unterscheidung, `.premium-badge` trägt nur
   `color`).
2. **Letzten Swipe zurücknehmen** — kleiner runder Knopf links neben „Nope",
   `POST /api/swipes/rewind`. Er erscheint **nur mit Premium**; ohne Abo steht
   dort nichts statt eines gesperrten Knopfes. Die Knopfreihe ist der
   meistbenutzte Ort der App, ein dauerhaft totes Element daneben wäre eine
   tägliche Belästigung.
3. **„Wer dich geliket hat"** — Karte über der Matchliste (Zahl im Kreis) und
   ein eigener Bildschirm dahinter (`Routes.INCOMING`, `ui/incoming/`). Ohne
   Premium liefert der Server die **Anzahl ohne Profile**; die Ansicht zeigt
   dann „3 Leute warten auf dich" plus den Hinweis, dass dieselben Leute
   ohnehin im Deck auftauchen — kein Fehlerbildschirm. Ohne offene Likes bleibt
   die Karte ganz weg, eine „0" wäre eine Enttäuschung ohne Anlass.

**Room-Schema 2 → 3**: `MatchEntity.isPremium` ist dazugekommen, damit das
Abzeichen auch in der offline gespiegelten Match-/Chatliste steht. Keine
Migration nötig — die Tabelle ist reiner Cache
(`fallbackToDestructiveMigration(dropAllTables = true)` in `DatabaseModule`).

**Das Restkontingent zieht jetzt nach.** `SwipeResultDto` und `RewindResultDto`
liefern `likes_remaining` mit; `BillingRepository.updateLikesRemaining()`
schreibt es in den zwischengespeicherten `Membership`, und `MainViewModel`
beobachtet diesen Fluss. Vorher zeigte die Pille im Kopf den Stand vom
App-Start, bis sich jemand neu anmeldete — ein zweiter `/api/billing/status`
nach jedem Like wäre die teure Alternative gewesen.

**Alles hängt weiterhin an `PREMIUM_ENABLED` am Server.** Solange der Schalter
aus ist, ist `is_premium` für jeden falsch: kein Abzeichen, kein
Zurücknehmen-Knopf, und die Karte zeigt den gesperrten Text. Es gibt in der App
keinen zweiten Ort, an dem sich das entscheidet.

**Geprüft:** `:app:compileProdReleaseKotlin` und
`:app:testProdReleaseUnitTest` grün, **49 Tests, 0 Fehler** — zwei davon neu
für das Zurücknehmen (Deck wird neu geladen; ein abgelehntes Zurücknehmen
lässt das Deck stehen). Auf einem Gerät ausprobiert ist noch nichts.

**Noch nicht nachgezogen:** der Like-Zähler unter dem Deck, den die Web-App
dort führt. Auf Android steht die Restzahl bereits in der Statuspille im Kopf
(`status_likes_left`) — ein zweiter Zähler wenige Zentimeter darunter wäre
Dopplung, keine Parität. Wenn er doch gewünscht ist, gehört er als Zeile unter
die Knopfreihe, samt „Unbegrenzt liken"-Knopf wie im Web.

## Wo das Projekt steht

Die browserbasierte Android-App (TWA in `android/`) wurde vollständig durch eine
native App in `android-native/` ersetzt: 73 Kotlin-Dateien, ~10.800 Zeilen,
Kotlin + Jetpack Compose + Material 3, MVVM + Repository, Hilt, Room, Retrofit,
CameraX, WorkManager. Kein WebView, kein HTML/CSS/JS. Das FastAPI-Backend blieb
unverändert — die App spricht denselben REST-Vertrag wie das Web-Frontend.

| | |
|---|---|
| applicationId | `flexr.social.app` (unverändert, Play-Store-Kontinuität) |
| Version | **`2.7.18`, versionCode 130** (Stand 22.09.2026, gebaut und in `release-2.7.18/`; Upload in die Play Console durch den Nutzer) |
| compileSdk / targetSdk / minSdk | 36 / 36 / 26 |
| Signatur | bestehender Upload-Key `android/android.keystore`, SHA-256 `BC:64:AD:3F:…:14:0E:79:80` |

**Offen: der Play-Store-Upload.** Das signierte Bundle entsteht unter
`app/build/outputs/bundle/prodRelease/app-prod-release.aab`, zu bauen mit
`./gradlew :app:bundleProdRelease` (siehe Build-Umgebung unten). Ohne
`android/KEYSTORE-CREDENTIALS.txt` entfällt die Signatur stillschweigend — das
Ergebnis ist dann nicht hochladbar, also nach dem Build gegenprüfen:
`unzip -l app-prod-release.aab | grep META-INF` muss `FLEXR.RSA` zeigen.

**Neu in 2.2.8 — der Wartebildschirm war eine Sackgasse.** Wer während der
Prüfung freigeschaltet wurde, drückte „Status aktualisieren" und bekam nichts:
keine Meldung, keinen Wechsel in die App. `refresh()` lud das Profil und baute
darauf, dass die App dem Sitzungszustand folgt — `MainViewModel` beobachtet aber
nur `isLoggedIn`, nie das Profil. Die Freischaltung steht ohnehin in der
Statusantwort selbst (`account_activated`); sie landet jetzt als
`VerificationGateUiState.isActivated` im UI-Zustand, und der Bildschirm stößt
daraufhin `loadSession()` an. Weil der Verifizierungsgraph nur über einen neu
geladenen Sitzungszustand verlassen wird, ist das der einzige Weg heraus — der
sichtbare „Weiter zu FLEXR"-Knopf ist der Ausweg, falls das Nachladen an einem
Netzfehler scheitert. Regressionstest: `VerificationGateViewModelTest`.

**Ebenfalls in 2.2.8 — der gesperrte Knopf war unsichtbar.** `FlexrButton` legte
im gesperrten Zustand `alpha 0.4` über den orangen Verlauf; auf `#121212`
verschwand er dabei praktisch vollständig. Gemeldet wurde das zuerst bei der
Registrierung, dann beim Login. Statt zu verblassen wechselt der Knopf jetzt die
Farbe: deckende Stahlfläche, 1 dp Rand, `chalkDim` als Schrift. Der Ladezustand
bleibt davon unberührt und sieht weiter nach Aktion aus. Der Login-Knopf ist
zusätzlich immer tippbar (`canSubmit` ist entfallen) — ein gesperrter Knopf sagt
nicht, was fehlt, `login()` nennt den Grund beim Tippen. Das entspricht dem
Verhalten der Registrierung.

**Neu in 2.2.0 — die Alters- und Identitätsprüfung.** Ein neu registriertes Konto
ist angelegt, aber nicht nutzbar, bis ein Mensch Profilfoto, Verifizierungs-Selfie
und einen amtlichen Lichtbildausweis verglichen und das Geburtsdatum abgeglichen
hat. Die App bildet den Ablauf vollständig ab:

* `AppState.NeedsVerification` ist ein eigener Navigationsgraph — ohne
  Freischaltung existiert die untere Navigation gar nicht, statt in einen 403 zu
  laufen. Er steht bewusst VOR der Paywall: Der Probemonat startet erst mit der
  Freischaltung.
* `ui/verification/VerificationGateScreen` zeigt den Stand (Schritt 1, Schritt 2,
  in Prüfung, Neu-Upload nötig, abgelehnt) samt Prüfgrund aus dem festen Katalog.
  Ausloggen und Kontolöschung bleiben dort erreichbar — sonst wäre eine
  abgelehnte Prüfung eine Sackgasse.
* `ui/verification/DocumentScreen` nimmt den Ausweis über die **Rückkamera** auf
  (Selfies laufen weiter über die Frontkamera). Die Kamera öffnet erst auf
  Tippen eines Aufnahmeplatzes. Personalausweis und Führerschein verlangen
  Vorder- und Rückseite, der Reisepass nur die Datenseite — welcher Typ was
  braucht, sagt der Server (`document_types`), die App pflegt keine eigene Liste.
* Die Aufnahmen gehen per Presigned PUT direkt in einen **privaten** Bereich des
  Objekt-Storage und bekommen nie eine öffentliche Adresse.

**Neu in 2.0.9.** Das Swipe-Deck folgt einer Änderung des Suchumkreises sofort.
Bis `2.0.8` las der Swipe-Bildschirm Radius und Gym nur einmal beim Erzeugen des
ViewModels; da ihn die untere Navigation am Leben hält (`saveState`/
`restoreState`), blieb dieser Stand bis zum Neustart der App stehen.

**Neu in 2.0.7/2.0.8 — die Standortberechtigung ist weg.** Die Umkreissuche geht seit
dieser Fassung von der Adresse des eingetragenen Gyms aus, nicht mehr von der
Geräteposition. Entfallen sind damit `ACCESS_COARSE_LOCATION`,
`ACCESS_FINE_LOCATION`, das Feature-Flag `android.hardware.location.gps`, die
Abhängigkeit `play-services-location` und `LocationRepository`. Für die
**Datensicherheitserklärung in der Play Console** heißt das: der Abschnitt
Standort entfällt ersatzlos — das ist beim Upload mit anzupassen, sonst weicht
die Angabe vom tatsächlichen Verhalten ab.

---

## Was vor der Veröffentlichung noch fehlt

Stand 04.10.2026 — die vollständige Liste der Console-Angaben steht in
[PLAY-CONSOLE.md](PLAY-CONSOLE.md), Abschnitt 0 und 1.

1. **Interner Test-Track vor der Freigabe.** Die App lief seit September auf dem
   Gerät des Betreibers, aber nur der Test-Track prüft genau das, was Nutzer
   bekommen — mit Play Billing (Testkauf) und App-Link-Verifizierung. Auf dieser
   Maschine gibt es weder Emulator noch Gerät (`adb devices` bleibt leer).
2. **Datensicherheit in der Console** nach PLAY-CONSOLE.md: Fotos (inkl.
   Ausweisaufnahme, nicht „flüchtig“), Geräte- oder andere IDs (Geräte-ID,
   FCM-Token), Kaufverlauf, sexuelle Orientierung; Web-Adresse zur Kontolöschung.
3. **App-Zugriff:** ein bereits freigeschaltetes Testkonto für Googles Prüfer
   hinterlegen — ohne kommen sie nicht an der Ausweisprüfung vorbei.
4. **Abo-Produkt** „FLEXR Premium“ in der Console angelegt und aktiv, mit
   derselben Produkt-ID wie im Backend.
5. ~~**Suchumkreis bis 580 km und Startboost**~~ — **erledigt in 2.7.23**
   (Abschnitt oben). Ursprüngliche Notiz (seit 13.10.2026, siehe
   Haupt-`HANDOFF.md`): Der Server erlaubt jetzt bis 580 km (vorher 250) und
   liefert bis 31.12.2026 `max_radius_km = 580` auch ohne Premium. **2.7.22
   kappt das auf 250** (`AccountViewModel.MAX_RADIUS_KM = 250`,
   `status.maxRadiusKm.coerceAtMost(MAX_RADIUS_KM)`), funktioniert also, nur
   eben bis 250 km, und nennt in den Texten noch 250 km. Für den nächsten Build:
   - `MAX_RADIUS_KM = 580` in `AccountViewModel.kt`. Der Regler
     (`valueRange` in `AccountScreen.kt`) ist linear. Die Web-App hat auf eine
     quadratische Skala umgestellt, weil 50 km sonst bei 8 % der Schiene
     lägen (km = 2 + 578·p², `frontend/app/index.html`, `radiusSetzen`).
   - Texte: `premium_feature_radius` in `res/values*/strings.xml` („Voller
     Suchumkreis bis 250 km“) und die AGB-Kurzfassung in
     `ui/legal/LegalContent.kt` („Suchumkreis bis 250 km“), beide auf 580.
     Die AGB haben jetzt die Fassung 2026-10-13 mit der Startaktion als Punkt 7 e.
   - Optional der Startboost-Hinweis unter dem Regler und der Zusatz „bis
     31.12.2026 für alle frei“ am Premium-Vorteil, gesteuert über
     `radius_boost_last_day` (ISO-Datum oder `null`) in
     `MembershipStatusDto`/`Membership`, wie in der Web-App.
   - Ab 01.01.2027 gilt auch in 2.7.22 wieder der alte Zustand ohne Premium:
     Der Server liefert 50, und `account_radius_capped` erscheint, wenn mehr
     gespeichert ist.

---

## Nicht offensichtliche Entscheidungen

**Room ist Single Source of Truth für Matches und Chats.** Die Oberfläche liest
ausschließlich aus der Datenbank, das Netz füllt sie nach. Wer Listen "direkt vom
Server" rendern will, bricht die Offline-Fähigkeit.

**Zeitstempel des Backends sind naives UTC.** `datetime.utcnow()` liefert keinen
Offset. `core/common/ServerTime` interpretiert fehlende Offsets deshalb explizit
als UTC — sonst wäre z. B. eine stundengenaue Chat-Sperre um den lokalen Offset
verschoben. Dieselbe Falle steckt serverseitig in `stripe_client.py`.

**Das Gym wird als volles Label gespeichert** (`Name — Straße 1, 1100 Wien`).
Nur das erkennt `gyms.gym_exists_for_profile()` als gültig; der bloße Name gilt
ausschließlich für Bestandsprofile.

**Der `AuthHeaderInterceptor` hängt Header nur an `/api/`-Pfade.** Ein
Authorization-Header auf einer Presigned-S3-URL würde die Signatur ungültig machen.

**Bewusste Abweichungen vom Web** (Begründungen in der README-Tabelle): keine
Browser-Dialoge (Material-3-Dialoge), keine Marketing-Landingpage, Stripe im
Custom Tab, Fused Location Provider statt `navigator.geolocation`, Android Photo
Picker statt File-Input.

**Das Emoji-Panel ist seit 03.08.2026 auch nativ da** — vorher galt die
Systemtastatur als ausreichend. Katalog und Einfügelogik liegen in
`core/designsystem/component/EmojiPicker.kt` und spiegeln `initEmojiPicker` im
Web-Frontend: dieselbe Liste, Einfügen an der Cursorposition, Auswahl wird
ersetzt, Längenlimit gilt. `FlexrTextField` schaltet es über `emojiPicker = true`
frei (Bio in Konto und Registrierung), der Chat baut es in seine Eingabezeile
ein. Weil die Cursorposition gebraucht wird, hält das Feld intern einen
`TextFieldValue` und gibt nach außen weiterhin nur den Text.

**Die Telefonprüfung (SMS-OTP) ist bewusst draußen** — im Web ebenfalls verworfen.
Die Endpunkte `/api/phone/*` existieren im Backend weiter. Ein späterer Einbau
beginnt bei einem neuen `PhoneRepository` gegen diese Endpunkte.

**Das App-Icon ist seit 31.07.2026 das FX-Zeichen, kein Vektor mehr.** Vorlage ist
`frontend/brand/app-icon-fx-1254.png`; wegen Verläufen und Glow lässt es sich nicht
als `<vector>` nachbauen. Alle Größen — Android-Mipmaps, Splash-Symbol, PWA-Icons,
Favicon, Play-Store-Kachel — erzeugt `frontend/brand/build_icons.py` in einem Lauf,
Details in `frontend/brand/README.md`. Die Hantel-Vektoren
`ic_launcher_foreground.xml`, `ic_launcher_monochrome.xml` und `ic_splash_logo.xml`
sind entfallen. Nur das In-App-Symbol (`core/designsystem/icon/FlexrIcons`) zeigt
noch die Hantel.

**Das Splash-Symbol ist kleiner skaliert als das Launcher-Icon.** Der
Android-12-Splash zeigt von der 288dp-Fläche nur einen Kreis von 192dp
Durchmesser. Das FX ist breiter als hoch; maßgeblich ist deshalb seine halbe
Diagonale, nicht die Breite — daher `TILE_ON_SPLASH = 0.67` gegen
`TILE_ON_CANVAS = 0.769` beim Launcher.

**Coil bekommt in `FlexrApplication` einen eigenen ImageLoader mit
`respectCacheHeaders(false)`.** Ohne den richtet sich Coil nach den
HTTP-Cache-Headern; R2 lieferte lange gar keine, wodurch praktisch jede Anzeige
eines Fotos ein Netz-Roundtrip war. Die Objektschlüssel sind UUIDs und werden nie
überschrieben — ein geladenes Bild bleibt gültig. Serverseitig setzt
`storage.set_photo_cache_control()` den Header zusätzlich.

**Die Wortmarke folgt `frontend/brand/README.md`:** FLEX in Kreideweiß, das **R** in
Signalrot `#E8412B`. Das orange X im HTML-Header der Web-App ist laut Markendokument
überholt.

---

## Backend-Änderung in diesem Zug (bereits live)

`stripe_client.py` übergab beim Checkout `trial_period_days=30` und kündigte damit
einen **neuen** 30-Tage-Zeitraum ab Zahlung an — die Gratiszeit verdoppelte sich
faktisch. Jetzt geht das feststehende `trial_ends_at` des Kontos als `trial_end`
an Stripe: nur der Rest ist gratis, danach beginnt das Abo sofort.

Randfälle: Probemonat abgelaufen → kein Trial. Weniger als 48 h Rest → ebenfalls
kein Trial, weil Stripe `trial_end` erst ab 48 h Vorlauf akzeptiert.
Abgedeckt von `backend/tests/test_billing_trial.py` (5 Tests, grün).

Wirkt für App **und** Web-Version gleichermaßen.

---

## Zustand der Test-Suites

**Android:** `./gradlew :app:testProdReleaseUnitTest` — 42 Tests in 9 Klassen, grün.

Seit 04.08.2026 sind auch **ViewModels testbar**. Bausteine liegen unter
`app/src/test/java/flexr/social/app/testing/`:

| | |
|---|---|
| `MainDispatcherRule` | ersetzt `Dispatchers.Main`; ohne sie scheitert schon der Konstruktor jedes ViewModels |
| `FakeFlexrApi` | alle 29 Endpunkte, jeder scheitert mit klarer Meldung — ein Test überschreibt nur, was er braucht |
| `FakeSessionStore` | Sitzung im Arbeitsspeicher |
| `FakeMatchDao` / `FakeMessageDao` | Room-DAOs im Arbeitsspeicher, inkl. der Sortierung |
| `TestDaten.kt` | DTO-Bausteine mit Vorgabewerten |

Getestet wird gegen die **echten** Repositories — nur die Retrofit-Schnittstelle
und die Sitzung sind ersetzt. Damit läuft die DTO-Abbildung mit durch die Tests,
statt von einer nachgebauten Fassade verdeckt zu werden.

Dafür musste `SessionStore` zur Schnittstelle werden (Umsetzung:
`DataStoreSessionStore`, gebunden in `di/SessionModule.kt`). Vorher hing daran
der Android-Context, und damit war jedes Repository und jedes ViewModel darüber
in reinen JVM-Tests nicht konstruierbar.

Erster Nutzer: `SwipeViewModelTest` — der Regressionstest zum Deck-Fehler aus
2.0.8. Gegen den Stand vor dem Fix fallen zwei seiner drei Fälle um.

**Backend:** `venv/bin/python -m pytest` — **120 grün**. Die elf zuvor roten
Deck-Tests hat `2f76147` an die Foto-Pflicht angepasst: `get_deck()` überspringt
Profile ohne freigegebenes Foto (`if not profile.photos: continue`), die Tests
legten über `conftest.register_user()` aber Nutzer ohne Fotos an — das Deck war
damit immer leer.

**Der lokale `backend/venv` löst sich wiederholt auf.** Am 31.07.2026 fehlten in
`site-packages` sämtliche `.py`-Dateien, am 03.08.2026 enthielt der Baum überhaupt
keine Datei mehr, nur noch leere Verzeichnisse. Ursache ungeklärt; der venv liegt
nicht im Git. Wiederherstellen kostet eine Minute:

```bash
cd backend && rm -rf venv && python3 -m venv venv && venv/bin/pip install -r requirements-dev.txt
```

---

## Build-Umgebung

Die Toolchain stammt aus dem alten Bubblewrap-Setup und wird weiterverwendet:

```bash
export JAVA_HOME=$HOME/.bubblewrap/jdk/jdk-17.0.11+9
export ANDROID_HOME=$HOME/.bubblewrap/android_sdk
cd android-native && ./gradlew :app:bundleProdRelease
```

Der Release-Build liest das Keystore-Passwort aus `android/KEYSTORE-CREDENTIALS.txt`
(gitignored) oder aus `-Pflexr.keystorePassword`. Ohne die Datei entfällt die
Signatur-Konfiguration stillschweigend — dann entsteht ein unsigniertes Artefakt.

`android/` (TWA, Bubblewrap, `build.sh`) ist abgelöst und sollte nicht mehr gebaut
werden. `frontend/.well-known/assetlinks.json` wird für die native App nicht mehr
gebraucht.
