package flexr.social.app.ui.components

import android.graphics.Paint
import android.graphics.Path
import android.graphics.Typeface
import android.os.Build
import androidx.compose.animation.core.LinearEasing
import androidx.compose.animation.core.animateFloat
import androidx.compose.animation.core.infiniteRepeatable
import androidx.compose.animation.core.rememberInfiniteTransition
import androidx.compose.animation.core.tween
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.remember
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.drawscope.Stroke
import androidx.compose.ui.graphics.drawscope.rotate
import androidx.compose.ui.graphics.nativeCanvas
import androidx.compose.ui.graphics.toArgb
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.pluralStringResource
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.LiveRegionMode
import androidx.compose.ui.semantics.clearAndSetSemantics
import androidx.compose.ui.semantics.contentDescription
import androidx.compose.ui.semantics.liveRegion
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.Dp
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.res.ResourcesCompat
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
import kotlin.math.PI
import kotlin.math.cos
import kotlin.math.sin
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow

/**
 * Siegel mit Livezaehler fuer die Premium-Aktion (seit 12.12.2026, wie
 * `frontend/promo-seal.js` in der Web-App).
 *
 * Gestaltung wie im Web (Stand 12.12.2026, DESIGN.md): ein runder Lime-Stempel
 * mit gewelltem Rand und umlaufender, langsam drehender Schrift klebt schraeg
 * auf einer flachen dunklen Karte. Die Restzahl steht gross in Oswald, der
 * Stand als 20 Striche (frei = Kreide, vergeben = Stahl). Keine Verlaeufe,
 * kein Leuchten, keine Eyebrow-Zeile.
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
    val colors = FlexrTheme.colors
    val left = status.left
    val description = pluralStringResource(
        R.plurals.promo_seal_a11y, left, status.months, left, status.slotsTotal,
    )
    val label = pluralStringResource(R.plurals.promo_seal_label, left)
    val shape = RoundedCornerShape(20.dp)
    // Strich-Anzeige: 20 Striche, mindestens einer frei, solange es Plaetze gibt.
    val freeTicks = ((left * TICKS + status.slotsTotal - 1) / status.slotsTotal).coerceIn(1, TICKS)

    Column(
        modifier = modifier
            .fillMaxWidth()
            .background(MaterialTheme.colorScheme.surface, shape)
            .border(1.dp, Color.White.copy(alpha = 0.1f), shape)
            .padding(start = 16.dp, top = 14.dp, end = 18.dp, bottom = 15.dp)
            .clearAndSetSemantics {
                contentDescription = description
                liveRegion = LiveRegionMode.Polite
            },
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            PromoStamp(
                months = status.months,
                ring = stringResource(R.string.promo_seal_ring, status.slotsTotal).uppercase(),
                monthsLabel = stringResource(R.string.promo_seal_months).uppercase(),
                size = 100.dp,
            )
            Spacer(Modifier.size(14.dp))
            Column {
                Row(verticalAlignment = Alignment.Bottom) {
                    Text(
                        left.toString(),
                        fontFamily = Oswald, fontWeight = FontWeight.Bold, fontSize = 52.sp, lineHeight = 52.sp,
                        color = colors.chalk,
                    )
                    Text(
                        "/${status.slotsTotal}",
                        modifier = Modifier.padding(start = 3.dp, bottom = 6.dp),
                        fontFamily = Oswald, fontWeight = FontWeight.Medium, fontSize = 20.sp,
                        color = colors.chalkDim,
                    )
                }
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Box(Modifier.size(8.dp).background(colors.lime, CircleShape))
                    Spacer(Modifier.size(7.dp))
                    Text(
                        "${label.uppercase()} · ",
                        fontFamily = Oswald, fontWeight = FontWeight.Medium, fontSize = 13.sp,
                        letterSpacing = 1.sp, color = colors.chalk,
                    )
                    Text(
                        stringResource(R.string.promo_seal_live).uppercase(),
                        fontFamily = Oswald, fontWeight = FontWeight.Medium, fontSize = 13.sp,
                        letterSpacing = 1.sp, color = colors.lime,
                    )
                }
            }
        }
        Spacer(Modifier.height(14.dp))
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(4.dp)) {
            repeat(TICKS) { i ->
                Box(
                    Modifier
                        .weight(1f)
                        .height(14.dp)
                        .background(if (i < freeTicks) colors.chalk else colors.steel, RoundedCornerShape(4.dp)),
                )
            }
        }
        Spacer(Modifier.height(10.dp))
        Text(
            if (variant == PromoSealVariant.GATE) {
                stringResource(R.string.promo_seal_fine_gate, status.months)
            } else {
                stringResource(R.string.promo_seal_fine, status.slotsTotal)
            },
            fontSize = 12.sp, lineHeight = 17.sp, color = colors.chalkDim,
        )
    }
}

private const val TICKS = 20
private val StampInk = Color(0xFF191008)

/**
 * Runder Lime-Stempel: gewellter Rand (18 Wellen), feiner Innenkreis,
 * umlaufende Schrift, die sich in 40 s einmal dreht, in der Mitte die Monate.
 * Das Ganze leicht schraeg wie aufgestempelt.
 */
@Composable
private fun PromoStamp(months: Int, ring: String, monthsLabel: String, size: Dp) {
    val colors = FlexrTheme.colors
    val context = LocalContext.current
    val ringTypeface = remember {
        val base = ResourcesCompat.getFont(context, R.font.oswald_variable) ?: Typeface.DEFAULT
        if (Build.VERSION.SDK_INT >= Build.VERSION_CODES.P) Typeface.create(base, 600, false) else base
    }
    val turn by rememberInfiniteTransition(label = "stempel").animateFloat(
        initialValue = 0f,
        targetValue = 360f,
        animationSpec = infiniteRepeatable(tween(40_000, easing = LinearEasing)),
        label = "drehung",
    )
    val lime = colors.lime
    Box(Modifier.size(size).rotate(-10f), contentAlignment = Alignment.Center) {
        Canvas(Modifier.fillMaxSize()) {
            val unit = this.size.minDimension / 120f   // Masse wie im Web-SVG (viewBox 120)
            val c = Offset(this.size.width / 2f, this.size.height / 2f)
            val edge = androidx.compose.ui.graphics.Path().apply {
                for (i in 0..180) {
                    val a = i / 180.0 * 2 * PI
                    val r = (57 + 2.6 * cos(a * 18)) * unit
                    val x = c.x + (r * cos(a)).toFloat()
                    val y = c.y + (r * sin(a)).toFloat()
                    if (i == 0) moveTo(x, y) else lineTo(x, y)
                }
                close()
            }
            drawPath(edge, lime)
            drawCircle(StampInk.copy(alpha = 0.35f), radius = 33 * unit, center = c, style = Stroke(1 * unit))
            rotate(turn, c) {
                val radius = 44 * unit
                val paint = Paint(Paint.ANTI_ALIAS_FLAG).apply {
                    color = StampInk.toArgb()
                    typeface = ringTypeface
                    textSize = 11 * unit
                }
                // Schrift genau einmal um den Kreis verteilen (wie textLength im Web).
                val circumference = (2 * PI * radius).toFloat()
                val natural = paint.measureText(ring)
                if (ring.isNotEmpty()) {
                    paint.letterSpacing = ((circumference - natural) / ring.length) / paint.textSize
                }
                val path = Path().apply { addCircle(c.x, c.y, radius, Path.Direction.CW) }
                drawContext.canvas.nativeCanvas.drawTextOnPath(ring, path, 0f, 0f, paint)
            }
        }
        Column(horizontalAlignment = Alignment.CenterHorizontally) {
            Text(
                months.toString(),
                fontFamily = Oswald, fontWeight = FontWeight.Bold, fontSize = 32.sp, lineHeight = 32.sp,
                color = StampInk,
            )
            Text(
                monthsLabel,
                fontFamily = Oswald, fontWeight = FontWeight.SemiBold, fontSize = 8.sp, lineHeight = 9.sp,
                letterSpacing = 1.2.sp, color = StampInk,
            )
        }
    }
}
