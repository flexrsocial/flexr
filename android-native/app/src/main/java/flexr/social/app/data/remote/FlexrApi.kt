package flexr.social.app.data.remote

import flexr.social.app.data.remote.dto.AddPhotoRequestDto
import flexr.social.app.data.remote.dto.EmailChangeRequestDto
import flexr.social.app.data.remote.dto.OkResponseDto
import flexr.social.app.data.remote.dto.PromoStatusDto
import flexr.social.app.data.remote.dto.PasswordChangeRequestDto
import flexr.social.app.data.remote.dto.PasswordForgotRequestDto
import flexr.social.app.data.remote.dto.PasswordResetRequestDto
import flexr.social.app.data.remote.dto.AgeCheckRequestDto
import flexr.social.app.data.remote.dto.AgeCheckResponseDto
import flexr.social.app.data.remote.dto.EmailConfirmRequestDto
import flexr.social.app.data.remote.dto.EmailConfirmResponseDto
import flexr.social.app.data.remote.dto.EmailResendResponseDto
import flexr.social.app.data.remote.dto.BlockRequestDto
import flexr.social.app.data.remote.dto.BlockedUserDto
import flexr.social.app.data.remote.dto.CheckoutRequestDto
import flexr.social.app.data.remote.dto.CheckoutUrlDto
import flexr.social.app.data.remote.dto.ConsentDto
import flexr.social.app.data.remote.dto.GooglePurchaseRequestDto
import flexr.social.app.data.remote.dto.StorePurchaseResultDto
import flexr.social.app.data.remote.dto.ConsentGrantRequestDto
import flexr.social.app.data.remote.dto.ConsentGrantResponseDto
import flexr.social.app.data.remote.dto.ConsentRevokeRequestDto
import flexr.social.app.data.remote.dto.ConsentRevokeResponseDto
import flexr.social.app.data.remote.dto.DeleteAccountRequestDto
import flexr.social.app.data.remote.dto.GymDto
import flexr.social.app.data.remote.dto.GymSuggestRequestDto
import flexr.social.app.data.remote.dto.IncomingLikesDto
import flexr.social.app.data.remote.dto.LoginRequestDto
import flexr.social.app.data.remote.dto.MarkDeliveredRequestDto
import flexr.social.app.data.remote.dto.MatchDto
import flexr.social.app.data.remote.dto.MembershipStatusDto
import flexr.social.app.data.remote.dto.MessageDto
import flexr.social.app.data.remote.dto.ModerationNoticeDto
import flexr.social.app.data.remote.dto.MyProfileDto
import flexr.social.app.data.remote.dto.MyReportDto
import flexr.social.app.data.remote.dto.NotificationSettingsRequestDto
import flexr.social.app.data.remote.dto.PlzLookupDto
import flexr.social.app.data.remote.dto.PortalUrlDto
import flexr.social.app.data.remote.dto.PushTokenRequestDto
import flexr.social.app.data.remote.dto.PresignPhotoRequestDto
import flexr.social.app.data.remote.dto.PresignPhotoResponseDto
import flexr.social.app.data.remote.dto.ProfileDto
import flexr.social.app.data.remote.dto.PushNotificationDto
import flexr.social.app.data.remote.dto.RegisterRequestDto
import flexr.social.app.data.remote.dto.ReorderPhotosRequestDto
import flexr.social.app.data.remote.dto.ReportAckDto
import flexr.social.app.data.remote.dto.ReportRequestDto
import flexr.social.app.data.remote.dto.SendMessageRequestDto
import flexr.social.app.data.remote.dto.RewindResultDto
import flexr.social.app.data.remote.dto.SwipeRequestDto
import flexr.social.app.data.remote.dto.SwipeResultDto
import flexr.social.app.data.remote.dto.TokenResponseDto
import flexr.social.app.data.remote.dto.RestoreKeyDeleteRequestDto
import flexr.social.app.data.remote.dto.RestoreKeyLoginRequestDto
import flexr.social.app.data.remote.dto.RestoreKeyOptionsDto
import flexr.social.app.data.remote.dto.RestoreKeyRegisterRequestDto
import flexr.social.app.data.remote.dto.RestoreKeyRegisterResponseDto
import flexr.social.app.data.remote.dto.VerificationDocumentPresignRequestDto
import flexr.social.app.data.remote.dto.VerificationDocumentSubmitRequestDto
import flexr.social.app.data.remote.dto.VerificationStatusDto
import flexr.social.app.data.remote.dto.VerificationSubmitRequestDto
import flexr.social.app.data.remote.dto.WithdrawalAckDto
import flexr.social.app.data.remote.dto.WithdrawalRequestDto
import okhttp3.RequestBody
import retrofit2.http.Body
import retrofit2.http.DELETE
import retrofit2.http.GET
import retrofit2.http.HTTP
import retrofit2.http.Header
import retrofit2.http.PATCH
import retrofit2.http.POST
import retrofit2.http.PUT
import retrofit2.http.Path
import retrofit2.http.Query
import retrofit2.http.Url

/**
 * Vollständige Abbildung der FastAPI-Router aus backend/app/routers/.
 * Ein Endpunkt pro Methode, gleiche Pfade wie im Web-Frontend.
 */
interface FlexrApi {

    // ---------- auth.py ----------

    @POST("api/auth/register")
    suspend fun register(@Body body: RegisterRequestDto): TokenResponseDto

    @POST("api/auth/login")
    suspend fun login(@Body body: LoginRequestDto): TokenResponseDto

    /**
     * Macht eine Selbstlöschung innerhalb der 30-Tage-Karenzzeit rückgängig.
     * Nimmt dieselben Zugangsdaten wie [login] entgegen (siehe
     * routers/auth.reactivate).
     */
    @POST("api/auth/reactivate")
    suspend fun reactivate(@Body body: LoginRequestDto): TokenResponseDto

    // Restore Key: Anmeldung nach dem Geraetewechsel (data/restore/RestoreKeyManager.kt)

    @POST("api/auth/restore-key/options")
    suspend fun restoreKeyOptions(): RestoreKeyOptionsDto

    @POST("api/auth/restore-key")
    suspend fun registerRestoreKey(@Body body: RestoreKeyRegisterRequestDto): RestoreKeyRegisterResponseDto

    @POST("api/auth/restore-key/delete")
    suspend fun deleteRestoreKey(@Body body: RestoreKeyDeleteRequestDto): OkResponseDto

    @POST("api/auth/restore-key/login/options")
    suspend fun restoreKeyLoginOptions(): RestoreKeyOptionsDto

    @POST("api/auth/restore-key/login")
    suspend fun restoreKeyLogin(@Body body: RestoreKeyLoginRequestDto): TokenResponseDto

    /** Zuruecksetz-Link per Mail anfordern. */
    @POST("api/auth/password/forgot")
    suspend fun forgotPassword(@Body body: PasswordForgotRequestDto): OkResponseDto

    /**
     * Token aus dem Mail-Link einloesen und direkt anmelden. Seit 2.7.38 in
     * der App (Link `https://flexr.social/app/open/?reset=...`), vorher nur
     * im Browser.
     */
    @POST("api/auth/password/reset")
    suspend fun resetPassword(@Body body: PasswordResetRequestDto): TokenResponseDto

    /**
     * Altersprüfung fürs Registrierungsformular. Verbindlich bleibt dieselbe
     * Prüfung in /register — dieser Aufruf verhindert nur, dass jemand unter 18
     * das Formular weiter ausfüllt.
     */
    /** Neuen Aktivierungslink anfordern (nur fuer unbestaetigte Adressen). */
    @POST("api/auth/email/resend")
    suspend fun resendVerificationEmail(): EmailResendResponseDto

    /** Token aus dem Aktivierungslink einloesen - braucht keine Anmeldung. */
    @POST("api/auth/email/confirm")
    suspend fun confirmEmail(@Body body: EmailConfirmRequestDto): EmailConfirmResponseDto

    @POST("api/auth/age-check")
    suspend fun checkAge(@Body body: AgeCheckRequestDto): AgeCheckResponseDto

    // ---------- profiles.py ----------

    @GET("api/profiles/me")
    suspend fun getMyProfile(): MyProfileDto

    @PATCH("api/profiles/me")
    suspend fun updateMyProfile(@Body body: flexr.social.app.data.remote.dto.UpdateProfileRequestDto): MyProfileDto

    /** DELETE mit Body — Retrofits @DELETE erlaubt das nicht, @HTTP schon. */
    @HTTP(method = "DELETE", path = "api/profiles/me", hasBody = true)
    suspend fun deleteMyAccount(@Body body: DeleteAccountRequestDto)

    /** Beendet alle anderen Sitzungen - die Antwort traegt einen frischen Token. */
    @POST("api/profiles/me/password")
    suspend fun changePassword(@Body body: PasswordChangeRequestDto): TokenResponseDto

    @POST("api/profiles/me/email")
    suspend fun changeEmail(@Body body: EmailChangeRequestDto): MyProfileDto

    @GET("api/profiles/me/consents")
    suspend fun getMyConsents(): List<ConsentDto>

    @POST("api/profiles/me/consents/revoke")
    suspend fun revokeMyConsent(@Body body: ConsentRevokeRequestDto): ConsentRevokeResponseDto

    @POST("api/profiles/me/consents/grant")
    suspend fun grantMyConsent(@Body body: ConsentGrantRequestDto): ConsentGrantResponseDto


    @POST("api/profiles/me/photos/presign")
    suspend fun presignPhoto(@Body body: PresignPhotoRequestDto): PresignPhotoResponseDto

    @POST("api/profiles/me/photos")
    suspend fun addPhoto(@Body body: AddPhotoRequestDto): MyProfileDto

    @DELETE("api/profiles/me/photos/{photoId}")
    suspend fun deletePhoto(@Path("photoId") photoId: String): MyProfileDto

    /** Reihenfolge der eigenen Fotos - photos[0] ist das Hauptfoto. */
    @PUT("api/profiles/me/photos/order")
    suspend fun reorderPhotos(@Body body: ReorderPhotosRequestDto): MyProfileDto

    @PATCH("api/profiles/me/notifications")
    suspend fun updateNotificationSettings(
        @Body body: NotificationSettingsRequestDto,
    ): MyProfileDto

    // ---------- notifications.py ----------

    /**
     * Bereitliegende App-Benachrichtigungen abholen.
     *
     * X-Flexr-Background markiert den Abruf als Hintergrundabgleich: ohne den
     * Header wuerde ausgerechnet der Poller, der die Inaktivitaets-Erinnerung
     * ausliefern soll, den Nutzer dauerhaft als aktiv erscheinen lassen.
     */
    @GET("api/notifications/pending")
    suspend fun pendingNotifications(
        @Header("X-Flexr-Background") background: String = "1",
    ): List<PushNotificationDto>

    /**
     * Gerätetoken für echte Push-Zustellung anmelden.
     *
     * Wird nach dem Anmelden und bei jedem Start aufgerufen sowie immer, wenn
     * Firebase den Token erneuert. Mehrfaches Anmelden ist der Normalfall.
     */
    @POST("api/notifications/token")
    suspend fun registerPushToken(@Body body: PushTokenRequestDto)

    /**
     * Gerätetoken abmelden. `HTTP` statt `DELETE`, weil Retrofits `@DELETE`
     * keinen Rumpf zulässt - der Server braucht aber den Token, um zu wissen,
     * welches Gerät gemeint ist.
     */
    @HTTP(method = "DELETE", path = "api/notifications/token", hasBody = true)
    suspend fun unregisterPushToken(@Body body: PushTokenRequestDto)

    @POST("api/notifications/delivered")
    suspend fun markNotificationsDelivered(
        @Body body: MarkDeliveredRequestDto,
        @Header("X-Flexr-Background") background: String = "1",
    )

    // ---------- swipes.py ----------

    @GET("api/swipes/deck")
    suspend fun getDeck(): List<ProfileDto>

    @POST("api/swipes")
    suspend fun swipe(@Body body: SwipeRequestDto): SwipeResultDto

    /**
     * Wer mich geliket hat. Ohne Premium kommt keine Fehlermeldung, sondern
     * nur die Anzahl ohne Profile (`premium_required = true`).
     */
    @GET("api/swipes/incoming")
    suspend fun incomingLikes(): IncomingLikesDto

    /** Letzten Swipe zuruecknehmen - nur mit Premium, sonst 403. */
    @POST("api/swipes/rewind")
    suspend fun rewindLastSwipe(): RewindResultDto

    // ---------- matches.py / messages.py ----------

    /**
     * [background] = "1" beim Abgleich durch den NewMessageWorker (siehe
     * [pendingNotifications]). Bis 2.7.50 fehlte das: Alle 15 Minuten galt der
     * Nutzer als aktiv, stand als online da, und der Server hielt Matches und
     * Erinnerungen für gesehen - sie kamen nie an.
     */
    @GET("api/matches")
    suspend fun getMatches(@Header("X-Flexr-Background") background: String? = null): List<MatchDto>

    @DELETE("api/matches/{matchId}")
    suspend fun unmatch(@Path("matchId") matchId: String)

    @GET("api/matches/{matchId}/messages")
    suspend fun getMessages(@Path("matchId") matchId: String): List<MessageDto>

    @POST("api/matches/{matchId}/messages")
    suspend fun sendMessage(
        @Path("matchId") matchId: String,
        @Body body: SendMessageRequestDto,
    ): MessageDto

    @DELETE("api/matches/{matchId}/messages")
    suspend fun clearMessages(@Path("matchId") matchId: String)

    @DELETE("api/matches/{matchId}/chat")
    suspend fun deleteChat(@Path("matchId") matchId: String)

    // ---------- billing.py ----------

    @GET("api/billing/status")
    suspend fun getMembershipStatus(): MembershipStatusDto

    /** Restplaetze der Premium-Aktion, ohne Anmeldung (Siegel, seit 12.12.2026). */
    @GET("api/billing/promo")
    suspend fun getPromoStatus(): PromoStatusDto

    @POST("api/billing/checkout")
    suspend fun createCheckout(@Body body: CheckoutRequestDto): CheckoutUrlDto

    @POST("api/billing/portal")
    suspend fun createPortal(): PortalUrlDto

    /**
     * Einen Play-Kauf einreichen.
     *
     * Wird nach jedem Kauf aufgerufen und ausserdem beim Start fuer alle
     * laufenden Kaeufe. Das zweite ist kein Beiwerk: Wer beim Kauf gerade
     * keine Verbindung hatte oder das Geraet gewechselt hat, bekommt sein
     * Premium dadurch von selbst zurueck - ohne einen Knopf "Kauf
     * wiederherstellen", den er erst suchen muesste.
     */
    @POST("api/billing/google/purchase")
    suspend fun submitGooglePurchase(
        @Body body: GooglePurchaseRequestDto,
    ): StorePurchaseResultDto

    // ---------- safety.py ----------

    @POST("api/reports")
    suspend fun report(@Body body: ReportRequestDto): ReportAckDto

    @GET("api/moderation/notice")
    suspend fun moderationNotice(): ModerationNoticeDto?

    @POST("api/blocks")
    suspend fun block(@Body body: BlockRequestDto)

    @GET("api/blocks")
    suspend fun listBlocks(): List<String>

    // Eigene Methode statt eines Defaultwerts auf listBlocks(): Retrofit
    // unterscheidet Endpunkte über die volle Signatur, ein zusätzlicher
    // Query-Parameter reicht dafür. Der Server-Standard (ohne ?detail=true)
    // bleibt bewusst die reine ID-Liste, siehe Docstring in safety.py.
    @GET("api/blocks")
    suspend fun listBlockedUsers(@Query("detail") detail: Boolean = true): List<BlockedUserDto>

    @DELETE("api/blocks/{userId}")
    suspend fun unblock(@Path("userId") userId: String)

    /** Eigene Meldungen mit Stand und Begründung (Art. 16 Abs. 5 DSA). */
    @GET("api/reports/mine")
    suspend fun listMyReports(): List<MyReportDto>

    // ---------- withdrawal.py ----------

    /**
     * Online-Rücktrittsfunktion (§ 13a FAGG) — direkt aus der App statt aus
     * einem Custom Tab auf flexr.social/widerruf.html. Braucht keine Anmeldung;
     * ein mitgeschickter Token ordnet die Erklärung nur zusätzlich dem Konto zu.
     */
    @POST("api/withdrawal")
    suspend fun declareWithdrawal(@Body body: WithdrawalRequestDto): WithdrawalAckDto

    // ---------- gyms.py ----------

    /** near: schon eingegebene PLZ - nahe Studios kommen dann zuerst. */
    @GET("api/gyms")
    suspend fun searchGyms(
        @Query("q") query: String,
        @Query("near") near: String? = null,
    ): List<GymDto>

    @POST("api/gyms/suggest")
    suspend fun suggestGym(@Body body: GymSuggestRequestDto): GymDto

    // ---------- geo.py ----------

    @GET("api/geo/plz/{plz}")
    suspend fun lookupPostalCode(@Path("plz") plz: String): PlzLookupDto

    // ---------- verification.py ----------

    @GET("api/verification/status")
    suspend fun getVerificationStatus(): VerificationStatusDto

    @POST("api/verification/start")
    suspend fun startVerification(): VerificationStatusDto

    @POST("api/verification/selfies/presign")
    suspend fun presignSelfie(@Body body: PresignPhotoRequestDto): PresignPhotoResponseDto

    @POST("api/verification/submit")
    suspend fun submitVerification(@Body body: VerificationSubmitRequestDto): VerificationStatusDto

    /** Schritt 2: amtlicher Lichtbildausweis, privat abgelegt und nur temporär. */
    @POST("api/verification/document/presign")
    suspend fun presignDocument(
        @Body body: VerificationDocumentPresignRequestDto,
    ): PresignPhotoResponseDto

    @POST("api/verification/document/submit")
    suspend fun submitDocument(
        @Body body: VerificationDocumentSubmitRequestDto,
    ): VerificationStatusDto

    /** Eingereichte Aufnahmen zurückziehen, solange niemand geprüft hat. */
    @DELETE("api/verification/document")
    suspend fun discardDocuments(): VerificationStatusDto

    // ---------- Objekt-Storage (Presigned PUT, absolute URL) ----------

    /**
     * Lädt eine Bilddatei direkt in den Objekt-Storage (S3/Cloudflare R2).
     * Bewusst absolut adressiert (@Url) — es fließen keine Bilddaten durchs Backend.
     */
    @PUT
    suspend fun uploadToPresignedUrl(
        @Url url: String,
        @Header("Content-Type") contentType: String,
        @Body body: RequestBody,
    )
}
