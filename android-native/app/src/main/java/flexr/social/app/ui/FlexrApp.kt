package flexr.social.app.ui

import android.Manifest
import android.content.pm.PackageManager
import android.net.Uri
import android.os.Build
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.WindowInsets
import androidx.compose.foundation.layout.WindowInsetsSides
import androidx.compose.foundation.layout.consumeWindowInsets
import androidx.compose.foundation.layout.displayCutout
import androidx.compose.foundation.layout.fillMaxHeight
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.only
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.widthIn
import androidx.compose.foundation.layout.windowInsetsPadding
import androidx.compose.foundation.layout.wrapContentHeight
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.Close
import androidx.compose.material3.Icon
import androidx.compose.material3.IconButton
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Scaffold
import androidx.compose.material3.SnackbarData
import androidx.compose.material3.SnackbarDuration
import androidx.compose.material3.SnackbarHost
import androidx.compose.material3.SnackbarHostState
import androidx.compose.material3.Surface
import androidx.compose.material3.Text
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.key
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.unit.dp
import androidx.core.content.ContextCompat
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import androidx.navigation.NavHostController
import androidx.navigation.NavType
import androidx.navigation.compose.NavHost
import androidx.navigation.compose.composable
import androidx.navigation.compose.currentBackStackEntryAsState
import androidx.navigation.compose.rememberNavController
import androidx.navigation.navArgument
import flexr.social.app.R
import flexr.social.app.core.browser.openExternalPage
import flexr.social.app.core.common.ServerTime
import flexr.social.app.core.designsystem.component.EmptyState
import flexr.social.app.core.designsystem.component.FlexrLinkButton
import flexr.social.app.core.designsystem.component.FlexrSecondaryButton
import flexr.social.app.core.designsystem.component.LanguageSwitch
import flexr.social.app.core.designsystem.component.LoadingState
import flexr.social.app.core.designsystem.component.PremiumActivatePill
import flexr.social.app.core.designsystem.component.StatusPill
import flexr.social.app.core.designsystem.icon.FlexrIcons
import flexr.social.app.core.designsystem.theme.FlexrBackground
import flexr.social.app.core.designsystem.theme.FlexrTheme
import flexr.social.app.core.locale.AppLanguageViewModel
import flexr.social.app.core.locale.LocalAppLanguage
import flexr.social.app.domain.model.Membership
import flexr.social.app.ui.account.AccountScreen
import flexr.social.app.ui.auth.LoginScreen
import flexr.social.app.ui.auth.RegisterScreen
import flexr.social.app.ui.auth.ResetPasswordDialog
import flexr.social.app.ui.chat.ChatScreen
import flexr.social.app.ui.components.InfoDialog
import flexr.social.app.ui.legal.LegalScreen
import flexr.social.app.ui.matches.ChatsScreen
import flexr.social.app.ui.matches.MatchProfileScreen
import flexr.social.app.ui.incoming.IncomingScreen
import flexr.social.app.ui.matches.MatchesScreen
import flexr.social.app.ui.navigation.APP_LINK_PREFIX
import flexr.social.app.ui.navigation.FlexrBottomBar
import flexr.social.app.ui.navigation.FlexrTopBar
import flexr.social.app.ui.navigation.LegalDocument
import flexr.social.app.ui.navigation.Routes
import flexr.social.app.ui.navigation.TopLevelDestination
import flexr.social.app.ui.paywall.PaywallScreen
import flexr.social.app.ui.swipe.SwipeScreen
import flexr.social.app.ui.verification.DocumentScreen
import flexr.social.app.ui.verification.VerificationGateScreen
import flexr.social.app.ui.verification.VerificationScreen
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

/**
 * Anzeigedauer aller Popup-Meldungen (`showMessage` in `FlexrApp`).
 *
 * Bis 19.09.2026 hatte nur "Profil gespeichert ✓" diese kurze Dauer, alles
 * andere blieb 20 Sekunden lang stehen. Auf Wunsch (wie zuvor schon in der
 * Web-App) gilt sie jetzt fuer jede Meldung - einzige Ausnahme ist die
 * Empfangsbestaetigung mit Aktenzeichen einer Profilmeldung, siehe
 * `showStickyMessage`.
 */
private const val MESSAGE_DURATION_MS = 2_000L

/** Signal an den Konto-Bildschirm: gleich zum Fotoraster scrollen (Hinweis ueber dem Deck). */
private const val ZU_DEN_FOTOS = "zu_den_fotos"

/** Breiteste Fassung der Oberfläche, siehe [AppFrame]. */
private val MAX_CONTENT_WIDTH = 600.dp

/**
 * Einstiegspunkt der Oberfläche.
 *
 * Je nach Sitzungszustand läuft ein eigener Navigationsgraph: ausgeloggt,
 * zahlungspflichtig gesperrt oder vollständige App. Das hält die Routen
 * sauber getrennt — ein gesperrtes Konto kann gar nicht erst auf das Deck
 * navigieren, statt dort auf einen 402 zu laufen.
 */
@Composable
fun FlexrApp(
    intentData: Uri? = null,
    /** Zähler je ankommendem Link - derselbe Link ein zweites Mal läuft so erneut durch. */
    intentId: Int = 0,
    /** Zielreiter einer angetippten Benachrichtigung, sonst null. */
    notificationTarget: String? = null,
    onNotificationTargetHandled: () -> Unit = {},
    viewModel: MainViewModel = hiltViewModel(),
) {
    val appState by viewModel.appState.collectAsStateWithLifecycle()
    val unreadCount by viewModel.unreadCount.collectAsStateWithLifecycle()
    val snackbarHostState = remember { SnackbarHostState() }
    val scope = rememberCoroutineScope()
    val context = LocalContext.current

    // SnackbarDuration.Long sitzt fest bei 10s - ein eigener Timer macht die
    // Dauer einstellbar; `dauerMs = null` laesst die Meldung stehen, bis der
    // Schliessen-Knopf angetippt wird oder eine neue Meldung sie ersetzt.
    fun showMessageFor(message: String, dauerMs: Long?) {
        scope.launch {
            val autoDismiss = dauerMs?.let { ms ->
                launch {
                    delay(ms)
                    snackbarHostState.currentSnackbarData?.dismiss()
                }
            }
            snackbarHostState.showSnackbar(message, withDismissAction = true, duration = SnackbarDuration.Indefinite)
            autoDismiss?.cancel()
        }
    }
    val showMessage: (String) -> Unit = { message -> showMessageFor(message, MESSAGE_DURATION_MS) }

    /**
     * Empfangsbestaetigung mit Aktenzeichen einer Profilmeldung
     * (Art. 16 Abs. 4 DSA) - als Dialog mit "OK". Bis 2.7.38 eine Snackbar,
     * die stehen blieb, bis man sie wegtippte: Im Deck lag sie ueber X und
     * Herz der naechsten Karte. Abschreiben muss niemand mehr etwas, das
     * Aktenzeichen steht auch unter "Meine Meldungen".
     */
    var meldungsBestaetigung by rememberSaveable { mutableStateOf<String?>(null) }
    val showStickyMessage: (String) -> Unit = { message -> meldungsBestaetigung = message }

    // Rueckkehr aus dem Stripe-Checkout im Browser: Premium-Status neu holen.
    // Frueher nur im gesperrten Zustand - den gibt es nicht mehr, also bei
    // jeder Rueckkehr in den Vordergrund. Der Aufruf ist billig und haelt
    // zugleich das Like-Kontingent aktuell.
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) {
        if (appState is AppState.Ready) viewModel.refreshMembership()
        // Ohne Netz gestartet: beim Zurueckholen in den Vordergrund (meist,
        // weil inzwischen wieder Empfang da ist) von selbst neu versuchen.
        if (appState is AppState.Unreachable) viewModel.loadSession()
    }
    // Reset-Link aus der Mail (seit 2.7.38): https://flexr.social/app/open/?reset=<token>.
    // Ueberlebt das Drehen; verschwindet, sobald das Passwort gesetzt oder der
    // Dialog geschlossen ist.
    var resetToken by rememberSaveable { mutableStateOf<String?>(null) }

    LaunchedEffect(intentData, intentId) {
        if (intentData?.scheme == "flexr") viewModel.refreshMembership()

        if (intentData?.path?.startsWith(APP_LINK_PREFIX) == true) {
            intentData.getQueryParameter("reset")?.takeIf { it.isNotBlank() }?.let { resetToken = it }
        }

        // Aktivierungslink aus der Bestätigungsmail. Der Link ist als App Link
        // eingetragen (AndroidManifest) und landet deshalb hier statt im
        // Browser - schlägt die Prüfung der assetlinks.json fehl, öffnet ihn
        // der Browser und bestätigt dort. Beide Wege führen zum Ziel.
        if (intentData?.path == "/mail-bestaetigen") {
            val token = intentData.getQueryParameter("token")
            if (token.isNullOrBlank()) {
                showMessage(context.getString(R.string.mail_link_incomplete))
            } else {
                viewModel.confirmEmailToken(token, showMessage)
            }
        }
    }

    Surface(Modifier.fillMaxSize(), color = MaterialTheme.colorScheme.background) {
        FlexrBackground {
            AppFrame {
                when (val state = appState) {
                    AppState.Loading -> LoadingState()

                    AppState.LoggedOut -> AuthGraph(
                        snackbarHostState = snackbarHostState,
                        onLoggedIn = viewModel::loadSession,
                        onShowMessage = showMessage,
                    )

                    is AppState.NeedsVerification -> VerificationGraph(
                        snackbarHostState = snackbarHostState,
                        onLogout = viewModel::logout,
                        onReloadSession = viewModel::loadSession,
                        onShowMessage = showMessage,
                    )

                    is AppState.Unreachable -> EmptyState(
                        modifier = Modifier.fillMaxSize().wrapContentHeight(),
                        icon = FlexrIcons.Offline,
                        title = stringResource(R.string.startup_offline_title),
                        description = stringResource(R.string.startup_offline_text) + "\n\n" + state.message,
                        action = {
                            Column(horizontalAlignment = Alignment.CenterHorizontally) {
                                FlexrSecondaryButton(
                                    text = stringResource(R.string.swipe_retry),
                                    onClick = viewModel::loadSession,
                                )
                                FlexrLinkButton(
                                    text = stringResource(R.string.common_logout),
                                    onClick = viewModel::logout,
                                    color = FlexrTheme.colors.chalkDim,
                                )
                            }
                        },
                    )

                    is AppState.Ready -> {
                        NotificationPermissionPrompt(viewModel)
                        MainGraph(
                            membership = state.membership,
                            ownUserId = state.profile.id,
                            unreadCount = unreadCount,
                            snackbarHostState = snackbarHostState,
                            onLogout = viewModel::logout,
                            onOpenUrl = { context.openExternalPage(it) },
                            onShowMessage = showMessage,
                            onShowStickyMessage = showStickyMessage,
                            notificationTarget = notificationTarget,
                            onNotificationTargetHandled = onNotificationTargetHandled,
                        )
                    }
                }
            }
        }
    }

    meldungsBestaetigung?.let { text ->
        InfoDialog(
            title = stringResource(R.string.report_ack_title),
            text = text,
            onDismiss = { meldungsBestaetigung = null },
        )
    }

    resetToken?.let { token ->
        // Je Link ein frischer Dialog: Kommt ein neuer Link, waehrend einer
        // offen ist, stuenden sonst Eingabe und Fehlermeldung des alten da.
        key(token) {
            ResetPasswordDialog(
                onSave = { neu, onFehler ->
                    viewModel.resetPassword(token, neu) { ok, meldung ->
                        if (ok) {
                            resetToken = null
                            showMessage(meldung)
                        } else {
                            onFehler(meldung)
                        }
                    }
                },
                onDismiss = { resetToken = null },
            )
        }
    }
}

/**
 * Hält die Oberfläche auf großen Displays in Handybreite.
 *
 * Seit 2.7.35 dreht die App auf Tablets und aufgeklappten Foldables frei
 * (Android 16 ignoriert dort jede Ausrichtungssperre, siehe `MainActivity`).
 * Alle Screens sind für Handybreite gebaut. Über die volle Breite eines
 * Tablets im Querformat liefen Knöpfe und Textzeilen über 1.200 dp. Bis
 * [MAX_CONTENT_WIDTH] bleibt alles wie bisher, darüber steht die App mittig,
 * der Hintergrund läuft über die ganze Fläche.
 *
 * Dazu kommt der seitliche Rand der Kamera-Aussparung: Ab Android 15 reicht das
 * Fenster auch im Querformat bis in die Aussparung, die Screens rechnen aber
 * nur mit Status- und Navigationsleiste.
 */
@Composable
private fun AppFrame(content: @Composable () -> Unit) {
    Box(
        Modifier
            .fillMaxSize()
            .windowInsetsPadding(WindowInsets.displayCutout.only(WindowInsetsSides.Horizontal)),
        contentAlignment = Alignment.TopCenter,
    ) {
        Box(
            Modifier
                .fillMaxHeight()
                .widthIn(max = MAX_CONTENT_WIDTH)
                .fillMaxWidth(),
        ) { content() }
    }
}

/**
 * Ersetzt den Standard-`Snackbar`: dessen Textzeile begann sichtbar erst in
 * der zweiten Zeile (Innenabstand des Standard-Layouts), noch dazu verschwand
 * er nach ein paar Sekunden ohne Möglichkeit, ihn vorher wegzutippen - bei
 * Widerrufs-Folgetexten (z. B. `AccountScreen.kt`, `revokeConsent`) zu kurz,
 * um sie in Ruhe zu lesen. Eigenes Layout mit engem oberen Abstand plus
 * Schließen-Knopf statt der Standard-`Snackbar`-Komposable.
 */
@Composable
private fun FlexrSnackbar(data: SnackbarData) {
    Surface(
        modifier = Modifier
            .padding(12.dp)
            .fillMaxWidth(),
        shape = RoundedCornerShape(12.dp),
        color = MaterialTheme.colorScheme.inverseSurface,
        contentColor = MaterialTheme.colorScheme.inverseOnSurface,
        tonalElevation = 6.dp,
        shadowElevation = 6.dp,
    ) {
        Row(
            Modifier.padding(start = 16.dp, top = 14.dp, end = 4.dp, bottom = 14.dp),
            verticalAlignment = Alignment.Top,
        ) {
            Text(
                data.visuals.message,
                style = MaterialTheme.typography.bodyMedium,
                modifier = Modifier.weight(1f),
            )
            IconButton(
                onClick = { data.dismiss() },
                modifier = Modifier.size(24.dp),
            ) {
                Icon(Icons.Default.Close, contentDescription = stringResource(R.string.common_close))
            }
        }
    }
}

// ---------- Ausgeloggt ----------

@Composable
private fun AuthGraph(
    snackbarHostState: SnackbarHostState,
    onLoggedIn: () -> Unit,
    onShowMessage: (String) -> Unit,
) {
    val navController = rememberNavController()

    Scaffold(
        containerColor = Color.Transparent,
        snackbarHost = { SnackbarHost(snackbarHostState) { data -> FlexrSnackbar(data) } },
        // Der Sprachregler steht hier, weil er sonst unerreichbar waere: In den
        // Kontobereich - seine zweite Stelle - kommt nur, wer schon angemeldet
        // ist. Wer die App zum ersten Mal oeffnet, sieht Login und
        // Registrierung, und die sollen sich auf Englisch stellen lassen,
        // bevor man ein Konto anlegt.
        //
        // Das weicht bewusst von der Web-App ab: Dort steht der Regler nur im
        // Kontobereich (app/index.html, "Die Sprachwahl steht nur hier"), aber
        // dort ist auch niemand gefangen - die Rechtstexte gibt es unter /en/,
        // und wem die erkannte Sprache nicht passt, der stellt den Browser um.
        // Eine installierte App hat keinen dieser Auswege.
        topBar = { FlexrTopBar(statusSlot = { LanguagePicker() }) },
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = Routes.LOGIN,
            modifier = Modifier.fillMaxSize().padding(padding),
        ) {
            composable(Routes.LOGIN) {
                LoginScreen(
                    onLoggedIn = onLoggedIn,
                    onGoToRegister = { navController.navigate(Routes.REGISTER) },
                )
            }
            composable(Routes.REGISTER) { entry ->
                // Das ViewModel gehört dem Login-Eintrag, nicht diesem: Zurück
                // oder der Reiter "Einloggen" nimmt REGISTER vom Stapel, und mit
                // ihm verschwanden bis 2.7.38 alle Eingaben samt gewählter
                // Fotos. LOGIN bleibt darunter liegen, bis die Anmeldung den
                // ganzen Graphen ersetzt.
                val loginEntry = remember(entry) { navController.getBackStackEntry(Routes.LOGIN) }
                RegisterScreen(
                    viewModel = hiltViewModel(loginEntry),
                    onRegistered = { notice ->
                        notice?.let(onShowMessage)
                        onLoggedIn()
                    },
                    onGoToLogin = { navController.popBackStack(Routes.LOGIN, inclusive = false) },
                    onOpenLegal = { navController.navigate(Routes.legal(it)) },
                )
            }
            legalDestination(navController)
        }
    }
}

// ---------- Angemeldet, aber Alters-/Identitätsprüfung offen ----------

/**
 * Eigener Graph statt einer Sperre in den einzelnen Bildschirmen: Ein Konto
 * ohne bestandene Prüfung kann gar nicht erst auf das Deck navigieren, statt
 * dort in einen 403 zu laufen. Die untere Navigation fehlt bewusst.
 */
@Composable
private fun VerificationGraph(
    snackbarHostState: SnackbarHostState,
    onLogout: () -> Unit,
    onReloadSession: () -> Unit,
    onShowMessage: (String) -> Unit,
) {
    val navController = rememberNavController()

    Scaffold(
        containerColor = Color.Transparent,
        snackbarHost = { SnackbarHost(snackbarHostState) { data -> FlexrSnackbar(data) } },
        // "In Prüfung" bekamen auch Konten angezeigt, die noch gar nichts
        // eingereicht hatten. Der Pillentext gilt für den ganzen Graphen,
        // also muss er in jedem Schritt stimmen.
        topBar = {
            FlexrTopBar(
                statusSlot = { StatusPill(stringResource(R.string.status_not_unlocked)) },
            )
        },
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = Routes.VERIFICATION_GATE,
            modifier = Modifier.fillMaxSize().padding(padding),
        ) {
            composable(Routes.VERIFICATION_GATE) {
                VerificationGateScreen(
                    onStartSelfies = { navController.navigate(Routes.VERIFICATION) },
                    onStartDocument = { navController.navigate(Routes.VERIFICATION_DOCUMENT) },
                    // Freigeschaltet: den Sitzungszustand neu bestimmen, damit
                    // die App diesen Graphen verlässt.
                    onActivated = onReloadSession,
                    onLogout = onLogout,
                    onShowMessage = onShowMessage,
                )
            }

            composable(Routes.VERIFICATION) {
                VerificationScreen(
                    // Nach dem Selfie steht der Ausweis an - direkt weiter,
                    // ohne Umweg über die Übersicht.
                    onFinished = {
                        navController.navigate(Routes.VERIFICATION_DOCUMENT) {
                            popUpTo(Routes.VERIFICATION_GATE)
                        }
                    },
                    // Abbruch führt zurück zur Übersicht - von dort aus zeigt der
                    // Server ohnehin an, welcher Schritt wirklich ansteht.
                    onBack = {
                        navController.popBackStack(Routes.VERIFICATION_GATE, inclusive = false)
                    },
                    onShowMessage = onShowMessage,
                )
            }

            composable(Routes.VERIFICATION_DOCUMENT) {
                DocumentScreen(
                    onBack = { navController.popBackStack(Routes.VERIFICATION_GATE, inclusive = false) },
                    onSubmitted = {
                        navController.popBackStack(Routes.VERIFICATION_GATE, inclusive = false)
                        onReloadSession()
                    },
                    onShowMessage = onShowMessage,
                )
            }

            legalDestination(navController)
        }
    }
}

// Hier stand bis zum 10.09.2026 der LockedGraph: der Zustand nach Ablauf des
// Probemonats, in dem nur noch die Bezahlwand erreichbar war. Die Plattform ist
// seither dauerhaft kostenlos - es gibt keinen Zustand mehr, in dem ein
// freigeschaltetes Konto die App nicht benutzen darf. Der Premium-Bildschirm
// ist jetzt Teil des Kontobereichs und wird aufgerufen, nicht erzwungen.

// ---------- Vollständige App ----------

/** Fragt ab Android 13 einmal nach der Systemberechtigung (siehe MainViewModel). */
@Composable
private fun NotificationPermissionPrompt(viewModel: MainViewModel) {
    if (Build.VERSION.SDK_INT < Build.VERSION_CODES.TIRAMISU) return
    val context = LocalContext.current
    val launcher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission(),
    ) { granted -> if (!granted) viewModel.onNotificationsDenied() }
    LaunchedEffect(Unit) {
        val granted = ContextCompat.checkSelfPermission(
            context, Manifest.permission.POST_NOTIFICATIONS,
        ) == PackageManager.PERMISSION_GRANTED
        if (!granted && viewModel.shouldAskForNotifications()) {
            launcher.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
    }
}

@Composable
private fun MainGraph(
    membership: Membership,
    ownUserId: String,
    unreadCount: Int,
    snackbarHostState: SnackbarHostState,
    onLogout: () -> Unit,
    onOpenUrl: (String) -> Unit,
    onShowMessage: (String) -> Unit,
    onShowStickyMessage: (String) -> Unit,
    notificationTarget: String? = null,
    onNotificationTargetHandled: () -> Unit = {},
) {
    val navController = rememberNavController()
    val backStackEntry by navController.currentBackStackEntryAsState()
    val currentRoute = backStackEntry?.destination?.route
    val isTopLevel = TopLevelDestination.entries.any { it.route == currentRoute }

    // Tipp auf eine Benachrichtigung: zum passenden Reiter springen.
    //
    // Gleiches Navigationsmuster wie die untere Leiste, damit kein zweiter
    // Eintrag im Backstack entsteht. Das Ziel wird anschliessend verbraucht -
    // ohne das wuerde jede Neuzusammensetzung (Drehen, Rueckkehr aus dem
    // Hintergrund) erneut dorthin springen und den Nutzer festhalten.
    LaunchedEffect(notificationTarget) {
        val target = notificationTarget ?: return@LaunchedEffect
        if (TopLevelDestination.entries.any { it.route == target }) {
            navController.navigate(target) {
                popUpTo(navController.graph.startDestinationId) { saveState = true }
                launchSingleTop = true
                restoreState = true
            }
        }
        onNotificationTargetHandled()
    }

    Scaffold(
        containerColor = Color.Transparent,
        snackbarHost = { SnackbarHost(snackbarHostState) { data -> FlexrSnackbar(data) } },
        topBar = {
            if (isTopLevel) {
                FlexrTopBar(
                    statusSlot = {
                        Row(
                            horizontalArrangement = Arrangement.spacedBy(8.dp),
                            verticalAlignment = Alignment.CenterVertically,
                        ) {
                            // Direkter Weg zum Angebot, unabhaengig vom
                            // Bildschirm - sichtbar nur, wenn es ueberhaupt
                            // etwas zu aktivieren gibt (nicht schon Premium,
                            // Kauf serverseitig moeglich). Entspricht dem
                            // Knopf im Web (#premiumCtaPill).
                            if (!membership.isPremium && membership.storePurchaseAvailable) {
                                PremiumActivatePill(onClick = { navController.navigate(Routes.PAYWALL) })
                            }
                            MembershipPill(membership)
                        }
                    },
                )
            }
        },
        bottomBar = {
            if (isTopLevel) {
                FlexrBottomBar(
                    currentRoute = currentRoute,
                    unreadCount = unreadCount,
                    onNavigate = { destination ->
                        navController.navigate(destination.route) {
                            popUpTo(navController.graph.startDestinationId) { saveState = true }
                            launchSingleTop = true
                            restoreState = true
                        }
                    },
                )
            }
        },
    ) { padding ->
        NavHost(
            navController = navController,
            startDestination = Routes.SWIPE,
            modifier = Modifier.fillMaxSize().padding(padding),
        ) {
            composable(Routes.SWIPE) {
                SwipeScreen(
                    onOpenChat = { matchId ->
                        navController.navigate(Routes.chat(matchId, Routes.CHATS))
                    },
                    onShowMessage = onShowMessage,
                    onShowStickyMessage = onShowStickyMessage,
                    onOpenOwnPhotos = {
                        // Wie ein Tipper auf "Konto" in der unteren Leiste,
                        // dazu das Signal, gleich zum Fotoraster zu scrollen.
                        navController.navigate(Routes.ACCOUNT) {
                            popUpTo(navController.graph.startDestinationId) { saveState = true }
                            launchSingleTop = true
                            restoreState = true
                        }
                        navController.currentBackStackEntry?.savedStateHandle?.set(ZU_DEN_FOTOS, true)
                    },
                )
            }

            composable(Routes.MATCHES) {
                MatchesScreen(
                    onOpenMatchProfile = { navController.navigate(Routes.matchProfile(it)) },
                    onOpenIncoming = { navController.navigate(Routes.INCOMING) },
                    onOpenChat = { navController.navigate(Routes.chat(it, Routes.MATCHES)) },
                )
            }

            // „Wer dich geliket hat". Bewusst kein Ziel der unteren Leiste:
            // Ohne offene Likes gaebe es dort einen Reiter, der meistens ins
            // Leere fuehrt - so taucht der Einstieg nur auf, wenn es etwas zu
            // sehen gibt.
            composable(Routes.INCOMING) {
                IncomingScreen(
                    onBack = { navController.popBackStack() },
                    onOpenPremium = { navController.navigate(Routes.PAYWALL) },
                    // Zurückgeliked und "Nachricht schreiben": Der Chat ersetzt
                    // die Liste, Zurück führt in die Matches.
                    onOpenChat = { matchId ->
                        navController.navigate(Routes.chat(matchId, Routes.MATCHES)) {
                            popUpTo(Routes.INCOMING) { inclusive = true }
                        }
                    },
                    onShowMessage = onShowMessage,
                    onShowStickyMessage = onShowStickyMessage,
                    premiumOffered = membership.storePurchaseAvailable,
                )
            }

            composable(Routes.CHATS) {
                ChatsScreen(
                    ownUserId = ownUserId,
                    onOpenChat = { navController.navigate(Routes.chat(it, Routes.CHATS)) },
                )
            }

            composable(Routes.ACCOUNT) { entry ->
                val zuDenFotos by entry.savedStateHandle
                    .getStateFlow(ZU_DEN_FOTOS, false)
                    .collectAsStateWithLifecycle()
                AccountScreen(
                    scrollToPhotos = zuDenFotos,
                    onScrolledToPhotos = { entry.savedStateHandle[ZU_DEN_FOTOS] = false },
                    onLogout = onLogout,
                    onOpenVerification = { navController.navigate(Routes.VERIFICATION) },
                    onOpenDocumentStep = { navController.navigate(Routes.VERIFICATION_DOCUMENT) },
                    onOpenLegal = { navController.navigate(Routes.legal(it)) },
                    onOpenPremium = { navController.navigate(Routes.PAYWALL) },
                    onOpenUrl = onOpenUrl,
                    onShowMessage = onShowMessage,
                    // Die untere Leiste haelt schon Abstand nach unten; ohne
                    // das zaehlte AccountScreen.imePadding() ihn bei offener
                    // Tastatur doppelt, und die Gym-Treffer lagen in einem
                    // leeren Streifen hinter ihr (Emulator, 22.10.2026).
                    modifier = Modifier.consumeWindowInsets(padding),
                )
            }

            // FLEXR Premium. Frueher der Zwangsbildschirm nach Ablauf des
            // Probemonats (eigener Navigationsgraph), jetzt ein normales Ziel
            // im Kontobereich, das man aufruft und wieder verlaesst.
            composable(Routes.PAYWALL) {
                PaywallScreen(
                    onBack = { navController.popBackStack() },
                    onOpenUrl = onOpenUrl,
                    onShowMessage = onShowMessage,
                )
            }

            composable(
                route = Routes.MATCH_PROFILE,
                arguments = listOf(navArgument("matchId") { type = NavType.StringType }),
            ) {
                MatchProfileScreen(
                    onBack = { navController.popBackStack() },
                    onOpenChat = { matchId ->
                        // Aus dem Chat geoeffnet (Tipp auf den Chatkopf): zurueck
                        // in diesen Chat statt einen zweiten daraufzulegen.
                        val vorher = navController.previousBackStackEntry
                        if (vorher?.destination?.route == Routes.CHAT &&
                            vorher.arguments?.getString("matchId") == matchId
                        ) {
                            navController.popBackStack()
                        } else {
                            navController.navigate(Routes.chat(matchId, Routes.MATCHES))
                        }
                    },
                    onShowMessage = onShowMessage,
                    onShowStickyMessage = onShowStickyMessage,
                )
            }

            composable(
                route = Routes.CHAT,
                arguments = listOf(
                    navArgument("matchId") { type = NavType.StringType },
                    navArgument("origin") {
                        type = NavType.StringType
                        defaultValue = Routes.CHATS
                    },
                ),
            ) {
                ChatScreen(
                    onBack = { navController.popBackStack() },
                    onOpenProfile = { navController.navigate(Routes.matchProfile(it)) },
                    onShowMessage = onShowMessage,
                    onShowStickyMessage = onShowStickyMessage,
                )
            }


            composable(Routes.VERIFICATION) {
                VerificationScreen(
                    // Auch bei einem bereits freigeschalteten Konto (Bestands-
                    // konto, das sich freiwillig verifiziert) folgt auf das
                    // Selfie der Ausweisschritt.
                    onFinished = {
                        navController.navigate(Routes.VERIFICATION_DOCUMENT) {
                            popUpTo(Routes.ACCOUNT)
                        }
                    },
                    onBack = { navController.popBackStack(Routes.ACCOUNT, inclusive = false) },
                    onShowMessage = onShowMessage,
                )
            }

            composable(Routes.VERIFICATION_DOCUMENT) {
                DocumentScreen(
                    onBack = { navController.popBackStack() },
                    onSubmitted = { navController.popBackStack(Routes.ACCOUNT, inclusive = false) },
                    onShowMessage = onShowMessage,
                )
            }

            legalDestination(navController)
        }
    }
}

/** Rechtstexte sind aus jedem Graphen erreichbar. */
private fun androidx.navigation.NavGraphBuilder.legalDestination(navController: NavHostController) {
    composable(
        route = Routes.LEGAL,
        arguments = listOf(navArgument("document") { type = NavType.StringType }),
    ) { entry ->
        val document = runCatching {
            LegalDocument.valueOf(entry.arguments?.getString("document").orEmpty())
        }.getOrDefault(LegalDocument.FAQ)

        LegalScreen(document = document, onBack = { navController.popBackStack() })
    }
}

/**
 * Sprachregler fuer die Kopfzeile des ausgeloggten Graphen.
 *
 * Holt sich seinen eigenen [AppLanguageViewModel] - genau wie der Regler im
 * Kontobereich. Beide sehen denselben Zustand, weil der `LanguageStore`
 * dahinter ein Singleton ist.
 */
@Composable
private fun LanguagePicker() {
    val viewModel: AppLanguageViewModel = hiltViewModel()
    LanguageSwitch(
        language = LocalAppLanguage.current,
        onSelect = viewModel::select,
    )
}

/**
 * Statusanzeige im Kopf.
 *
 * Es gibt nichts mehr herunterzuzaehlen: Frueher stand hier die Restlaufzeit
 * des Probemonats. Was knapp werden kann, sind die Likes des kostenlosen
 * Kontos - und genau die zeigt die Pille jetzt.
 */
@Composable
private fun MembershipPill(membership: Membership) {
    val rest = membership.likesRemaining
    // Was gerade knapp werden kann - oder, wenn nichts knapp wird, was das
    // Konto kostet.
    val zustand = when {
        membership.isPremium -> stringResource(R.string.status_premium)
        membership.limitsActive && rest != null ->
            stringResource(R.string.status_likes_left, rest)
        else -> stringResource(R.string.status_free)
    }
    // Solange FLEXR als Beta gekennzeichnet ist, steht genau das in der Pille -
    // ohne Zusatz. Der Like-Zaehler stand hier am 17.09.2026 kurz mit drin und
    // war der Kopfzeile zu viel; die Restzahl steht ohnehin im Konto.
    //
    // Das Abzeichen haengt bewusst an betaActive und nicht mehr daran, dass
    // Premium nicht kaufbar waere - sonst verschwaende es beim Scharfschalten
    // von selbst, obwohl FLEXR im Aufbau bleibt.
    when {
        membership.isPremium -> StatusPill(stringResource(R.string.status_premium))
        membership.betaActive -> StatusPill(stringResource(R.string.status_beta))
        else -> StatusPill(
            text = zustand,
            expired = membership.limitsActive && rest == 0,
        )
    }
}
