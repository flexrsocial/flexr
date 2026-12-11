package flexr.social.app.ui.legal

import flexr.social.app.ui.navigation.LegalDocument

/**
 * Rechtstexte als strukturierte Daten.
 *
 * Die Web-App lud Impressum, AGB, Datenschutz und FAQ als HTML-Seiten nach.
 * Nativ sind es Compose-Bausteine: kein Nachladen, offline verfügbar, mit der
 * Systemschriftgröße skalierbar und für TalkBack korrekt ausgezeichnet.
 * Inhaltlich sind die Texte unverändert übernommen — sie sind rechtsverbindlich.
 */
sealed interface LegalBlock {
    data class Heading(val text: String) : LegalBlock
    data class Paragraph(val text: String) : LegalBlock
    data class Bullets(val items: List<String>) : LegalBlock
    data class Lettered(val items: List<String>) : LegalBlock
    data class KeyValues(val rows: List<Pair<String, String>>) : LegalBlock
    data class Table(val headers: List<String>, val rows: List<List<String>>) : LegalBlock
    data class Faq(val question: String, val answer: String) : LegalBlock
    data class Note(val text: String) : LegalBlock

    /**
     * Die eingebettete Online-Rücktrittsfunktion (§ 13a FAGG) - kein reiner
     * Text wie die übrigen Bausteine, sondern ein Formular mit
     * Server-Anbindung (POST /api/withdrawal). Gerendert von
     * [flexr.social.app.ui.legal.WithdrawalFormBlock].
     */
    data object WithdrawalForm : LegalBlock
}

data class LegalPage(
    val document: LegalDocument,
    val intro: String? = null,
    val blocks: List<LegalBlock>,
)

object LegalContent {

    fun of(document: LegalDocument): LegalPage = when (document) {
        LegalDocument.FAQ -> faq
        LegalDocument.IMPRESSUM -> impressum
        LegalDocument.DATENSCHUTZ -> datenschutz
        LegalDocument.AGB -> agb
        LegalDocument.SICHERHEIT -> sicherheit
        LegalDocument.NUTZUNGSRICHTLINIEN -> nutzungsrichtlinien
        LegalDocument.KINDERSCHUTZ -> kinderschutz
        LegalDocument.STRAFVERFOLGUNG -> strafverfolgung
        LegalDocument.WIDERRUF -> widerruf
    }

    private val faq = LegalPage(
        document = LegalDocument.FAQ,
        intro = "Alles Wichtige zu FLEXR — der Dating-App für Gym-People in Österreich und Deutschland. Tippe auf eine Frage, um die Antwort zu öffnen.",
        blocks = listOf(
            LegalBlock.Faq(
                "Was ist FLEXR?",
                "FLEXR ist eine Dating-App für Menschen, denen Training und Gym wichtig " +
                    "sind. Du findest Matches nach deinem Fitnessstudio und deiner Stadt — " +
                    "Leute in ganz Österreich und Deutschland, die einen ähnlichen Lifestyle " +
                    "leben wie du.",
            ),
            LegalBlock.Faq(
                "Was kostet FLEXR?",
                "Die Nutzung kostet nichts — dauerhaft. Profile ansehen, liken, matchen " +
                    "und schreiben sind und bleiben kostenlos. Für das kostenlose Konto " +
                    "gelten 20 Likes pro Tag, 3 gleichzeitige Unterhaltungen und 50 km " +
                    "Suchumkreis. Darüber hinaus gibt es FLEXR Premium. Bestellen kannst " +
                    "du es direkt hier in der App über Google Play oder auf flexr.social " +
                    "im Browser — den jeweils geltenden Preis zeigt dir der Play Store vor " +
                    "dem Kauf an; auf flexr.social sind es 10 € pro Monat. Gekündigt wird " +
                    "dort, wo du bestellt hast.",
            ),
            LegalBlock.Faq(
                "In welchen Städten ist FLEXR verfügbar?",
                "FLEXR ist in ganz Österreich und Deutschland verfügbar. Die Matches " +
                    "richten sich nach deinem Gym und deinem Umkreis — von Wien, Graz und " +
                    "Salzburg bis Berlin, Hamburg und München.",
            ),
            LegalBlock.Faq(
                "Wie funktioniert das Matching?",
                "Du wählst dein Gym und deinen Suchradius. FLEXR zeigt dir passende " +
                    "Profile in der Nähe. Liken sich zwei Personen gegenseitig, entsteht ein " +
                    "Match und ihr könnt im Chat schreiben.",
            ),
            LegalBlock.Faq(
                "Ist FLEXR sicher und seriös?",
                "Ja. Jedes Konto durchläuft vor der Freischaltung eine manuelle Alters- " +
                    "und Identitätsprüfung mit Verifizierungs-Selfie und amtlichem " +
                    "Lichtbildausweis. Dazu kommen eine Melde- und Blockfunktion, der " +
                    "Verifizierungshaken im Profil sowie ein automatischer Schutz im Chat, " +
                    "der Scam-Nachrichten und externe Links erkennt und entfernt.",
            ),
            LegalBlock.Faq(
                "Für wen ist FLEXR gedacht?",
                "Für alle, die Training ernst nehmen und jemanden mit ähnlichem Lifestyle " +
                    "kennenlernen wollen — egal ob Kraftsport, Functional Fitness oder " +
                    "Ausdauer, und unabhängig vom Level.",
            ),
            LegalBlock.Faq(
                "Kann ich jederzeit kündigen?",
                "Ja. Es gibt keine Mindestlaufzeit. Du kannst dein Abo jederzeit in " +
                    "deinem Konto beenden — der Zugang bleibt bis zum Ende des bezahlten " +
                    "Zeitraums aktiv.",
            ),
        ),
    )

    private val impressum = LegalPage(
        document = LegalDocument.IMPRESSUM,
        intro = "Offenlegung gemäß §5 E-Commerce-Gesetz (ECG), §25 Mediengesetz und §14 UGB.",
        blocks = listOf(
            LegalBlock.Heading("Diensteanbieter und Inhaber"),
            LegalBlock.Paragraph(
                "Julian Pachernegg\nEinzelunternehmer, Betreiber von " +
                    "FLEXR\nJohann-Schrey-Weg 260\n8232 Grafendorf, Österreich",
            ),
            LegalBlock.Heading("Kontakt"),
            LegalBlock.KeyValues(listOf("E-Mail" to "flexr.social@proton.me")),
            LegalBlock.Heading("Unternehmensrechtliche Angaben"),
            LegalBlock.KeyValues(
                listOf(
                    "Rechtsform" to "Einzelunternehmen (nicht im Firmenbuch eingetragen)",
                    "Firmenbuchnummer" to "entfällt (nicht protokolliertes Einzelunternehmen)",
                    "UID-Nummer" to "entfällt (umsatzsteuerbefreit gem. Kleinunternehmerregelung, § 6 Abs. 1 Z 27 UStG)",
                ),
            ),
            LegalBlock.Heading("Anwendbare Rechtsvorschriften"),
            LegalBlock.KeyValues(listOf("Gewerbeordnung" to "www.ris.bka.gv.at")),
            LegalBlock.Heading("Verbraucherbeschwerden und Streitbeilegung"),
            LegalBlock.Paragraph(
                "Unsere E-Mail-Adresse für Verbraucherbeschwerden: flexr.social@proton.me.",
            ),
            LegalBlock.Paragraph(
                "Die Plattform der Europäischen Kommission zur Online-Streitbeilegung " +
                    "(„OS-Plattform“) wurde am 20. Juli 2025 eingestellt. Die Verordnung (EU) " +
                    "Nr. 524/2013 und die daraus folgende Pflicht, auf diese Plattform zu " +
                    "verlinken, wurden durch die Verordnung (EU) 2024/3228 aufgehoben; ein " +
                    "entsprechender Link entfällt daher.",
            ),
            LegalBlock.Heading("Haftung für Inhalte"),
            LegalBlock.Paragraph(
                "Als Diensteanbieter sind wir für eigene Inhalte auf diesen Seiten nach " +
                    "den allgemeinen Gesetzen verantwortlich. Für nutzergenerierte Inhalte " +
                    "(Profile, Fotos, Nachrichten) haften wir im Rahmen der §§16–19 ECG, " +
                    "insbesondere ohne Verpflichtung zur anlasslosen Überwachung. Bekannt " +
                    "gewordene rechtswidrige Inhalte werden nach Meldung (siehe Melde- und " +
                    "Blockfunktion in der App) unverzüglich entfernt.",
            ),
        ),
    )

    private val agb = LegalPage(
        document = LegalDocument.AGB,
        blocks = listOf(
            LegalBlock.Heading("1. Geltungsbereich"),
            LegalBlock.Paragraph(
                "Diese AGB gelten für die Nutzung der Plattform FLEXR („wir“, „FLEXR“), " +
                    "betrieben von Julian Pachernegg, Einzelunternehmer, Johann-Schrey-Weg " +
                    "260, 8232 Grafendorf (siehe Impressum), durch registrierte Nutzer " +
                    "(„Nutzer“).",
            ),
            LegalBlock.Heading("2. Registrierungsvoraussetzungen"),
            LegalBlock.Lettered(
                listOf(
                    "Mindestalter 18 Jahre. Bei der Registrierung gibt der Nutzer sein " +
                        "Geburtsdatum an; das Alter wird serverseitig berechnet (zulässig " +
                        "sind 18–99 Jahre). Liegt es unter 18 Jahren, kann die Registrierung " +
                        "nicht abgeschlossen werden.",
                    "Alters- und Identitätsprüfung vor der Freischaltung. Zusätzlich zur " +
                        "Angabe des Geburtsdatums ist vor der Freischaltung des Accounts eine " +
                        "Prüfung zu durchlaufen: Der Nutzer nimmt ein Verifizierungs-Selfie " +
                        "live über die Kamera auf und lädt einmalig eine Aufnahme eines " +
                        "gültigen amtlichen Lichtbildausweises (Personalausweis, Reisepass " +
                        "oder Führerschein) hoch. Die Prüfung erfolgt manuell durch FLEXR — " +
                        "Profilfotos, Verifizierungs-Selfie und Ausweisfoto werden von einem " +
                        "Menschen verglichen und das Geburtsdatum abgeglichen. Eine " +
                        "automatisierte biometrische Gesichtserkennung findet nicht statt. Es " +
                        "handelt sich um eine Sichtprüfung des vorgelegten Dokuments, nicht " +
                        "um ein behördliches Identifizierungsverfahren.",
                    "Freischaltung. Der Account wird erst nach erfolgreicher Prüfung " +
                        "freigeschaltet; erst dann sind Swipen, Matchen und Chatten " +
                        "möglich. Die Prüfzeit kostet nichts — die Nutzung ist ohnehin " +
                        "unentgeltlich (siehe Punkt 4). Verläuft die " +
                        "Prüfung nicht erfolgreich — etwa weil das Dokument nicht lesbar ist, " +
                        "die Person nicht übereinstimmt, das Geburtsdatum abweicht oder der " +
                        "Nutzer noch nicht 18 Jahre alt ist — können wir eine neue Aufnahme " +
                        "anfordern oder die Registrierung ablehnen. Die Aufnahmen des " +
                        "Ausweises und die Verifizierungs-Selfie werden nach Abschluss der " +
                        "Prüfung gelöscht (Einzelheiten in der Datenschutzerklärung).",
                    "Löschfrist. Wird nicht innerhalb von 30 Tagen nach der Registrierung " +
                        "ein Ausweis zur Prüfung eingereicht, löschen wir das noch nicht " +
                        "freigeschaltete Konto automatisch und endgültig, samt Profil, Fotos " +
                        "und allen übrigen Daten. Bis dahin erinnern wir jede Woche per " +
                        "E-Mail an die Frist und nennen das Löschdatum. Fordern wir eine neue " +
                        "Aufnahme an, beginnt die Frist ab dieser Anforderung neu; solange " +
                        "der Ausweis auf die Prüfung wartet, wird nichts gelöscht.",
                    "Bei begründetem Verdacht auf Falschangaben behalten wir uns die " +
                        "Sperre des Accounts vor. Bestehende Accounts können wir zur Alters- " +
                        "und Identitätsprüfung nachträglich auffordern.",
                    "Nutzung für Personen mit Wohnsitz/Aufenthalt in Österreich oder " +
                        "Deutschland (Postleitzahl bei der Registrierung).",
                    "Ein Account pro Person; keine Erstellung von Fake-Profilen oder " +
                        "Profilen für Dritte.",
                ),
            ),
            LegalBlock.Heading("3. Leistungsbeschreibung"),
            LegalBlock.Paragraph(
                "FLEXR vermittelt Kontakte zwischen Nutzern anhand gegenseitiger " +
                    "Interessensbekundung („Swipe“). Bei beidseitigem Interesse entsteht ein " +
                    "„Match“; die weitere Kontaktaufnahme erfolgt eigenverantwortlich " +
                    "zwischen den Nutzern. Wir garantieren keine Matches, keine bestimmte " +
                    "Anzahl an Matches und keinen Erfolg bei der Partnersuche.",
            ),
            LegalBlock.Heading("4. Kostenlose Nutzung, FLEXR Premium, Kündigung"),
            LegalBlock.Lettered(
                listOf(
                    "Die Nutzung von FLEXR ist unbefristet unentgeltlich. Profile " +
                        "ansehen, liken, matchen und schreiben kosten nichts; ein Konto " +
                        "ruht nie und wird nie gesperrt, weil nichts bezahlt wurde.",
                    "Für das kostenlose Konto gelten Nutzungsgrenzen: 20 Likes je 24 " +
                        "Stunden (ein Ablehnen zählt nicht mit), 3 gleichzeitig laufende " +
                        "Unterhaltungen (gezählt werden nur Matches, in denen selbst schon " +
                        "geschrieben wurde; die Zahl der Matches ist nicht begrenzt) und " +
                        "ein Suchumkreis bis 50 km. Diese Grenzen gelten seit 17. " +
                        "September 2026; davor war für alle Konten alles unbegrenzt. " +
                        "Startaktion: Bis auf Weiteres gilt für alle Konten der volle " +
                        "Suchumkreis bis 1.100 km (ganz Österreich und Deutschland), auch " +
                        "ohne Premium. Die Aktion hat kein festes Enddatum; beenden wir sie, " +
                        "gilt wieder der Suchumkreis bis 50 km, und wir kündigen das wie " +
                        "eine Senkung einer Grenze nach Punkt 18 vorher an. Aktionen: " +
                        "Gelegentlich schenken wir Premium für eine begrenzte Zeit, etwa den " +
                        "ersten Konten, die die Prüfung bestehen. Einen Anspruch darauf gibt " +
                        "es nicht; geschenktes Premium kostet nichts, wird nicht zum Abo und " +
                        "endet von selbst - eine Woche vorher sagen wir per E-Mail Bescheid.",
                    "FLEXR Premium ist ein freiwilliges Zusatzpaket um 10 € pro Monat. Es " +
                        "hebt die Grenzen aus lit. b auf und enthält zusätzlich: sehen, wer " +
                        "geliket hat, das Zurücknehmen des letzten Swipes, den vollen " +
                        "Suchumkreis bis 1.100 km und ein Premium-Abzeichen im Profil. " +
                        "Bestellen kannst du Premium in dieser App über Google Play oder " +
                        "auf flexr.social. Bei einem Kauf über Google Play kommt der " +
                        "Zahlungsvertrag mit Google zustande: Google rechnet ab, zeigt " +
                        "den dort geltenden Preis vor dem Kauf an, und gekündigt wird in " +
                        "der Abo-Verwaltung des Play Store. Was Premium leistet, ist " +
                        "überall dasselbe.",
                    "Kostenpflichtig wird nichts von selbst: Bei der Registrierung wird " +
                        "kein Zahlungsmittel erhoben, und Premium entsteht nur durch eine " +
                        "ausdrückliche Bestellung. Es gibt keine Kündigungsfrist, die " +
                        "versäumt werden könnte.",
                    "Premium verlängert sich jeweils um einen Monat, bis es gekündigt " +
                        "wird. Keine Mindestlaufzeit. Kündigung jederzeit zum Ende der " +
                        "laufenden Abrechnungsperiode selbstständig über „Abo verwalten / " +
                        "kündigen“ im Konto-Bereich der App (Stripe Billing Portal) oder " +
                        "ohne Anmeldung über „Verträge hier kündigen“ auf " +
                        "flexr.social/kuendigen.html (§ 312k BGB). " +
                        "Danach läuft das Konto als kostenloses Konto weiter.",
                    "Zahlungsabwicklung über Stripe. Es gelten zusätzlich die " +
                        "Stripe-Nutzungsbedingungen.",
                ),
            ),
            LegalBlock.Heading("5. Widerrufsrecht (Verbraucher)"),
            LegalBlock.Paragraph(
                "Verbrauchern steht bei einem entgeltlichen Vertrag ein 14-tägiges " +
                    "Rücktrittsrecht ohne Angabe von Gründen zu (§ 11 FAGG). Eine formlose " +
                    "eindeutige Erklärung genügt; am einfachsten geht es über die " +
                    "Online-Rücktrittsfunktion im Bereich „Rechtliches“ unter " +
                    "„Rücktrittsrecht“, wo auch die vollständige Belehrung und das " +
                    "Muster-Formular stehen. Für das kostenlose Konto besteht kein " +
                    "Rücktrittsrecht, weil dabei keine Zahlungspflicht entsteht. Bis zum " +
                    "15.08.2026 musste bei der Registrierung erklärt werden, das " +
                    "Rücktrittsrecht gehe mit dem sofortigen Leistungsbeginn verloren. Diese " +
                    "Erklärung ist entfallen; wir leiten daraus keinen Verzicht ab.",
            ),
            LegalBlock.Heading("6. Nutzungsregeln"),
            LegalBlock.Paragraph(
                "Welche Inhalte und Verhaltensweisen zulässig sind, regeln abschließend " +
                    "die Nutzungsrichtlinien (Acceptable Use Policy, im Konto-Bereich und " +
                    "unter flexr.social/nutzungsrichtlinien.html). Sie sind Bestandteil " +
                    "dieses Vertrags. Dort sind auch die Schutzprotokolle gegen " +
                    "Menschenhandel, strafbare Handlungen, Identitätsmissbrauch und " +
                    "Darstellungen sexuellen Kindesmissbrauchs sowie das Melde- und " +
                    "Beschwerdeverfahren beschrieben. Verstöße können über die Melde-Funktion " +
                    "in der App gemeldet werden; wir behalten uns vor, gemeldete Inhalte zu " +
                    "entfernen und Konten befristet oder dauerhaft zu sperren. " +
                    "Auskunftsersuchen von Behörden behandeln wir nach den Richtlinien für " +
                    "Strafverfolgungsbehörden.",
            ),
            LegalBlock.Paragraph(
                "Moderation, Beschwerde und Kontaktstelle (Art. 14 DSA): Inhalte werden " +
                    "auf zwei Wegen geprüft — automatisiert durch Filter, die Profiltexte mit " +
                    "Links, Telefonnummern oder Scam-Begriffen zurückweisen, Links und " +
                    "Kontaktdaten in Chatnachrichten unkenntlich machen und auffällige " +
                    "Nachrichten zur Prüfung vorlegen, und durch menschliche Prüfung, die " +
                    "über jede Fotofreigabe und jede Maßnahme gegen ein Konto entscheidet. " +
                    "Über eine Beschränkung informieren wir dich begründet; du kannst ihr " +
                    "formlos per E-Mail an flexr.social@proton.me widersprechen. Dieselbe " +
                    "Adresse ist unsere zentrale Kontaktstelle für Nutzer (Art. 12 DSA) und " +
                    "für Behörden (Art. 11 DSA), erreichbar auf Deutsch und Englisch.",
            ),
            LegalBlock.Heading("7. Haftungsbeschränkung"),
            LegalBlock.Paragraph(
                "Wir haften nicht für das Verhalten, die Angaben oder die Identität " +
                    "anderer Nutzer. Für Vorsatz und grobe Fahrlässigkeit sowie " +
                    "Personenschäden haften wir unbeschränkt; im Übrigen ist die Haftung auf " +
                    "den vertragstypisch vorhersehbaren Schaden beschränkt.",
            ),
            LegalBlock.Heading("8. Änderungen der AGB"),
            LegalBlock.Paragraph(
                "Änderungen werden 4 Wochen vor Inkrafttreten per E-Mail angekündigt; " +
                    "widerspricht der Nutzer nicht fristgerecht, gelten sie als angenommen.",
            ),
            LegalBlock.Heading("9. Anwendbares Recht, Gerichtsstand, Streitschlichtung"),
            LegalBlock.Lettered(
                listOf(
                    "Es gilt österreichisches Recht unter Ausschluss der " +
                        "Verweisungsnormen des IPR.",
                    "Für Verbraucher gelten die zwingenden Bestimmungen des Wohnsitzstaates.",
                    "Beschwerden richte bitte an flexr.social@proton.me. Die OS-Plattform " +
                        "der Europäischen Kommission wurde am 20. Juli 2025 eingestellt " +
                        "(siehe Impressum).",
                ),
            ),
        ),
    )

    // Rücktrittsrecht (§ 13a FAGG). Inhaltsgleich mit
    // flexr.social/widerruf.html, nur dass die Online-Rücktrittsfunktion hier
    // nicht als externes Formular verlinkt, sondern als eigener Baustein
    // (LegalBlock.WithdrawalForm, gerendert von WithdrawalFormBlock) direkt
    // eingebettet ist - kein Custom Tab, kein Verlassen der App.
    private val widerruf = LegalPage(
        document = LegalDocument.WIDERRUF,
        intro = "Informationen zum gesetzlichen Rücktrittsrecht bei kostenpflichtigen " +
            "FLEXR-Abonnements.",
        blocks = listOf(
            LegalBlock.Heading("Vier verschiedene Dinge — bitte nicht verwechseln"),
            LegalBlock.Bullets(
                listOf(
                    "Das kostenlose FLEXR-Konto. Kostet nichts — dauerhaft. Es entsteht " +
                        "kein zahlungspflichtiger Vertrag, und aus dem Konto wird nie " +
                        "automatisch ein Abo. Es läuft auch nichts ab, nach dem die App " +
                        "gesperrt wäre.",
                    "FLEXR Premium abschließen. Erst hier entsteht ein " +
                        "zahlungspflichtiger Vertrag: durch deine ausdrückliche Bestellung " +
                        "und den anschließenden Bezahlvorgang.",
                    "Premium kündigen. Beendet ein laufendes Premium-Abo zum Ende der " +
                        "bezahlten Periode. Gekündigt wird dort, wo bestellt wurde: auf " +
                        "flexr.social im Konto-Bereich über „Abo verwalten / kündigen“, bei " +
                        "einem In-App-Kauf über Google Play in der Abo-Verwaltung des " +
                        "Play Store. Dein Konto bleibt danach als kostenloses Konto " +
                        "bestehen. Bereits Bezahltes bekommst du dabei nicht zurück.",
                    "Rücktritt (Widerruf). Löst den Vertrag binnen 14 Tagen ab Abschluss " +
                        "auf, ohne dass du einen Grund brauchst. Bereits Gezahltes bekommst " +
                        "du zurück. Das ist etwas anderes als eine Kündigung — dafür ist " +
                        "diese Seite da.",
                ),
            ),

            LegalBlock.Heading("1. Wann du überhaupt zurücktreten kannst"),
            LegalBlock.Paragraph(
                "Das gesetzliche Rücktrittsrecht für das kostenpflichtige FLEXR Premium " +
                    "besteht grundsätzlich 14 Tage ab Vertragsabschluss. Für das " +
                    "kostenlose FLEXR-Konto entsteht keine Zahlungspflicht; es kann " +
                    "jederzeit durch Löschung des Kontos beendet werden. Zwingende " +
                    "gesetzliche Verbraucherrechte bleiben unberührt.",
            ),

            LegalBlock.Heading("2. Je nachdem, wo du bestellt hast"),
            LegalBlock.Paragraph(
                "FLEXR Premium lässt sich an drei Stellen bestellen — direkt auf " +
                    "flexr.social, als In-App-Kauf in der iOS-App oder als In-App-Kauf in " +
                    "dieser Android-App. Dein Vertragspartner für die Zahlung ist dabei " +
                    "nicht immer FLEXR (siehe AGB, Punkt 6 c). Wie der Rücktritt läuft, " +
                    "hängt deshalb davon ab, wo du bestellt hast:",
            ),
            LegalBlock.Table(
                headers = listOf("Bestellt auf", "Vertragspartner (Zahlung)", "Rücktritt / Rückerstattung"),
                rows = listOf(
                    listOf(
                        "flexr.social (Stripe)",
                        "FLEXR",
                        "Nutze die Online-Rücktrittsfunktion weiter unten — dein Abo wird " +
                            "sofort gestoppt und bereits Gezahltes nach Punkt 3 erstattet. " +
                            "Eine formlose E-Mail an flexr.social@proton.me genügt ebenso.",
                    ),
                    listOf(
                        "iOS-App (App Store)",
                        "Apple",
                        "Ausschließlich über Apple: Apple Support oder auf dem iPhone unter " +
                            "Einstellungen → [dein Name] → Abonnements. FLEXR kann diesen " +
                            "Kauf technisch weder stoppen noch erstatten.",
                    ),
                    listOf(
                        "Diese Android-App (Google Play)",
                        "Google",
                        "Ausschließlich über Google Play: Support-Seite von Google oder in " +
                            "der Play Store-App unter Zahlungen & Abos. FLEXR kann diesen " +
                            "Kauf technisch weder stoppen noch erstatten.",
                    ),
                ),
            ),

            LegalBlock.Heading("3. Rücktrittsbelehrung"),
            LegalBlock.Paragraph(
                "Du hast das Recht, binnen vierzehn Tagen ohne Angabe von Gründen von " +
                    "diesem Vertrag zurückzutreten. Die Rücktrittsfrist beträgt vierzehn " +
                    "Tage ab dem Tag des Vertragsabschlusses.",
            ),
            LegalBlock.Paragraph(
                "Um dein Rücktrittsrecht auszuüben, musst du uns — Julian Pachernegg, " +
                    "Einzelunternehmer, Betreiber von FLEXR, Johann-Schrey-Weg 260, 8232 " +
                    "Grafendorf, Österreich, Telefon +43 676 874030574, E-Mail " +
                    "flexr.social@proton.me — mittels einer eindeutigen Erklärung (z. B. " +
                    "ein mit der Post versandter Brief oder eine E-Mail) über deinen " +
                    "Entschluss, von diesem Vertrag zurückzutreten, informieren. Du kannst " +
                    "dafür das Muster-Formular weiter unten verwenden, das aber nicht " +
                    "vorgeschrieben ist. Am einfachsten geht es über die " +
                    "Online-Rücktrittsfunktion weiter unten auf dieser Seite.",
            ),
            LegalBlock.Paragraph(
                "Zur Wahrung der Rücktrittsfrist reicht es aus, dass du die Mitteilung " +
                    "über die Ausübung des Rücktrittsrechts vor Ablauf der Rücktrittsfrist " +
                    "absendest.",
            ),
            LegalBlock.Note(
                "Wenn du die Online-Rücktrittsfunktion nutzt, senden wir dir unverzüglich " +
                    "per E-Mail eine Eingangsbestätigung mit dem Inhalt deiner " +
                    "Rücktrittserklärung sowie Datum und Uhrzeit ihres Eingangs.",
            ),
            LegalBlock.Paragraph(
                "Folgen des Rücktritts: Wenn du von diesem Vertrag zurücktrittst, haben " +
                    "wir dir alle Zahlungen, die wir von dir erhalten haben, unverzüglich " +
                    "und spätestens binnen vierzehn Tagen ab dem Tag zurückzuzahlen, an dem " +
                    "die Mitteilung über deinen Rücktritt bei uns eingegangen ist. Für " +
                    "diese Rückzahlung verwenden wir dasselbe Zahlungsmittel, das du bei " +
                    "der ursprünglichen Transaktion eingesetzt hast, es sei denn, mit dir " +
                    "wurde ausdrücklich etwas anderes vereinbart; in keinem Fall werden dir " +
                    "wegen dieser Rückzahlung Entgelte berechnet.",
            ),
            LegalBlock.Paragraph(
                "Hast du verlangt, dass die Dienstleistung schon während der " +
                    "Rücktrittsfrist beginnen soll, so hast du uns einen angemessenen " +
                    "Betrag zu zahlen, der dem Anteil der bis zum Zeitpunkt deiner " +
                    "Mitteilung bereits erbrachten Leistung im Vergleich zum Gesamtumfang " +
                    "der vertraglich vereinbarten Leistung entspricht.",
            ),

            LegalBlock.Heading("4. Beginn der Dienstleistung und Erlöschen des Rücktrittsrechts"),
            LegalBlock.Paragraph(
                "Auf ausdrücklichen Wunsch kann die kostenpflichtige FLEXR-Dienstleistung " +
                    "bereits vor Ablauf der 14-tägigen Rücktrittsfrist beginnen.",
            ),
            LegalBlock.Paragraph(
                "Bei einem Rücktritt während dieser Frist kann unter den gesetzlichen " +
                    "Voraussetzungen ein angemessener anteiliger Betrag für den bis zum " +
                    "Rücktritt bereits erbrachten Teil der Dienstleistung anfallen.",
            ),
            LegalBlock.Paragraph(
                "Bei einer Dienstleistung erlischt das Rücktrittsrecht nach § 18 Abs. 1 " +
                    "Z 1 FAGG erst nach vollständiger Vertragserfüllung und — bei einem " +
                    "zahlungspflichtigen Vertrag — nur unter den dafür gesetzlich " +
                    "vorgesehenen Voraussetzungen.",
            ),
            LegalBlock.Paragraph(
                "Die bloße Freischaltung oder Nutzung eines noch laufenden " +
                    "FLEXR-Abonnements führt nicht für sich allein zum Erlöschen des " +
                    "Rücktrittsrechts.",
            ),

            LegalBlock.Heading("5. Online-Rücktrittsfunktion"),
            LegalBlock.Paragraph(
                "Hier kannst du deinen Rücktritt direkt erklären. Du bekommst " +
                    "unmittelbar danach eine Bestätigung per E-Mail, die den Wortlaut " +
                    "deiner Erklärung samt Datum und Uhrzeit enthält — bewahre sie als " +
                    "Nachweis auf.",
            ),
            LegalBlock.Note(
                "Diese Funktion setzt § 13a FAGG um. Du musst dafür nicht angemeldet " +
                    "sein. Bist du es, ordnen wir die Erklärung automatisch deinem Konto " +
                    "zu.",
            ),
            LegalBlock.WithdrawalForm,

            LegalBlock.Heading("6. Muster-Widerrufsformular"),
            LegalBlock.Paragraph(
                "Du kannst auch dieses Formular ausfüllen und uns per E-Mail oder Post " +
                    "schicken. Vorgeschrieben ist es nicht — eine formlose eindeutige " +
                    "Erklärung genügt.",
            ),
            LegalBlock.Paragraph(
                "An: Julian Pachernegg, Einzelunternehmer, Betreiber von FLEXR, " +
                    "Johann-Schrey-Weg 260, 8232 Grafendorf, Österreich, " +
                    "flexr.social@proton.me\n\n" +
                    "Hiermit widerrufe(n) ich/wir (*) den von mir/uns (*) abgeschlossenen " +
                    "Vertrag über die Erbringung der folgenden Dienstleistung: FLEXR " +
                    "Premium (flexr.social)\n\n" +
                    "Bestellt am (*): ______________________\n" +
                    "Name des/der Verbraucher(s): ______________________\n" +
                    "Anschrift des/der Verbraucher(s): ______________________\n" +
                    "E-Mail-Adresse des FLEXR-Kontos: ______________________\n" +
                    "Unterschrift des/der Verbraucher(s) (nur bei Mitteilung auf Papier): " +
                    "______________________\n" +
                    "Datum: ______________________",
            ),
            LegalBlock.Note("(*) Unzutreffendes streichen."),

            LegalBlock.Heading("7. Häufige Fragen"),
            LegalBlock.Faq(
                "Ich habe nur ein kostenloses Konto — muss ich widerrufen?",
                "Nein. Die Nutzung von FLEXR ist dauerhaft kostenlos und wird nicht " +
                    "automatisch kostenpflichtig. Es gibt keinen Vertrag, von dem du " +
                    "zurücktreten müsstest. Wenn du dein Konto loswerden willst, lösche " +
                    "es im Konto-Bereich.",
            ),
            LegalBlock.Faq(
                "Ich habe ein Abo und will einfach aufhören zu zahlen.",
                "Dann ist die Kündigung der richtige Weg: auf flexr.social im " +
                    "Konto-Bereich über „Abo verwalten / kündigen“, bei einem In-App-Kauf " +
                    "in der Abo-Verwaltung des App Store bzw. des Play Store. Der Zugang " +
                    "bleibt bis zum Ende der bezahlten Periode aktiv. Willst du dagegen " +
                    "Geld zurück und ist der Abschluss keine 14 Tage her, ist der " +
                    "Rücktritt hier richtig.",
            ),
            LegalBlock.Faq(
                "Bekomme ich mein Geld vollständig zurück?",
                "Bei einem Rücktritt binnen 14 Tagen erstatten wir das Entgelt. Hast du " +
                    "verlangt, dass die Leistung sofort beginnt, dürfen wir den Anteil " +
                    "einbehalten, der auf die bis zu deiner Erklärung tatsächlich " +
                    "genutzte Zeit entfällt. Bei 10 € im Monat sind das rund 33 Cent pro " +
                    "Tag.",
            ),
            LegalBlock.Faq(
                "Wie schnell bekomme ich eine Bestätigung?",
                "Unmittelbar — die Bestätigungsmail wird ausgelöst, sobald du oben " +
                    "bestätigst. Kommt sie nicht an, sieh im Spam-Ordner nach und schreib " +
                    "uns zur Sicherheit an flexr.social@proton.me. Deine Erklärung ist " +
                    "mit dem Absenden wirksam, unabhängig von der Zustellung der Mail.",
            ),
        ),
    )

    // Sicherheitstipps. Inhaltsgleich mit flexr.social/sicherheit.html.
    private val sicherheit = LegalPage(
        document = LegalDocument.SICHERHEIT,
        intro = "Worauf du beim Daten achten solltest — und was wir im Hintergrund tun.",
        blocks = listOf(
            LegalBlock.Heading("1. Vor dem ersten Treffen"),
            LegalBlock.Bullets(
                listOf(
                    "Bleib bis dahin im Chat. Es gibt keinen guten Grund, sofort auf " +
                        "WhatsApp, Telegram oder Instagram wechseln zu müssen. Wer darauf " +
                        "drängt, will meist raus aus einem Bereich, in dem du melden und " +
                        "blockieren kannst.",
                    "Sieh dir das Profil genau an: nur ein Foto, auffällig professionelle " +
                        "Aufnahmen, keine Angaben zum Studio — das muss nichts heißen, ist " +
                        "aber ein Grund, genauer hinzusehen. Der Verifizierungshaken " +
                        "bedeutet, dass wir ein live aufgenommenes Selfie mit den Profilfotos " +
                        "verglichen haben.",
                    "Telefoniert oder macht einen Videocall, bevor ihr euch trefft.",
                    "Sag jemandem Bescheid, wen du triffst, wo und wie lange.",
                ),
            ),
            LegalBlock.Heading("2. Beim Treffen"),
            LegalBlock.Bullets(
                listOf(
                    "Trefft euch öffentlich — im Studio, im Café, im Park. Nicht bei dir " +
                        "oder bei der anderen Person zuhause.",
                    "Komm und geh selbstständig. Lass dich beim ersten Mal nicht abholen " +
                        "und gib deine Adresse noch nicht heraus.",
                    "Behalte Getränk und Handy bei dir und achte auf einen geladenen Akku.",
                    "Trink in Maßen — du willst klar entscheiden können, wie der Abend " +
                        "weitergeht.",
                    "Geh, wenn es sich falsch anfühlt. Du schuldest niemandem eine Erklärung.",
                ),
            ),
            LegalBlock.Heading("3. Betrugsmaschen erkennen"),
            LegalBlock.Note(
                "Jede Bitte um Geld, Gutscheine, Paysafe-Codes oder Krypto ist ein " +
                    "Betrugsversuch — auch die rührendste Notlage, auch nach Wochen Chat.",
            ),
            LegalBlock.Bullets(
                listOf(
                    "Anlagetipps: „Ich zeig dir, wie ich mit Trading verdiene“ ist die " +
                        "häufigste Masche auf Dating-Plattformen.",
                    "Zu schnell, zu viel: Liebeserklärungen nach drei Tagen, ständige " +
                        "Erreichbarkeitsforderungen, Eifersucht vor dem ersten Treffen.",
                    "Nie erreichbar: Videocalls scheitern immer, Treffen platzen " +
                        "kurzfristig, die Person arbeitet „auf einer Bohrinsel“ oder „im " +
                        "Auslandseinsatz“.",
                    "Intime Aufnahmen: Wer schnell Nacktbilder will, will sie manchmal, " +
                        "um dich damit zu erpressen (Sextortion).",
                    "Links: Wir entfernen Links und E-Mail-Adressen automatisch aus " +
                        "Nachrichten. Umgeht jemand das mit „Punkt“ statt „.“, ist das ein " +
                        "deutliches Signal.",
                ),
            ),
            LegalBlock.Paragraph(
                "Wenn du erpresst wirst: nicht zahlen — Zahlungen führen praktisch immer " +
                    "zu weiteren Forderungen. Kontakt abbrechen, blockieren, melden. " +
                    "Screenshots von Profil, Chat und Zahlungsaufforderung sichern und " +
                    "Anzeige bei der nächsten Polizeidienststelle erstatten.",
            ),
            LegalBlock.Heading("4. Melden und Blockieren"),
            LegalBlock.Bullets(
                listOf(
                    "Blockieren wirkt sofort und beidseitig: Das Match verschwindet, " +
                        "Nachrichten sind nicht mehr möglich, ihr seht euch nicht mehr im " +
                        "Deck.",
                    "Melden geht in jedem Profil und in jedem Chat. Du bekommst ein " +
                        "Aktenzeichen, wir prüfen binnen 72 Stunden — bei Gefahr für eine " +
                        "Person sofort — und du siehst das Ergebnis unter „Meine Meldungen“.",
                    "Ohne Konto erreichst du uns unter flexr.social@proton.me, etwa wenn " +
                        "deine Fotos hier ohne dein Wissen verwendet werden.",
                ),
            ),
            LegalBlock.Heading("5. Was wir tun"),
            LegalBlock.Bullets(
                listOf(
                    "Jedes Foto wird von einem Menschen geprüft, bevor es jemand zu sehen " +
                        "bekommt.",
                    "Profiltexte mit Links, Telefonnummern oder Scam-Begriffen werden gar " +
                        "nicht erst veröffentlicht.",
                    "In Nachrichten machen wir Links und E-Mail-Adressen unkenntlich und " +
                        "legen auffällige Nachrichten der Moderation vor.",
                    "Mindestalter 18, serverseitig aus dem Geburtsdatum geprüft.",
                    "Verifizierung über ein live aufgenommenes Selfie.",
                ),
            ),
            LegalBlock.Heading("6. Im Notfall"),
            LegalBlock.Note("Bei akuter Gefahr: Euronotruf 112, Polizei in Österreich 133, in Deutschland 110."),
            LegalBlock.KeyValues(
                listOf(
                    "Opfer-Notruf" to "0800 112 112 (rund um die Uhr, kostenlos)",
                    "Frauenhelpline gegen Gewalt" to "0800 222 555",
                    "Männerinfo" to "0800 400 777",
                    "Rat auf Draht" to "147 (für junge Menschen)",
                ),
            ),
            LegalBlock.Paragraph(
                "Wenn dir hier auf FLEXR etwas zugestoßen ist, melde es uns zusätzlich " +
                    "unter flexr.social@proton.me. Wir sichern die Daten zu deinem Fall, " +
                    "damit sie für eine Anzeige verfügbar bleiben.",
            ),
        ),
    )

    // Acceptable Use Policy. Inhaltsgleich mit
    // flexr.social/nutzungsrichtlinien.html — beide Fassungen zusammen pflegen.
    private val nutzungsrichtlinien = LegalPage(
        document = LegalDocument.NUTZUNGSRICHTLINIEN,
        intro = "Verbindliche Verhaltens- und Inhaltsregeln für alle Nutzer von FLEXR. Stand: 3. November 2026. Diese Fassung ist gekürzt; maßgeblich ist der vollständige Text unter flexr.social/nutzungsrichtlinien.html.",
        blocks = listOf(
            LegalBlock.Heading("1. Geltung"),
            LegalBlock.Paragraph(
                "Diese Nutzungsrichtlinien gelten für jede Nutzung von FLEXR, betrieben " +
                    "von Julian Pachernegg, Einzelunternehmer, Johann-Schrey-Weg 260, 8232 " +
                    "Grafendorf. Sie ergänzen die AGB und sind Bestandteil des " +
                    "Nutzungsvertrags. Ein Verstoß berechtigt uns zur Sperre oder Löschung " +
                    "des Kontos, unabhängig von einer bestehenden Zahlungsverpflichtung.",
            ),
            LegalBlock.Heading("2. Grundregeln"),
            LegalBlock.Bullets(
                listOf(
                    "FLEXR ist ausschließlich für Personen ab 18 Jahren. Das Geburtsdatum " +
                        "wird bei der Registrierung serverseitig geprüft; Konten unter 18 " +
                        "Jahren werden technisch nicht angelegt.",
                    "Ein Konto pro Person. Konten dürfen nicht geteilt, verkauft, " +
                        "vermietet oder für Dritte betrieben werden.",
                    "Alle Angaben im Profil müssen der Wahrheit entsprechen und die " +
                        "eigene Person betreffen.",
                    "Jedes hochgeladene Foto muss die anmeldende Person selbst zeigen. " +
                        "Fotos Dritter, Prominenter, aus dem Internet oder von Minderjährigen " +
                        "sind unzulässig.",
                    "FLEXR ist eine Kontaktplattform, kein Marktplatz. Kommerzielle " +
                        "Angebote, Werbung, Anwerbung und Vermittlung jeder Art sind " +
                        "untersagt.",
                ),
            ),
            LegalBlock.Heading("3. Verbotene Inhalte und Verhaltensweisen"),
            LegalBlock.Bullets(
                listOf(
                    "Menschenhandel, Zwangsprostitution, sexuelle Ausbeutung sowie jede " +
                        "Form der Anwerbung dafür (Abschnitt 4).",
                    "Alle sonstigen strafbaren Handlungen, insbesondere Betrug, " +
                        "Erpressung, Sextortion, Drogen- und Waffenhandel, Geldwäsche " +
                        "(Abschnitt 5).",
                    "Identitätsmissbrauch, Fake-Profile, Auftreten im Namen einer anderen " +
                        "realen oder juristischen Person (Abschnitt 6).",
                    "Darstellungen sexuellen Kindesmissbrauchs (CSAM) und jede " +
                        "Sexualisierung Minderjähriger (Abschnitt 7).",
                    "Belästigung, Stalking, Drohungen, Hassrede, Diskriminierung.",
                    "Weitergabe fremder personenbezogener Daten oder von Chatinhalten " +
                        "Dritter ohne deren Einwilligung.",
                    "Unaufgeforderte sexuell explizite Bilder.",
                    "Kommerzielle Werbung, Spam, Weiterleitung auf externe Bezahl-, Cam-, " +
                        "Krypto- oder Investmentangebote.",
                    "Automatisierter Zugriff (Bots, Scraper) sowie Umgehung von Sperren, " +
                        "etwa durch Neuanmeldung nach einem Ausschluss.",
                ),
            ),
            LegalBlock.Heading("4. Protokoll: Menschenhandel und sexuelle Ausbeutung"),
            LegalBlock.Note("Nulltoleranz — bei Verdacht wird ohne Abstufung sofort gesperrt."),
            LegalBlock.Bullets(
                listOf(
                    "Verboten: das Anbieten, Bewerben, Vermitteln oder Nachfragen " +
                        "sexueller Handlungen gegen Geld oder geldwerte Leistungen.",
                    "Verboten: das Anwerben von Personen für Prostitution, Cam-Angebote, " +
                        "Escort-, Sugar- oder Modelagenturen, auch als vorgebliches " +
                        "Jobangebot.",
                    "Verboten: das Betreiben eines Profils für oder unter der Kontrolle " +
                        "einer anderen Person (Betreuer, Manager, Agentur).",
                    "Verboten: jede Kommunikation, die auf Zwang, Schuldknechtschaft, " +
                        "Einbehalten von Ausweisdokumenten, Isolation oder Transport zum " +
                        "Zweck der Ausbeutung hindeutet.",
                ),
            ),
            LegalBlock.Paragraph(
                "Erkennung: Öffentliche Profiltexte werden serverseitig geprüft — Bios " +
                    "mit Links, Telefonnummern oder einschlägigen Begriffen werden beim " +
                    "Speichern abgewiesen und gar nicht erst veröffentlicht. Chatnachrichten " +
                    "mit denselben Signalen werden zugestellt, aber mit Grund markiert und " +
                    "der Moderation vorgelegt; externe Links und E-Mail-Adressen werden dem " +
                    "Empfänger gegenüber automatisch unkenntlich gemacht. Jedes Foto wird vor " +
                    "Veröffentlichung von einem Menschen freigegeben; Agentur- oder " +
                    "Studioaufnahmen mit Werbecharakter werden abgelehnt. Dazu kommen " +
                    "Meldungen aus Profil und Chat.",
            ),
            LegalBlock.Lettered(
                listOf(
                    "Sofortmaßnahme innerhalb von 24 Stunden nach Kenntnis: Konto " +
                        "gesperrt, Profil nicht mehr sichtbar, laufende Chats unterbunden.",
                    "Beweissicherung: Profil, Fotos, Chatverlauf und Zeitstempel werden " +
                        "vor der Löschroutine gesichert.",
                    "Manuelle Bewertung durch den Betreiber anhand des gesicherten Materials.",
                    "Bei erhärtetem Verdacht: Anzeige bei der zuständigen " +
                        "österreichischen Strafverfolgungsbehörde (Bundeskriminalamt, " +
                        "Zentralstelle zur Bekämpfung der Schlepperkriminalität und des " +
                        "Menschenhandels) und endgültige Löschung des Kontos.",
                    "Bei akuter Gefahr für eine Person: unverzüglich Polizeinotruf " +
                        "(Österreich 133, Deutschland 110, EU-weit 112).",
                    "Betroffene werden auf Hilfsangebote hingewiesen, in Österreich " +
                        "insbesondere LEFÖ-IBF und den Opfer-Notruf 0800 112 112, in " +
                        "Deutschland das Hilfetelefon 116 016 und den Weißen Ring 116 006.",
                ),
            ),
            LegalBlock.Heading("5. Protokoll: Illegale Handlungen"),
            LegalBlock.Bullets(
                listOf(
                    "Verboten: Betrug jeder Art, insbesondere Romance Scam, " +
                        "Vorschussbetrug, angebliche Notlagen mit Geldforderung, gefälschte " +
                        "Investment- und Krypto-Angebote, Weiterleitung auf Phishing-Seiten.",
                    "Verboten: Erpressung und Sextortion, also das Androhen der " +
                        "Veröffentlichung intimer Aufnahmen.",
                    "Verboten: Handel mit Betäubungsmitteln, Waffen, gestohlenen Daten " +
                        "oder gefälschten Dokumenten.",
                    "Verboten: Geldwäsche, Weiterleitung von Zahlungen für Dritte, " +
                        "Missbrauch der Plattform zur Anbahnung von Finanztransaktionen.",
                    "Verboten: Zahlungsbetrug gegenüber FLEXR, insbesondere die Nutzung " +
                        "fremder oder gestohlener Zahlungsmittel.",
                ),
            ),
            LegalBlock.Paragraph(
                "Erkennung: serverseitige Scam-Begriffsprüfung in Bios (harte Ablehnung) " +
                    "und in Chatnachrichten (Markierung zur Prüfung), automatische Entfernung " +
                    "externer Links und E-Mail-Adressen aus zugestellten Nachrichten, " +
                    "Blocklist für Wegwerf-E-Mail-Adressen bei der Registrierung, " +
                    "Ratenbegrenzung auf allen sicherheitsrelevanten Endpunkten. Die " +
                    "Zahlungsabwicklung läuft ausschließlich über Stripe; FLEXR verarbeitet " +
                    "und speichert keine Kartendaten.",
            ),
            LegalBlock.Lettered(
                listOf(
                    "Meldung oder Systemmarkierung erreicht die Prüfliste der Moderation.",
                    "Sichtung binnen 72 Stunden, bei Gefahr im Verzug unverzüglich.",
                    "Abgestufte Maßnahme: befristete Chat-Sperre bei einmaligem, " +
                        "leichterem Verstoß — sofortige Kontosperre bei Betrugs-, " +
                        "Erpressungs- oder Handelsversuchen.",
                    "Beweissicherung und Anzeige bei der Kriminalpolizei, wenn ein " +
                        "Anfangsverdacht auf eine gerichtlich strafbare Handlung besteht.",
                    "Geschädigte erhalten auf Anfrage die zu ihrem Fall gehörenden Daten " +
                        "für eine eigene Anzeige, soweit datenschutzrechtlich zulässig.",
                ),
            ),
            LegalBlock.Heading("6. Protokoll: Identitätsmissbrauch und Fake-Profile"),
            LegalBlock.Bullets(
                listOf(
                    "Verboten: das Auftreten unter dem Namen, mit den Fotos oder mit der " +
                        "Identität einer anderen realen Person, eines Unternehmens oder einer " +
                        "Behörde.",
                    "Verboten: die Verwendung fremder, generierter oder aus dem Internet " +
                        "entnommener Fotos.",
                    "Verboten: falsche Angaben zu Alter, Geschlecht, Wohnort oder Studio, " +
                        "soweit sie zur Täuschung anderer Nutzer dienen.",
                    "Verboten: das Anlegen von Zweit- oder Ersatzkonten, insbesondere " +
                        "nach einer Sperre.",
                ),
            ),
            LegalBlock.Paragraph(
                "Vorbeugend: Ohne mindestens ein freigegebenes Foto ist ein Profil für " +
                    "andere nicht sichtbar. Jedes hochgeladene Foto steht zunächst auf " +
                    "ausstehend und wird erst nach menschlicher Prüfung ausgeliefert. Bei der " +
                    "Alters- und Identitätsprüfung verlangt der Server ein Selfie, das live " +
                    "über die Kamera entsteht — ein vorhandenes Bild aus der Galerie lässt " +
                    "sich dafür nicht auswählen; dazu kommt der Abgleich mit einem " +
                    "vorgelegten amtlichen Lichtbildausweis. Nach der Prüfung werden Selfie " +
                    "und Ausweisaufnahmen gelöscht. Dazu kommen die E-Mail-Eindeutigkeit je " +
                    "Konto und die Sperrliste für Wegwerf-Adressen.",
            ),
            LegalBlock.Lettered(
                listOf(
                    "Meldung über die Melden-Funktion oder per E-Mail an " +
                        "flexr.social@proton.me — auch von Betroffenen ohne eigenes Konto.",
                    "Prüfung binnen 72 Stunden. Beanstandete Fotos werden für die Dauer " +
                        "der Prüfung aus der Auslieferung genommen.",
                    "Bei begründetem Verdacht fordern wir eine Foto-Verifizierung nach " +
                        "dem oben beschriebenen Verfahren an.",
                    "Wird sie nicht binnen sieben Tagen erbracht oder besteht sie die " +
                        "Prüfung nicht, werden die Fotos entfernt und das Konto gesperrt.",
                    "Bei gewerbsmäßigem oder wiederholtem Identitätsmissbrauch folgen " +
                        "endgültige Löschung und, bei Anhaltspunkten für Betrug, eine " +
                        "Anzeige.",
                ),
            ),
            LegalBlock.Heading("7. Protokoll: Schutz Minderjähriger und CSAM"),
            LegalBlock.Paragraph(
                "Zusammengefasst samt Ansprechpartner unter „Kinderschutz“ (Rechtliches) " +
                    "und auf flexr.social/kinderschutz.html.",
            ),
            LegalBlock.Note(
                "Nulltoleranz — Meldungen zu diesem Bereich haben unbedingten Vorrang vor " +
                    "allen anderen Vorgängen.",
            ),
            LegalBlock.Bullets(
                listOf(
                    "Verboten: jede Darstellung sexuellen Kindesmissbrauchs (CSAM) in " +
                        "Profilfotos, Chatnachrichten oder Profiltexten.",
                    "Verboten: jede Sexualisierung von Minderjährigen, auch in Text-, " +
                        "Zeichnungs-, Comic- oder KI-generierter Form.",
                    "Verboten: das Anbahnen sexueller Kontakte zu Minderjährigen " +
                        "(Grooming) sowie das Erfragen oder Anbieten entsprechender Inhalte.",
                    "Verboten: die Nutzung der Plattform durch Personen unter 18 Jahren.",
                    "Verboten: das Hochladen von Fotos, auf denen Minderjährige erkennbar " +
                        "abgebildet sind — auch als Beiwerk oder Familienfoto.",
                ),
            ),
            LegalBlock.Paragraph(
                "Vorbeugend: Die Registrierung verlangt ein Geburtsdatum; der Server " +
                    "weist jeden Wert unter 18 Jahren ab, und das Alter wird laufend aus dem " +
                    "Geburtsdatum berechnet statt als frei änderbare Zahl geführt. Vor der " +
                    "Freischaltung des Kontos prüft ein Mensch zusätzlich einen vorgelegten " +
                    "amtlichen Lichtbildausweis gegen die Angabe bei der Registrierung. Kein " +
                    "Foto wird ohne manuelle Freigabe ausgeliefert; bei Zweifeln an der " +
                    "Volljährigkeit der abgebildeten Person wird im Zweifel gegen die " +
                    "Freigabe entschieden und das Konto geprüft. Der Chat überträgt " +
                    "ausschließlich Text — die Verbreitung von Bildmaterial über die " +
                    "Plattform ist damit auf den vorab moderierten Profilbereich beschränkt.",
            ),
            LegalBlock.Lettered(
                listOf(
                    "Sofortige Entfernung des Inhalts aus der Auslieferung und sofortige " +
                        "Sperre des Kontos — ohne vorherige Anhörung, ohne Wartefrist.",
                    "Beweissicherung: Das Material wird gegen automatische Löschung " +
                        "gesperrt, der Zugriff auf den Betreiber beschränkt und " +
                        "ausschließlich zur Weitergabe an die Strafverfolgung aufbewahrt. Es " +
                        "wird nicht weiter angesehen, kopiert oder verbreitet.",
                    "Meldung binnen 24 Stunden nach Kenntnis an das Bundeskriminalamt, " +
                        "Meldestelle für Kinderpornografie und Kindersextourismus, und " +
                        "Anzeige bei der Kriminalpolizei. Bei akuter Gefahr für ein Kind " +
                        "zusätzlich sofort Polizeinotruf (112, in Österreich 133, in " +
                        "Deutschland 110).",
                    "Endgültige Löschung des Kontos; ein erneuter Zugang wird dauerhaft " +
                        "verweigert.",
                    "Bei einem Konto, das eine minderjährige Person betreibt: Sperre und " +
                        "Löschung; die Daten werden nur so lange aufbewahrt, wie es zur " +
                        "Erfüllung einer behördlichen Anordnung erforderlich ist.",
                ),
            ),
            LegalBlock.Paragraph(
                "Meldungen zu diesem Bereich bitte mit dem Betreff CSAM an " +
                    "flexr.social@proton.me. Bitte fügen Sie keine Bilddateien an, sondern " +
                    "nur Profil-Links, Namen und Zeitpunkte.",
            ),
            LegalBlock.Heading("8. Durchsetzung"),
            LegalBlock.Table(
                headers = listOf("Maßnahme", "Wirkung", "Anlass"),
                rows = listOf(
                    listOf(
                        "Inhalt abgelehnt",
                        "Bio oder Foto wird nicht veröffentlicht",
                        "Regelverstoß im Inhalt, ohne Täuschungsabsicht",
                    ),
                    listOf(
                        "Befristete Chat-Sperre",
                        "Lesen möglich, Senden gesperrt",
                        "Belästigung, Spam, erster leichterer Verstoß",
                    ),
                    listOf(
                        "Kontosperre",
                        "Kein Zugang, Profil unsichtbar",
                        "Wiederholung, Betrug, Identitätsmissbrauch",
                    ),
                    listOf(
                        "Endgültige Löschung",
                        "Konto und Inhalte entfernt, Zugang dauerhaft verweigert",
                        "Menschenhandel, CSAM, schwere Straftaten",
                    ),
                ),
            ),
            LegalBlock.Paragraph(
                "Die Maßnahme richtet sich nach Schwere, Vorsatz und Wiederholung. In den " +
                    "Fällen der Abschnitte 4 und 7 entfällt die Abstufung: Es wird sofort " +
                    "gesperrt.",
            ),
            LegalBlock.Heading("9. Melden, Entscheidung und Beschwerde"),
            LegalBlock.Paragraph(
                "Das Meldeverfahren ist auf Art. 16 der Verordnung (EU) 2022/2065 (DSA) " +
                    "ausgelegt: Melden geht elektronisch, jede Meldung wird bestätigt, und " +
                    "der Melder erfährt, was daraus geworden ist.",
            ),
            LegalBlock.Bullets(
                listOf(
                    "In der App: Melden- und Blockieren-Funktion in jedem Profil und in " +
                        "jedem Chat. Blockieren wirkt sofort und beidseitig.",
                    "Per E-Mail: flexr.social@proton.me, auch ohne eigenes Konto — etwa " +
                        "wenn die eigene Identität hier missbraucht wird.",
                ),
            ),
            LegalBlock.Lettered(
                listOf(
                    "Empfangsbestätigung sofort: Jede Meldung bekommt beim Absenden ein " +
                        "Aktenzeichen, das dir angezeigt wird.",
                    "Prüfung binnen 72 Stunden — bei Gefahr im Verzug sowie in den Fällen " +
                        "der Abschnitte 4 und 7 unverzüglich, spätestens binnen 24 Stunden. " +
                        "Es prüft ein Mensch; kein Automatismus entscheidet über eine Sperre.",
                    "Entscheidung mit Begründung: Unter „Meine Meldungen“ im " +
                        "Konto-Bereich steht zu jeder Meldung, ob wir eingeschritten sind " +
                        "oder keinen Verstoß feststellen konnten — samt Begründung im " +
                        "Wortlaut.",
                    "Widerspruch: Wer mit der Entscheidung nicht einverstanden ist, kann " +
                        "ihr formlos per E-Mail widersprechen. Wir prüfen erneut und " +
                        "antworten begründet.",
                ),
            ),
            LegalBlock.Paragraph(
                "Wenn wir gegen dein Konto vorgehen, bekommst du nach Art. 17 DSA eine " +
                    "Begründung: bei einer befristeten Chat-Sperre im Chat, bei einer " +
                    "Kontosperre beim Anmeldeversuch. Beides nennt Grund, Dauer und den Weg " +
                    "zum Widerspruch. Der Rechtsweg bleibt unberührt; ebenso die Möglichkeit, " +
                    "sich an den österreichischen Koordinator für digitale Dienste " +
                    "(KommAustria/RTR) oder an den des eigenen Wohnsitzstaates zu wenden, " +
                    "in Deutschland die Bundesnetzagentur.",
            ),
            LegalBlock.Heading("10. Kontakt und Kontaktstellen"),
            LegalBlock.Paragraph(
                "Julian Pachernegg, Einzelunternehmer, Johann-Schrey-Weg 260, 8232 " +
                    "Grafendorf, Österreich. E-Mail: flexr.social@proton.me. Dieselbe Adresse " +
                    "ist die zentrale Kontaktstelle für Nutzer (Art. 12 DSA) und für Behörden " +
                    "(Art. 11 DSA), elektronisch erreichbar auf Deutsch und Englisch. FLEXR " +
                    "ist ein Kleinstunternehmen und daher nach Art. 19 DSA von den " +
                    "zusätzlichen Pflichten für Online-Plattformen ausgenommen; die Pflichten " +
                    "für Hostingdienste erfüllen wir wie oben beschrieben.",
            ),
        ),
    )

    // Kinderschutz-Standards (CSAE), seit 22.10.2026 fuer Google Play. Gekuerzt
    // aus flexr.social/kinderschutz.html — beide Fassungen zusammen pflegen.
    private val kinderschutz = LegalPage(
        document = LegalDocument.KINDERSCHUTZ,
        intro = "Standards gegen sexuellen Kindesmissbrauch und sexuelle Ausbeutung von Kindern (CSAE) für FLEXR – Gym Dating Österreich. Stand: 3. November 2026. Diese Fassung ist gekürzt; maßgeblich ist der vollständige Text unter flexr.social/kinderschutz.html.",
        blocks = listOf(
            LegalBlock.Heading("1. Geltungsbereich"),
            LegalBlock.Paragraph(
                "Diese Standards gelten für FLEXR – Gym Dating Österreich: die Android-App " +
                    "(bei Google Play, Entwicklername flexr.social), die iOS-App und die " +
                    "Web-App unter flexr.social. Betreiber ist Julian Pachernegg, " +
                    "Einzelunternehmer, Johann-Schrey-Weg 260, 8232 Grafendorf, Österreich. " +
                    "FLEXR ist ausschließlich für Erwachsene ab 18 Jahren. Die Standards " +
                    "ergänzen die Nutzungsrichtlinien (Abschnitt 7) und die AGB.",
            ),
            LegalBlock.Heading("2. Verbot von CSAE — Nulltoleranz"),
            LegalBlock.Note(
                "FLEXR verbietet sexuellen Kindesmissbrauch und die sexuelle Ausbeutung " +
                    "von Kindern (CSAE) in jeder Form.",
            ),
            LegalBlock.Bullets(
                listOf(
                    "Jede Darstellung sexuellen Kindesmissbrauchs (CSAM) in Profilfotos, " +
                        "Chatnachrichten oder Profiltexten — einschließlich des Teilens, " +
                        "Anforderns, Anbietens oder Verlinkens solcher Inhalte.",
                    "Jede Sexualisierung von Minderjährigen, auch in Text-, Zeichnungs-, " +
                        "Comic- oder KI-generierter Form.",
                    "Das Anbahnen sexueller Kontakte zu Minderjährigen (Grooming) sowie " +
                        "das Erfragen oder Anbieten entsprechender Inhalte.",
                    "Das Erpressen oder Nötigen Minderjähriger zu sexuellen Inhalten " +
                        "(Sextortion) und jede Form des Menschenhandels mit Minderjährigen.",
                    "Die Nutzung der Plattform durch Personen unter 18 Jahren.",
                    "Fotos, auf denen Minderjährige erkennbar abgebildet sind — auch als " +
                        "Beiwerk oder Familienfoto.",
                ),
            ),
            LegalBlock.Paragraph(
                "Ein Verstoß führt zur sofortigen Sperre und endgültigen Löschung des " +
                    "Kontos und wird den Strafverfolgungsbehörden gemeldet.",
            ),
            LegalBlock.Heading("3. Vorbeugende Maßnahmen"),
            LegalBlock.Bullets(
                listOf(
                    "Altersgrenze: Der Server weist jedes Geburtsdatum unter 18 Jahren ab; " +
                        "vor der Freischaltung prüft ein Mensch das Alter anhand eines " +
                        "amtlichen Lichtbildausweises und eines Live-Selfies.",
                    "Kein Foto wird ohne manuelle Freigabe an andere ausgeliefert; bei " +
                        "Zweifeln an der Volljährigkeit wird es abgelehnt und das Konto geprüft.",
                    "Der Chat überträgt ausschließlich Text.",
                    "Zulässig sind nur Fotos, die die anmeldende Person selbst zeigen.",
                ),
            ),
            LegalBlock.Heading("4. Melden"),
            LegalBlock.Bullets(
                listOf(
                    "In der App: Knopf „Melden“ an jedem Profil und in jedem Chat. Stand " +
                        "und Ergebnis stehen unter „Meine Meldungen“ im Konto.",
                    "Ohne Konto: über das Formular flexr.social/meldung.html.",
                    "Per E-Mail mit dem Betreff „CSAM“ an flexr.social@proton.me — bitte " +
                        "keine Bilddateien anhängen, nur Profil-Links, Namen und Zeitpunkte.",
                    "Bei akuter Gefahr für ein Kind: sofort Polizeinotruf (112, in Österreich 133, in Deutschland 110).",
                ),
            ),
            LegalBlock.Heading("5. Umgang mit CSAM und minderjährigen Konten"),
            LegalBlock.Lettered(
                listOf(
                    "Unbedingter Vorrang vor allen anderen Vorgängen in der Prüfliste.",
                    "Sofortige Entfernung des Inhalts und sofortige Sperre des Kontos — " +
                        "ohne vorherige Anhörung, ohne Wartefrist.",
                    "Beweissicherung: gegen automatische Löschung gesperrt, nur zur " +
                        "Weitergabe an die Strafverfolgung aufbewahrt.",
                    "Meldung binnen 24 Stunden an das Bundeskriminalamt (Meldestelle für " +
                        "Kinderpornografie und Kindersextourismus) und Anzeige bei der " +
                        "Kriminalpolizei.",
                    "Endgültige Löschung des Kontos; ein erneuter Zugang wird dauerhaft " +
                        "verweigert. Konten Minderjähriger werden gesperrt und gelöscht.",
                ),
            ),
            LegalBlock.Heading("6. Gesetze"),
            LegalBlock.Paragraph(
                "FLEXR hält die Gesetze zum Schutz von Kindern ein, insbesondere das " +
                    "österreichische Strafrecht und die Verordnung (EU) 2022/2065 (DSA), " +
                    "einschließlich der Meldung des Verdachts auf Straftaten nach Art. 18 DSA.",
            ),
            LegalBlock.Heading("7. Ansprechpartner für Kinderschutz"),
            LegalBlock.KeyValues(
                listOf(
                    "Name" to "Julian Pachernegg, Betreiber von FLEXR – Gym Dating Österreich",
                    "E-Mail" to "flexr.social@proton.me (Betreff „CSAM“ oder „Kinderschutz“)",
                ),
            ),
        ),
    )

    // Law Enforcement Guidelines. Inhaltsgleich mit
    // flexr.social/strafverfolgung.html — beide Fassungen zusammen pflegen.
    private val strafverfolgung = LegalPage(
        document = LegalDocument.STRAFVERFOLGUNG,
        intro = "Verfahren für behördliche Auskunfts-, Sicherungs- und Notfallersuchen. Stand: 19. August 2026. Diese Fassung ist gekürzt; maßgeblich ist der vollständige Text unter flexr.social/strafverfolgung.html.",
        blocks = listOf(
            LegalBlock.Heading("1. Wer wir sind"),
            LegalBlock.Paragraph(
                "Verantwortlich für FLEXR ist Julian Pachernegg, Einzelunternehmer, " +
                    "Johann-Schrey-Weg 260, 8232 Grafendorf, Österreich. Der Dienst wird aus " +
                    "Österreich betrieben; es gilt österreichisches Recht. FLEXR ist ein " +
                    "Einzelunternehmen ohne eigene Rechtsabteilung — Anfragen bearbeitet der " +
                    "Betreiber persönlich.",
            ),
            LegalBlock.Heading("2. Zustellung von Anfragen"),
            LegalBlock.Paragraph(
                "Behördliche Ersuchen an flexr.social@proton.me, Betreff Behördenanfrage, " +
                    "bei Gefahr im Verzug NOTFALL — Behördenanfrage. Postalisch an die oben " +
                    "genannte Anschrift. Ersuchen sind auf Behördenpapier einzureichen; wir " +
                    "antworten ausschließlich an eine dienstliche Adresse der ersuchenden " +
                    "Behörde. Anfragen von Privatpersonen, Anwaltskanzleien oder Detekteien " +
                    "werden über dieses Verfahren nicht beantwortet.",
            ),
            LegalBlock.Heading("3. Erforderliche Angaben"),
            LegalBlock.Bullets(
                listOf(
                    "Ersuchende Behörde, Aktenzeichen, Name und dienstliche Kontaktdaten " +
                        "der sachbearbeitenden Person.",
                    "Rechtsgrundlage und, soweit erforderlich, gerichtliche Bewilligung " +
                        "bzw. staatsanwaltschaftliche Anordnung.",
                    "Möglichst genaue Bezeichnung der betroffenen Person: E-Mail-Adresse " +
                        "des Kontos, Profilname oder Konto-ID.",
                    "Präzise Bezeichnung der angeforderten Daten und des Zeitraums.",
                    "Frist, bis zu der die Auskunft benötigt wird.",
                ),
            ),
            LegalBlock.Heading("4. Rechtsgrundlage"),
            LegalBlock.Bullets(
                listOf(
                    "Österreichische Behörden: auf Grundlage der Strafprozessordnung, " +
                        "insbesondere auf staatsanwaltschaftliche Anordnung bzw. gerichtliche " +
                        "Bewilligung, sowie sonstiger gesetzlicher Auskunftspflichten.",
                    "Behörden anderer EU-Mitgliedstaaten: über die justizielle " +
                        "Zusammenarbeit, insbesondere die Europäische Ermittlungsanordnung, " +
                        "sowie die europäische Herausgabeanordnung (Verordnung (EU) " +
                        "2023/1543), sobald anwendbar.",
                    "Behörden aus Drittstaaten: über den Rechtshilfeweg (MLAT) unter " +
                        "Einbindung der österreichischen Justizbehörden.",
                    "Freiwillige Auskünfte über die gesetzlichen Pflichten hinaus " +
                        "erteilen wir nicht — ausgenommen Notfälle nach Abschnitt 6.",
                ),
            ),
            LegalBlock.Heading("5. Welche Daten überhaupt vorhanden sind"),
            LegalBlock.Paragraph(
                "Wir können nur herausgeben, was tatsächlich gespeichert ist. FLEXR " +
                    "betreibt keine Vorratsdatenspeicherung und protokolliert keine " +
                    "Verbindungsdaten je Nutzerkonto.",
            ),
            LegalBlock.Table(
                headers = listOf("Datenart", "Vorhanden?", "Anmerkung"),
                rows = listOf(
                    listOf(
                        "Bestandsdaten (E-Mail, Name, Geburtsdatum, PLZ/Ort, Geschlecht, " +
                            "Studio, Registrierungszeitpunkt)",
                        "ja",
                        "Selbstangaben; Geburtsdatum und Lichtbild werden vor der " +
                            "Freischaltung manuell sichtgeprüft, der Name nicht gegen ein " +
                            "Register abgeglichen",
                    ),
                    listOf("Profilfotos", "ja", "inkl. Freigabestatus"),
                    listOf(
                        "Verifizierungs-Selfies und Ausweisaufnahmen",
                        "in der Regel nein",
                        "nur während einer offenen Prüfung vorhanden; werden nach der " +
                            "Entscheidung gelöscht",
                    ),
                    listOf(
                        "Chatnachrichten (Inhalt, Zeitstempel, Absender)",
                        "ja",
                        "Klartext in der Datenbank, keine Ende-zu-Ende-Verschlüsselung; " +
                            "Original und bereinigte Fassung liegen getrennt vor",
                    ),
                    listOf(
                        "Matches, Swipes, Blockierungen, Meldungen",
                        "ja",
                        "mit Zeitstempel",
                    ),
                    listOf(
                        "Systemseitig markierte Nachrichten",
                        "ja",
                        "inkl. Markierungsgrund",
                    ),
                    listOf(
                        "IP-Adressen je Konto oder Login",
                        "nein",
                        "nicht kontobezogen gespeichert; kurzlebige Server-Logs können IP " +
                            "und Zeitstempel ohne Kontozuordnung enthalten",
                    ),
                    listOf(
                        "Zahlungs- und Kartendaten",
                        "nein",
                        "ausschließlich bei Stripe; bei uns nur die Stripe-Kennungen des " +
                            "Kontos",
                    ),
                    listOf("Passwörter", "nicht lesbar", "nur als Hash gespeichert"),
                ),
            ),
            LegalBlock.Heading("6. Notfallanfragen"),
            LegalBlock.Note(
                "Bei unmittelbarer Gefahr für Leben oder körperliche Unversehrtheit " +
                    "erteilen wir die zur Abwehr erforderliche Auskunft ohne vorherige " +
                    "gerichtliche Anordnung.",
            ),
            LegalBlock.Bullets(
                listOf(
                    "Betreff: NOTFALL — Behördenanfrage.",
                    "Bitte schildern Sie die konkrete Gefahrenlage und die betroffene Person.",
                    "Bitte begründen Sie, warum die Auskunft zur Abwehr erforderlich und " +
                        "dringlich ist, und benennen Sie die benötigten Daten.",
                    "Bitte geben Sie eine dienstliche Rückrufnummer an.",
                    "Wir bearbeiten Notfallanfragen vorrangig, können als " +
                        "Einzelunternehmen aber keinen Rund-um-die-Uhr-Bereitschaftsdienst " +
                        "zusichern.",
                ),
            ),
            LegalBlock.Heading("7. Sicherungsersuchen"),
            LegalBlock.Lettered(
                listOf(
                    "Ersuchen per E-Mail mit Betreff Sicherung, unter Angabe des Kontos " +
                        "und des Zeitraums.",
                    "Wir sichern die betroffenen Daten und bestätigen dies schriftlich.",
                    "Die Sicherung gilt 90 Tage und wird auf Ersuchen einmalig um 90 Tage " +
                        "verlängert.",
                    "Geht innerhalb dieser Frist keine förmliche Anordnung ein, wird die " +
                        "Sicherung aufgehoben und die reguläre Löschfrist läuft weiter.",
                ),
            ),
            LegalBlock.Heading("8. Aufbewahrung und Löschung"),
            LegalBlock.Bullets(
                listOf(
                    "Gelöschte Konten werden sofort deaktiviert und nach 30 Tagen " +
                        "Karenzzeit endgültig gelöscht, einschließlich der Fotos im " +
                        "Objektspeicher. Danach sind die Daten nicht wiederherstellbar.",
                    "Ein rechtzeitiges Sicherungsersuchen hemmt die endgültige Löschung.",
                    "Zahlungsbezogene Aufzeichnungen unterliegen den gesetzlichen " +
                        "Aufbewahrungspflichten (in der Regel sieben Jahre, § 132 BAO).",
                    "Material zu CSAM-Fällen wird unabhängig davon zur Übergabe an die " +
                        "Strafverfolgung gesichert.",
                ),
            ),
            LegalBlock.Heading("9. Benachrichtigung der betroffenen Person"),
            LegalBlock.Paragraph(
                "Datenschutzrechtlich sind wir grundsätzlich verpflichtet, betroffene " +
                    "Personen zu informieren. Wir sehen davon ab, wenn die Behörde ein " +
                    "gesetzlich vorgesehenes Auskunftsverbot mitteilt, eine gerichtliche " +
                    "Anordnung dies untersagt oder die Benachrichtigung eine Ermittlung " +
                    "gefährden oder eine Person in Gefahr bringen würde. Bitte weisen Sie im " +
                    "Ersuchen ausdrücklich darauf hin.",
            ),
            LegalBlock.Heading("10. Bearbeitung, Form und Kosten"),
            LegalBlock.Bullets(
                listOf(
                    "Eingangsbestätigung in der Regel binnen drei Werktagen, Notfälle " +
                        "vorrangig.",
                    "Auskünfte erteilen wir schriftlich in strukturierter Form (Text oder " +
                        "CSV).",
                    "Für die Bearbeitung stellen wir keine Kosten in Rechnung.",
                    "Wir prüfen jedes Ersuchen auf Zuständigkeit, Rechtsgrundlage und " +
                        "Verhältnismäßigkeit und widersprechen offensichtlich unzulässigen " +
                        "oder unverhältnismäßig weiten Ersuchen.",
                ),
            ),
        ),
    )

    // Kurzfassung von flexr.social/datenschutz.html — bei jeder Änderung dort
    // mitziehen (zuletzt Fassung 2026-10-14: markierte Nachricht nach Auflösen des
    // Matches).
    private val datenschutz = LegalPage(
        document = LegalDocument.DATENSCHUTZ,
        intro = "Wie FLEXR mit deinen Daten umgeht. Stand: 9. November 2026. Diese Fassung ist gekürzt; maßgeblich ist der vollständige Text unter flexr.social/datenschutz.html.",
        blocks = listOf(
            LegalBlock.Heading("1. Verantwortlicher"),
            LegalBlock.Paragraph(
                "Julian Pachernegg, Einzelunternehmer\nJohann-Schrey-Weg 260, 8232 " +
                    "Grafendorf\nE-Mail: flexr.social@proton.me",
            ),
            LegalBlock.Note(
                "Ein gesonderter Datenschutzbeauftragter wurde nicht bestellt; " +
                    "datenschutzrechtliche Anfragen werden von Julian Pachernegg direkt " +
                    "bearbeitet (siehe Kontakt oben).",
            ),
            LegalBlock.Heading("2. Welche Daten wir verarbeiten"),
            LegalBlock.Table(
                headers = listOf("Kategorie", "Beispiele", "Quelle"),
                rows = listOf(
                    listOf("Kontodaten", "E-Mail, Passwort-Hash (bcrypt, nie im Klartext)", "Registrierung"),
                    listOf(
                        "Profildaten",
                        "Name, Geburtsdatum, Stadt, Gym (Studio aus der öffentlichen " +
                            "Liste), Suchradius, Bio",
                        "Registrierung / Profilbearbeitung",
                    ),
                    listOf(
                        "Präferenzdaten (Art. 9 DSGVO)",
                        "Geschlecht, gesuchtes Geschlecht (→ sexuelle Orientierung)",
                        "Registrierung",
                    ),
                    listOf("Fotos", "Profilbilder", "Upload durch Nutzer, gespeichert bei Cloudflare R2"),
                    listOf(
                        "Verifizierungs-Selfie",
                        "Selfie-Aufnahme für die Alters- und Identitätsprüfung",
                        "Live-Aufnahme über die Kamera, temporär bei Cloudflare R2",
                    ),
                    listOf(
                        "Ausweisaufnahmen",
                        "Aufnahme eines amtlichen Lichtbildausweises (Personalausweis, " +
                            "Reisepass oder Führerschein) für die Alters- und " +
                            "Identitätsprüfung",
                        "Upload durch Nutzer, temporär in einem nicht öffentlich " +
                            "abrufbaren Bereich bei Cloudflare R2",
                    ),
                    listOf(
                        "Verifizierungs-Status",
                        "Ergebnis der Prüfung, Prüfgrund aus einer festen Liste, " +
                            "Zeitpunkt der Prüfung und der Freischaltung, Prüfkennung",
                        "Ergebnis der manuellen Prüfung",
                    ),
                    listOf(
                        "Registrierungsversuche unter 18",
                        "Zufällige Geräte-ID und Zeitpunkt — kein Name, keine E-Mail, " +
                            "kein Geburtsdatum",
                        "Registrierungsformular",
                    ),
                    listOf("Nutzungsdaten", "Swipes, Matches, Reports/Blocks", "App-Nutzung"),
                    listOf(
                        "Push-Mitteilungen",
                        "Firebase-Token dieses Geräts; Inhalt einer Mitteilung: Titel " +
                            "und kurzer Text, bei Chatnachrichten Absendername und " +
                            "Nachrichtentext",
                        "Nach dem Anmelden, solange Mitteilungen in der App " +
                            "eingeschaltet sind; gelöscht beim Ausschalten, Abmelden oder " +
                            "wenn Google den Token als ungültig meldet",
                    ),
                    listOf(
                        "Anmeldung nach dem Gerätewechsel",
                        "Öffentlicher Teil eines Wiederherstellungsschlüssels (Restore Key), " +
                            "dessen Kennung, Geräte-ID und Zeitpunkte. Der private Schlüssel " +
                            "bleibt auf dem Gerät und wandert beim Gerätewechsel mit (direkt " +
                            "oder Ende-zu-Ende-verschlüsselt über die Google-Datensicherung); " +
                            "wir erhalten ihn nie. Kein Name, keine E-Mail",
                        "Still nach dem Anmelden; damit du auf einem neuen Gerät, auf das du " +
                            "deine Daten überträgst, ohne erneute Anmeldung eingeloggt bist",
                    ),
                    listOf(
                        "Zahlungsdaten",
                        "Abo-Status, Stripe-Kunden-/Abo-ID (keine Kartendaten bei uns)",
                        "Stripe Checkout",
                    ),
                    listOf(
                        "Technische Daten",
                        "IP-Adresse (Server-Logs), Zeitstempel",
                        "Automatisch beim Zugriff",
                    ),
                ),
            ),
            LegalBlock.Heading("3. Zwecke und Rechtsgrundlagen (Art. 6 DSGVO)"),
            LegalBlock.Bullets(
                listOf(
                    "Vertragserfüllung (Art. 6 Abs. 1 lit. b): Bereitstellung des " +
                        "Matching-Dienstes, Abo-Abwicklung.",
                    "Berechtigtes Interesse (Art. 6 Abs. 1 lit. f): " +
                        "Betrugs-/Missbrauchsprävention, Sicherheit (Report/Block-Funktion).",
                    "Einwilligung (Art. 6 Abs. 1 lit. a i. V. m. Art. 9 Abs. 2 lit. a): " +
                        "Verarbeitung der sexuellen Orientierung über das Präferenzfeld.",
                ),
            ),
            LegalBlock.Heading("3a. Alters- und Identitätsprüfung"),
            LegalBlock.Paragraph(
                "Was geprüft wird. Vor der Freischaltung eines Accounts prüfen wir " +
                    "einmalig, ob der Nutzer mindestens 18 Jahre alt ist und ob die " +
                    "Verifizierung zu seinem Profil gehört. Verarbeitet werden dafür: das " +
                    "Verifizierungs-Selfie, eine temporäre Aufnahme eines amtlichen " +
                    "Lichtbildausweises, das bei der Registrierung angegebene Geburtsdatum " +
                    "sowie der Verifizierungs-Status samt Prüfzeitpunkt.",
            ),
            LegalBlock.Paragraph(
                "Zwecke. Altersprüfung und Verhinderung von Accounts Minderjähriger, " +
                    "Prüfung der Plausibilität von Identität und Profil sowie Missbrauchs- " +
                    "und Fake-Profil-Prävention.",
            ),
            LegalBlock.Paragraph(
                "Art der Prüfung — kein biometrisches Verfahren. Die Prüfung erfolgt " +
                    "ausschließlich manuell: Ein Mensch vergleicht Profilbild, " +
                    "Verifizierungs-Selfie und Ausweisfoto durch Sichtvergleich und gleicht " +
                    "das Geburtsdatum ab. Es kommt keine automatisierte biometrische " +
                    "Gesichtserkennung zum Einsatz, es werden keine Gesichtsmerkmale " +
                    "berechnet, gespeichert oder mit einer Datenbank abgeglichen, und es ist " +
                    "kein externer Identifizierungsdienstleister eingebunden. Es findet keine " +
                    "automatisierte Entscheidung im Sinne des Art. 22 DSGVO statt.",
            ),
            LegalBlock.Paragraph(
                "Datenminimierung. Es wird nur verlangt, was für die Prüfung nötig ist: " +
                    "Lichtbild, Geburtsdatum, Dokumenttyp und die zur Plausibilitätsprüfung " +
                    "erforderlichen Gültigkeitsangaben. Nicht benötigte Angaben auf dem " +
                    "Dokument dürfen vor dem Hochladen geschwärzt werden. Ausweisnummer, " +
                    "maschinenlesbare Zone und der übrige Dokumentinhalt werden nicht " +
                    "ausgelesen und nicht gespeichert; es wird auch keine zusätzliche Kopie " +
                    "des Geburtsdatums aus dem Ausweis angelegt.",
            ),
            LegalBlock.Paragraph(
                "Zugriff und Speicherort. Die Ausweisaufnahmen liegen in einem eigenen, " +
                    "nicht öffentlich abrufbaren Bereich des Objektspeichers. Sie erhalten " +
                    "keine öffentliche Adresse; für die Prüfung werden ausschließlich Links " +
                    "mit sehr kurzer Gültigkeit erzeugt, die nur angemeldeten Prüfern " +
                    "angezeigt werden.",
            ),
            LegalBlock.Paragraph(
                "Rechtsgrundlage. Die Prüfung ist Voraussetzung für die Nutzung von FLEXR " +
                    "und dient der Einhaltung des Mindestalters sowie der Sicherheit der " +
                    "Plattform (Art. 6 Abs. 1 lit. b und lit. f DSGVO). Für die Aufnahmen von " +
                    "Gesicht und Ausweis holen wir zusätzlich eine ausdrückliche Einwilligung " +
                    "ein, die vor der Aufnahme erteilt wird (Art. 6 Abs. 1 lit. a DSGVO); " +
                    "ohne sie kann der Account nicht freigeschaltet werden. Die Einwilligung " +
                    "kann jederzeit mit Wirkung für die Zukunft widerrufen werden — noch " +
                    "nicht geprüfte Aufnahmen lassen sich in der App selbst zurückziehen und " +
                    "werden dann sofort gelöscht.",
            ),
            LegalBlock.Paragraph(
                "Endgültige Ablehnung. Wird die Prüfung endgültig abgelehnt, löschen wir " +
                    "nicht nur Selfie und Ausweisaufnahme, sondern zusätzlich alle " +
                    "Profilfotos dieses Kontos — unabhängig davon, ob sie bereits " +
                    "freigegeben waren. Ein Konto, dessen Alter und Identität nicht " +
                    "feststehen, soll keine Bilder im Dienst hinterlassen. Das Konto selbst " +
                    "bleibt zunächst bestehen: Es ist gesperrt, ein neuer Prüfungsdurchlauf " +
                    "ist nur nach ausdrücklicher Freigabe durch uns möglich, und du kannst " +
                    "es jederzeit selbst löschen.",
            ),
            LegalBlock.Paragraph(
                "Registrierungsversuche unter 18. Wird bei der Registrierung ein " +
                    "Geburtsdatum unter 18 Jahren angegeben, halten wir zum Schutz vor " +
                    "systematischem Ausprobieren der Altersgrenze fest, dass ein solcher " +
                    "Versuch stattgefunden hat — gespeichert werden dabei nur die zufällige " +
                    "Geräte-ID und der Zeitpunkt, keine Namens-, Kontakt- oder Geburtsdaten. " +
                    "Diese Einträge werden nur für ein kurzes Zeitfenster ausgewertet.",
            ),
            LegalBlock.Heading("4. Empfänger / Auftragsverarbeiter"),
            LegalBlock.Table(
                headers = listOf("Dienst", "Zweck", "Sitz / Übermittlung"),
                rows = listOf(
                    listOf(
                        "Cloudflare R2",
                        "Speicherung von Profilfotos; temporäre Speicherung von " +
                            "Verifizierungs-Selfie und Ausweisaufnahmen; verschlüsselte " +
                            "Sicherungskopien",
                        "Cloudflare, Anbieter mit Sitz in den USA. Eine Übermittlung in " +
                            "die USA ist nicht ausgeschlossen; ein Standort-Hinweis ist keine " +
                            "Zusicherung der EU-Speicherung",
                    ),
                    listOf(
                        "Stripe",
                        "Zahlungsabwicklung, Abo-Verwaltung — bei einem Kauf im Browser",
                        "Stripe-Gesellschaften in Irland und den USA; " +
                            "Standardvertragsklauseln bzw. EU-US Data Privacy Framework",
                    ),
                    listOf(
                        "Google Play (Google Ireland Limited, Gordon House, Barrow Street, " +
                            "Dublin 4, Irland)",
                        "Zahlungsabwicklung und Abo-Verwaltung bei einem Kauf in dieser App " +
                            "— dein Vertragspartner ist dabei Google, nicht FLEXR. FLEXR " +
                            "erhält nur den Kauf-Token zur Freischaltung, keine Zahlungsdaten",
                        "Irland/EU, Übermittlung in die USA nicht ausgeschlossen; " +
                            "Standardvertragsklauseln bzw. EU-US Data Privacy Framework",
                    ),
                    listOf(
                        "Contabo GmbH, Welfenstraße 22, 81541 München, Deutschland",
                        "Serverbetrieb (VPS), Datenbank, verschlüsselte Sicherungskopien",
                        "Deutschland/EU",
                    ),
                    listOf(
                        "Google (Firebase Cloud Messaging, Google Ireland Limited)",
                        "Zustellung von Push-Mitteilungen; Titel und Text laufen über Google",
                        "Irland/EU, Übermittlung in die USA nicht ausgeschlossen; " +
                            "Standardvertragsklauseln bzw. EU-US Data Privacy Framework",
                    ),
                    listOf(
                        "Brevo (Sendinblue SAS, 7 rue de Madrid, 75008 Paris, Frankreich)",
                        "Versand von Bestätigungs-, Rücktritts- und Melde-E-Mails",
                        "Frankreich/EU",
                    ),
                ),
            ),
            LegalBlock.Note(
                "Contabo, Cloudflare und Brevo verarbeiten Daten für die genannten Zwecke " +
                    "als Dienstleister. Stripe verarbeitet Zahlungsdaten teilweise in " +
                    "eigener datenschutzrechtlicher Verantwortung. Bei einem Kauf über " +
                    "Google Play ist Google für die Zahlungsabwicklung eigenständig " +
                    "verantwortlich; FLEXR bekommt nur den Kaufbeleg zur Freischaltung von " +
                    "Premium übermittelt, keine Zahlungs- oder Kontodaten.",
            ),
            LegalBlock.Heading("5. Speicherdauer"),
            LegalBlock.Bullets(
                listOf(
                    "Kontodaten: bis zur Löschung des Profils durch den Nutzer.",
                    "Konto ohne abgeschlossene Alters- und Identitätsprüfung: wird 30 Tage " +
                        "nach der Registrierung mit allen Konto-, Profil- und Fotodaten " +
                        "gelöscht, wenn bis dahin kein Ausweis zur Prüfung eingereicht wurde; " +
                        "vorher wöchentliche Erinnerung per E-Mail mit dem Löschdatum.",
                    "Nach Löschung: 30 Tage Karenzzeit, danach werden die Datensätze und " +
                        "die Dateien im Objektspeicher gelöscht und sind über die App nicht " +
                        "wiederherstellbar. Zahlungsbezogene Aufzeichnungen bleiben nach " +
                        "§ 132 BAO länger erhalten.",
                    "Sicherungskopien: Datenbank und Profilfotos werden täglich " +
                        "verschlüsselt gesichert, auf unserem Server und zusätzlich bei " +
                        "Cloudflare R2. Diese Sicherungen werden nach höchstens 3 Monaten " +
                        "gelöscht und dienen nur dazu, den Dienst nach einem technischen " +
                        "Ausfall wiederherzustellen; einzelne Konten werden daraus nicht " +
                        "wiederhergestellt. Verifizierungs-Selfies und Ausweisaufnahmen sind " +
                        "darin nicht enthalten.",
                    "Wiederherstellungsschlüssel (öffentlicher Teil): bis zum Abmelden auf " +
                        "dem Gerät, zur Passwortänderung oder Kontolöschung, spätestens 90 Tage " +
                        "nach dem Anlegen; die App erneuert ihn regelmäßig.",
                    "Verifizierungs-Selfie: wird unmittelbar nach Abschluss der Prüfung " +
                        "(Freigabe oder Ablehnung) gelöscht.",
                    "Automatisch markierte Nachricht, wenn das Match vor der Prüfung " +
                        "aufgelöst wird: bis zur Prüfung durch die Moderation, höchstens 30 " +
                        "Tage nach dem Senden. Für beide Seiten ist der Chat sofort weg.",
                    "Zahlungsbezogene Daten, auch Google-Play-Kaufbelege: gemäß " +
                        "gesetzlicher Aufbewahrungspflichten (i. d. R. 7 Jahre, §132 BAO).",
                ),
            ),
            LegalBlock.Heading("6. Betroffenenrechte"),
            LegalBlock.Paragraph(
                "Auskunft (Art. 15), Berichtigung (Art. 16), Löschung (Art. 17), " +
                    "Einschränkung (Art. 18), Datenübertragbarkeit (Art. 20), Widerspruch " +
                    "(Art. 21), Widerruf einer Einwilligung mit Wirkung für die Zukunft (Art. " +
                    "7 Abs. 3). Kontakt dafür: flexr.social@proton.me.",
            ),
            LegalBlock.Heading("7. Beschwerderecht"),
            LegalBlock.Paragraph(
                "Österreichische Datenschutzbehörde (DSB), Barichgasse 40–42, 1030 Wien, " +
                    "www.dsb.gv.at - oder die Aufsichtsbehörde deines Wohnorts, in " +
                    "Deutschland die Datenschutzaufsicht deines Bundeslandes.",
            ),
            LegalBlock.Heading("8. Keine Standortdaten"),
            LegalBlock.Paragraph(
                "FLEXR erhebt keine Standortdaten. Die Umkreissuche rechnet " +
                    "ausschließlich mit der öffentlichen Adresse des Studios, das du selbst " +
                    "im Profil auswählst, und dem von dir eingestellten Suchradius. Die App " +
                    "fragt keine Geräteposition ab und verlangt dafür auch keine " +
                    "Berechtigung.",
            ),
            LegalBlock.Heading("9. Kein Tracking"),
            LegalBlock.Paragraph(
                "Die App setzt keine Analyse- oder Werbe-SDKs ein. Der Login-Token und " +
                    "ein zufällig erzeugter Gerätebezug (Mehrfachkonto-Erkennung) werden " +
                    "ausschließlich lokal auf dem Gerät gespeichert, vom Cloud-Backup " +
                    "ausgenommen und beim Deinstallieren gelöscht.",
            ),
        ),
    )
}
