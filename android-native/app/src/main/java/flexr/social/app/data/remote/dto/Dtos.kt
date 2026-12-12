package flexr.social.app.data.remote.dto

import kotlinx.serialization.SerialName
import kotlinx.serialization.Serializable

/*
 * Eins-zu-eins-Abbildung der Pydantic-Schemas aus backend/app/schemas.py.
 * Die Feldnamen bleiben in snake_case (@SerialName), damit der Vertrag mit dem
 * bestehenden Backend unverändert bleibt.
 */

// ---------- Auth ----------

@Serializable
data class RegisterRequestDto(
    val email: String,
    val password: String,
    val name: String,
    val birthdate: String,
    val plz: String,
    val city: String,
    val gender: String,
    val gym: String,
    val bio: String? = null,
    @SerialName("consent_sensitive_data") val consentSensitiveData: Boolean,
    // consent_withdrawal_waiver wird seit dem 15.08.2026 nicht mehr geschickt.
    // Der Server nimmt das Feld noch entgegen, damit ausgelieferte Fassungen
    // weiter registrieren können, wertet es aber nicht aus.
    //
    // Die Sprache merkt sich der Server am Profil: Er verschickt E-Mails, die
    // ohne Zutun der App entstehen (Inaktivitäts-Erinnerung aus dem Tagesjob,
    // Zahlungsmail aus einem Stripe-Webhook, Moderationsmitteilung aus dem
    // Admin-Bereich) und kann die Einstellung nirgends sonst nachlesen.
    val language: String? = null,
)

@Serializable
data class LoginRequestDto(val email: String, val password: String)

/** "Passwort vergessen": Link anfordern. Antwortet immer gleich (routers/auth.forgot_password). */
@Serializable
data class PasswordForgotRequestDto(val email: String, val language: String? = null)

/** Neues Passwort mit dem Token aus dem Mail-Link (routers/auth.reset_password). */
@Serializable
data class PasswordResetRequestDto(
    val token: String,
    @SerialName("new_password") val newPassword: String,
)

@Serializable
data class PasswordChangeRequestDto(
    @SerialName("current_password") val currentPassword: String,
    @SerialName("new_password") val newPassword: String,
)

@Serializable
data class EmailChangeRequestDto(
    @SerialName("new_email") val newEmail: String,
    val password: String,
)

@Serializable
data class OkResponseDto(val ok: Boolean = true)

/** Vorabprüfung des Geburtsdatums im Registrierungsformular. */
@Serializable
data class AgeCheckRequestDto(val birthdate: String)

@Serializable
data class AgeCheckResponseDto(
    val eligible: Boolean,
    val age: Int? = null,
    val message: String? = null,
    @SerialName("verification_required") val verificationRequired: Boolean = true,
)

@Serializable
data class TokenResponseDto(
    @SerialName("access_token") val accessToken: String,
    @SerialName("token_type") val tokenType: String = "bearer",
)

// ---------- Restore Key (routers/auth.py, restore_keys.py) ----------

/** WebAuthn-Optionen als fertiger JSON-Text fuer den Credential Manager. */
@Serializable
data class RestoreKeyOptionsDto(@SerialName("request_json") val requestJson: String)

@Serializable
data class RestoreKeyRegisterRequestDto(
    @SerialName("registration_response_json") val registrationResponseJson: String,
)

@Serializable
data class RestoreKeyRegisterResponseDto(@SerialName("credential_id") val credentialId: String)

@Serializable
data class RestoreKeyLoginRequestDto(
    @SerialName("authentication_response_json") val authenticationResponseJson: String,
)

@Serializable
data class RestoreKeyDeleteRequestDto(@SerialName("credential_id") val credentialId: String? = null)

// ---------- Profile ----------

@Serializable
data class PhotoDto(
    val id: String,
    val url: String,
    @SerialName("thumb_url") val thumbUrl: String? = null,
    val position: Int = 0,
    val status: String = "pending",
    /** Nur in der Selbstansicht: darf dieses Foto jetzt geloescht werden? (Server entscheidet.) */
    val deletable: Boolean? = null,
)

@Serializable
data class ProfileDto(
    val id: String,
    val name: String,
    val age: Int,
    val city: String,
    val gender: String,
    val gym: String,
    val bio: String? = null,
    @SerialName("is_online") val isOnline: Boolean = false,
    @SerialName("is_verified") val isVerified: Boolean = false,
    // Premium-Abzeichen neben dem Namen. Waehrend der Beta traegt es niemand -
    // der Server liefert es nur, solange Premium scharf geschaltet ist.
    @SerialName("is_premium") val isPremium: Boolean = false,
    @SerialName("distance_km") val distanceKm: Int? = null,
    val photos: List<PhotoDto> = emptyList(),
)

@Serializable
data class MyProfileDto(
    val id: String,
    val name: String,
    val age: Int,
    val city: String,
    val gender: String,
    val gym: String,
    val bio: String? = null,
    @SerialName("is_online") val isOnline: Boolean = false,
    @SerialName("is_verified") val isVerified: Boolean = false,
    @SerialName("is_premium") val isPremium: Boolean = false,
    @SerialName("distance_km") val distanceKm: Int? = null,
    val photos: List<PhotoDto> = emptyList(),
    val plz: String,
    val birthdate: String,
    // Nur in der eigenen Ansicht - der Nutzer muss sehen, an welche Adresse die
    // Bestaetigungsmail ging. Default leer: aeltere Backends liefern sie nicht.
    val email: String = "",
    @SerialName("email_verified") val emailVerified: Boolean = true,
    @SerialName("search_radius_km") val searchRadiusKm: Int = 20,
    // phone/phone_verified liefert das Backend zwar mit, die App nutzt sie
    // nicht — die Telefonprüfung ist auch im Web verworfen worden.
    @SerialName("messaging_muted_until") val messagingMutedUntil: String? = null,
    // Karenz zwischen zwei Gym-Wechseln (alle 3 Monate) - siehe MyProfile.gymChangeLockedUntil.
    @SerialName("gym_change_locked_until") val gymChangeLockedUntil: String? = null,
    // Alters- und Identitätsprüfung. Bestandskonten liefern verification_required
    // = false; Defaults hier so gewählt, dass ein älteres Backend ohne diese
    // Felder ein nutzbares Konto ergibt.
    @SerialName("verification_required") val verificationRequired: Boolean = false,
    @SerialName("is_account_activated") val isAccountActivated: Boolean = true,
    @SerialName("age_verified") val ageVerified: Boolean = false,
    // Schalterstellung unter "Benachrichtigungen". Default an - ein aelteres
    // Backend ohne diese Felder soll nicht so aussehen, als haette der Nutzer
    // alles abgeschaltet.
    @SerialName("notify_match_email") val notifyMatchEmail: Boolean = true,
    @SerialName("notify_match_push") val notifyMatchPush: Boolean = true,
    @SerialName("notify_queue_email") val notifyQueueEmail: Boolean = true,
    @SerialName("notify_queue_push") val notifyQueuePush: Boolean = true,
    @SerialName("notify_inactive_email") val notifyInactiveEmail: Boolean = true,
    @SerialName("notify_inactive_push") val notifyInactivePush: Boolean = true,
    @SerialName("notify_pending_likes_email") val notifyPendingLikesEmail: Boolean = true,
    @SerialName("notify_pending_likes_push") val notifyPendingLikesPush: Boolean = true,
    // Am Profil hinterlegte Sprache. Default "de": ein aelteres Backend ohne
    // dieses Feld liefert die Ausgangssprache, nicht einen leeren Wert.
    val language: String = "de",
    // Vom Server abgeleitete Foto-Regeln (seit 22.09.2026). Null bzw. die
    // Defaults bei einem aelteren Backend - dann rechnet die App selbst.
    @SerialName("avatar_url") val avatarUrl: String? = null,
    @SerialName("min_photos") val minPhotos: Int = 3,
    @SerialName("max_photos") val maxPhotos: Int = 6,
    // Erscheint das Profil seiner Fotos wegen in der Suche? "visible",
    // "pending", "rejected" oder "none" (seit 14.10.2026). Null bei einem
    // aelteren Backend - dann rechnet die App aus den Fotos selbst.
    @SerialName("photo_visibility") val photoVisibility: String? = null,
)

/** Einzelner Schalter - nur das gesetzte Feld wird geschickt. */
@Serializable
data class NotificationSettingsRequestDto(
    @SerialName("notify_match_email") val notifyMatchEmail: Boolean? = null,
    @SerialName("notify_match_push") val notifyMatchPush: Boolean? = null,
    @SerialName("notify_queue_email") val notifyQueueEmail: Boolean? = null,
    @SerialName("notify_queue_push") val notifyQueuePush: Boolean? = null,
    @SerialName("notify_inactive_email") val notifyInactiveEmail: Boolean? = null,
    @SerialName("notify_inactive_push") val notifyInactivePush: Boolean? = null,
    @SerialName("notify_pending_likes_email") val notifyPendingLikesEmail: Boolean? = null,
    @SerialName("notify_pending_likes_push") val notifyPendingLikesPush: Boolean? = null,
)

/** Neue Reihenfolge der eigenen Fotos (Drag & Drop im Profil). */
@Serializable
data class ReorderPhotosRequestDto(
    @SerialName("photo_ids") val photoIds: List<String>,
)

/**
 * Eine vom Server bereitgelegte App-Benachrichtigung.
 *
 * FLEXR hat kein FCM: der Hintergrundabgleich holt diese Eintraege ab und zeigt
 * sie lokal an (siehe ActivityNotificationWorker).
 */
@Serializable
data class PushNotificationDto(
    val id: String,
    val topic: String,
    val title: String,
    val body: String,
    val target: String? = null,
    @SerialName("created_at") val createdAt: String,
)

@Serializable
data class MarkDeliveredRequestDto(val ids: List<String>)

@Serializable
data class UpdateProfileRequestDto(
    val plz: String? = null,
    val city: String? = null,
    val gym: String? = null,
    val bio: String? = null,
    @SerialName("search_radius_km") val searchRadiusKm: Int? = null,
    // Kein Profilfeld im engeren Sinn, sondern die Sprache, in der der Server
    // diesem Nutzer schreibt. Wird allein geschickt, sobald jemand den Regler
    // bedient — die uebrigen Felder bleiben dabei null und damit unberuehrt.
    val language: String? = null,
)

@Serializable
data class DeleteAccountRequestDto(val password: String)

@Serializable
data class ConsentDto(
    @SerialName("consent_type") val consentType: String,
    val version: String,
    @SerialName("granted_at") val grantedAt: String,
    @SerialName("revoked_at") val revokedAt: String? = null,
    val active: Boolean,
)

@Serializable
data class ConsentRevokeRequestDto(@SerialName("consent_type") val consentType: String)

@Serializable
data class ConsentRevokeResponseDto(
    val revoked: Boolean,
    @SerialName("consent_type") val consentType: String,
    val consequence: String,
)

@Serializable
data class ConsentGrantRequestDto(@SerialName("consent_type") val consentType: String)

@Serializable
data class ConsentGrantResponseDto(
    val granted: Boolean,
    @SerialName("consent_type") val consentType: String,
    val consequence: String,
)

@Serializable
data class PresignPhotoRequestDto(@SerialName("content_type") val contentType: String)

@Serializable
data class PresignPhotoResponseDto(
    @SerialName("upload_url") val uploadUrl: String,
    @SerialName("object_key") val objectKey: String,
)

@Serializable
data class AddPhotoRequestDto(
    @SerialName("object_key") val objectKey: String,
    @SerialName("thumb_object_key") val thumbObjectKey: String? = null,
)

// ---------- Billing ----------

/**
 * Antwort von GET /api/billing/status.
 *
 * Seit dem 10.09.2026 ist die Nutzung von FLEXR dauerhaft kostenlos; bezahlt
 * wird nur das freiwillige Zusatzpaket FLEXR Premium. Alle Zahlen - Preis,
 * Grenzen, Restkontingente - kommen fertig vom Server, damit Web, Android und
 * iOS nicht dreimal dieselbe Formel treffen muessen.
 *
 * **Jedes neue Feld hat einen Standardwert.** Ein Server, der es noch nicht
 * liefert (oder eine aeltere Fassung), darf die App nicht am Parsen hindern -
 * genau daran waere die Fassung 2.5.5 gescheitert, haetten wir die Altfelder
 * unten einfach entfernt.
 */
/** `GET /api/billing/promo` - oeffentlicher Stand der Premium-Aktion. */
@Serializable
data class PromoStatusDto(
    val active: Boolean = false,
    @SerialName("slots_total") val slotsTotal: Int = 0,
    @SerialName("slots_left") val slotsLeft: Int = 0,
    val months: Int = 0,
)

@Serializable
data class MembershipStatusDto(
    @SerialName("is_premium") val isPremium: Boolean = false,
    @SerialName("premium_enabled") val premiumEnabled: Boolean = false,
    /** Darf **dieser** Client ueber Stripe abschliessen? In der App nie. */
    @SerialName("checkout_available") val checkoutAvailable: Boolean? = null,
    /** Darf dieser Client ueber Play Billing kaufen? Das Gegenstueck dazu. */
    @SerialName("store_purchase_available") val storePurchaseAvailable: Boolean = false,
    /** Produktkennung im Play Store - der Preis kommt von dort, nicht von uns. */
    @SerialName("store_product_id") val storeProductId: String? = null,
    /** Gelten die Grenzen des kostenlosen Kontos? Am Konto, nicht am Geraet. */
    @SerialName("limits_active") val limitsActive: Boolean? = null,
    /** Traegt FLEXR noch das Beta-Abzeichen? Eigener Schalter des Servers. */
    @SerialName("beta_active") val betaActive: Boolean = true,
    @SerialName("has_stripe_subscription") val hasStripeSubscription: Boolean = false,
    /** Geschenktes Premium aus der Pruefungs-Aktion: bis wann (sonst null). */
    @SerialName("promo_premium_until") val promoPremiumUntil: String? = null,
    @SerialName("price_cents") val priceCents: Int = 1000,
    @SerialName("currency") val currency: String = "EUR",
    @SerialName("free_daily_likes") val freeDailyLikes: Int = 20,
    @SerialName("free_open_chats") val freeOpenChats: Int = 3,
    @SerialName("free_max_radius_km") val freeMaxRadiusKm: Int = 50,
    @SerialName("max_radius_km") val maxRadiusKm: Int = 1100,
    /**
     * Startboost: letzter Tag (ISO), an dem dieses Konto ohne Premium den
     * vollen Umkreis hat. Nur gesetzt, solange der Boost laeuft und dem Konto
     * etwas bringt (premium.radius_boost_last_day); sonst null.
     */
    @SerialName("radius_boost_last_day") val radiusBoostLastDay: String? = null,
    /** Voller Umkreis unbefristet fuer alle (seit 07.11.2026, premium.radius_free_for_all). */
    @SerialName("radius_free_for_all") val radiusFreeForAll: Boolean = false,
    /** null = unbegrenzt (Beta oder Premium). */
    @SerialName("likes_remaining") val likesRemaining: Int? = null,
    @SerialName("open_chats_remaining") val openChatsRemaining: Int? = null,
    @SerialName("next_like_at") val nextLikeAt: String? = null,

    // ---- Altfelder, vom Server nur noch fuer Clients vor 2.6.0 geliefert.
    // Diese Fassung wertet sie nicht mehr aus.
    @SerialName("is_subscribed") val isSubscribed: Boolean = false,
    @SerialName("trial_ends_at") val trialEndsAt: String? = null,
    @SerialName("is_active") val isActive: Boolean = true,
    @SerialName("billing_enabled") val billingEnabled: Boolean = false,
)

/** Gerätetoken für echte Push-Zustellung. Der Token **ist** der Schalter:
 *  Wer Benachrichtigungen abschaltet, meldet ihn ab. */
@Serializable
data class PushTokenRequestDto(
    val platform: String,
    val token: String,
)

/** Ein Play-Kauf, wie ihn die App einreicht. Mehr braucht der Server nicht -
 *  alles Weitere holt er sich bei Google (siehe backend/app/store_billing.py). */
@Serializable
data class GooglePurchaseRequestDto(
    @SerialName("purchase_token") val purchaseToken: String,
)

/** Was nach dem Einreichen gilt. Der Client zeichnet daraufhin sofort neu. */
@Serializable
data class StorePurchaseResultDto(
    @SerialName("is_premium") val isPremium: Boolean = false,
    @SerialName("premium_until") val premiumUntil: String? = null,
)

@Serializable
data class CheckoutRequestDto(
    @SerialName("immediate_start") val immediateStart: Boolean,
    @SerialName("withdrawal_ack") val withdrawalAck: Boolean,
)

@Serializable
data class CheckoutUrlDto(@SerialName("checkout_url") val checkoutUrl: String)

@Serializable
data class PortalUrlDto(@SerialName("portal_url") val portalUrl: String)

// ---------- Swipes & Matches ----------

@Serializable
data class SwipeRequestDto(
    @SerialName("to_user_id") val toUserId: String,
    val action: String,
)

@Serializable
data class SwipeResultDto(
    val matched: Boolean,
    // null = unbegrenzt (Beta oder Premium). Spart nach jedem Like den
    // zusaetzlichen Aufruf von /api/billing/status.
    @SerialName("likes_remaining") val likesRemaining: Int? = null,
)

/** Antwort von `GET /api/swipes/incoming`. */
@Serializable
data class IncomingLikesDto(
    val count: Int = 0,
    // Ohne Premium liefert der Server die Zahl, aber keine Profile.
    val profiles: List<ProfileDto> = emptyList(),
    @SerialName("premium_required") val premiumRequired: Boolean = false,
)

/** Antwort von `POST /api/swipes/rewind`. */
@Serializable
data class RewindResultDto(
    @SerialName("to_user_id") val toUserId: String,
    @SerialName("likes_remaining") val likesRemaining: Int? = null,
)

@Serializable
data class MessageDto(
    val id: String,
    @SerialName("match_id") val matchId: String,
    @SerialName("sender_id") val senderId: String,
    val content: String,
    @SerialName("created_at") val createdAt: String,
    @SerialName("read_at") val readAt: String? = null,
    @SerialName("was_censored") val wasCensored: Boolean = false,
)

@Serializable
data class SendMessageRequestDto(val content: String)

@Serializable
data class MatchDto(
    @SerialName("match_id") val matchId: String,
    val profile: ProfileDto,
    @SerialName("last_message") val lastMessage: MessageDto? = null,
    @SerialName("unread_count") val unreadCount: Int = 0,
    @SerialName("is_online") val isOnline: Boolean = false,
    @SerialName("in_chats") val inChats: Boolean = false,
)

// ---------- Gyms ----------

@Serializable
data class GymDto(
    val id: String,
    val name: String,
    val street: String,
    @SerialName("house_number") val houseNumber: String,
    val plz: String,
    val city: String,
    val label: String,
)

@Serializable
data class GymSuggestRequestDto(
    val name: String,
    val street: String,
    @SerialName("house_number") val houseNumber: String,
    val plz: String,
    val city: String? = null,
)

// ---------- Sicherheit ----------

@Serializable
data class ReportRequestDto(
    @SerialName("reported_user_id") val reportedUserId: String,
    val reason: String,
)

/** Empfangsbestätigung einer Meldung (Art. 16 Abs. 4 DSA). */
@Serializable
data class ReportAckDto(
    val reference: String,
    @SerialName("created_at") val createdAt: String,
    val message: String,
)

/** Begründete Mitteilung zu einer laufenden Maßnahme (Art. 17 DSA). */
@Serializable
data class ModerationNoticeDto(
    val action: String,
    val reason: String,
    @SerialName("action_at") val actionAt: String,
    @SerialName("muted_until") val mutedUntil: String? = null,
    @SerialName("appeal_hint") val appealHint: String,
)

// ---------- Rücktrittsrecht (§ 13a FAGG, withdrawal.py) ----------

@Serializable
data class WithdrawalRequestDto(
    val name: String,
    val email: String,
    @SerialName("contract_reference") val contractReference: String? = null,
    val message: String? = null,
    val confirmed: Boolean,
    @SerialName("request_id") val requestId: String? = null,
    val language: String? = null,
)

@Serializable
data class WithdrawalAckDto(
    val reference: String,
    @SerialName("declaration_text") val declarationText: String,
    @SerialName("confirmation_sent") val confirmationSent: Boolean,
    val message: String,
    val status: String,
)

@Serializable
data class BlockRequestDto(@SerialName("user_id") val userId: String)

/**
 * Blockierte Person für die Verwaltungsliste im Konto — entspricht
 * `backend/app/schemas.py::BlockedUserOut`. Bewusst nur das Nötigste zum
 * Wiedererkennen, kein Bio/Gym/Entfernung (siehe dortiger Docstring).
 */
@Serializable
data class BlockedUserDto(
    @SerialName("user_id") val userId: String,
    val name: String,
    val age: Int? = null,
    @SerialName("photo_url") val photoUrl: String? = null,
    @SerialName("blocked_at") val blockedAt: String? = null,
)

/** Eine eigene Meldung mit ihrem Stand — `MyReportOut` in backend/app/schemas.py. */
@Serializable
data class MyReportDto(
    val reference: String,
    @SerialName("created_at") val createdAt: String? = null,
    val reason: String,
    /** "open" oder "decided". */
    val status: String,
    /** "action_taken" oder "no_action", solange offen null. */
    val outcome: String? = null,
    @SerialName("decision_note") val decisionNote: String? = null,
    @SerialName("decided_at") val decidedAt: String? = null,
)

// ---------- Alters- und Identitätsprüfung ----------

@Serializable
data class VerificationStatusDto(
    val status: String,
    val prompts: List<String>? = null,
    /** Was als Nächstes zu tun ist: selfie | document | wait | none. */
    @SerialName("next_step") val nextStep: String? = null,
    /** Sachlicher Grund aus dem festen Katalog, wenn etwas nachzuholen ist. */
    val reason: String? = null,
    @SerialName("verification_required") val verificationRequired: Boolean = false,
    @SerialName("account_activated") val accountActivated: Boolean = true,
    // Default true: Ein aelteres Backend ohne dieses Feld soll den Schritt
    // nicht faelschlich als offen anzeigen.
    @SerialName("email_verified") val emailVerified: Boolean = true,
    @SerialName("document_types") val documentTypes: List<VerificationDocumentTypeDto>? = null,
)

@Serializable
data class VerificationDocumentTypeDto(
    val value: String,
    val label: String,
    @SerialName("needs_back") val needsBack: Boolean = false,
)

@Serializable
data class VerificationDocumentPresignRequestDto(
    @SerialName("content_type") val contentType: String,
    @SerialName("byte_size") val byteSize: Int,
)

@Serializable
data class VerificationDocumentSubmitRequestDto(
    @SerialName("document_type") val documentType: String,
    @SerialName("front_object_key") val frontObjectKey: String,
    @SerialName("back_object_key") val backObjectKey: String? = null,
)

@Serializable
data class VerificationSelfieDto(
    val prompt: String,
    @SerialName("object_key") val objectKey: String,
)

@Serializable
data class VerificationSubmitRequestDto(val selfies: List<VerificationSelfieDto>)

// ---------- PLZ-Lookup (eigenes Backend, GET /api/geo/plz/{plz}) ----------

@Serializable
data class PlzLookupDto(val plz: String, val city: String)

/** Neuen Aktivierungslink anfordern - Antwort auf POST /api/auth/email/resend. */
@Serializable
data class EmailResendResponseDto(
    val email: String,
    @SerialName("valid_hours") val validHours: Int = 24,
)

/** Token aus dem Aktivierungslink einlösen. */
@Serializable
data class EmailConfirmRequestDto(val token: String)

@Serializable
data class EmailConfirmResponseDto(
    val email: String,
    val name: String,
    val confirmed: Boolean = true,
)
