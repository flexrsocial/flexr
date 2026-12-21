package flexr.social.app.push

import android.Manifest
import android.app.PendingIntent
import android.content.Intent
import android.content.pm.PackageManager
import androidx.core.app.NotificationCompat
import androidx.core.app.NotificationManagerCompat
import androidx.core.content.ContextCompat
import com.google.firebase.messaging.FirebaseMessagingService
import com.google.firebase.messaging.RemoteMessage
import dagger.hilt.android.AndroidEntryPoint
import flexr.social.app.FlexrApplication
import flexr.social.app.MainActivity
import flexr.social.app.R
import kotlinx.coroutines.CoroutineScope
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.SupervisorJob
import kotlinx.coroutines.launch
import javax.inject.Inject

/**
 * Nimmt echte Push-Nachrichten entgegen.
 *
 * **Warum es diesen Dienst gibt.** Bis zum 17.09.2026 holten sich die Apps ihre
 * Benachrichtigungen selbst ab — auf Android per WorkManager. Das hat eine
 * Decke, die keine Einstellung verschiebt: 15 Minuten ist das kürzeste zulässige
 * Intervall, im Doze-Modus schiebt Android den Lauf in die nächste
 * Wartungsphase, und nach einem erzwungenen Beenden läuft gar nichts mehr.
 * Gemeldet wurde genau das — eine Chatnachricht kam erst an, als die App eine
 * Stunde später von Hand gestartet wurde.
 *
 * Über FCM schickt der Server, und das Gerät wacht dafür auf (der Server setzt
 * dazu `priority: high`, siehe `backend/app/push.py`).
 *
 * Der WorkManager-Abgleich bleibt **zusätzlich** bestehen: Er ist der Fallback,
 * wenn Push nicht eingerichtet ist, die Play-Dienste fehlen oder eine
 * Zustellung verlorengeht.
 */
@AndroidEntryPoint
class FlexrMessagingService : FirebaseMessagingService() {

    @Inject
    lateinit var tokenRegistrar: PushTokenRegistrar

    @Inject
    lateinit var chatNotifications: ChatNotifications

    private val scope = CoroutineScope(SupervisorJob() + Dispatchers.IO)

    /**
     * Firebase vergibt den Token neu, wenn die App neu installiert wird, Daten
     * gelöscht werden oder der Token altert. Ohne dieses Nachmelden wäre das
     * Gerät danach still — der Server schickte an eine Adresse, die es nicht
     * mehr gibt.
     */
    override fun onNewToken(token: String) {
        scope.launch { tokenRegistrar.registrieren(token) }
    }

    override fun onMessageReceived(message: RemoteMessage) {
        val granted = ContextCompat.checkSelfPermission(
            this, Manifest.permission.POST_NOTIFICATIONS,
        ) == PackageManager.PERMISSION_GRANTED
        if (!granted) return

        val tag = message.notification?.tag
        if (chatNotifications.isOnScreen(tag)) return

        // Titel und Text kommen fertig vom Server. Bewusst dort und nicht hier
        // zusammengesetzt: Der Server kennt die Profilsprache des Empfängers,
        // und er zensiert den Text, bevor er ihn auf einen gesperrten
        // Bildschirm schickt (siehe routers/messages.py).
        val titel = message.notification?.title ?: message.data["title"] ?: return
        val text = message.notification?.body ?: message.data["body"].orEmpty()

        val intent = Intent(this, MainActivity::class.java).apply {
            flags = Intent.FLAG_ACTIVITY_CLEAR_TOP or Intent.FLAG_ACTIVITY_SINGLE_TOP
            // MainActivity prüft den Wert gegen die bekannten Reiter.
            putExtra(DATA_TARGET, message.data[DATA_TARGET])
        }
        val pendingIntent = PendingIntent.getActivity(
            // Eigener Request-Code je Meldung, sonst überschreibt die nächste
            // das Ziel der vorigen (FLAG_UPDATE_CURRENT).
            this, (tag ?: message.messageId).hashCode(), intent,
            PendingIntent.FLAG_UPDATE_CURRENT or PendingIntent.FLAG_IMMUTABLE,
        )

        val isActivity = message.notification?.channelId == FlexrApplication.CHANNEL_ACTIVITY
        val channel = if (isActivity) FlexrApplication.CHANNEL_ACTIVITY else FlexrApplication.CHANNEL_MESSAGES
        val notification = NotificationCompat.Builder(this, channel)
            .setSmallIcon(R.drawable.ic_dumbbell)
            .setColor(android.graphics.Color.parseColor("#FF5A1F"))
            .setContentTitle(titel)
            .setContentText(text)
            .setStyle(NotificationCompat.BigTextStyle().bigText(text))
            .setContentIntent(pendingIntent)
            .setCategory(
                if (isActivity) NotificationCompat.CATEGORY_SOCIAL else NotificationCompat.CATEGORY_MESSAGE,
            )
            .setAutoCancel(true)
            .build()

        // Kennung und Nummer wie beim Firebase-SDK, das im Hintergrund selbst
        // zeichnet: Dieselbe Unterhaltung ersetzt ihre Meldung in jedem Fall.
        NotificationManagerCompat.from(this).notify(
            tag ?: message.messageId,
            ChatNotifications.PUSH_NOTIFICATION_ID,
            notification,
        )
    }

    companion object {
        /**
         * Schluessel des Ziels in der Datennutzlast des Servers (siehe
         * `backend/app/push.py`).
         *
         * Steht hier und nicht nur als Zeichenkette in [onMessageReceived],
         * weil ihn eine zweite Stelle braucht: Ist die App **beendet**, zeigt
         * das Firebase-SDK die Benachrichtigung selbst an und legt die
         * Datennutzlast als Extras in den Start-Intent - unter genau diesem
         * Namen. [MainActivity] liest ihn dort aus.
         */
        const val DATA_TARGET = "target"
    }
}
