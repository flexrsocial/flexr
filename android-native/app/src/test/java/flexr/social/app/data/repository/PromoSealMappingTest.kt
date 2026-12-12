package flexr.social.app.data.repository

import flexr.social.app.data.remote.dto.PromoStatusDto
import org.junit.Assert.assertEquals
import org.junit.Assert.assertFalse
import org.junit.Assert.assertTrue
import org.junit.Test

/** Siegel mit Livezaehler (GET /api/billing/promo, seit 12.12.2026). */
class PromoSealMappingTest {

    @Test
    fun `laufende Aktion wird gezeigt`() {
        val status = PromoStatusDto(active = true, slotsTotal = 100, slotsLeft = 97, months = 3).toDomain()
        assertTrue(status.visible)
        assertEquals(97, status.left)
        assertEquals(0.97f, status.fraction, 0.001f)
    }

    @Test
    fun `ohne Plaetze oder inaktiv verschwindet das Siegel`() {
        assertFalse(PromoStatusDto(active = true, slotsTotal = 100, slotsLeft = 0, months = 3).toDomain().visible)
        assertFalse(PromoStatusDto(active = false, slotsTotal = 100, slotsLeft = 50, months = 3).toDomain().visible)
        assertFalse(PromoStatusDto().toDomain().visible)
    }

    @Test
    fun `Balken zeigt bei einem Platz noch einen Strich und nie mehr als voll`() {
        assertEquals(0.02f, PromoStatusDto(true, 100, 1, 3).toDomain().fraction, 0.001f)
        val gesenkt = PromoStatusDto(true, 50, 80, 3).toDomain()
        assertEquals(50, gesenkt.left)
        assertEquals(1f, gesenkt.fraction, 0.001f)
    }
}
