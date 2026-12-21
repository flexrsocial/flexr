package flexr.social.app.push

import flexr.social.app.data.repository.MatchRepository
import flexr.social.app.data.repository.toDomain
import flexr.social.app.domain.model.MatchSummary
import flexr.social.app.domain.model.Message
import flexr.social.app.testing.FakeFlexrApi
import flexr.social.app.testing.FakeMatchDao
import flexr.social.app.testing.FakeMessageDao
import flexr.social.app.testing.profilDto
import kotlinx.coroutines.test.runTest
import org.junit.Assert.assertEquals
import org.junit.Test
import java.time.Instant

class ChatNotificationsTest {

    private val sent = Instant.parse("2026-12-21T18:00:00Z")

    private fun unread(id: String) = MatchSummary(
        matchId = id,
        profile = profilDto(id).toDomain(),
        lastMessage = Message("m-$id", id, id, "Hallo", sent, null, false),
        unreadCount = 1,
        isOnline = false,
    )

    @Test
    fun `was der Push schon zeigt, meldet der Abgleich nicht noch einmal`() {
        val shown = mapOf("chat:a" to sent.plusSeconds(2))
        assertEquals(
            listOf("b"),
            ChatNotifications.notYetShown(listOf(unread("a"), unread("b")), shown).map { it.matchId },
        )
    }

    @Test
    fun `eine aeltere Meldung verdeckt die neue Nachricht nicht`() {
        val shown = mapOf("chat:a" to sent.minusSeconds(600))
        assertEquals(1, ChatNotifications.notYetShown(listOf(unread("a")), shown).size)
    }

    @Test
    fun `Abgleich im Hintergrund weist sich aus, der im Vordergrund nicht`() = runTest {
        val api = FakeFlexrApi()
        val repository = MatchRepository(api, FakeMatchDao(), FakeMessageDao())
        repository.refresh(background = true)
        repository.refresh()
        assertEquals(listOf("1", null), api.matchesBackground)
    }
}
