package flexr.social.app.data.repository

import flexr.social.app.data.remote.dto.MembershipStatusDto
import java.time.Instant
import org.junit.Assert.assertEquals
import org.junit.Assert.assertNull
import org.junit.Test

/** Geschenktes Premium aus der Pruefungs-Aktion (Server seit 12.12.2026). */
class PromoPremiumMappingTest {

    @Test
    fun `promo_premium_until ohne Zeitzone gilt als UTC`() {
        val dto = MembershipStatusDto(isPremium = true, promoPremiumUntil = "2027-03-12T08:00:00")
        assertEquals(Instant.parse("2027-03-12T08:00:00Z"), dto.toDomain().promoPremiumUntil)
    }

    @Test
    fun `ohne Aktion bleibt das Feld leer`() {
        assertNull(MembershipStatusDto(isPremium = true).toDomain().promoPremiumUntil)
    }
}
