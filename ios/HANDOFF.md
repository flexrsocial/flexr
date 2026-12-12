# HANDOFF — native iOS-App

Stand: **12.12.2026**, Version 2.4.23. Für Aufbau, Build-Befehle und die
Migrationstabelle siehe [README.md](README.md) — hier steht nur, was daraus
*nicht* hervorgeht.

---

## Siegel Premium-Aktion, 12.12.2026 (2.4.23) — **nicht compilerverifiziert**

* `UI/Components/PromoSeal.swift`: Siegel wie im Web (Lime-Stempel `PromoStamp`
  mit `WavyCircle`, Zeichen einzeln auf dem Kreis, Drehung aus bei „Bewegung
  reduzieren“; dunkle Karte, große Restzahl, 20 Striche) mit Livezähler aus
  `GET /api/billing/promo` (`FlexrAPI.promoStatus`, `PromoStatusDTO`,
  `PromoStatus`, `BillingRepository.promoStatus`). Auf `RegisterView` unter dem
  Kopf und auf `VerificationGateView` (nicht freigeschaltet). `.task(id:
  scenePhase)` fragt jede Minute neu, nur im Vordergrund; ohne laufende
  Aktion zeichnet es nichts. Container ist ein `VStack`, kein `Group` (ein
  leerer `Group` startete das `.task` nie).
* Schlüssel `.promoSeal*` (de/en), Tests in `DTOMappingTests`.
* Beim ersten Mac-Build prüfen: Stempel-Schriftring (Abstände) und Drehung.

## Geschenktes Premium, AGB 7 f, 12.12.2026 (2.4.22) — **nicht compilerverifiziert**

Version 2.4.21 → **2.4.22**. Auf Linux geschrieben, nicht in Xcode gebaut.

* **Premium-Aktion des Servers** (erste 100 geprüfte Konten, 3 Monate):
  `MembershipStatusDTO.promoPremiumUntil` → `Membership.promoPremiumUntil`
  (`var … = nil`, auch in `withLikesRemaining` durchgereicht). Im Konto
  zeigt `subscriptionSection` dann nur „FLEXR Premium geschenkt bis …“
  (`.accountPromoUntil`, `ServerTime.formatDay`) statt „Abo verwalten“, das
  sonst in Apples Abo-Verwaltung ins Leere führte. Einen Abo-Hinweis im
  Lösch-Dialog hat iOS nicht.
* **AGB 7 (`LegalContent.swift`):** Satz zu Aktionen mit geschenktem Premium,
  wie Web-AGB 7 f (Fassung 2026-12-12).

## Neues Passwort in der App, Deck-Kopf wie im Web, 22.10.2026 (2.4.16) — **nicht compilerverifiziert**

Version 2.4.15 → **2.4.16** (enthält 2.4.15, die nie gebaut wurde).

* **Passwort-Link:** Keine Universal Links (kein Associated Domains); die
  Web-App reicht `/app/open/?reset=…` am iPhone per Leiste als
  `flexr://flexr.social/app/open/?reset=…` weiter. `RootView.onOpenURL` →
  `AppModel.handleLink` → `MailLinkZiel` (reine Auswertung, getestet in
  `FLEXRTests/MailLinkTests.swift`) → `resetToken` → `.sheet` mit
  `ResetPasswordSheet` (in `LoginView.swift`, `interactiveDismissDisabled`,
  `.id(token)`). `AppModel.resetPassword` löst den Token ein
  (`AuthRepository.resetPassword`, `FlexrAPI.resetPassword`,
  `PasswordResetRequestDTO`), meldet ein angemeldetes Konto vorher ab
  (`logout()` samt Push) und speichert den neuen Token - der Sitzungsstrom
  übernimmt wie beim Login. Neue Schlüssel `.resetTitle`, `.resetSub`,
  `.resetSave`, `.resetDone`; `.forgotSub`/`.forgotDone` ohne „im Browser“,
  mit Hinweis auf „In der App öffnen“.
* **Deck-Kopf** `.swipeEyebrow`/`.swipeTitle` „Heutige Sätze“ / „Wer
  trainiert, wo du bist“ wie im Web.
* **UI-Test** `passwortLink()` am Ende: `app.open(flexr://…)` mit dem Token aus
  `seed.py`, gleiches Passwort setzen (Zeilenschaltung im zweiten Feld),
  danach Tab-Leiste da; derselbe Link noch einmal → „bereits benutzt“. Bilder
  `16-passwort-neu`, `16-passwort-gesetzt`, `16-passwort-link-benutzt`.

## Fotoindex nach Melden/Blockieren, Kinderschutz, Freunde einladen, 22.10.2026 (2.4.15) — **nicht compilerverifiziert**

Version 2.4.14 → **2.4.15** (Übersicht in der Haupt-`HANDOFF.md`, Sitzung
22.10.2026 (4)).

* **Fehler:** Nach „Melden“ oder „Blockieren“ im Deck öffnete die nächste
  Karte beim Foto, bis zu dem man die vorige geblättert hatte - `photoIndex`
  liegt im `SwipeModel`, `.id(current.id)` setzt es nicht zurück. Bei weniger
  Fotos blieb das Bild leer. `SwipeModel.ueberspringe` schaltet weiter und
  setzt es auf 0 (Like/Pass taten das schon über `resetCard`).
* **Kinderschutz-Standards (CSAE)** als eigener Rechtstext
  (`LegalDocument.kinderschutz`, `L.legalKinderschutz`, Inhalt gekürzt aus
  `frontend/kinderschutz.html`) unter „Rechtliches“ im Konto; Verweis in
  Abschnitt 7 der Nutzungsrichtlinien.
* **„Freunde einladen“** im leeren Deck (`ShareLink`, Schlüssel
  `.swipeInvite`, `.swipeInviteText`, `.swipeInviteURL`).
* **Ladekreise bei der Mehrfachauswahl** der Fotos (`PhotoGridEditor.laedt`,
  `LoadingPhotoSlot`), solange `loadTransferable` läuft.
* **UI-Test:** neuer Schritt `offeneLikes()` vor dem Deck (im Workflow
  gesperrte Ansicht, Bild `02-offene-likes`; mit Premium zusätzlich
  `02-offene-likes-profil`), im Deck vor dem Melden über die Galerie zum
  zweiten Foto und danach Prüfung „Foto 1 von …“ auf der nächsten Karte.

## Registrierung behält Eingaben, offene Likes mit X/Herz und mehr, 22.10.2026 (2.4.14) — **nicht compilerverifiziert**

Version 2.4.13 → **2.4.14**. Gleiche Änderungen wie Android 2.7.39 (oberster
Abschnitt in `android-native/HANDOFF.md`, Übersicht in der Haupt-`HANDOFF.md`):

* **Offene Likes** (`IncomingView`): Zeile antippen → `SwipeableCard`
  (`isDraggable: false`) mit `RoundActionButton` X/Herz darunter, Melden/
  Blockieren auf der Karte, `MatchOverlay` als `.overlay` bei Match;
  `RootView` gibt `onOpenChat` mit (ersetzt die Liste durch den Chat).
* **Melden im Deck** überspringt die Karte (`SwipeModel.report`).
* **Meldebestätigung** als `.alert` in `RootView` (`AppModel.meldungsBestaetigung`,
  `showSticky` setzt nur noch das); `toastSticky`/`isSticky` sind weg.
  Neue Schlüssel `.commonOk`, `.reportAckTitle`.
* **Mehrfachauswahl** bei der Registrierung: `PhotoGridEditor(onPhotosPicked:)`,
  `EmptyPhotoSlot(auswahl: .mehrere(…, max:))` mit `PhotosPicker(maxSelectionCount:
  selectionBehavior: .ordered)`; `RegisterView` lädt nacheinander.
* `Entfernung.text` („< 1 km“, Test in `FotoWischenTests`), Foto-Striche Weiß
  55 % + Schatten, `.deleteConfirm` „Konto löschen“ und Rücknahme-Satz in
  `.deleteBody`, 409 bei der Registrierung → `errorField = .email`.
* **UI-Test:** Melden jetzt nach dem Match (die nächste Karte, im Lauf Anna,
  statt Theresa - deren Like braucht das Match-Overlay, und gemeldete Karten
  verschwinden jetzt), Dialog mit „OK“ bestätigt, neues Bild
  `01-deck-nach-meldung`.
* **Codemagic grün** (22.10.2026, `fd25ac9`): `ios-tests` 72 Tests
  (`6ad9b3a6…cf0`), `ios-screenshots` (`6ad9b3a7…d5f`) mit der neuen
  Registrierungs-Prüfung; Bilder zeigen Dialog „Meldung eingegangen“, danach
  Julia statt Anna oben, Löschdialog „Konto löschen“. TestFlight `ios-flexr`
  gestartet (`6ad9dced…e34`).

### Registrierung behält Eingaben beim Reiterwechsel

Gleicher Fehler wie auf Android, dort im Emulator gefunden; hier aus dem Code
abgeleitet.

* **Fehler:** `LoginView` zeigt die `RegisterView` als `fullScreenCover`.
  Der Reiter „Einloggen“ setzt `showRegister = false`, das Vollbild verschwindet
  samt `@State private var model: RegisterModel?` - beim nächsten
  „Registrieren“ war das Formular leer, auch die gewählten Fotos.
* **Jetzt:** `LoginView` hält `@State private var registerModel` und reicht
  es als `@Binding var model` hinein (`RegisterView(onGoToLogin:onOpenLegal:model:)`).
  Angelegt wird es weiter in `RegisterView.onAppear`. Nach der Anmeldung
  baut `RootView` die Login-Ansicht ab, das Modell geht mit.
* **Test:** `ScreenshotTests` tippt nach der Bio und dem leeren Abschicken
  „Einloggen“ und dann wieder „Registrieren“ und prüft, ob die Bio („Training
  am Morgen“) noch im Feld steht.
* **Nicht geprüft:** kompiliert wurde nichts (Linux). Nach dem Push
  `python3 tools/ios-screenshots/codemagic.py start ios-tests` und
  `start ios-screenshots`, dann `hol`.

## Fotos im Match-Profil per Wischen, 21.10.2026 (2.4.13)

Wie Android 2.7.37 (oberster Abschnitt in `android-native/HANDOFF.md`):
Im Match-Profil blätterte man bisher nur per Tipp auf die Striche oder über
die Vollbildansicht. Version 2.4.12 → **2.4.13** (enthält auch den
Deck-Fix vom 17.10. unten).

* `SwipeCard.swift`: `CardContent` bekommt `swipesPhotos` (`SwipeableCard`
  setzt `!isDraggable`, `BackgroundCard` `false`). Am Kartenfoto hängt
  `.gesture(photoSwipeGesture, including: canSwipePhotos ? .all : .subviews)` -
  `.subviews` lässt im Deck den Tipp aktiv, dort gehört das Wischen weiter
  dem Like/Pass. `DragGesture(minimumDistance: 12)`, ausgewertet in
  `FotoWischen.photoIndex` (40 pt wie Android, eher senkrechte Bewegungen
  zählen nicht), getestet in `FLEXRTests/FotoWischenTests.swift`.
* Das Kartenfoto trägt jetzt den Wert „Foto x von y“
  (`photoLightboxPosition`) für VoiceOver. Daran prüft der UI-Test
  (`matchProfilFotosWischen` in `ScreenshotTests`, Mia mit drei Fotos):
  links → 2, zweimal links → bleibt 3, rechts → 2; Bild
  `03-match-profil-gewischt`.
* Den Index-Fehler der Android-Vollbildansicht gab es hier nicht: SwiftUI
  baut den Tipp-Closure bei jedem `body` neu.
* Auf diesem Rechner nicht compilierbar - geprüft über Codemagic:
  `ios-tests` grün (71 Tests, `6ad8c9a1…`), `ios-screenshots` grün
  (`6ad8f850…` auf `d90e8fd`, 67 Bilder, der Wisch-Schritt bestanden).
  TestFlight-Lauf `ios-flexr` (`6ad8d0b1…`) vom Nutzer, erfolgreich.

## Bio im Deck über X/Herz, 17.10.2026 (nach 2.4.12) — **nicht compilerverifiziert**

**Ohne Versionssprung**, Branch `claude/ios-deck-bio` (lokal, nicht gepusht),
aufgesetzt auf `main` (`b02d499`). Gleicher Fehler und gleiche Lösung wie auf
Android (Branch `claude/android-deck-bio-texte`, Commit `05175a4`, oberster
Abschnitt in `android-native/HANDOFF.md`), dort gefunden beim Aufnehmen der
Store-Bilder.

* **Fehler:** `SwipeCard.swift`, `CardContent.detailContent` trug
  `.padding(.bottom, textBottomInset)` (im Deck `deckButtonsInset` = 88 pt,
  Platz für X und Herz). Wurde der Text gekappt, landete `detailContent` samt
  Abstand im `ScrollView`, und `PhotoOverDetailLayout(maxDetailShare: 0.42)`
  zählte den Abstand zu den 42 %. Brauchten Gym-Chip (zweizeilig bei langer
  Adresse, z. B. „Plate Club — Landstraßer Hauptstraße 50, 1030 Wien“),
  Online-Chip und Bio mehr Platz, reichte der sichtbare Text bis zum
  Kartenrand, also unter X und Herz; der Abstand lag unsichtbar am Ende des
  Scrollinhalts.
* **Jetzt:** `PhotoOverDetailLayout` hat `bottomInset` und hält den Abstand
  selbst unter dem Text frei, außerhalb von `detailSection` und damit des
  `ScrollView`. Die 42 % gelten für die Karte ohne den Abstand:
  `(Höhe − bottomInset) × 0,42`, wie Android und das Web (dort stehen die
  Knöpfe unter der Karte). `detailContent` hat unten keinen Abstand mehr.
  Lange Bios scrollen weiter, ihr sichtbarer Teil endet 88 pt über dem
  Kartenrand, also über den Knöpfen (64 pt + 14 pt).
* **Was sich sonst ändert:** Passt der Text ohne Scrollen, bleibt die
  Aufteilung wie bisher (Text + Abstand unten, das Foto den Rest). Bei langer
  Bio im Deck bekommt der Text mehr und das Foto weniger, z. B. bei einer
  520 pt hohen Karte Text 181 statt 130 pt, Foto 251 statt 302 pt (Foto
  weiter mindestens 58 % der Karte über den Knöpfen). Im Match-Profil
  (`textBottom` = 16) wächst die Höchstgrenze nur um 0,58 × 16 ≈ 9 pt, und
  gescrollter Text endet 16 pt über dem Kartenrand statt daran.
* **Hintergrundkarte:** `BackgroundCard` übergibt weiter
  `textBottomInset: CardContent.deckButtonsInset` und läuft durch dasselbe
  Layout, die Aufteilung ist also gleich wie bei der Karte vorn; das Foto
  springt nicht, wenn sie nach vorn rückt.
* **„Online“** (`onlineChip`) kommt aus `FlexrStrings`: neuer Schlüssel
  `.commonOnline`, DE und EN „Online“ (Android `common_online`).
  `FlexrStringsTests` deckt ihn über `L.allCases` ab.

**Nicht geprüft:** Auf diesem Rechner (Linux) gibt es keine Swift-Toolchain
und kein SwiftUI; kompiliert wurde nichts, auch kein Simulator. Codemagic
baut vom GitHub-Stand (`tools/ios-screenshots/codemagic.py start` nimmt
`main`), eine Prüfung dort hätte einen Push gebraucht. Nach dem Mergen und Pushen:
`python3 tools/ios-screenshots/codemagic.py start ios-tests`, dann `hol`. Im
Simulator lohnt der Blick auf dieselben Fälle wie auf Android: Profil mit
zweizeiligem Gym-Chip, Online und zweizeiliger Bio (alles über den Knöpfen),
lange Bio (scrollt bis zum letzten Satz, endet über den Knöpfen), Karte
ziehen (Foto der Hintergrundkarte springt nicht), Match-Profil mit kurzer und
langer Bio.

---

## Bugfix- und Optikrunde, 16.10.2026 (2.4.12) — kompiliert, im Simulator durchgespielt

Seit 15.10.2026 lässt sich die App ohne Mac prüfen: Codemagic `ios-tests`
(Unit-Tests) und `ios-screenshots` (UI-Test gegen lokales Testbackend), beide
per `python3 tools/ios-screenshots/codemagic.py start <workflow>` + `hol`.
Details und Liste der Korrekturen im Haupt-`HANDOFF.md` (Sitzung 16.10.2026
(2)). Für die Arbeit am Code wichtig:

- **Tab-Wechsel:** `MainFlow` (RootView.swift) zeigt die Reiter per `switch`,
  jeder Wechsel baut den Bereich neu auf. Zustand, der das überstehen muss,
  gehört deshalb nach `MainFlow`: `swipeModel` und `accountModel` (als
  `@Binding` an `SwipeView`/`AccountView`). `SwipeModel.loadedCriteria` +
  `photoIndex`, `AccountModel.isPrefilled` (load() überschreibt keine
  ungespeicherten Änderungen). Chat-Entwürfe liegen in
  `MessageRepository.drafts` (ChatView `.onDisappear` → `persistDraft()`).
- **Match-Overlay** wird in `MainFlow` über die ganze App gelegt, nicht mehr
  in `SwipeView`. Tab-Leiste bei offener Tastatur aus (`isKeyboardVisible`),
  Toasts mit `bottomInset` 76 pt in der App.
- **Texte:** `L` ist `CaseIterable`; `FLEXRTests/FlexrStringsTests.swift`
  prüft alle Schlüssel DE/EN samt Platzhaltern. Neue Schlüssel immer in
  beide Wörterbücher.
- **GrowingTextView** nur noch für Felder mit Emoji-Auswahl (Chat, Bio) -
  dort wird die Cursorposition gebraucht. Die Auswahl wird nur zusammen mit
  einer Textänderung von außen gesetzt; der frühere Abgleich bei jeder
  Aktualisierung ließ die Schreibmarke im Meldeblatt an den Anfang springen.
  Platzhalter am `frameLayoutGuide` (einzeilig, gekürzt), Parameter
  `voiceOverLabel`, `doneLabel` (UIToolbar „Fertig“), `onFocusChange`.
  Mehrzeilige Felder ohne Emoji: `TextField(axis: .vertical)`.
- **Verifizierung:** `JourneyStep` (profile, mail, selfie, id, review) und
  `VerificationStepBar(current:)` in DocumentView.swift - fünf Etappen wie
  `JourneyBar` auf Android. `GateHeader(step:)` statt `stepIndex`.
- **Rechtstexte:** `LegalTable` zeigt jede Zeile als Karte (erster Wert als
  Titel, übrige mit Spaltenüberschrift) statt waagrecht scrollender Spalten.
- `MARKETING_VERSION` 2.4.12. TestFlight 2.4.12 (50), Codemagic `ios-flexr` `6ad1dcc5…`.
  **Nicht zur Prüfung einreichen.**

---

## Suchumkreis bis 580 km und Startboost, 13.10.2026 (2.4.11) — **in Codemagic zu prüfen**

Gleicher Stand wie Android 2.7.23 und Web (Haupt-`HANDOFF.md`, Sitzungen
13.10.2026). Auf dem Entwicklungsrechner gibt es keine Swift-Toolchain.
Kompiliert und getestet wird nur in Codemagic: `ios-tests` läuft beim Push von
selbst, der IPA-Build `ios-flexr` (lädt zu TestFlight hoch) wird von Hand
gestartet. **Die App nicht erneut zur Prüfung einreichen** (Ablehnung nach
4.3(b) am 04.10.2026, siehe Haupt-`HANDOFF.md`).

- `RadiusSkala` (neu, oben in `UI/Account/AccountModel.swift`, bewusst ohne
  `@MainActor`, damit Tests es direkt aufrufen): `maxKm = 580`, quadratische
  Skala `radius(fromPosition:maxKm:)`/`position(fromRadius:maxKm:)`.
  `AccountModel.min/maxRadiusKm` verweisen darauf. Der `Slider` in
  `AccountView.radiusSlider` läuft über ein `Binding` in 0…1,
  `accessibilityValue` nennt km.
- `MembershipStatusDTO.radiusBoostLastDay` → `Membership.radiusBoostLastDay`
  (`Date?`, UTC-Mitternacht über `ServerTime.parseDate`). Angezeigt wird mit
  dem neuen `ServerTime.formatCalendarDay(_:plusDays:)` in UTC, sonst
  verschöbe die Gerätezeitzone den Tag. Hinweis unter dem Regler
  (`.accountRadiusBoost`), Paywall-Vorteil `.premiumFeatureRadiusBoost`
  statt `.premiumFeatureRadius`, solange ein Datum da ist.
- Texte DE/EN: `.premiumFeatureRadius` 580 km. AGB-Kurzfassung mit 580 km und
  Startaktion (AGB 2026-10-13, Punkt 7 e). `MARKETING_VERSION` 2.4.11.
- Test: neu `FLEXRTests/RadiusSkalaTests.swift` (Skala, Weg über die Stellung,
  Dekodieren von `radius_boost_last_day`, Anzeige „31.12.2026“/„01.01.2027“).
  Die Datei landet über die synchronisierten Ordner von Xcode 16 von selbst
  im Test-Target.

---

## Natives Rücktrittsrecht (§ 13a FAGG), 21.09.2026 — **nicht compilerverifiziert**

Android bekam am selben Tag (Commit `5c0a056`, Version 2.7.17) das
Rücktrittsrecht nativ eingebettet statt als externem Link. Ein
Codebase-Audit hat dabei festgestellt, dass iOS bis dahin **überhaupt
keinen** Zugang zur Rücktrittsfunktion hatte — nicht einmal einen Link auf
flexr.social/widerruf.html wie Android vor 2.7.17. Das ist jetzt
nachgezogen, direkt als natives Formular (kein Zwischenschritt über einen
externen Link):

- `LegalDocument.widerruf` neu im Enum (`Destinations.swift`) — erscheint
  automatisch in der Rechtliches-Liste im Konto-Bereich, da diese über
  `LegalDocument.allCases` iteriert.
- Kompletter Widerruf-Text aus `frontend/widerruf.html` als
  `LegalBlock`-Bausteine in `LegalContent.swift` (die vier Dinge zum
  Nicht-Verwechseln, Tabelle nach Bestellweg, Rücktrittsbelehrung,
  Muster-Formular, FAQ) — inhaltsgleich mit Android/Web.
- Neuer Baustein `LegalBlock.withdrawalForm`, gerendert von
  `WithdrawalFormView` (`UI/Legal/`): Name, E-Mail, Vertrag/Konto,
  Anmerkung, Bestätigungscheckbox, ruft `POST /api/withdrawal` direkt auf
  und zeigt danach den aufgezeichneten Wortlaut der Erklärung — kein
  Browser, kein Safari-Tab.
- Neu: `WithdrawalRepository` (`Data/Repository/`), `WithdrawalModel`
  (`UI/Legal/`), `WithdrawalAck`-Domainmodell (`Domain/Models.swift`),
  `WithdrawalRequestDTO`/`WithdrawalAckDTO` (`Data/Remote/DTOs.swift`),
  `FlexrAPI.declareWithdrawal` — eins zu eins entsprechend der
  Android-Fassung (`WithdrawalRepository.kt`/`WithdrawalViewModel.kt`/
  `WithdrawalFormBlock.kt`). In `AppContainer` als `withdrawal` verdrahtet.
- 16 neue Oberflächentexte (`withdrawal*`) plus `legalWiderruf` in
  `FlexrStrings.swift`/`+German`/`+English` — die Formularbeschriftungen
  sind zweisprachig, der große Rechtstext bleibt wie bei allen anderen
  Dokumenten bewusst nur Deutsch (siehe Kommentar in `FlexrStrings.swift`).
- AGB Punkt 5 verweist entsprechend nicht mehr auf die URL, sondern auf
  den Bereich Rechtliches → Rücktrittsrecht in der App.

**Wichtig: nicht compilerverifiziert.** Auf diesem Entwicklungsrechner
steht keine Swift-Toolchain zur Verfügung (wie in diesem Dokument seit
16.09. vermerkt). Geprüft wurde ausschließlich von Hand: Klammernbilanz,
jede neue Typ-/Methodensignatur gegen ihre Aufrufstellen abgeglichen,
jeder neue `L`-Fall gegen beide Sprachdateien abgeglichen, jeder
existierende `switch` über `LegalDocument` auf Vollständigkeit geprüft.
**Vor dem ersten TestFlight-Versand unbedingt einen Codemagic-Lauf
abwarten und bei Rot die Fehlermeldung genau lesen** — bei einer Änderung
dieser Größe (13 Dateien, 3 davon neu) ist ein Tippfehler, der nur der
Compiler findet, wahrscheinlicher als bei den kleineren Layout-Fixes der
letzten Sitzungen.

---

## FLEXR Premium: die drei Zusatzfunktionen, 16.09.2026

Backend und Web-App haben sie seit dem 10.09.2026, die nativen Clients trugen
bis jetzt nur den Werbetext auf der Paywall. Android und iOS sind im selben Zug
nachgezogen; die Aufteilung ist auf beiden Seiten dieselbe.

1. **Premium-Abzeichen** — gefüllter Stern (`star.fill`) in Plate-Orange neben
   dem Namen, in Swipe-Karte, Match-/Chatliste, Chat-Kopfzeile und
   Kontobereich. `PremiumBadge` steht bewusst **ohne** runden Grund neben dem
   blauen Verifiziert-Haken: zwei gleich gebaute Plaketten nebeneinander liest
   niemand auseinander (im Web dieselbe Unterscheidung, `.premium-badge` trägt
   nur `color`).
2. **Letzten Swipe zurücknehmen** — kleiner runder Knopf links neben „Nope"
   (`RoundActionButton` hat dafür `isCompact`), `POST /api/swipes/rewind`. Er
   erscheint **nur mit Premium**; ohne Abo steht dort nichts statt eines
   gesperrten Knopfes.
3. **„Wer dich geliket hat"** — Karte über der Matchliste (Zahl im Kreis) und
   ein eigener Bildschirm dahinter (`Route.incoming`, `UI/Incoming/`). Ohne
   Premium liefert der Server die **Anzahl ohne Profile**; die Ansicht zeigt
   dann „3 Leute warten auf dich" plus den Hinweis, dass dieselben Leute
   ohnehin im Deck auftauchen — kein Fehlerbildschirm.

**SwiftData**: `MatchEntity.isPremium` ist dazugekommen, mit Vorgabewert
`false` — aus demselben Grund wie bei `inChats`: So ergänzt SwiftData das Feld
leichtgewichtig, statt die angelegte Datei zu verwerfen. Folgenlos wäre auch
das, der Bestand ist reiner Spiegel des Servers.

**`AppModel.membership` liest jetzt durch aufs Repository** statt aus der Kopie
im `state`. Das Restkontingent ändert sich nach jedem Like und nach jedem
zurückgenommenen Swipe (beide Antworten tragen `likes_remaining`,
`BillingRepository.updateLikesRemaining` schreibt es fort). Die Kopie entsteht
nur beim Anmelden — die Pille im Kopf hätte sonst bis zur nächsten Anmeldung
den Stand vom App-Start gezeigt.

**Neue Dateien brauchen keinen Eintrag in `FLEXR.xcodeproj`**: Das Projekt
benutzt `PBXFileSystemSynchronizedRootGroup`, alles unter `ios/FLEXR/` wird von
Xcode selbst aufgenommen. `UI/Incoming/IncomingView.swift` ist deshalb nur eine
Datei, kein Projekteingriff.

**Alles hängt weiterhin an `PREMIUM_ENABLED` am Server.** Solange der Schalter
aus ist, ist `is_premium` für jeden falsch: kein Abzeichen, kein
Zurücknehmen-Knopf, und die Karte zeigt den gesperrten Text. Es gibt in der App
keinen zweiten Ort, an dem sich das entscheidet.

**Compilerverifiziert seit dem 16.09.2026** — der Codemagic-Lauf über `4587ed5`
ist beim **ersten Versuch** grün durchgelaufen und in TestFlight. Auf diesem
Entwicklungsrechner steht weiterhin keine Swift-Toolchain zur Verfügung; vor dem
Push waren nur Klammerbilanz und Aufrufstellen von Hand geprüft. Dass es auf
Anhieb baute, ist erfreulich und **kein Grund, den Nachweis künftig zu
überspringen**: Der Abschnitt „Was am 16.09.2026 nachgezogen wurde" zeigt, wie
viele latente Fehler der erste strenge Durchgang zutage gefördert hat.

**Auf einem Gerät angesehen ist die Premium-Seite trotzdem nicht** — und mit
`PREMIUM_ENABLED = false` am Server ist sie das auch gar nicht: `is_premium` ist
dann für jeden falsch, es gibt kein Abzeichen, keinen Zurücknehmen-Knopf, und
die Likes-Karte zeigt den gesperrten Text. Wer sie sehen will, legt den Schalter
kurz um oder verschafft einem Testkonto `is_premium`.

## Bugfixes aus dem ersten TestFlight-Durchgang, 16.09.2026

Drei Befunde vom Gerät, alle rein in der Darstellung — kein Backend, keine
Migration, keine neuen Zeichenketten. **Compilerverifiziert**: Der
Codemagic-Lauf über `fe6af02` ist grün durchgelaufen und in TestFlight. Auf
einem Gerät nachgesehen hat sie dort noch niemand.

1. **Der Login-Knopf sah aus wie ein Fehler, nicht wie „gesperrt".**
   `FlexrButton` legte den gesperrten Zustand auf `opacity(0.4)`. Ein oranger
   Verlauf auf `#121212` verschwindet dabei fast vollständig, und die dunkle
   Schrift darauf (`plateInk`) erst recht — übrig blieb ein brauner Balken mit
   kaum lesbarer Beschriftung. **Genau dieser Fehler ist in Web und Android
   längst behoben** (siehe Kommentar an `.btn:disabled` in
   `frontend/app/index.html` und an `isBlocked` in Androids `Buttons.kt`); iOS
   war als einzige Plattform nicht nachgezogen worden. Der Knopf verblasst
   jetzt nicht mehr, sondern wechselt die Farbe: deckendes `surface3`,
   Stahlrahmen, `chalkDim`-Schrift. Während einer laufenden Aktion
   (`isLoading`) bleibt er bewusst orange — er ist dann nicht tippbar, aber
   auch nicht „unfertig". `FlexrSecondaryButton`/`FlexrDangerButton` bleiben bei
   `opacity(0.5)`: Deren Rahmen und Schrift bleiben dabei sichtbar, das Problem
   gab es nur beim orangefarbenen Vollflächenknopf.

2. **Jede Chatblase war 300 pt breit, auch die um ein Wort.** In
   `MessageBubble` stand `.frame(maxWidth: .infinity, alignment:)` am
   Nachrichtentext. Damit nahm der Text immer die volle angebotene Breite, und
   weil sich Hintergrund und Rahmen nach ihm richten, stand die Umrandung weit
   neben dem Text. Entfernt; die Ausrichtung macht ohnehin die VStack-Achse.
   Das `.frame(maxWidth: 300)` um die Blase bleibt — eine **endliche**
   maxWidth ist eine Obergrenze und lässt die Blase auf ihren Inhalt
   schrumpfen, nur `.infinity` bläst sie auf. Android macht dasselbe mit
   `widthIn(max = 300.dp)`.

3. **Das Fotoraster zerfiel in verschieden große, überlappende Kacheln.**
   `FilledPhotoSlot` hatte `.aspectRatio(3:4, contentMode: .fill)` am Foto.
   `.fill` darf laut Dokumentation ausdrücklich über die angebotene Fläche
   hinauswachsen: Das Bild wuchs aus seiner Rasterzelle heraus, das `clipShape`
   dahinter schnitt nur auf die (bereits zu große) Bildfläche, und die `ZStack`
   darum übernahm diese Größe — das abschließende `.aspectRatio(…, .fit)` kam
   zu spät. Die Kachel bekommt ihre Größe jetzt von einer `Color.clear` mit
   festem 3:4 (volle Spaltenbreite → Höhe daraus); Foto, Rahmen, ✕, Positions-
   und Statusabzeichen liegen als Overlays darin. `EmptyPhotoSlot` ist auf
   dieselbe Logik umgestellt, damit belegte und leere Felder in einer Zeile
   exakt gleich hoch sind.

**Zu „verschieben, löschen, neu hochladen" (ausdrücklich mitgeprüft):** Die
Logik dahinter war nie kaputt, nur unsichtbar unter dem Layoutfehler. Gegen
Android und das Backend abgeglichen und unverändert gelassen:

* Verschieben: `PhotoReorderDropDelegate` rechnet
  `ids.insert(ids.remove(at: from), at: to)` — zeichengleich mit Androids
  `keys.add(to, keys.removeAt(from))`. Verschieben, nicht tauschen.
* Löschen: `AccountModel.removePhoto` hält vorab die Mindestanzahl ein
  (`ImageProcessor.minPhotos`), dieselbe Grenze setzt der Server durch.
* Hochladen: `presign` → PUT in den Objektspeicher → `POST /me/photos`; alle
  vier Endpunkte und alle DTO-Felder decken sich mit
  `backend/app/routers/profiles.py` bzw. `schemas.py`.

Die Trefferfläche jeder Kachel ist zusätzlich als `contentShape` gesetzt —
`Color.clear` ist von sich aus nicht tippbar, und Ziehen wie Antippen sollen
auf der ganzen Kachel gelten, nicht nur auf ihren deckenden Stellen.

### Vierter Befund: ein Probemonat, den es nicht mehr gibt

Unter dem Login stand „Erstell dein Profil und teste FLEXR einen Monat
gratis." (`loginRegisterHint`) — **in iOS und Android**. Einen Probemonat gibt
es seit dem 10.09.2026 nicht mehr; die AGB sagen ausdrücklich, dass die Nutzung
dauerhaft unentgeltlich ist. Eine falsche Zusage in zwei Clients, auf Ansage
des Betreibers ersetzt durch den Wortlaut, den `register_subtitle` und
`paywall_sub` schon führen:

    Neu hier? Erstell dein Profil — FLEXR zu nutzen kostet nichts.
    New here? Create your profile — using FLEXR costs nothing.

Vier Stellen: `values/strings.xml`, `values-en/strings.xml`,
`FlexrStrings+German.swift`, `FlexrStrings+English.swift`. **Android braucht
dafür einen eigenen Build** — der Text steckt in den Ressourcen, der
ausgelieferte Stand 2.6.8 führt weiter den alten.

## Was am 16.09.2026 nachgezogen wurde

Erster produktiver Release-Build über Codemagic eingerichtet (Details zur
Konfiguration in der README unter „CI/CD (Codemagic)"). Bis dahin war der
Xcode-16-Stand nie gegen Xcode 26 / einen frischen, strengeren
Swift-Compiler archiviert worden — entsprechend kamen beim ersten
`xcodebuild archive` mehrere latente Bugs hoch, die lokal nie aufgefallen
waren:

1. **`PlzRepository.isValidPostalCode`** ist eine reine Funktion ohne
   Actor-Zustand, hing aber am `@MainActor` der Klasse und ließ sich darum
   nicht mehr synchron aus `GymSuggestionState.isValid` aufrufen. Jetzt
   `nonisolated`.
2. **`MatchOverlay.ownName`** hatte `= s(.swipeOwnName)` als Property-Default
   — ungültig, weil Property-Initializer vor `self` laufen und `s` eine
   Instanzmethode ist. Der einzige Aufrufer (`SwipeView`) übergibt den
   lokalisierten Namen jetzt explizit, `ownName` ist ein Pflichtparameter.
3. **`ConfirmDialog`** (`UI/Components/Dialogs.swift`) nutzte `s(...)`, ohne
   wie die anderen Dialoge in der Datei einen eigenen `languageStore`/`s`-
   Zugriff zu deklarieren.
4. **`AccountView.legalSection()`** griff auf `document.title` zu — das gibt
   es nicht, `LegalDocument` hat nur `titleKey: L`. Jetzt `s(document.titleKey)`,
   wie `LegalView` es schon vormacht.
5. **`AccountModel`** deklarierte `notifications` zweimal: einmal als
   berechnete `NotificationSettings` (Server-Schalter aus dem Profil), einmal
   als gespeicherter `MessageRefreshService` (lokale Planung). Der Service
   heißt jetzt `messageRefresh`.
6. **`AccountView`**: In `content(_ model:)` schattet `@Bindable var model =
   model` das äußere optionale `model`. Ein `if let model` in der
   Benachrichtigungs-Sheet-Closure versuchte, das bereits entpackte `model`
   nochmal zu entpacken — entfernt, `model` ist dort immer vorhanden.
7. **iPad-Multitasking-Manifest**: App Store Connect lehnte den Upload mit
   Fehler 90474 ab — ein iPad-fähiger Build (`TARGETED_DEVICE_FAMILY =
   "1,2"`) muss alle vier `UISupportedInterfaceOrientations` deklarieren,
   auch wenn er sie nie zeigt. `Config/Info.plist` bekam einen
   `~ipad`-Override mit allen vier Werten, `FlexrApp.AppDelegate` sperrt die
   tatsächliche Ausrichtung weiterhin per
   `application(_:supportedInterfaceOrientationsFor:)` auf Hochformat — am
   sichtbaren Verhalten ändert sich nichts.

Alle sieben Punkte sind reine Bugfixes ohne Verhaltensänderung (außer Punkt
7, der nur das Manifest betrifft, nicht die tatsächliche Ausrichtung).
Version/Build unverändert bei `2.4.9`/Build 1 — der erste TestFlight-Upload
lief unter diesem Stand durch.

---

## Paritätsabgleich mit Android, 16.09.2026

iOS stand auf **2.4.9**, Android auf **2.6.7** — der letzte Abgleich war der
23.08.2026, seitdem sind 26 Android-Commits ins Repo gegangen. Ein
Domäne-für-Domäne-Vergleich hat den Rückstand aufgenommen. Behoben ist der
erste Teil, der Rest steht unten als offene Liste.

### Behoben

1. **Mindestens drei Profilfotos** (`ImageProcessor.minPhotos`). Android und
   Backend verlangen seit `648f273` drei; iOS prüfte auf eins bzw. „nicht
   leer". Betroffen waren Registrierung (`RegisterModel.canSubmit`,
   `validate()`), Speichern und Löschen im Konto (`AccountModel`) sowie der
   Sichtbarkeitshinweis unter dem Raster, der bei 1–2 Fotos „Profil sichtbar"
   behauptete, obwohl der Server das Profil gar nicht ausspielt.
2. **Einwilligung zum Verzicht aufs Rücktrittsrecht entfernt.** Android hat
   sie am 15.08.2026 ersatzlos gestrichen (sie war an das Abo gebunden, FLEXR
   ist dauerhaft kostenlos); iOS verlangte sie weiter und schickte
   `consent_withdrawal_waiver` mit, das im Backend nur noch entgegengenommen
   und ignoriert wird.
3. **Sprachmeldung warf ausgeloggte Nutzer aus der App.**
   `ProfileRepository.reportLanguage` lief auch ohne Sitzung los, der 401
   löste über `SessionStore.handleUnauthorized()` einen Logout aus — mitten
   in der Sprachwahl auf dem Login-Schirm.
4. **Sackgasse in der Selfie-Verifizierung.** Lieferte der Server keine
   Aufgaben, zeigte der Bildschirm „Fertig" samt scharfer Kamera; `isComplete`
   blieb mangels Aufgaben für immer falsch, Aufnahmen sammelten sich an, der
   Einreichen-Knopf erschien nie. Jetzt ein eigener Zustand mit Erklärung und
   Rückweg.
5. **Paywall**: „ / Monat" war fest verdrahtet, und ohne Serverstatus erschien
   das Premium-Abzeichen doppelt (Android lässt die Radius-Zeile per
   `listOfNotNull` einfach weg).
6. **Fest verdrahtete deutsche Texte** in `PostalCodeField` und `PhotoGrid`
   über Schlüssel aufgelöst; die Fotogrenzen-Texte nennen jetzt die richtige
   Zahl statt „mindestens ein Foto".

### Die Verifizierung — in drei Runden nachgezogen

Das war kein Feinschliff, sondern ein fehlendes Teilsystem: Ohne bestandene
Prüfung sperrt `require_activated_account` Deck, Matches und Chat; ein frisch
registriertes iOS-Konto kam damit nirgendwo hin. Nachgebaut wird in drei
Runden, jede einzeln in Codemagic überprüfbar.

**Runde 1 — Datenschicht (erledigt, `dd6bb8b`).**
Die fünf fehlenden Endpunkte (`verification/document/presign`, `…/submit`,
`DELETE …/document`, `auth/email/resend`, `auth/email/confirm`), die fehlenden
DTO-Felder (`MyProfileDTO` um `email`, `email_verified`,
`verification_required`, `is_account_activated`, `age_verified`;
`VerificationStatusDTO` von 2 auf 8 Felder) und die zugehörigen
Repository-Methoden samt `ImageProcessor.compressDocument`.

**Runde 2 — Ausweisbildschirm (erledigt).**
`UI/Verification/DocumentView.swift` ist die Entsprechung von Androids
`DocumentScreen.kt` + `DocumentViewModel.kt`: Typauswahl vom Server,
Vorder-/Rückseite je nach Ausweisart, Rückkamera (`CameraController` kennt
jetzt beide Blickrichtungen), Auswahl aus der Mediathek als zweiter Weg,
Neuaufnahme, Einreichen. Dazu:

- neues Ziel `Route.verificationDocument`;
- der Selfie-Bildschirm führt nach dem Einreichen weiter zum Ausweis statt
  zurück — und zeigt in der Sackgasse jetzt Androids drei Fälle
  (`verify_selfie_exists` / `_already_submitted` / `_none_running`) samt Knopf
  dorthin, wo es weitergeht;
- `NSCameraUsageDescription` nennt auch die Ausweisaufnahme.

**Runde 3 — Gate (erledigt).**
`AppState` hat einen dritten Zustand zwischen angemeldet und einsatzbereit:
`verificationRequired`. `loadSession()` entscheidet am Profil
(`isAccountActivated`), `RootView` schaltet auf einen eigenen Navigationsbaum
ohne Tab-Leiste — die Entsprechung des Verifizierungsgraphen der Android-App.

`UI/Verification/VerificationGateView.swift` deckt dieselben sechs Zustände ab
wie Androids `VerificationGateScreen.kt`: E-Mail-Bestätigung, fehlende
Profilfotos zum Nachreichen, Selfie-Schritt, Ausweisschritt, Wartezustand mit
„Status aktualisieren", Ablehnung. Abmelden und die passwortbestätigte
Kontolöschung stehen in jedem davon — ohne sie wäre eine abgelehnte Prüfung
eine Sackgasse.

Der 403 mit `detail.code == "verification_required"` wird ausgewertet:
`FlexrAPIError.isVerificationRequired`, der Netzwerk-Client meldet ihn dem
`SessionStore`, `AppModel` bestimmt daraufhin den Zustand neu. Anders als beim
401 bleibt die Anmeldung bestehen — nur die Dating-Funktionen sind zu.

Nachgeladen wird der Stand an drei Stellen: beim Betreten, bei der Rückkehr aus
dem Hintergrund (der Bestätigungslink öffnet den Browser, nicht die App) und
nach jedem Prüfschritt. Letzteres über die Tiefe des Navigationspfades statt
über `onAppear`: Der Wurzelbildschirm bleibt beim Weiterschalten in der
Hierarchie stehen, sein `onAppear` feuert beim Zurückkommen nicht verlässlich.

**Offen bleibt** die Verarbeitung des Bestätigungslinks in der App. Der Weg
über den Browser funktioniert; ein Tippen auf den Link, das direkt die App
öffnet, braucht zusätzlich Associated Domains und eine
`apple-app-site-association` auf flexr.social. Der Endpunkt
(`auth/email/confirm`) liegt seit Runde 1 bereit.

### Kleinere Paritätslücken — geschlossen am 16.09.2026

- **Registrierung brach den Foto-Upload ab.** `session.save(token:)` feuerte
  sofort, `AppModel` schaltete auf `.ready`, SwiftUI räumte `RegisterView` samt
  laufendem Upload-Task ab — das Konto stand ohne Fotos da. `AuthRepository`
  hat jetzt wie Android eine Klammer (`beginRegistration`/`finishRegistration`),
  die `isLoggedIn` bis zum Ende des Erstuploads auf `false` hält.
- **Optimistisch gesendete Nachricht** erschien erst nach der Serverantwort:
  `ChatModel.send` rief `reload()` auf, bevor das Repository die Pending-Zeile
  anlegte. Das Anlegen sitzt jetzt in `insertPending` und läuft synchron vor
  dem Neulesen.
- **Passwort-Wiederholungsfeld** bei der Registrierung, mit Hinweis am Feld,
  sobald beide Eingaben auseinandergehen.
- **Registrierknopf ist nicht mehr gesperrt.** Ein grauer Knopf sagt nicht,
  *was* fehlt. Er löst jetzt die Prüfung aus, und darunter steht, solange etwas
  offen ist, der Hinweis aus `registerIncompleteHint`.
- **Sprachregler an der richtigen Stelle.** Er stand auf jeder Kopfzeile;
  angemeldet ist er im Kontobereich erreichbar, und dort steht er mit
  Beschriftung statt nur als Kürzel. Jetzt wie auf Android: ausgeloggt im Kopf,
  im Gate die Zustandspille „Nicht freigeschaltet", in der App der
  Mitgliedschaftsstatus.
- **Vierzehn fest verdrahtete deutsche Texte** in Swipe, Match-Overlay,
  Matches, Chat und Konto über Schlüssel aufgelöst.
- **Veralteter Hinweis im Kontobereich.** `verifyBadgeDocumentMissing` schickte
  für den Ausweisschritt noch auf flexr.social — den kann die App seit
  Runde 2 selbst. Der Text ist jetzt Androids („Selfie erledigt. Jetzt noch den
  Ausweis aufnehmen."), und die Karte hat in diesem Zustand wieder einen Knopf,
  der direkt zum Ausweis führt statt über den Selfie-Bildschirm.
- **Selfie-Bildschirm: fünf fehlende Zustände.** Vorzeile „Nicht gestartet"
  samt Überschrift und Wiederholen-Knopf, Rahmen-Hinweis unter der Vorschau,
  eigene Vorzeile nach der letzten Aufnahme, „Aufnahme wird eingereicht …"
  statt „Fertig!", und eine eigene Meldung, wenn die Kamera noch nicht bereit
  ist.
- **Fehler:** Scheiterte `verification/start`, blieb `hasNothingToCapture`
  falsch (die Bedingung schloss `error == nil` ein). Die Ansicht zeigte dann
  eine scharfe Kamera, deren Auslöser `onCaptured` mangels Anweisungen wieder
  verwarf — eine Sackgasse. Der Fehlerfall gehört jetzt zum Zustand
  „nicht gestartet", und die Servermeldung steht darin.

### Bewusste Abweichungen von Android

Nicht alles, was auseinandergeht, ist eine Lücke. Diese Unterschiede bleiben:

- **Chat-Poll — erledigt, Android hat nachgezogen.** Auf Android lief er im
  `viewModelScope` weiter, auch wenn der Chat nicht sichtbar war, und
  markierte dabei Nachrichten als gelesen, die niemand angesehen hatte. Auf
  iOS endet er seit jeher mit der Ansicht (`.task`). Android hängt ihn seit
  2.6.8 an `LifecycleResumeEffect`; iOS blieb unverändert, weil es hier
  richtig war.
- **Preis auf der Bezahlwand.** Android schreibt „10 €" fest, iOS liest ihn aus
  `billing/status`. Wer die Zahl in `config.py` ändert, ändert damit auch die
  App — nur auf iOS.
- **„Aufheben fehlgeschlagen."** war auf beiden Seiten fest verdrahtet; auf iOS
  liegt der Text jetzt im Wörterbuch. **Android sollte nachziehen.**
- **„Online"** steht auf beiden Seiten fest im Code — dasselbe Wort in beiden
  Sprachen.
- **Gruppierung im Kontobereich.** Android fasst die Sprachwahl unter
  „Einstellungen", iOS gibt ihr eine eigene Überschrift. Reine Optik.

### Ergebnis des Gesamtabgleichs, 16.09.2026

Maschinell geprüft, nicht nach Augenmaß:

- **Endpunkte:** 44 auf jeder Seite, nach Normalisierung der Platzhalter
  deckungsgleich. Einzige Abweichung: `POST api/auth/age-check` ist in Androids
  `FlexrApi.kt` deklariert, wird aber nirgends aufgerufen — toter Code, keine
  Lücke.
- **DTO-Felder:** Alle 75 ausdrücklich benannten Felder der Android-DTOs haben
  auf iOS eine Entsprechung (iOS deckt sie über `convertFromSnakeCase` ab).
- **Bildschirme:** zwölf zu zwölf, 1:1.
- **Texte:** 442 Schlüssel, keine Dublette, keine Lücke in Deutsch oder
  Englisch, keine Waise, keine ungültige Referenz. Von den Anzeigetexten stehen
  nur noch reine Einsetzungen ohne übersetzbare Wörter im Code („12/280",
  „50 km", „3 / 6", „Lena, 27") — genau wie auf Android.
- **Nicht implementiert, auf beiden Seiten:** „Wer hat dich geliket" und
  „letzten Swipe zurücknehmen" stehen nur als Aufzählungspunkte auf der
  Bezahlwand; die Endpunkte gibt es, kein Client ruft sie auf. Sieben
  Premium-Texte aus der Bezahlzeit liegen auf beiden Seiten ungenutzt herum.

### Fehlgeschlagene Anmeldung ist keine abgelaufene Sitzung — 16.09.2026

`APIClient.perform` meldete **jeden** 401 des eigenen Backends als
Sitzungsende an den `SessionStore`. Das galt damit auch für
`POST /api/auth/login`, wo der Server mit 401 „E-Mail oder Passwort falsch."
antwortet: Wer sich vertippte, wurde auf den Login geworfen und las, seine
Sitzung sei abgelaufen — obwohl er nie angemeldet war. Derselbe Fehler steckte
im Web (`api()` in `frontend/app/index.html`) und in Androids
`SessionExpiryInterceptor`; alle drei sind gleichzeitig korrigiert worden.

Ausgenommen sind die fünf Wege, die ohne Anmeldung auskommen
(`Self.sessionlessPaths`): `login`, `register`, `reactivate`, `email/confirm`,
`age-check`. **Bewusst eine Liste und kein Präfix-Vergleich auf `/api/auth/`:**
`auth/email/resend` liegt im selben Zweig, braucht aber eine Sitzung — ein 401
von dort ist ein echtes Sitzungsende und muss abmelden.

Die Meldung bleibt die kombinierte („E-Mail oder Passwort falsch."), auch wenn
die Adresse gar nicht existiert. Getrennte Meldungen würden verraten, welche
Adressen ein FLEXR-Konto haben; bei einer Dating-App ist schon die
Mitgliedschaft die schützenswerte Information. Das ist eine Entscheidung im
Backend (`routers/auth.py`), nicht in den Clients.

---

## Was am 23.08.2026 nachgezogen wurde

Die App stand zuletzt auf dem Stand vom 15.08.2026 (Commit `eb93e15`).
Zwischen diesem Tag und dem 23.08.2026 sind 107 Commits ins Backend, ins
Web-Frontend und in die Android-App gegangen; diese Sitzung hat den für iOS
maßgeblichen Teil davon portiert. Version steht jetzt auf **2.4.9**, gleich
mit Android (`versionCode 37`).

### Vertragsbrüche, die die App sonst kaputt gemacht hätten

1. **`POST /api/billing/checkout` braucht seit 17.08. einen Körper.**
   `{immediate_start, withdrawal_ack}`, beide zwingend `true` (§ 10 und § 18
   Abs. 1 Z 1 FAGG, `CheckoutRequest` in `backend/app/schemas.py`). Die App
   schickte gar keinen — jeder Abo-Abschluss wäre mit **422** gescheitert.
   Neu: `CheckoutConsentSheet` (in `UI/Account/AccountView.swift`) mit zwei
   getrennten, nicht vorangekreuzten Kästchen, Wortlaut identisch mit Web und
   Android. Konto-Bildschirm und Paywall nutzen dasselbe Blatt.
2. **`in_chats` auf `MatchOut`.** Der „Chats"-Tab filterte auf
   `lastMessage != nil`. Nach „Chatverlauf leeren" liefert der Server korrekt
   `last_message: null` — der Chat verschwand dadurch ganz aus der Liste
   statt leer stehen zu bleiben (derselbe Bug, der in Web und Android am
   21.08. behoben wurde). `MatchRepository.conversations` filtert jetzt auf
   `inChats`, `MatchListItem` zeigt bei fehlender Nachricht
   „Chatverlauf geleert".
3. **`DELETE /api/matches/{id}/chat`.** „Chat löschen" rief bislang
   `unmatch` auf und löschte damit Match, Swipe und Verlauf — obwohl der
   Knopf etwas anderes verspricht. Jetzt bleibt das Match bestehen.
4. **`POST /api/auth/reactivate`.** Ein Login auf ein selbstgelöschtes Konto
   antwortet innerhalb der 30-Tage-Karenz mit `403` und
   `detail.code = "account_deleted"`. `FlexrAPIError` trägt jetzt `code`,
   `LoginView` bietet daraufhin die Reaktivierung an statt in einer Sackgasse
   zu enden.
5. **Einwilligungen (`GET/POST /api/profiles/me/consents[/revoke|/grant]`).**
   Neu im Konto unter „Datenschutz & Sicherheit": aufklappbare Liste mit
   Sofort-Widerruf und Rücknahme des Widerrufs (Art. 7 Abs. 3 DSGVO). Wie in
   Web und Android erscheint pro Art nur die **neueste** Zeile, und
   `immediate_start` gar nicht — die maßgebliche FAGG-Erklärung liegt
   unveränderlich im `CheckoutConsent`-Datensatz, ein Widerruf hätte dort
   nichts bewirkt. Der Widerruf von `sensitive_data` fragt vorher nach: er
   leert das Deck in beide Richtungen.

### Angleichungen an Web und Android

- **Thumbnail-Zuschnitt** senkrecht bei 0.15 statt mittig
  (`Core/Media/ImageProcessor`) — mittig schnitt Hochformat-Portraits die
  Stirn ab. Wirkt nur für **neu** hochgeladene Fotos.
- **Chat-Kopfzeile:** Der Ring um den Avatar zeigt jetzt den echten
  Online-Status (stand vorher unbedingt); „Melden" und „Blockieren" sind aus
  der Kopfzeile ins Menü gewandert.
- **Toast** 20 s statt 4 s, dazu ein Schließen-Knopf — die
  Widerrufs-Folgetexte sind zu lang für vier Sekunden.
- **Kürzere Foto- und Swipe-Texte**, wortgleich mit Android.
- **Rechtstexte:** Telefonprüfung raus (auch aus der Behörden-Datenübersicht),
  Bestandsdaten-Zeile präzisiert, Verifizierungs-Selfies/Ausweisaufnahmen als
  „in der Regel nein", Brevo als Auftragsverarbeiter ergänzt, Hinweis zu den
  Auftragsverarbeitungsbedingungen neu gefasst.
- **Ein** Live-Selfie statt „drei" in `NSCameraUsageDescription`, im
  Verifizierungshinweis und in den Store-Texten — die Prüfung nimmt seit
  Commit `66be588` genau eines auf.

### Nebenbei behoben

`Data/Repository/ProfileRepository.swift` trug zwei verwaiste
`@discardableResult`-Attribute ohne zugehörige Funktion (Rest einer früher
entfernten GPS-Funktion). Das wäre beim ersten Übersetzen ein **Fehler**
gewesen, kein Hinweis.

### Noch offen für iOS

- Die Rechtstexte weichen an zwei Stellen zwischen iOS und Android ab, beide
  älter als diese Sitzung und beide inhaltlich vertretbar: iOS formuliert die
  Speicherdauer der Verifizierungsaufnahmen ausführlicher (näher am Web),
  Android knapper. Nicht angeglichen — das ist eine rechtliche, keine
  technische Entscheidung.
- `frontend/`-only-Themen (Rücktrittsformular nach § 13a, Landingpage,
  Admin-Tool) sind wie bisher nicht Teil der App.

---

## Wo das Projekt steht

`ios/` enthält eine vollständige SwiftUI-Neuimplementierung der nativen
Android-App: ~60 Swift-Dateien, Swift + SwiftUI, MVVM + Repository, SwiftData,
URLSession, AVFoundation, BackgroundTasks. Alle Bildschirme der Android-Fassung
sind portiert, ebenso die Rechtstexte im Wortlaut.

**Das Projekt wurde nie kompiliert.** Es ist auf einem Linux-Rechner ohne Xcode
und ohne Swift-Toolchain entstanden; weder `swiftc` noch `xcodebuild` waren
verfügbar. Der erste Lauf auf einem Mac ist damit zugleich der erste
Übersetzungsvorgang — plane Zeit für Kleinigkeiten ein, die kein Mensch ohne
Compiler ausschließen kann (Argumentreihenfolgen, `some View`-Ableitungen,
Nebenläufigkeitswarnungen).

> **Nachtrag 07.09.2026:** Daran hat sich nichts geändert — auf dem Gerät der
> Sitzung vom 07.09. gibt es weiterhin kein `swiftc`/`xcodebuild` (Linux). Die
> Änderungen für die ausgesetzte Abogebühr (`Membership.billingEnabled`,
> `MembershipPill`, `AccountView.membershipText`, `RegisterView`,
> `LegalContent`) sind deshalb wie unten beschrieben nur statisch geprüft:
> alle `Membership(...)`-Konstruktionsstellen erfasst (nur `Mappers.swift`),
> `billingEnabled: Bool?` im DTO ist optional und bleibt mit `?? true`
> abwärtskompatibel zu einem Server ohne das Feld, die `if`-Ketten in
> `MembershipPill` und `membershipCard` haben ihren abschließenden Zweig
> behalten. Der Android-Zwilling derselben Änderung **ist** compilergeprüft.

### Was stattdessen statisch geprüft wurde

Ersatzweise sind drei Dinge maschinell gegengelesen worden — das ersetzt keinen
Compiler, fängt aber die Fehlerklassen ab, die sich ohne ihn überhaupt finden
lassen:

1. **Argumentreihenfolge und Pflichtfelder aller 129 synthetisierten
   Initializer** samt der Frage, auf welchem Parameter eine abschließende
   Closure landet. Dabei kamen zwei echte Fehler heraus: bei
   `EmojiPickerPanel` und `EmojiToggleButton` stand die Closure nicht zuletzt,
   die abschließende Closure wäre also auf `height` bzw. `size` gelaufen. Beide
   Typen tragen jetzt einen Kommentar an der Stelle, damit das beim nächsten
   Feld nicht wieder passiert.
2. **Mitglieder-Zugriffe** (`model.x`, `container.repository.methode`) gegen die
   tatsächlichen Klassen — ohne Beanstandung.
3. **Nutzersichtbare Texte** gegen die Android-Fassung. Ergebnis: alle Meldungen
   sind übernommen, aber die `contentDescription` der Profilfotos fehlte. Ohne
   sie bleiben Fotos für VoiceOver stumm — in einer App, deren Inhalt Fotos
   sind. Nachgezogen in `PhotoImage`/`AvatarImage` und an allen Aufrufstellen,
   die auf Android eine hatten.

Erwartbare Stellen, an denen es trotzdem zuerst hakt:

- **`Sendable`-Warnungen** rund um `AVCaptureSession` (`CameraController`) und
  `UIImage` (`ImageProcessor`). Im Swift-5-Modus sind das Warnungen; wer auf den
  Swift-6-Modus umstellt, muss dort nachziehen.
- **`GrowingTextView`** — das `UITextView`-Wrapping für Cursorposition und
  mitwachsende Höhe ist der fummeligste Teil und will am Gerät gesehen werden.
- **SwiftData**: `MessageEntity` heißt sein Schlüsselfeld bewusst `messageID`
  und nicht `id`, weil `PersistentModel` bereits ein `id` mitbringt.

---

## Weg zum TestFlight-Build

Alles, was ohne Mac vorbereitet werden konnte, ist vorbereitet. Was bleibt,
braucht zwingend Xcode und ein Apple-Developer-Konto:

0. **Xcode installieren** (App Store), danach einmal
   `sudo xcode-select -s /Applications/Xcode.app/Contents/Developer` und
   `sudo xcodebuild -license accept`.
1. **Team-ID eintragen.** In `FLEXR.xcodeproj/project.pbxproj` steht auf
   Projektebene `FLEXR_DEVELOPMENT_TEAM = ""`. Einmal die zehnstellige Team-ID
   eintragen, dann signieren App- und Testziel:

   ```bash
   ./ios/tools/mac-build.sh team ABCDE12345
   ```

   Alternativ in Xcode unter *Signing & Capabilities*.
2. **Übersetzen und Tests laufen lassen** — `./ios/tools/mac-build.sh test`
   (oder ⌘U). Erster Compile-Durchgang überhaupt, siehe oben; das Skript legt
   die vollständige Ausgabe in `ios/build/test.log` ab.
3. **Im Simulator durchspielen**, danach auf einem Gerät: Registrierung inkl.
   Foto-Upload, Swipe, Chat, Verifizierung (braucht ein echtes Gerät, der
   Simulator hat keine Kamera), Rückkehr aus dem Stripe-Checkout.
4. **App-ID anlegen** in App Store Connect mit Bundle-ID `social.flexr.app`,
   SKU `flexr-ios`, Verfügbarkeit Österreich. Texte in
   [store/store-texte.md](store/store-texte.md).
5. **Archivieren und hochladen** — `./ios/tools/mac-build.sh archive` baut das
   Archiv und schreibt die passende `ExportOptions.plist`,
   `./ios/tools/mac-build.sh upload` exportiert die `.ipa` und nennt den
   `altool`-Befehl. Von Hand geht dasselbe über *Product → Archive → Distribute
   App → App Store Connect*. Die Exportbestimmungen sind über `ITSAppUsesNonExemptEncryption`
   in der Info.plist bereits beantwortet, das Privacy-Manifest liegt als
   `FLEXR/PrivacyInfo.xcprivacy` bei — ohne das weist der Upload seit Mai 2024
   mit ITMS-91053 zurück.
6. **App-Datenschutzangaben** in App Store Connect ausfüllen. Die Tabelle in
   `store/store-texte.md` ist eins zu eins die Auswahl, die dort anzuklicken
   ist, und deckungsgleich mit dem Privacy-Manifest.
7. **Altersfreigabe 18+** setzen; die App ist eine Dating-Plattform.
8. **Interne Tester** freischalten — dafür braucht es nichts weiter. Für
   **externe** Tester kommt eine Beta-App-Review dazu: Beschreibung,
   Feedback-Adresse und ein Testzugang stehen fertig in `store/store-texte.md`,
   das Testkonto selbst muss noch angelegt werden.

Screenshots braucht TestFlight nicht. Für die spätere Veröffentlichung erzeugt
`python3 ios/store/gen.py` sie in den verlangten Größen — es sind
Marketing-Panels mit nachgestelltem App-Screen, dieselbe Machart wie die
Play-Store-Assets, kein Abzug der laufenden App.

### Der wahrscheinlichste Streitpunkt im Review: Stripe

> **Stand 07.09.2026: derzeit entschärft.** Die Abogebühr ist ausgesetzt
> (`BILLING_ENABLED=false` im Backend, siehe HANDOFF im Projektwurzelverzeichnis).
> Solange das so ist, liefert `GET /api/billing/status` `billing_enabled: false`,
> die App zeigt **keinen Preis, keine Bezahlwand und keinen Kaufknopf**, und
> `openCheckoutSheet()` ist von keinem Bildschirm aus erreichbar — es gibt in
> der App also nichts zu kaufen und nichts nach draußen zu verlinken. Für einen
> ersten TestFlight- oder Store-Review fällt Richtlinie 3.1.1 damit weg.
>
> Der Absatz darunter gilt unverändert für den Tag, an dem die Gebühr wieder
> scharf geschaltet wird — **vorher zu entscheiden, nicht danach.**

Die App schickt zum Bezahlen in eine externe Browser-Sitzung
(`SFSafariViewController`). Für **digitale Inhalte innerhalb der App** verlangt
Apple nach Richtlinie 3.1.1 grundsätzlich In-App-Kauf; ein Link nach draußen
gilt dort als „Steering". Die Android-Fassung hat dieses Problem nicht.

Drei gangbare Wege, in aufsteigendem Aufwand:

1. **StoreKit-2-Abo zusätzlich einbauen** und das Backend um einen
   Beleg-/`Transaction`-Abgleich erweitern, parallel zu Stripe. Sauberste,
   teuerste Lösung (Apple behält 15–30 %).
2. **External Purchase Link Entitlement** beantragen (in der EU über den
   Link-Out-Weg möglich, mit Provision und Pflichthinweis).
3. **„Reader"-Argumentation** — hier nicht tragfähig, weil der Kauf den Zugang
   zur App selbst freischaltet.

Das ist eine Produktentscheidung, keine technische: Deshalb ist der Code so
gebaut, dass `BillingRepository` die einzige Stelle ist, die den Kaufweg kennt.
Ein StoreKit-Weg käme dort hinein, ohne die Bildschirme anzufassen.

---

## Nicht offensichtliche Entscheidungen

**Zeitstempel des Backends sind naives UTC.** `datetime.utcnow()` liefert keinen
Offset. `Core/Common/ServerTime` interpretiert fehlende Offsets deshalb explizit
als UTC — sonst wäre eine stundengenaue Chat-Sperre um den lokalen Offset
verschoben. Dieselbe Falle steckt serverseitig in `stripe_client.py` und ist auf
Android identisch gelöst.

**Längen werden in Unicode-Codepoints gezählt, nicht in Zeichen.** Pydantic
prüft mit Pythons `len()`. Swifts `count` zählt Graphemcluster: „🏋️‍♀️" ist für
Swift ein Zeichen, für Python fünf. Nach `count` gekappte Bios würde der Server
mit 422 zurückweisen. Siehe `String.backendLength` in `Core/Common/TextLength`.

**Das Gym wird als volles Label gespeichert** (`Name — Straße 1, 1100 Wien`).
Nur das erkennt `gyms.gym_exists_for_profile()` als gültig; der bloße Name gilt
ausschließlich für Bestandsprofile.

**Der `APIClient` hängt Header nur an `/api/`-Pfade.** Ein Authorization-Header
auf einer Presigned-S3-URL würde die Signatur ungültig machen. Die
PLZ-Datenbank läuft über einen zweiten Client, der 401 nicht als Sitzungsende
meldet — sonst würde eine fremde API die eigene Anmeldung beenden.

**Der Bildspeicher ignoriert HTTP-Cache-Header bewusst.** `AsyncImage` hält
nichts auf der Platte und richtet sich sonst nach den Headern; R2 lieferte lange
gar keine. Die Objektschlüssel sind UUIDs und werden nie überschrieben — ein
geladenes Bild bleibt gültig. Dieselbe Begründung wie bei Coils
`respectCacheHeaders(false)` auf Android.

**Kein `didSet` in `@Observable`-Klassen.** Das Makro schreibt gespeicherte
Eigenschaften in berechnete um, Property-Observer sind dort nicht zulässig. Die
PLZ-Ermittlung stößt deshalb die Ansicht über `.onChange` an — wer das
zurückbaut, bekommt einen Übersetzungsfehler oder still totes Verhalten.

**`BGTaskScheduler.register` läuft auf der Hauptwarteschlange** (`using: .main`).
Die Repositories sind MainActor-isoliert; mit `nil` liefe der Handler auf einer
Hintergrundwarteschlange und `MainActor.assumeIsolated` würde abstürzen.

**Die Combine-Abonnements in `AppModel` gehen durch `receive(on: .main)`.** Der
401-Zweig des `APIClient` feuert aus dem URLSession-Thread; der Zustand gehört
auf den MainActor.

**Das Icon ist ein volles Quadrat ohne Alpha.** Details in der README unter
„Marke und Assets".

---

## Zustand der Test-Suites

**iOS:** vier Testklassen (`ServerTime`, `APIErrorParser`, `PlzRepository`,
`EmojiInsertion`) plus `DTOMapping` — sie spiegeln die vier Android-Tests und
prüfen zusätzlich den snake_case-Vertrag der DTOs. **Nie ausgeführt**, siehe
oben: kein Xcode auf der Maschine, auf der sie entstanden sind.

Am 23.08.2026 dazugekommen: `in_chats` (gesetzt, fehlend und nach dem Leeren
des Verlaufs), das Lesen der Einwilligungs-Einträge und der Widerrufsantwort,
der snake_case-Körper von `CheckoutRequestDTO`/`ConsentRevokeRequestDTO` sowie
`detail.code = "account_deleted"` im Fehler-Parser.

Der DTO-Test ist der wichtigste von ihnen: Anders als die Android-Fassung, die
jedes Feld per `@SerialName` benennt, verlässt sich die iOS-App auf
`convertFromSnakeCase`. Fällt ein Feldname aus dem Muster, bleibt das sonst bis
zur Laufzeit unbemerkt und das Feld ist still leer.

**Android und Backend** sind davon unberührt und stehen wie in
`android-native/HANDOFF.md` beschrieben.

---

## Wenn als Nächstes etwas dazukommt

- **Neuer Endpunkt:** DTO in `Data/Remote/DTOs.swift`, Aufruf in `FlexrAPI`,
  Übersetzung in `Repository/Mappers.swift`, dann das Repository.
- **Neuer Bildschirm:** Ordner unter `UI/`, ein `@Observable`-Model plus View,
  Ziel in `UI/Navigation/Destinations.swift` und in `FlexrRoutes` (RootView).
  Neue Dateien landen dank der dateisystem-synchronisierten Gruppe automatisch
  im Target — die `project.pbxproj` muss nicht angefasst werden.
- **Telefonprüfung nachrüsten:** neues `PhoneRepository` gegen `/api/phone/*`.
- **Rechtstexte ändern:** `UI/Legal/LegalContent.swift` **und**
  `android-native/.../LegalContent.kt` **und** die HTML-Fassungen unter
  `frontend/` zusammen pflegen — sie sind rechtsverbindlich und müssen
  wortgleich bleiben.
