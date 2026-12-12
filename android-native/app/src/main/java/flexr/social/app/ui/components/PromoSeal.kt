package flexr.social.app.ui.components

import androidx.compose.foundation.background
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.compose.LocalLifecycleOwner
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.lifecycle.repeatOnLifecycle
import dagger.hilt.android.lifecycle.HiltViewModel
import flexr.social.app.R
import flexr.social.app.core.designsystem.theme.FlexrTheme
import flexr.social.app.core.designsystem.theme.Oswald
import flexr.social.app.data.repository.BillingRepository
import flexr.social.app.domain.model.PromoStatus
import javax.inject.Inject
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * Siegel mit Livezaehler fuer die Premium-Aktion (seit 12.12.2026, wie
 * `frontend/promo-seal.js` in der Web-App).
 *
 * Zeigt die echte Restzahl aus `GET /api/billing/promo` (Entscheidung des
 * Betreibers) und fragt jede Minute neu, solange der Bildschirm sichtbar ist.
 * Laeuft keine Aktion oder ist der Server nicht erreichbar, zeichnet es
 * nichts - es verschwindet also von selbst, wenn die Plaetze vergeben sind.
 */
enum class PromoSealVariant { REGISTER, GATE }

@HiltViewModel
class PromoSealViewModel @Inject constructor(
    private val billing: BillingRepository,
) : ViewModel() {

    private val _status = MutableStateFlow<PromoStatus?>(null)
    val status: StateFlow<PromoStatus?> = _status.asStateFlow()

    suspend fun refresh() {
        // Offline oder Fehler: den letzten Stand stehen lassen.
        runCatching { billing.promoStatus() }.onSuccess { _status.value = it }
    }

    companion object {
        const val REFRESH_MS = 60_000L
    }
}

@Composable
fun PromoSeal(
    variant: PromoSealVariant,
    modifier: Modifier = Modifier,
    viewModel: PromoSealViewModel = hiltViewModel(),
) {
    val status by viewModel.status.collectAsStateWithLifecycle()
    val lifecycle = LocalLifecycleOwner.current.lifecycle
    LaunchedEffect(lifecycle) {
        lifecycle.repeatOnLifecycle(Lifecycle.State.RESUMED) {
            while (true) {
                viewModel.refresh()
                // Aktion vorbei: nicht weiter fragen (bis zum naechsten Oeffnen).
                if (viewModel.status.value?.visible == false) break
                delay(PromoSealViewModel.REFRESH_MS)
            }
        }
    }
    status?.takeIf { it.visible }?.let { PromoSealContent(it, variant, modifier) }
}

@Composable
fun PromoSealContent(status: PromoStatus, variant: PromoSealVariant, modifier: Modifier = Modifier) {
    // Vollflaechig im Marken-Orange mit dunkler Schrift wie die orangen
    // Knoepfe (DESIGN.md Punkt 3) - gleiches Bild wie in der Web-App.
    val colors = FlexrTheme.colors
    val ink = colors.plateInk
    val shape = RoundedCornerShape(16.dp)
    val left = status.left
    val description = pluralStringResource(
        R.plurals.promo_seal_a11y, left, status.months, left, status.slotsTotal,
    )
    val countText = pluralStringResource(R.plurals.promo_seal_count, left, left, status.slotsTotal)
    // Die Zahl gross in Oswald hervorheben, wie im Web.
    val count = buildAnnotatedString {
        val number = left.toString()
        val at = countText.indexOf(number)
        if (at < 0) {
            append(countText)
        } else {
            append(countText.substring(0, at))
            withStyle(SpanStyle(fontFamily = Oswald, fontWeight = FontWeight.Bold, fontSize = 28.sp)) {
                append(number)
            }
            append(countText.substring(at + number.length))
        }
    }

    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(colors.plate, shape)
            .padding(start = 16.dp, top = 13.dp, end = 16.dp, bottom = 14.dp)
            .clearAndSetSemantics {
                contentDescription = description
                liveRegion = LiveRegionMode.Polite
            },
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            Text(
                stringResource(R.string.promo_seal_eyebrow, status.slotsTotal).uppercase(),
                modifier = Modifier.weight(1f),
                fontFamily = Oswald, fontWeight = FontWeight.SemiBold, fontSize = 11.5.sp,
                letterSpacing = 1.8.sp, color = ink,
            )
            Box(Modifier.size(7.dp).background(ink, CircleShape))
            Spacer(Modifier.size(6.dp))
            Text(
                stringResource(R.string.promo_seal_live).uppercase(),
                fontFamily = Oswald, fontWeight = FontWeight.SemiBold, fontSize = 11.5.sp,
                letterSpacing = 1.8.sp, color = ink,
            )
        }
        Text(
            stringResource(R.string.promo_seal_head, status.months).uppercase(),
            modifier = Modifier.padding(top = 6.dp, bottom = 4.dp),
            fontFamily = Oswald, fontWeight = FontWeight.Bold, fontSize = 24.sp, lineHeight = 26.sp,
            color = ink,
        )
        Text(count, fontSize = 14.5.sp, fontWeight = FontWeight.SemiBold, color = ink)
        Spacer(Modifier.height(8.dp))
        Box(
            Modifier
                .fillMaxWidth()
                .height(6.dp)
                .background(ink.copy(alpha = 0.2f), RoundedCornerShape(3.dp)),
        ) {
            Box(
                Modifier
                    .fillMaxWidth(status.fraction)
                    .fillMaxHeight()
                    .background(ink, RoundedCornerShape(3.dp)),
            )
        }
        Spacer(Modifier.height(8.dp))
        Text(
            if (variant == PromoSealVariant.GATE) {
                stringResource(R.string.promo_seal_fine_gate, status.months)
            } else {
                stringResource(R.string.promo_seal_fine, status.slotsTotal)
            },
            fontSize = 12.sp, lineHeight = 16.sp, color = ink.copy(alpha = 0.8f),
        )
    }
}
