package flexr.social.app.domain.model

import androidx.annotation.StringRes
import flexr.social.app.R
import java.time.Instant
import java.time.LocalDate

enum class PhotoStatus { PENDING, APPROVED, REJECTED;

    companion object {
        fun from(raw: String?): PhotoStatus = when (raw?.lowercase()) {
            "approved" -> APPROVED
            "rejected" -> REJECTED
            else -> PENDING
        }
    }
}

enum class Gender(val apiValue: String, @param:StringRes val labelRes: Int) {
    MANN("mann", R.string.gender_male),
    FRAU("frau", R.string.gender_female);

    companion object {
        fun from(raw: String?): Gender = if (raw?.lowercase() == "frau") FRAU else MANN
    }
}

data class Photo(
    val id: String,
    val url: String,
    val thumbUrl: String?,
    val position: Int,
    val status: PhotoStatus,
    /** Vom Server: darf jetzt geloescht werden? Null = unbekannt (aelteres Backend). */
    val deletable: Boolean? = null,
) {
    /** Für kleine Avatare: Thumbnail bevorzugen, sonst Vollbild (Bestandsfotos). */
    val avatarUrl: String get() = thumbUrl ?: url
}

data class Profile(
    val id: String,
    val name: String,
    val age: Int,
    val city: String,
    val gender: Gender,
    val gym: String,
    val bio: String?,
    val isOnline: Boolean,
    val isVerified: Boolean,
    /** Premium-Abzeichen neben dem Namen, analog zum Verifiziert-Haken. */
    val isPremium: Boolean,
    val distanceKm: Int?,
    val photos: List<Photo>,
) {
    /** Gym wird als volles Label "Name — Straße 1, 1100 Wien" gespeichert. */
    val gymName: String get() = gym.substringBefore(" — ")
    val primaryPhoto: Photo? get() = photos.firstOrNull()
}

/** Sichtbarkeit in der Suche wegen der Fotos (MyProfileOut.photo_visibility). */
enum class PhotoVisibility {
    VISIBLE, PENDING, REJECTED, NONE;

    companion object {
        fun fromServer(value: String?): PhotoVisibility? = when (value) {
            "visible" -> VISIBLE
            "pending" -> PENDING
            "rejected" -> REJECTED
            "none" -> NONE
            else -> null
        }
    }
}

data class MyProfile(
    val profile: Profile,
    val plz: String,
    val birthdate: LocalDate?,
    val searchRadiusKm: Int,
    val messagingMutedUntil: Instant?,
    /**
     * Karenz zwischen zwei Gym-Wechseln (siehe Backend GYM_CHANGE_COOLDOWN_DAYS):
     * der Suchumkreis wird ab der Gym-Adresse berechnet, ohne Sperre liesse sich
     * der mit FLEXR Premium bezahlte groessere Radius durch haeufiges Wechseln
     * umgehen. Null, solange gerade kein Wechsel gesperrt ist.
     */
    val gymChangeLockedUntil: Instant? = null,
    /**
     * Alters- und Identitätsprüfung. Ein Konto mit verificationRequired = true
     * und isAccountActivated = false ist angelegt, aber noch nicht nutzbar:
     * kein Deck, keine Matches, kein Chat.
     */
    val verificationRequired: Boolean = false,
    val isAccountActivated: Boolean = true,
    /** Eigene Adresse und ihr Bestaetigungsstand - nur in der eigenen Ansicht. */
    val email: String = "",
    val emailVerified: Boolean = true,
    val ageVerified: Boolean = false,
    /** Schalterstellung unter "Benachrichtigungen" im Konto. */
    val notifications: NotificationSettings = NotificationSettings(),
    /**
     * Am Profil hinterlegte Sprache ("de" oder "en").
     *
     * Nicht die Sprache der Oberflaeche — die kommt aus dem
     * `core.locale.LanguageStore` und gehoert dem Geraet. Diese hier sagt, in
     * welcher Sprache der Server seine E-Mails schreibt; beide werden beim
     * Anmelden abgeglichen (`ui.MainViewModel.syncLanguage`).
     */
    val language: String = "de",
    /** Vom Server bestimmtes eigenes Bild (MyProfileOut.avatar_url). */
    val serverAvatarUrl: String? = null,
    /** MyProfileOut.photo_visibility; null bei einem aelteren Backend. */
    val serverPhotoVisibility: String? = null,
) {
    val id: String get() = profile.id
    val name: String get() = profile.name
    val photos: List<Photo> get() = profile.photos

    /**
     * Das eigene Bild fuer Avatare. Die Selbstansicht enthaelt auch abgelehnte
     * Fotos - deren Datei ist geloescht, photos.first() zeigte dann ein leeres
     * Bild. Freigegebene zuerst, sonst ein noch wartendes.
     */
    val ownAvatarUrl: String?
        get() = serverAvatarUrl ?: (photos.firstOrNull { it.status == PhotoStatus.APPROVED }
            ?: photos.firstOrNull { it.status != PhotoStatus.REJECTED })?.avatarUrl

    /** Fotos, die fuer die Mindestanzahl zaehlen - abgelehnte nicht. */
    val validPhotoCount: Int get() = photos.count { it.status != PhotoStatus.REJECTED }

    /**
     * Erscheint das Profil seiner Fotos wegen in der Suche? Das Deck zeigt nur
     * Profile mit mindestens [MIN_DECK_PHOTOS] freigegebenen Fotos (seit
     * 15.10.2026). Vom Server, sonst aus den Fotos gerechnet - dieselbe Regel.
     */
    val photoVisibility: PhotoVisibility
        get() = PhotoVisibility.fromServer(serverPhotoVisibility) ?: when {
            photos.count { it.status == PhotoStatus.APPROVED } >= MIN_DECK_PHOTOS -> PhotoVisibility.VISIBLE
            validPhotoCount >= MIN_DECK_PHOTOS -> PhotoVisibility.PENDING
            photos.any { it.status == PhotoStatus.REJECTED } -> PhotoVisibility.REJECTED
            else -> PhotoVisibility.NONE
        }

    companion object {
        /** Wie backend models.MIN_PHOTOS / ImageProcessor.MIN_PHOTOS. */
        const val MIN_DECK_PHOTOS = 3
    }

    /** Aktive Chat-Sperre ("Abmahnung"), sonst null. */
    fun activeMuteUntil(now: Instant = Instant.now()): Instant? =
        messagingMutedUntil?.takeIf { it.isAfter(now) }

    /** Naechster erlaubter Gym-Wechsel, solange die Karenz noch laeuft - sonst null. */
    fun activeGymLockUntil(now: Instant = Instant.now()): Instant? =
        gymChangeLockedUntil?.takeIf { it.isAfter(now) }
}

/**
 * Vier Anlaesse, je getrennt fuer E-Mail und App.
 *
 * Ob eine App-Benachrichtigung ueberhaupt entsteht, entscheidet der Server -
 * die Schalter hier sind die Anzeige derselben Einstellung, nicht eine zweite
 * Regel daneben.
 */
data class NotificationSettings(
    val matchEmail: Boolean = true,
    val matchPush: Boolean = true,
    val queueEmail: Boolean = true,
    val queuePush: Boolean = true,
    val inactiveEmail: Boolean = true,
    val inactivePush: Boolean = true,
    val pendingLikesEmail: Boolean = true,
    val pendingLikesPush: Boolean = true,
)

/** Eine vom Server bereitgelegte, noch nicht angezeigte Benachrichtigung. */
data class PushNotification(
    val id: String,
    val topic: String,
    val title: String,
    val body: String,
    val target: String?,
)

/**
 * Was dieses Konto darf.
 *
 * Die Nutzung von FLEXR ist dauerhaft kostenlos - es gibt keinen Zustand mehr,
 * in dem ein freigeschaltetes Konto die App nicht benutzen darf. Was Premium
 * zusaetzlich kann und wo die Grenzen des kostenlosen Kontos liegen, entscheidet
 * ausschliesslich der Server.
 */
/**
 * Oeffentlicher Stand der Premium-Aktion (erste N gepruefte Konten bekommen
 * Premium geschenkt, backend/app/promo.py). Grundlage fuer das Siegel mit
 * Livezaehler auf Registrierung und Freischalt-Bildschirm.
 */
data class PromoStatus(
    val active: Boolean,
    val slotsTotal: Int,
    val slotsLeft: Int,
    val months: Int,
) {
    /** Siegel zeigen? Ohne laufende Aktion verschwindet es von selbst. */
    val visible: Boolean get() = active && slotsLeft > 0 && slotsTotal > 0 && months > 0

    /** Restplaetze, nie mehr als insgesamt (falls die Grenze gesenkt wurde). */
    val left: Int get() = slotsLeft.coerceIn(0, slotsTotal.coerceAtLeast(0))

    /** Anteil freier Plaetze fuer den Balken, mindestens ein Strich. */
    val fraction: Float get() =
        if (slotsTotal <= 0) 0f else (left.toFloat() / slotsTotal).coerceIn(0.02f, 1f)
}

data class Membership(
    /** Laeuft ein Premium-Abo? Nur wahr, wenn Premium scharf geschaltet ist. */
    val isPremium: Boolean,
    /**
     * Darf **diese App** einen Abschluss anbieten? Nein - der Server meldet das
     * jeder App so, weil ein Kauf ausserhalb von Play Billing gegen die
     * Payments-Policy verstiesse (siehe `backend/app/clients.py`). Das Feld
     * bleibt trotzdem stehen, statt fest auf `false` verdrahtet zu werden: Es
     * ist der Server, der das entscheidet, nicht die App.
     */
    val premiumEnabled: Boolean,
    /**
     * Gelten die Grenzen des kostenlosen Kontos? Die haengen am Konto, nicht am
     * Geraet - hier also sehr wohl `true`, seit Premium laeuft.
     */
    val limitsActive: Boolean,
    /**
     * Darf in dieser App ueber Play Billing gekauft werden? Das ist der
     * Kaufweg der Android-App - `premiumEnabled` (Stripe) ist hier immer
     * falsch, siehe backend/app/clients.py.
     */
    val storePurchaseAvailable: Boolean,
    /** Produktkennung im Play Store. Preis und Text kommen von dort. */
    val storeProductId: String?,
    /**
     * Traegt FLEXR das Beta-Abzeichen? Seit 17.09.2026 ein eigener Schalter des
     * Servers: Vorher hing es daran, dass Premium noch nicht kaufbar war, und
     * waere beim Scharfschalten stillschweigend verschwunden.
     */
    val betaActive: Boolean,
    /** Ein Stripe-Abo, das gekuendigt werden koennen muss. */
    val hasStripeSubscription: Boolean,
    /**
     * Geschenktes Premium (Aktion "Premium nach bestandener Pruefung", seit
     * 12.12.2026): bis wann. Dann gibt es nichts zu kuendigen - weder Stripe
     * noch Play.
     */
    val promoPremiumUntil: Instant? = null,
    val priceCents: Int,
    val currency: String,
    val freeDailyLikes: Int,
    val freeOpenChats: Int,
    val freeMaxRadiusKm: Int,
    val maxRadiusKm: Int,
    /** Startboost: letzter Tag mit vollem Umkreis ohne Premium, sonst null. */
    val radiusBoostLastDay: LocalDate? = null,
    /** Voller Umkreis unbefristet fuer alle, ohne Datum (radius_free_for_all). */
    val radiusFreeForAll: Boolean = false,
    /** null = unbegrenzt (Beta oder Premium). */
    val likesRemaining: Int?,
    val openChatsRemaining: Int?,
    val nextLikeAt: Instant?,
)

data class Message(
    val id: String,
    val matchId: String,
    val senderId: String,
    val content: String,
    val createdAt: Instant,
    val readAt: Instant?,
    val wasCensored: Boolean,
)

data class MatchSummary(
    val matchId: String,
    val profile: Profile,
    val lastMessage: Message?,
    val unreadCount: Int,
    val isOnline: Boolean,
    // Bleibt nach "Chatverlauf leeren" true (Chat bleibt gelistet, nur leer),
    // wird erst durch "Chat löschen" false, bis eine neue Nachricht eintrifft.
    val inChats: Boolean = false,
)

data class Gym(
    val id: String,
    val name: String,
    val street: String,
    val houseNumber: String,
    val plz: String,
    val city: String,
    val label: String,
) {
    val addressLine: String
        get() = listOf("$street $houseNumber".trim(), "$plz $city".trim())
            .filter { it.isNotBlank() }
            .joinToString(", ")
}

/**
 * Stand der Alters- und Identitätsprüfung.
 *
 * ID_REQUIRED und REUPLOAD_REQUIRED gehören zum Ausweisschritt, den diese App
 * noch nicht selbst anbietet — siehe VerificationHint in AccountScreen.kt.
 */
enum class VerificationStatus {
    NONE, IN_PROGRESS, ID_REQUIRED, REUPLOAD_REQUIRED, SUBMITTED, APPROVED, REJECTED;

    /** Der Ausweisschritt steht noch aus. */
    val needsDocument: Boolean
        get() = this == ID_REQUIRED || this == REUPLOAD_REQUIRED

    companion object {
        fun from(raw: String?): VerificationStatus = when (raw?.lowercase()) {
            "in_progress" -> IN_PROGRESS
            "id_required" -> ID_REQUIRED
            "reupload_required" -> REUPLOAD_REQUIRED
            "submitted" -> SUBMITTED
            "approved" -> APPROVED
            "rejected" -> REJECTED
            else -> NONE
        }
    }
}

/** Was der Nutzer als Nächstes beitragen muss. */
enum class VerificationStep {
    SELFIE, DOCUMENT, WAIT, NONE;

    companion object {
        fun from(raw: String?): VerificationStep = when (raw?.lowercase()) {
            "selfie" -> SELFIE
            "document" -> DOCUMENT
            "wait" -> WAIT
            else -> NONE
        }
    }
}

/** Zugelassener Ausweistyp, vom Server geliefert. */
data class VerificationDocumentType(
    val value: String,
    val label: String,
    val needsBack: Boolean,
)

data class VerificationState(
    val status: VerificationStatus,
    val prompts: List<String>,
    val nextStep: VerificationStep = VerificationStep.NONE,
    /** Sachlicher Grund aus festem Katalog, wenn etwas nachzuholen ist. */
    val reason: String? = null,
    val verificationRequired: Boolean = false,
    val accountActivated: Boolean = true,
    /** Steht vor allen anderen Schritten - ohne sie lehnt /start ab. */
    val emailVerified: Boolean = true,
    val documentTypes: List<VerificationDocumentType> = emptyList(),
)

/** Ergebnis der Altersprüfung im Registrierungsformular. */
data class AgeCheck(
    val eligible: Boolean,
    val age: Int?,
    val message: String?,
)

/** Ergebnis eines Swipes. */
data class SwipeOutcome(
    val matched: Boolean,
    /** Verbleibende Likes nach diesem Swipe; null = unbegrenzt. */
    val likesRemaining: Int?,
)

/**
 * Wer mich geliket hat, ohne dass ich schon zurueckgeswipet haette.
 *
 * Ohne Premium ist [profiles] leer und [premiumRequired] wahr - [count] stimmt
 * trotzdem. Das ist Absicht: "3 Leute warten auf dich" ist die ehrliche Antwort
 * und zugleich der beste Grund, sich Premium anzusehen.
 */
data class IncomingLikes(
    val count: Int,
    val profiles: List<Profile>,
    val premiumRequired: Boolean,
)

/**
 * Bestätigung einer abgegebenen Meldung. Das Aktenzeichen macht sie für den
 * Melder nachverfolgbar (Art. 16 Abs. 4 DSA).
 */
data class ReportAck(
    val reference: String,
    val message: String,
)

/**
 * Bestätigung einer erklärten Rücktrittserklärung (§ 13a FAGG). [declarationText]
 * ist der aufgezeichnete Wortlaut - er muss auch dann sichtbar bleiben, wenn
 * [confirmationSent] false ist, weil dann keine Bestätigungsmail als Nachweis
 * nachkommt.
 */
data class WithdrawalAck(
    val reference: String,
    val declarationText: String,
    val confirmationSent: Boolean,
    val message: String,
)

/**
 * Begründete Mitteilung zu einer Beschränkung des eigenen Kontos (Art. 17 DSA)
 * — Grund, Dauer und der Weg zum Widerspruch.
 */
data class ModerationNotice(
    val reason: String,
    val mutedUntil: Instant?,
    val appealHint: String,
)

/**
 * Blockierte Person für die Verwaltungsliste im Konto. Bewusst nur Name,
 * Alter und Vorschaubild — kein Bio/Gym/Entfernung, siehe
 * `backend/app/schemas.py::BlockedUserOut`.
 */
data class BlockedUser(
    val userId: String,
    val name: String,
    val age: Int?,
    val photoUrl: String?,
    val blockedAt: Instant?,
)

/**
 * Eine eigene Meldung mit ihrem Stand. Die Nutzungsrichtlinien versprechen
 * diese Ansicht ("Meine Meldungen" im Konto-Bereich, Art. 16 Abs. 5 DSA);
 * bis 2.7.31 gab es sie nur im Web.
 */
data class MyReport(
    val reference: String,
    val createdAt: Instant?,
    val reason: String,
    val isOpen: Boolean,
    val outcome: String?,
    val decisionNote: String?,
)
