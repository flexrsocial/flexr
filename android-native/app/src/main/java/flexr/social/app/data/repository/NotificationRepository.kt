package flexr.social.app.data.repository

import flexr.social.app.core.network.apiCall
import flexr.social.app.data.remote.FlexrApi
import flexr.social.app.data.remote.dto.MarkDeliveredRequestDto
import flexr.social.app.domain.model.PushNotification
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Abholfach für die vom Server bereitgelegten App-Benachrichtigungen.
 *
 * Rückfall: Neues Match, wartende Profile und Erinnerungen schickt der Server
 * seit 21.12.2026 sofort per FCM. Hier liegt nur, was kein Gerät angenommen
 * hat. Ob ein Anlass überhaupt im Fach landet, entscheidet der Server
 * anhand der Schalter unter "Benachrichtigungen"; die App zeigt nur an, was
 * ihr gereicht wird.
 */
@Singleton
class NotificationRepository @Inject constructor(
    private val api: FlexrApi,
) {

    suspend fun pending(): List<PushNotification> =
        apiCall { api.pendingNotifications() }.map { it.toDomain() }

    /**
     * Quittiert erst nach dem Anzeigen, nicht beim Abholen: bricht der
     * Hintergrundlauf dazwischen ab, kommt die Nachricht im nächsten Durchgang
     * erneut — besser doppelt als verschluckt.
     */
    suspend fun markDelivered(ids: List<String>) {
        if (ids.isEmpty()) return
        apiCall { api.markNotificationsDelivered(MarkDeliveredRequestDto(ids)) }
    }
}
