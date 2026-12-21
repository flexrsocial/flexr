package flexr.social.app.push

import android.content.Context
import androidx.core.app.NotificationManagerCompat
import dagger.hilt.android.qualifiers.ApplicationContext
import flexr.social.app.domain.model.MatchSummary
import flexr.social.app.notifications.NewMessageWorker
import java.time.Instant
import javax.inject.Inject
import javax.inject.Singleton

/**
 * Verbindet die Benachrichtigungen mit dem, was gerade zu sehen ist.
 *
 * Der Server legt jede Chat-Meldung unter `chat:<matchId>` ab
 * (`routers/messages.py`). Diese Kennung gilt auch für Meldungen, die das
 * Firebase-SDK im Hintergrund selbst zeichnet. Damit lässt sich eine Meldung
 * wegräumen, sobald der Chat offen ist, und der 15-Minuten-Abgleich meldet
 * nicht ein zweites Mal, was schon in der Leiste steht. Bis 2.7.50 passierte
 * beides nicht.
 */
@Singleton
class ChatNotifications @Inject constructor(
    @param:ApplicationContext private val context: Context,
) {

    @Volatile
    private var openMatchId: String? = null

    /** Der Chat ist sichtbar: seine Meldung ist erledigt, neue braucht es nicht. */
    fun onChatVisible(matchId: String) {
        openMatchId = matchId
        NotificationManagerCompat.from(context).run {
            cancel(chatTag(matchId), PUSH_NOTIFICATION_ID)
            cancel(NewMessageWorker.NOTIFICATION_ID)
        }
    }

    fun onChatHidden(matchId: String) {
        if (openMatchId == matchId) openMatchId = null
    }

    /** Wer den Chat vor sich hat, liest die Nachricht dort. */
    fun isOnScreen(tag: String?): Boolean = tag != null && openMatchId?.let(::chatTag) == tag

    /** Wann welche Push-Meldung angezeigt wurde, nach Kennung. */
    fun shownPushes(): Map<String, Instant> =
        NotificationManagerCompat.from(context).activeNotifications
            .filter { it.id == PUSH_NOTIFICATION_ID && it.tag != null }
            .associate { it.tag to Instant.ofEpochMilli(it.postTime) }

    companion object {
        /** Feste Nummer des Firebase-SDK für selbst gezeichnete Meldungen. */
        const val PUSH_NOTIFICATION_ID = 0

        fun chatTag(matchId: String) = "chat:$matchId"

        /**
         * Ungelesene Unterhaltungen, deren jüngste Nachricht noch in keiner
         * Push-Meldung steht. Eine Minute Spielraum, weil die Uhr des Geräts
         * gegen die des Servers verglichen wird.
         */
        fun notYetShown(unread: List<MatchSummary>, shown: Map<String, Instant>): List<MatchSummary> =
            unread.filter { match ->
                val shownAt = shown[chatTag(match.matchId)]
                val sentAt = match.lastMessage?.createdAt
                shownAt == null || sentAt == null || shownAt.isBefore(sentAt.minusSeconds(60))
            }
    }
}
