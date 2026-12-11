package flexr.social.app.ui.account

import android.Manifest
import android.content.Intent
import android.content.pm.PackageManager
import android.os.Build
import android.provider.Settings
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.PickVisualMediaRequest
import androidx.activity.result.contract.ActivityResultContracts
import androidx.compose.foundation.background
import androidx.compose.foundation.border
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.Arrangement
import androidx.compose.foundation.layout.Box
import androidx.compose.foundation.layout.Column
import androidx.compose.foundation.layout.Row
import androidx.compose.foundation.layout.Spacer
import androidx.compose.foundation.layout.fillMaxSize
import androidx.compose.foundation.layout.fillMaxWidth
import androidx.compose.foundation.layout.height
import androidx.compose.foundation.layout.heightIn
import androidx.compose.foundation.layout.imePadding
import androidx.compose.foundation.layout.offset
import androidx.compose.foundation.layout.padding
import androidx.compose.foundation.layout.size
import androidx.compose.foundation.layout.width
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.foundation.relocation.BringIntoViewRequester
import androidx.compose.foundation.relocation.bringIntoViewRequester
import androidx.compose.foundation.selection.toggleable
import androidx.compose.foundation.verticalScroll
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.KeyboardArrowRight
import androidx.compose.material.icons.filled.Warning
import androidx.compose.material3.AlertDialog
import androidx.compose.material3.Checkbox
import androidx.compose.material3.CheckboxDefaults
import androidx.compose.material3.CircularProgressIndicator
import androidx.compose.material3.HorizontalDivider
import androidx.compose.material3.Icon
import androidx.compose.material3.MaterialTheme
import androidx.compose.material3.Slider
import androidx.compose.material3.SliderDefaults
import androidx.compose.material3.Switch
import androidx.compose.material3.SwitchDefaults
import androidx.compose.material3.Text
import androidx.compose.material3.TextButton
import androidx.compose.runtime.Composable
import androidx.compose.runtime.LaunchedEffect
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.remember
import androidx.compose.runtime.rememberCoroutineScope
import androidx.compose.runtime.setValue
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.layout.ContentScale
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.res.stringResource
import androidx.compose.ui.semantics.Role
import androidx.compose.ui.semantics.semantics
import androidx.compose.ui.semantics.stateDescription
import androidx.compose.ui.text.PlatformTextStyle
import androidx.compose.ui.text.SpanStyle
import androidx.compose.ui.text.buildAnnotatedString
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.text.input.ImeAction
import androidx.compose.ui.text.input.KeyboardType
import androidx.compose.ui.text.style.LineHeightStyle
import androidx.compose.ui.text.style.TextAlign
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.withStyle
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.ContextCompat
import androidx.hilt.navigation.compose.hiltViewModel
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.compose.LifecycleEventEffect
import androidx.lifecycle.compose.collectAsStateWithLifecycle
import coil.compose.AsyncImage
import flexr.social.app.R
import flexr.social.app.core.common.ServerTime
import flexr.social.app.core.designsystem.component.FieldError
import flexr.social.app.core.designsystem.component.FieldLabel
import flexr.social.app.core.designsystem.component.FlexrButton
import flexr.social.app.core.designsystem.component.FlexrDangerButton
import flexr.social.app.core.designsystem.component.FlexrLinkButton
import flexr.social.app.core.designsystem.component.FlexrPasswordField
import flexr.social.app.core.designsystem.component.FlexrSecondaryButton
import flexr.social.app.core.designsystem.component.FlexrTextField
import flexr.social.app.core.designsystem.component.LanguageSwitch
import flexr.social.app.core.designsystem.component.SectionTitle
import flexr.social.app.core.media.ImageProcessor
import flexr.social.app.core.designsystem.component.PremiumBadge
import flexr.social.app.core.designsystem.component.VerifiedBadge
import flexr.social.app.core.designsystem.theme.FlexrTheme
import flexr.social.app.core.designsystem.theme.MonoStyle
import flexr.social.app.core.locale.AppLanguageViewModel
import flexr.social.app.core.locale.LocalAppLanguage
import flexr.social.app.data.remote.dto.ConsentDto
import flexr.social.app.data.remote.dto.NotificationSettingsRequestDto
import flexr.social.app.domain.model.BlockedUser
import flexr.social.app.domain.model.MyReport
import flexr.social.app.domain.model.NotificationSettings
import flexr.social.app.domain.model.PhotoStatus
import flexr.social.app.domain.model.PhotoVisibility
import flexr.social.app.domain.model.VerificationStatus
import flexr.social.app.notifications.Akkuoptimierung
import flexr.social.app.ui.components.ConfirmDialog
import flexr.social.app.ui.components.GymPicker
import flexr.social.app.ui.components.GymSuggestionDialog
import flexr.social.app.ui.components.PhotoGridEditor
import flexr.social.app.ui.components.PhotoSlot
import flexr.social.app.ui.components.PhotoVisibilityHint
import flexr.social.app.ui.components.SearchVisibilityBanner
import flexr.social.app.ui.components.PostalCodeField
import flexr.social.app.ui.navigation.LegalDocument
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch

@Composable
fun AccountScreen(
    onLogout: () -> Unit,
    onOpenVerification: () -> Unit,
    onOpenDocumentStep: () -> Unit,
    onOpenLegal: (LegalDocument) -> Unit,
    onOpenPremium: () -> Unit,
    onOpenUrl: (String) -> Unit,
    onShowMessage: (String) -> Unit,
    /** Vom Hinweis ueber dem Deck: gleich zum Fotoraster scrollen. */
    scrollToPhotos: Boolean = false,
    onScrolledToPhotos: () -> Unit = {},
    modifier: Modifier = Modifier,
    viewModel: AccountViewModel = hiltViewModel(),
) {
    val state by viewModel.uiState.collectAsStateWithLifecycle()
    val profile by viewModel.profile.collectAsStateWithLifecycle()
    val membership by viewModel.membership.collectAsStateWithLifecycle()

    // Fotostatus aendert die Moderation im Hintergrund - bei jedem Zurueckkehren
    // neu holen, sonst steht ein inzwischen abgelehntes Foto als "in Pruefung"
    // da und das ✕ rechnet mit einer veralteten Fotozahl.
    LifecycleEventEffect(Lifecycle.Event.ON_RESUME) { viewModel.refreshProfile() }

    val fotoBereich = remember { BringIntoViewRequester() }
    val scope = rememberCoroutineScope()
    // Bildauswahl fuer "Foto austauschen" und den Knopf im Hinweis. Das
    // Raster hat seine eigene fuer die leeren Plaetze.
    val replacementPicker = rememberLauncherForActivityResult(
        ActivityResultContracts.PickVisualMedia(),
    ) { uri ->
        if (uri != null) viewModel.onReplacementPicked(uri) else viewModel.cancelReplacement()
    }
    val pickImage = {
        replacementPicker.launch(
            PickVisualMediaRequest(ActivityResultContracts.PickVisualMedia.ImageOnly),
        )
    }
    LaunchedEffect(scrollToPhotos) {
        if (scrollToPhotos) {
            // Erst nach dem ersten Layout ist bekannt, wo das Raster liegt.
            delay(150)
            fotoBereich.bringIntoView()
            onScrolledToPhotos()
        }
    }
    state.swapCandidate?.let {
        ConfirmDialog(
            title = stringResource(R.string.photo_swap_title),
            text = stringResource(R.string.photo_swap_text, ImageProcessor.MIN_PHOTOS),
            confirmLabel = stringResource(R.string.photo_swap_choose),
            onConfirm = {
                viewModel.confirmSwap()
                pickImage()
            },
            onDismiss = viewModel::dismissSwap,
            destructive = false,
        )
    }

    LaunchedEffect(Unit) {
        viewModel.events.collect { event ->
            when (event) {
                is AccountEvent.Message -> onShowMessage(event.text)
                is AccountEvent.OpenUrl -> onOpenUrl(event.url)
                AccountEvent.LoggedOut -> onLogout()
                AccountEvent.StartVerification -> onOpenVerification()
                AccountEvent.ContinueWithDocument -> onOpenDocumentStep()
            }
        }
    }

    val colors = FlexrTheme.colors
    val currentProfile = profile
    val context = LocalContext.current
    // Sprachwahl: derselbe Zustand wie der Regler in der ausgeloggten
    // Kopfzeile - der LanguageStore dahinter ist ein Singleton.
    val languageViewModel: AppLanguageViewModel = hiltViewModel()
    var legalDialogVisible by remember { mutableStateOf(false) }
    var notificationDialogVisible by remember { mutableStateOf(false) }
    var pendingSensitiveRevoke by remember { mutableStateOf(false) }
    var consentsExpanded by remember { mutableStateOf(false) }
    var blockedUsersExpanded by remember { mutableStateOf(false) }
    var myReportsExpanded by remember { mutableStateOf(false) }
    val notificationPermissionLauncher = rememberLauncherForActivityResult(
        ActivityResultContracts.RequestPermission(),
    ) { granted ->
        if (!granted) {
            viewModel.setNotificationsEnabled(false)
            onShowMessage(context.getString(R.string.account_notification_permission))
        }
    }

    // Der Schalter oben zeigt "an", sobald ein Konto entsteht - das ist nur die
    // gespeicherte Absicht, keine erteilte Systemberechtigung. Ohne diesen Check
    // bliebe POST_NOTIFICATIONS unter Android 13+ auf ewig ungefragt, solange
    // niemand den Schalter manuell aus- und wieder einschaltet: Der Screen
    // fragt deshalb beim ersten Laden einmalig nach, sobald der echte
    // gespeicherte Wert da ist, und deckt sich danach mit der Systemwahrheit.
    LaunchedEffect(state.notificationsLoaded) {
        if (state.notificationsLoaded &&
            state.notificationsEnabled &&
            Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
            ContextCompat.checkSelfPermission(
                context,
                Manifest.permission.POST_NOTIFICATIONS,
            ) != PackageManager.PERMISSION_GRANTED
        ) {
            notificationPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
        }
    }

    Column(
        modifier
            .fillMaxSize()
            // Tastatur vor dem Scrollen: Sonst verschwanden Bio, PLZ und
            // Gym-Suche beim Tippen hinter der Tastatur, die Seite scrollte das
            // Feld nicht hoch (Emulator, 15.10.2026).
            .imePadding()
            .verticalScroll(rememberScrollState())
            .padding(horizontal = 20.dp),
    ) {
        Spacer(Modifier.height(18.dp))

        // ---------- Kopf: Avatar, Name, Verifizierung ----------
        Row(verticalAlignment = Alignment.CenterVertically, modifier = Modifier.fillMaxWidth()) {
            Box(
                Modifier
                    .size(64.dp)
                    .clip(CircleShape)
                    .background(colors.surface2)
                    .border(2.dp, colors.plateDim, CircleShape),
                contentAlignment = Alignment.Center,
            ) {
                val avatar = currentProfile?.ownAvatarUrl
                if (avatar != null) {
                    AsyncImage(
                        model = avatar,
                        contentDescription = stringResource(R.string.account_own_photo),
                        contentScale = ContentScale.Crop,
                        modifier = Modifier.fillMaxSize().clip(CircleShape),
                    )
                } else {
                    Text(
                        text = currentProfile?.name?.take(1)?.uppercase() ?: "?",
                        style = MaterialTheme.typography.headlineMedium,
                        color = colors.chalkDim,
                    )
                }
            }
            Spacer(Modifier.width(14.dp))
            Column(Modifier.weight(1f)) {
                Row(verticalAlignment = Alignment.CenterVertically) {
                    Text(
                        text = currentProfile?.let { "${it.name}, ${it.profile.age}" } ?: "—",
                        // Box-zentriert (Row.verticalAlignment) sass der Haken
                        // bisher zu hoch, weil titleLarge's Zeilenhoehe (25sp)
                        // oberhalb der Versalien mehr Luft traegt als
                        // unterhalb der Grundlinie (Schriftmetrik von Oswald)
                        // plus die zusaetzliche Android-Legacy-"Font Padding"
                        // ueber der Versalienoberkante. alignByBaseline() war
                        // ein erster Versuch, hat es aber sichtbar schlimmer
                        // gemacht (die Grundlinie liegt bei Oswald ihrerseits
                        // ungewoehnlich tief in der Zeile). Stattdessen wird
                        // die Zeilenbox selbst auf ihre tatsaechlichen
                        // Schriftmetriken zusammengezogen (kein Font-Padding,
                        // Zeilenhoehe mittig getrimmt) - das macht die Box um
                        // Text und Haken herum so eng wie moeglich an das
                        // sichtbare Schriftbild, wodurch die normale
                        // Row-Zentrierung von selbst passt.
                        style = MaterialTheme.typography.titleLarge.copy(
                            platformStyle = PlatformTextStyle(includeFontPadding = false),
                            lineHeightStyle = LineHeightStyle(
                                alignment = LineHeightStyle.Alignment.Center,
                                trim = LineHeightStyle.Trim.Both,
                            ),
                        ),
                        color = colors.chalk,
                        maxLines = 1,
                        overflow = TextOverflow.Ellipsis,
                    )
                    if (currentProfile?.profile?.isVerified == true) {
                        Spacer(Modifier.width(6.dp))
                        // Oswalds Versalhoehe sitzt deutlich unterhalb der
                        // Font-Ascent (mehr Luft ueber den Versalien als
                        // Descent darunter) - selbst mit auf die reinen
                        // Schriftmetriken getrimmter Zeilenbox (oben) liegt
                        // deren geometrische Mitte dadurch noch ueber der
                        // sichtbaren Mitte von Text wie "37", wodurch der an
                        // der Box zentrierte Haken zu hoch sitzt. Kein
                        // Text-Metrik-Trick loest das (siehe Kommentar oben);
                        // der Web-Haken hat dasselbe Problem und behebt es
                        // ebenfalls mit einem festen Versatz statt ueber
                        // Metriken. Hier daher analog ein kleiner manueller
                        // Versatz nach unten.
                        VerifiedBadge(modifier = Modifier.offset(y = 1.5.dp))
                    }
                    if (currentProfile?.profile?.isPremium == true) {
                        Spacer(Modifier.width(6.dp))
                        // Derselbe Versatz wie beim Verifiziert-Haken oben, aus
                        // demselben Grund: an der Zeilenbox zentriert sitzt der
                        // Stern sonst sichtbar hoeher als der Haken daneben,
                        // per Screenshot nachgemessen (Zentren beider Abzeichen
                        // vorher rund 2.3px auseinander bei ~1.5px/dp).
                        PremiumBadge(modifier = Modifier.offset(y = 1.5.dp))
                    }
                }
                Text(
                    text = listOfNotNull(
                        currentProfile?.profile?.city,
                        currentProfile?.profile?.gymName?.takeIf { it.isNotBlank() },
                    ).joinToString(" · "),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                    maxLines = 1,
                    overflow = TextOverflow.Ellipsis,
                )
            }
        }

        val isVerified = currentProfile?.profile?.isVerified == true ||
            state.verificationStatus == VerificationStatus.APPROVED
        // Der blaue Haken im Profilkopf reicht als positives Feedback. Das
        // Hinweisfeld bleibt nur sichtbar, solange tatsächlich etwas zu tun ist.
        if (!isVerified) {
            Spacer(Modifier.height(14.dp))
            VerificationHint(
                status = state.verificationStatus,
                onStartVerification = viewModel::startVerification,
            )
        }

        // In der Suche unsichtbar, solange kein Foto freigegeben ist. Nur fuer
        // freigeschaltete Konten - die anderen stehen ohnehin vor der Pruefung.
        val sichtbarkeit = currentProfile?.photoVisibility ?: PhotoVisibility.VISIBLE
        if (currentProfile?.isAccountActivated == true && sichtbarkeit != PhotoVisibility.VISIBLE) {
            Spacer(Modifier.height(14.dp))
            SearchVisibilityBanner(
                visibility = sichtbarkeit,
                onAction = {
                    scope.launch { fotoBereich.bringIntoView() }
                    if (sichtbarkeit != PhotoVisibility.PENDING &&
                        (currentProfile.photos.size) < ImageProcessor.MAX_PHOTOS &&
                        !state.isUploadingPhoto
                    ) {
                        viewModel.cancelReplacement()
                        pickImage()
                    }
                },
            )
        }

        // ---------- Profil ----------
        // Die Karte mit dem Beta-/Frei-Grenzen-Text ("Dein Konto ist
        // kostenlos ...") stand bis 19.09.2026 hier, fuer Premium-Konten schon
        // seit dem Vortag entfernt. Auf Wunsch faellt sie jetzt auch fuer
        // Nicht-Premium-Konten weg; "Profil" ruekt direkt unter den Kopf bzw.
        // den Verifizierungs-Hinweis nach.
        Spacer(Modifier.height(26.dp))
        SectionTitle(stringResource(R.string.account_section_profile))

        PostalCodeField(
            postalCode = state.postalCode,
            lookupState = state.plzLookup,
            onPostalCodeChange = viewModel::onPostalCodeChange,
        )

        GymPicker(
            state = state.gymPicker,
            onQueryChange = viewModel::onGymQueryChange,
            onSelect = viewModel::onGymSelected,
            onSuggestRequested = viewModel::openGymSuggestion,
            enabled = state.gymChangeLockedUntil == null,
            lockedUntilLabel = state.gymChangeLockedUntil?.let(ServerTime::formatDay),
        )

        FlexrTextField(
            value = state.bio,
            onValueChange = viewModel::onBioChange,
            label = stringResource(R.string.field_bio),
            placeholder = stringResource(R.string.field_bio_placeholder),
            singleLine = false,
            maxLines = 5,
            minHeight = 96,
            maxLength = AccountViewModel.BIO_MAX_LENGTH,
            imeAction = ImeAction.Default,
            emojiPicker = true,
        )

        FieldLabel(stringResource(R.string.account_radius_label))
        Row(verticalAlignment = Alignment.CenterVertically) {
            // Der Regler endet dort, wo der Server kappt. Ohne Grenze fuer
            // dieses Konto ist das der volle Ausschlag, mit Grenze die
            // erlaubten Kilometer - ein Regler, der ueber etwas hinausgeht, das
            // gar nicht gespeichert wird, ist keine Auswahl, sondern eine Falle.
            // Quadratische Skala (AccountViewModel.radiusAusStellung): Der Regler
            // laeuft in Stellungen 0..1, Screenreader hoeren trotzdem km.
            val radiusText = stringResource(R.string.account_radius_value, state.searchRadiusKm)
            Slider(
                value = AccountViewModel.stellungAusRadius(state.searchRadiusKm, state.maxSelectableRadiusKm),
                onValueChange = {
                    viewModel.onSearchRadiusChange(
                        AccountViewModel.radiusAusStellung(it, state.maxSelectableRadiusKm),
                    )
                },
                valueRange = 0f..1f,
                modifier = Modifier
                    .weight(1f)
                    .semantics { stateDescription = radiusText },
                colors = SliderDefaults.colors(
                    thumbColor = colors.plate,
                    activeTrackColor = colors.plate,
                    inactiveTrackColor = colors.steel,
                ),
            )
            Spacer(Modifier.width(12.dp))
            Text(
                radiusText,
                style = MonoStyle,
                color = colors.chalk,
            )
        }
        if (state.isRadiusCapped) {
            Text(
                text = stringResource(R.string.account_radius_capped, state.maxSelectableRadiusKm),
                style = MaterialTheme.typography.bodySmall,
                color = colors.plate,
                modifier = Modifier.padding(bottom = 4.dp),
            )
        }
        Text(
            text = stringResource(R.string.account_radius_hint),
            style = MaterialTheme.typography.bodySmall,
            color = colors.chalkDim,
        )
        // Voller Umkreis fuer alle (unbefristet) bzw. befristeter Startboost -
        // wie in der Web-App unter dem Regler. Ohne beides entfaellt der Hinweis.
        val boostBis = state.radiusBoostLastDay
        val boostText = when {
            state.radiusFreeForAll -> stringResource(R.string.account_radius_free)
            boostBis != null -> stringResource(
                R.string.account_radius_boost,
                ServerTime.formatDay(boostBis),
                AccountViewModel.MAX_RADIUS_KM,
                ServerTime.formatDay(boostBis.plusDays(1)),
                state.freeMaxRadiusKm,
            )
            else -> null
        }
        boostText?.let { text ->
            Text(
                text = text,
                style = MaterialTheme.typography.bodySmall,
                color = colors.lime,
                modifier = Modifier
                    .padding(top = 8.dp)
                    .fillMaxWidth()
                    .border(1.dp, colors.lime.copy(alpha = 0.3f), MaterialTheme.shapes.small)
                    .padding(horizontal = 10.dp, vertical = 8.dp),
            )
        }

        FieldError(state.saveError)
        if (state.hatUngespeicherteAenderungen(currentProfile)) {
            Spacer(Modifier.height(14.dp))
            Row(verticalAlignment = Alignment.CenterVertically) {
                Box(
                    Modifier
                        .size(7.dp)
                        .clip(CircleShape)
                        .background(colors.plate),
                )
                Spacer(Modifier.width(8.dp))
                Text(
                    text = stringResource(R.string.account_unsaved),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.plateBright,
                )
            }
            Spacer(Modifier.height(10.dp))
            FlexrButton(
                text = stringResource(R.string.account_save),
                onClick = viewModel::saveProfile,
                loading = state.isSaving,
            )
        } else {
            Spacer(Modifier.height(16.dp))
            FlexrSecondaryButton(
                text = stringResource(R.string.account_save),
                onClick = viewModel::saveProfile,
                loading = state.isSaving,
            )
        }

        // ---------- Fotos ----------
        Spacer(Modifier.height(28.dp))
        SectionTitle(stringResource(R.string.account_section_photos))
        Spacer(Modifier.height(8.dp))
        PhotoGridEditor(
            // Ziel des Sprungs vom Hinweis: das ganze Raster, nicht nur die
            // Ueberschrift (sonst stand es halb abgeschnitten am unteren Rand).
            modifier = Modifier.bringIntoViewRequester(fotoBereich),
            slots = currentProfile?.photos?.map {
                PhotoSlot(
                    key = it.id,
                    model = it.url,
                    status = it.status,
                    // Der Server sagt es pro Foto; sonst dieselbe Rechnung wie
                    // im ViewModel.
                    removable = it.deletable ?: (
                        it.status == PhotoStatus.REJECTED ||
                            currentProfile.validPhotoCount > ImageProcessor.MIN_PHOTOS
                        ),
                )
            }.orEmpty(),
            onPhotoPicked = viewModel::onPhotoPicked,
            onRemove = viewModel::onPhotoRemoved,
            showStatus = true,
            // Langer Druck auf ein Foto sortiert es um; Position 1 ist das
            // Hauptfoto (Swipe-Karte, Avatar, Chat-Kopf).
            onReorder = viewModel::onPhotosReordered,
        )
        if (state.isUploadingPhoto) {
            Row(
                Modifier.fillMaxWidth().padding(top = 8.dp),
                verticalAlignment = Alignment.CenterVertically,
            ) {
                CircularProgressIndicator(Modifier.size(14.dp), color = colors.plate, strokeWidth = 1.5.dp)
                Spacer(Modifier.width(8.dp))
                Text(
                    stringResource(R.string.photo_uploading),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                )
            }
        }
        PhotoVisibilityHint(
            photoStatuses = currentProfile?.photos?.map { it.status }.orEmpty(),
            visibility = currentProfile?.photoVisibility ?: PhotoVisibility.NONE,
        )
        FieldError(state.photoError)

        // ---------- Einstellungen ----------
        Spacer(Modifier.height(28.dp))
        SectionTitle(stringResource(R.string.account_section_settings))

        // Sprachwahl auch hier, weil Einstellungen im Profil gesucht werden -
        // derselbe Regler wie auf dem Startbildschirm, gleicher Zustand.
        Row(
            Modifier.fillMaxWidth().padding(top = 12.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f).padding(end = 12.dp)) {
                Text(
                    stringResource(R.string.lang_row_title),
                    style = MaterialTheme.typography.bodyLarge,
                    color = colors.chalk,
                )
                Text(
                    stringResource(R.string.lang_row_hint),
                    style = MaterialTheme.typography.bodySmall,
                    // Der einzige Hinweis im Konto, der ueber mehrere Zeilen
                    // laeuft: Mit der Zeilenhoehe aus bodySmall (20sp auf 13sp
                    // Schrift) stehen die Zeilen so weit auseinander, dass der
                    // Satz nicht mehr als Block liest und der Abstand nach oben
                    // im Zeilenabstand untergeht. Eng gesetzt plus eigener
                    // Abstand zur Ueberschrift trennt beides wieder sauber.
                    lineHeight = 16.sp,
                    color = colors.chalkDim,
                    modifier = Modifier.padding(top = 4.dp),
                )
            }
            LanguageSwitch(
                language = LocalAppLanguage.current,
                onSelect = languageViewModel::select,
            )
        }
        // Die ganze Zeile schaltet, nicht nur der Schalter: Ein Tipp auf die
        // Beschriftung tat vorher nichts.
        Row(
            Modifier
                .fillMaxWidth()
                .padding(top = 12.dp)
                .toggleable(
                    value = state.notificationsEnabled,
                    role = Role.Switch,
                    onValueChange = { enabled ->
                        // Ab Android 13 braucht das Anzeigen von Benachrichtigungen
                        // eine Laufzeitberechtigung — hier im Moment des Einschaltens
                        // erfragt, wo der Zweck offensichtlich ist.
                        if (enabled &&
                            Build.VERSION.SDK_INT >= Build.VERSION_CODES.TIRAMISU &&
                            ContextCompat.checkSelfPermission(
                                context,
                                Manifest.permission.POST_NOTIFICATIONS,
                            ) != PackageManager.PERMISSION_GRANTED
                        ) {
                            notificationPermissionLauncher.launch(Manifest.permission.POST_NOTIFICATIONS)
                        }
                        viewModel.setNotificationsEnabled(enabled)
                    },
                ),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            // Bis 2.7.38 nur "Nachrichten erhalten" - las sich wie "darf man
            // mir schreiben?". Der Schalter steuert die Push-Benachrichtigung
            // bei neuen Chatnachrichten; Wortlaut wie iOS.
            Column(Modifier.weight(1f)) {
                Text(
                    stringResource(R.string.account_messages_switch),
                    style = MaterialTheme.typography.bodyLarge,
                    color = colors.chalk,
                )
                Text(
                    stringResource(R.string.account_messages_switch_hint),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                )
            }
            Switch(
                checked = state.notificationsEnabled,
                onCheckedChange = null,
                colors = SwitchDefaults.colors(
                    checkedThumbColor = colors.plateInk,
                    checkedTrackColor = colors.plate,
                    uncheckedTrackColor = colors.surface3,
                    uncheckedBorderColor = colors.steel,
                ),
            )
        }

        Row(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(10.dp))
                .clickable { notificationDialogVisible = true }
                .padding(vertical = 15.dp, horizontal = 2.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    stringResource(R.string.account_notifications_title),
                    style = MaterialTheme.typography.bodyLarge,
                    color = colors.chalk,
                )
                Text(
                    stringResource(R.string.account_notifications_row),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                )
            }
            Icon(
                Icons.AutoMirrored.Filled.KeyboardArrowRight,
                contentDescription = null,
                tint = colors.chalkDim,
                modifier = Modifier.size(18.dp),
            )
        }

        Row(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(10.dp))
                .clickable { legalDialogVisible = true }
                .padding(vertical = 15.dp, horizontal = 2.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    stringResource(R.string.account_legal_title),
                    style = MaterialTheme.typography.bodyLarge,
                    color = colors.chalk,
                )
                Text(
                    stringResource(R.string.account_legal_row),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                )
            }
            Icon(
                Icons.AutoMirrored.Filled.KeyboardArrowRight,
                contentDescription = null,
                tint = colors.chalkDim,
                modifier = Modifier.size(18.dp),
            )
        }

        // ---------- Datenschutz & Sicherheit ----------
        // Der Widerruf einer Einwilligung (Art. 7 Abs. 3 DSGVO) darf nicht
        // schwerer sein als die Erteilung - die war ebenfalls ein Klick bei der
        // Registrierung. Bislang ging das nur über die Web-App, das gleicht
        // diese Lücke nativ an. Gleiche Zeilen-Optik wie "Hilfe & Rechtliches"
        // darüber - nur klappt der Pfeil hier die Liste direkt auf, statt einen
        // Dialog zu öffnen.
        Row(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(10.dp))
                .clickable { consentsExpanded = !consentsExpanded }
                .padding(vertical = 15.dp, horizontal = 2.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    stringResource(R.string.account_privacy_title),
                    style = MaterialTheme.typography.bodyLarge,
                    color = colors.chalk,
                )
                Text(
                    stringResource(R.string.account_consents_row),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                )
            }
            Icon(
                Icons.AutoMirrored.Filled.KeyboardArrowRight,
                contentDescription = null,
                tint = colors.chalkDim,
                modifier = Modifier
                    .size(18.dp)
                    .rotate(if (consentsExpanded) 90f else 0f),
            )
        }
        if (consentsExpanded) {
            ConsentSection(
                consents = state.consents,
                loading = state.consentsLoading,
                error = state.consentError,
                revokingType = state.revokingConsentType,
                grantingType = state.grantingConsentType,
                onRevoke = { consentType ->
                    if (consentType == "sensitive_data") {
                        pendingSensitiveRevoke = true
                    } else {
                        viewModel.revokeConsent(consentType)
                    }
                },
                onGrant = viewModel::grantConsent,
            )
        }

        // ---------- Blockierte Personen ----------
        // Blockieren war bis hierher eine Einbahnstraße: das Backend kann eine
        // Blockierung längst zurücknehmen (DELETE /api/blocks/{id}), nur zeigte
        // kein Client das an. Entspricht der Web-Fassung unter "Datenschutz &
        // Sicherheit" (frontend/app/index.html, "loadMyBlocks").
        Row(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(10.dp))
                .clickable {
                    blockedUsersExpanded = !blockedUsersExpanded
                    // Beim Aufklappen frisch holen: Das Konto-ViewModel lebt über
                    // Tab-Wechsel hinweg, eine Blockierung aus Deck oder Chat kam
                    // sonst erst nach einem Neustart der App hier an.
                    if (blockedUsersExpanded) viewModel.refreshBlockedUsers()
                }
                .padding(vertical = 15.dp, horizontal = 2.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    stringResource(R.string.account_blocks_title),
                    style = MaterialTheme.typography.bodyLarge,
                    color = colors.chalk,
                )
                Text(
                    stringResource(R.string.account_blocks_row),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                )
            }
            Icon(
                Icons.AutoMirrored.Filled.KeyboardArrowRight,
                contentDescription = null,
                tint = colors.chalkDim,
                modifier = Modifier
                    .size(18.dp)
                    .rotate(if (blockedUsersExpanded) 90f else 0f),
            )
        }
        if (blockedUsersExpanded) {
            BlockedUsersSection(
                blockedUsers = state.blockedUsers,
                loading = state.blockedUsersLoading,
                error = state.blockedUsersError,
                unblockingUserId = state.unblockingUserId,
                onUnblock = viewModel::unblockUser,
            )
        }

        // ---------- Meine Meldungen ----------
        // Die Nutzungsrichtlinien (Abschnitt "Was wir tun") und die
        // Sicherheitsseite versprechen: "Unter 'Meine Meldungen' im
        // Konto-Bereich steht zu jeder Meldung, ob wir eingeschritten sind
        // [...] samt Begründung im Wortlaut." Bis 2.7.31 gab es das nur im Web
        // (frontend/app/index.html, "loadMyReports").
        Row(
            Modifier
                .fillMaxWidth()
                .clip(RoundedCornerShape(10.dp))
                .clickable {
                    myReportsExpanded = !myReportsExpanded
                    // Beim Aufklappen frisch holen: Die Entscheidung kann seit
                    // dem Öffnen des Kontos gefallen sein.
                    if (myReportsExpanded) viewModel.refreshMyReports()
                }
                .padding(vertical = 15.dp, horizontal = 2.dp),
            verticalAlignment = Alignment.CenterVertically,
        ) {
            Column(Modifier.weight(1f)) {
                Text(
                    stringResource(R.string.account_reports_title),
                    style = MaterialTheme.typography.bodyLarge,
                    color = colors.chalk,
                )
                Text(
                    stringResource(R.string.account_reports_row),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                )
            }
            Icon(
                Icons.AutoMirrored.Filled.KeyboardArrowRight,
                contentDescription = null,
                tint = colors.chalkDim,
                modifier = Modifier
                    .size(18.dp)
                    .rotate(if (myReportsExpanded) 90f else 0f),
            )
        }
        if (myReportsExpanded) {
            MyReportsSection(
                reports = state.myReports,
                loading = state.myReportsLoading,
                error = state.myReportsError,
            )
        }

        // ---------- Aboverwaltung ----------
        // Ein laufendes Abo wird hier beendet, nicht mehr oben in der
        // Statuskarte unter dem Profilbild. Der Abschnitt steht bewusst als
        // letzter *inhaltlicher* vor "Konto": Ausloggen und Kontoloeschung
        // gehoeren ans Ende, alles andere davor.
        //
        // Gekuendigt wird dort, wo gekauft wurde - das ist keine
        // Bequemlichkeitsfrage: Bei einem Play-Kauf ist Google der Haendler,
        // wir koennten das Abo gar nicht beenden. Gibt es nichts zu verwalten,
        // bleibt der Abschnitt ganz weg statt als leere Ueberschrift dazustehen.
        // Geschenktes Premium (Pruefungs-Aktion): nichts zu verwalten, nur
        // sagen, bis wann es laeuft - es endet von selbst.
        membership?.takeIf { it.promoPremiumUntil != null && !it.hasStripeSubscription }?.let { status ->
            Spacer(Modifier.height(28.dp))
            SectionTitle(stringResource(R.string.account_section_subscription))
            Text(
                stringResource(R.string.account_promo_until, ServerTime.formatDay(status.promoPremiumUntil!!)),
                style = MaterialTheme.typography.bodyMedium,
                color = colors.chalkDim,
                modifier = Modifier.padding(vertical = 12.dp, horizontal = 2.dp),
            )
        }
        membership?.takeUnless { it.promoPremiumUntil != null && !it.hasStripeSubscription }?.let { status ->
            val verwaltung: (() -> Unit)? = when {
                // Im Browser ueber Stripe gekauft: unser Portal.
                status.hasStripeSubscription -> viewModel::openBillingPortal
                // Ueber Play gekauft (Premium laeuft, aber ohne Stripe):
                // die Abo-Verwaltung des Play Stores.
                status.isPremium -> viewModel::playAboVerwalten
                else -> null
            }
            if (verwaltung != null) {
                Spacer(Modifier.height(28.dp))
                SectionTitle(stringResource(R.string.account_section_subscription))
                // Gleiche Zeilen-Optik wie "Blockierte Personen" & Co. darueber
                // - weisse Schrift statt Link-Farbe/Unterstreichung, das ist
                // eine Aktion unter Einstellungen, kein Hyperlink. Fuehrt
                // direkt zum Stripe-Portal bzw. zur Play-Store-Abo-Verwaltung,
                // beides ausserhalb der App - kein Aufklapp-Pfeil, der eine
                // Ansicht *innerhalb* suggerieren wuerde.
                Row(
                    Modifier
                        .fillMaxWidth()
                        .clip(RoundedCornerShape(10.dp))
                        .clickable(onClick = verwaltung)
                        .padding(vertical = 15.dp, horizontal = 2.dp),
                    verticalAlignment = Alignment.CenterVertically,
                ) {
                    Text(
                        stringResource(R.string.account_manage_subscription),
                        style = MaterialTheme.typography.bodyLarge,
                        color = colors.chalk,
                        modifier = Modifier.weight(1f),
                    )
                    Icon(
                        Icons.AutoMirrored.Filled.KeyboardArrowRight,
                        contentDescription = null,
                        tint = colors.chalkDim,
                        modifier = Modifier.size(18.dp),
                    )
                }
            }
        }

        // ---------- Zugangsdaten ----------
        Spacer(Modifier.height(28.dp))
        SectionTitle(stringResource(R.string.cred_section))
        Spacer(Modifier.height(8.dp))
        currentProfile?.let { profil ->
            Text(
                text = stringResource(R.string.cred_email_label, profil.email) +
                    if (!profil.emailVerified) " · " + stringResource(R.string.cred_unconfirmed) else "",
                style = MaterialTheme.typography.bodySmall,
                color = colors.chalkDim,
            )
        }
        Spacer(Modifier.height(12.dp))
        FlexrSecondaryButton(
            text = stringResource(R.string.cred_change_email),
            onClick = { viewModel.openCredentials(CredentialsMode.EMAIL) },
        )
        Spacer(Modifier.height(10.dp))
        FlexrSecondaryButton(
            text = stringResource(R.string.cred_change_pw),
            onClick = { viewModel.openCredentials(CredentialsMode.PASSWORD) },
        )

        // ---------- Konto ----------
        Spacer(Modifier.height(28.dp))
        SectionTitle(stringResource(R.string.common_account))
        Spacer(Modifier.height(12.dp))
        FlexrSecondaryButton(text = stringResource(R.string.common_logout), onClick = onLogout)
        Spacer(Modifier.height(10.dp))
        FlexrDangerButton(
            text = stringResource(R.string.common_delete_account),
            onClick = viewModel::showDeleteDialog,
        )

        Spacer(Modifier.height(40.dp))
    }

    if (notificationDialogVisible) {
        NotificationSettingsDialog(
            settings = currentProfile?.notifications ?: NotificationSettings(),
            saving = state.isSavingNotifications,
            onChange = viewModel::updateNotificationSetting,
            onDismiss = { notificationDialogVisible = false },
        )
    }

    if (legalDialogVisible) {
        LegalAndHelpDialog(
            onOpenLegal = { document ->
                legalDialogVisible = false
                onOpenLegal(document)
            },
            onDismiss = { legalDialogVisible = false },
        )
    }

    state.gymSuggestion?.let { suggestion ->
        GymSuggestionDialog(
            state = suggestion,
            onNameChange = { value -> viewModel.onGymSuggestionChange { it.copy(name = value) } },
            onStreetChange = { value -> viewModel.onGymSuggestionChange { it.copy(street = value) } },
            onHouseNumberChange = { value -> viewModel.onGymSuggestionChange { it.copy(houseNumber = value) } },
            onPostalCodeChange = { value -> viewModel.onGymSuggestionChange { it.copy(postalCode = value) } },
            onSubmit = viewModel::submitGymSuggestion,
            onDismiss = viewModel::closeGymSuggestion,
        )
    }

    state.credentials?.let { dialog ->
        CredentialsDialog(
            state = dialog,
            onChange = viewModel::onCredentialsChange,
            onSave = viewModel::saveCredentials,
            onDismiss = viewModel::closeCredentials,
        )
    }

    if (state.deleteDialogVisible) {
        // Laufendes Premium: Ein Stripe-Abo beendet der Server mit der
        // Loeschung, ein Store-Abo kann er nicht kuendigen.
        // Geschenktes Premium hat nichts zu kuendigen - kein Hinweis.
        val aboHinweis = membership?.takeIf {
            it.isPremium && !(it.promoPremiumUntil != null && !it.hasStripeSubscription)
        }?.let { status ->
            stringResource(
                if (status.hasStripeSubscription) R.string.delete_sub_stripe else R.string.delete_sub_store,
            )
        }
        DeleteAccountDialog(
            password = state.deletePassword,
            error = state.deleteError,
            isDeleting = state.isDeleting,
            onPasswordChange = viewModel::onDeletePasswordChange,
            onConfirm = viewModel::confirmDelete,
            onDismiss = viewModel::hideDeleteDialog,
            aboHinweis = aboHinweis,
        )
    }

    if (pendingSensitiveRevoke) {
        AlertDialog(
            onDismissRequest = { pendingSensitiveRevoke = false },
            containerColor = MaterialTheme.colorScheme.surface,
            title = { Text(stringResource(R.string.consent_revoke_title), style = MaterialTheme.typography.headlineSmall) },
            text = {
                Text(
                    text = stringResource(R.string.consent_revoke_body),
                    style = MaterialTheme.typography.bodyMedium,
                    color = FlexrTheme.colors.chalkDim,
                )
            },
            confirmButton = {
                TextButton(onClick = {
                    pendingSensitiveRevoke = false
                    viewModel.revokeConsent("sensitive_data")
                }) {
                    Text(stringResource(R.string.consent_revoke_confirm), color = FlexrTheme.colors.danger)
                }
            },
            dismissButton = {
                TextButton(onClick = { pendingSensitiveRevoke = false }) {
                    Text(stringResource(R.string.common_cancel), color = FlexrTheme.colors.chalkDim)
                }
            },
        )
    }

    if (state.checkoutDialogVisible) {
        CheckoutDialog(
            immediateStartChecked = state.checkoutImmediateStart,
            withdrawalAckChecked = state.checkoutWithdrawalAck,
            error = state.checkoutError,
            isStarting = state.isStartingCheckout,
            onImmediateStartChange = viewModel::onCheckoutImmediateStartChange,
            onWithdrawalAckChange = viewModel::onCheckoutWithdrawalAckChange,
            onConfirm = viewModel::confirmCheckout,
            onDismiss = viewModel::closeCheckoutDialog,
        )
    }
}

/**
 * Zwei getrennte, nicht vorangekreuzte Erklärungen vor jedem Wechsel zu
 * Stripe (§ 10 und § 18 Abs. 1 Z 1 FAGG) - ohne beide sendet das Backend
 * `422 field required` zurück (`backend/app/schemas.py:CheckoutRequest`).
 * Wortlaut identisch mit der Web-App (`frontend/app/index.html`,
 * `immediateStartOverlay`). Nicht `private`: `PaywallScreen` nutzt denselben
 * Dialog für denselben Checkout-Weg (siehe `DeleteAccountDialog` darunter).
 */
@Composable
internal fun CheckoutDialog(
    immediateStartChecked: Boolean,
    withdrawalAckChecked: Boolean,
    error: String?,
    isStarting: Boolean,
    onImmediateStartChange: (Boolean) -> Unit,
    onWithdrawalAckChange: (Boolean) -> Unit,
    onConfirm: () -> Unit,
    onDismiss: () -> Unit,
) {
    val colors = FlexrTheme.colors
    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = MaterialTheme.colorScheme.surface,
        title = { Text(stringResource(R.string.checkout_title), style = MaterialTheme.typography.headlineSmall) },
        text = {
            Column(Modifier.verticalScroll(rememberScrollState())) {
                CheckoutConsentRow(
                    checked = immediateStartChecked,
                    onCheckedChange = onImmediateStartChange,
                    text = stringResource(R.string.checkout_consent_immediate),
                )
                CheckoutConsentRow(
                    checked = withdrawalAckChecked,
                    onCheckedChange = onWithdrawalAckChange,
                    text = stringResource(R.string.checkout_consent_withdrawal),
                )
                FieldError(error)
            }
        },
        confirmButton = {
            TextButton(onClick = onConfirm, enabled = !isStarting) {
                Text(stringResource(R.string.checkout_continue), color = colors.plate)
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss, enabled = !isStarting) {
                Text(stringResource(R.string.common_cancel), color = colors.chalkDim)
            }
        },
    )
}

/** Eine der beiden Checkout-Erklärungen - gleiches Muster wie `ConsentCheckbox` in RegisterScreen.kt. */
@Composable
private fun CheckoutConsentRow(
    checked: Boolean,
    onCheckedChange: (Boolean) -> Unit,
    text: String,
) {
    val colors = FlexrTheme.colors
    Row(
        Modifier
            .fillMaxWidth()
            .clickable { onCheckedChange(!checked) }
            .padding(vertical = 6.dp),
        verticalAlignment = Alignment.Top,
    ) {
        Checkbox(
            checked = checked,
            onCheckedChange = onCheckedChange,
            colors = CheckboxDefaults.colors(
                checkedColor = colors.plate,
                checkmarkColor = colors.plateInk,
                uncheckedColor = colors.steel,
            ),
        )
        Text(
            text = text,
            style = MaterialTheme.typography.bodyMedium,
            color = colors.chalk,
            modifier = Modifier.padding(top = 12.dp, end = 4.dp),
        )
    }
}

/**
 * Liste der DSGVO-Einwilligungen mit Sofort-Widerruf (Art. 7 Abs. 3 DSGVO) -
 * angehakt wurde mit einem Klick, also geht auch der Widerruf mit einem Klick.
 * Texte und Rechtsgrundlagen sind bewusst identisch mit der Web-App gehalten
 * (`frontend/app/index.html`, `CONSENT_TEXT`/`CONSENT_GRUNDLAGE`).
 */
@Composable
private fun ConsentSection(
    consents: List<ConsentDto>,
    loading: Boolean,
    error: String?,
    revokingType: String?,
    grantingType: String?,
    onRevoke: (String) -> Unit,
    onGrant: (String) -> Unit,
) {
    val colors = FlexrTheme.colors
    val busy = revokingType != null || grantingType != null
    // "Sofortiger Leistungsbeginn" gehört gar nicht erst in diese Liste: nicht
    // widerrufbar (siehe CONSENT_REVOCABLE unten) und stand hier trotzdem als
    // eigener Eintrag samt "— widerrufen"-Zeile, obwohl der Klick daneben
    // ohnehin nichts ausgelöst hätte.
    //
    // Der Server liefert die volle Historie (neueste zuerst) - fuer den
    // Nachweis nach Art. 7 Abs. 1 DSGVO noetig, bleibt also in der DB.
    // Angezeigt wird pro Art aber nur die neueste Zeile: eine wachsende Liste
    // aus "widerrufen"/"erteilt"-Karten derselben Sache (z. B. Geschlecht)
    // las sich wie ein Protokoll statt wie eine Einstellung.
    val revokedSuffix = stringResource(R.string.consent_revoked_suffix)
    val sichtbareConsents = remember(consents) {
        val gesehen = mutableSetOf<String>()
        consents
            .filterNot { it.consentType == "immediate_start" }
            .filter { gesehen.add(it.consentType) }
    }
    when {
        loading && sichtbareConsents.isEmpty() -> Row(verticalAlignment = Alignment.CenterVertically) {
            CircularProgressIndicator(Modifier.size(14.dp), color = colors.plate, strokeWidth = 1.5.dp)
            Spacer(Modifier.width(8.dp))
            Text(stringResource(R.string.common_loading), style = MaterialTheme.typography.bodySmall, color = colors.chalkDim)
        }
        sichtbareConsents.isEmpty() && error == null -> Text(
            stringResource(R.string.consent_none),
            style = MaterialTheme.typography.bodySmall,
            color = colors.chalkDim,
        )
        else -> Column {
            sichtbareConsents.forEachIndexed { index, consent ->
                Column(Modifier.fillMaxWidth().padding(vertical = 10.dp)) {
                    val label = CONSENT_LABELS[consent.consentType]
                        ?.let { stringResource(it) } ?: consent.consentType
                    // EIN Text statt Row(Text, Text): "— widerrufen" als Row-
                    // Geschwister neben einem langen Label (z. B. "Verarbeitung
                    // von Geschlecht und gesuchtem Geschlecht") bekam kaum noch
                    // Restbreite, weil Row seine Kinder ohne weight() nicht
                    // umbricht - der Suffix landete dadurch einzeln Buchstabe
                    // für Buchstabe untereinander am rechten Rand. Ein
                    // AnnotatedString wickelt als EIN Absatz normal um.
                    Text(
                        buildAnnotatedString {
                            append(label)
                            if (!consent.active) {
                                withStyle(SpanStyle(color = colors.chalkDim)) {
                                    append(revokedSuffix)
                                }
                            }
                        },
                        style = MaterialTheme.typography.bodyMedium,
                        color = colors.chalk,
                    )
                    val datum = ServerTime
                        .parse(if (consent.active) consent.grantedAt else consent.revokedAt)
                        ?.let(ServerTime::formatDay)
                    val tag = datum ?: stringResource(R.string.date_unknown)
                    val grundlage = CONSENT_GRUNDLAGE[consent.consentType]?.let { stringResource(it) }
                    val details = buildString {
                        if (consent.active) {
                            append(stringResource(R.string.consent_granted_version, tag, consent.version))
                        } else {
                            append(stringResource(R.string.consent_revoked_on_day, tag))
                        }
                        grundlage?.let { append(" $it") }
                    }
                    Text(
                        details,
                        style = MaterialTheme.typography.bodySmall,
                        color = colors.chalkDim,
                        modifier = Modifier.padding(top = 2.dp),
                    )
                    if (consent.consentType in CONSENT_REVOCABLE) {
                        if (consent.active) {
                            FlexrLinkButton(
                                text = stringResource(R.string.consent_revoke_link),
                                onClick = { onRevoke(consent.consentType) },
                                enabled = !busy,
                            )
                        } else {
                            FlexrLinkButton(
                                text = stringResource(R.string.consent_grant_link),
                                onClick = { onGrant(consent.consentType) },
                                enabled = !busy,
                            )
                        }
                    }
                }
                if (index != sichtbareConsents.lastIndex) {
                    HorizontalDivider(color = colors.hairline)
                }
            }
        }
    }
    FieldError(error)
}

/**
 * Verwaltungsliste blockierter Personen mit Aufheben-Knopf. Entspricht der
 * Web-Fassung (`frontend/app/index.html`, "loadMyBlocks"/"unblockUser").
 * Bewusst nur Name, Alter, Vorschaubild und Blockierdatum — kein Bio/Gym/
 * Entfernung, siehe `backend/app/schemas.py::BlockedUserOut`.
 */
@Composable
private fun BlockedUsersSection(
    blockedUsers: List<BlockedUser>,
    loading: Boolean,
    error: String?,
    unblockingUserId: String?,
    onUnblock: (String) -> Unit,
) {
    val colors = FlexrTheme.colors
    when {
        loading && blockedUsers.isEmpty() -> Row(verticalAlignment = Alignment.CenterVertically) {
            CircularProgressIndicator(Modifier.size(14.dp), color = colors.plate, strokeWidth = 1.5.dp)
            Spacer(Modifier.width(8.dp))
            Text(stringResource(R.string.common_loading), style = MaterialTheme.typography.bodySmall, color = colors.chalkDim)
        }
        blockedUsers.isEmpty() && error == null -> Text(
            stringResource(R.string.blocks_empty),
            style = MaterialTheme.typography.bodySmall,
            color = colors.chalkDim,
        )
        else -> Column {
            blockedUsers.forEachIndexed { index, user ->
                Row(
                    Modifier.fillMaxWidth().padding(vertical = 10.dp),
                    verticalAlignment = Alignment.CenterVertically,
                    horizontalArrangement = Arrangement.spacedBy(12.dp),
                ) {
                    AsyncImage(
                        model = user.photoUrl,
                        contentDescription = stringResource(R.string.common_profile_photo_of, user.name),
                        contentScale = ContentScale.Crop,
                        modifier = Modifier
                            .size(44.dp)
                            .clip(CircleShape)
                            .background(colors.surface2),
                    )
                    Column(Modifier.weight(1f)) {
                        Text(
                            text = user.name + (user.age?.let { ", $it" } ?: ""),
                            style = MaterialTheme.typography.bodyMedium,
                            color = colors.chalk,
                        )
                        val seit = user.blockedAt?.let(ServerTime::formatDay)
                        Text(
                            text = seit?.let { stringResource(R.string.blocks_blocked_since, it) }
                                ?: stringResource(R.string.blocks_blocked),
                            style = MaterialTheme.typography.bodySmall,
                            color = colors.chalkDim,
                        )
                    }
                    FlexrLinkButton(
                        text = stringResource(R.string.blocks_unblock),
                        onClick = { onUnblock(user.userId) },
                        enabled = unblockingUserId == null,
                    )
                }
                if (index != blockedUsers.lastIndex) {
                    HorizontalDivider(color = colors.hairline)
                }
            }
            // Blockieren löst ein Match nicht auf, es blendet es nur aus - nach
            // dem Aufheben sind Match und Chatverlauf wieder da (dieselbe
            // Klarstellung wie in der Web-Fassung, siehe HANDOFF.md 23.08.).
            Text(
                stringResource(R.string.blocks_note),
                style = MaterialTheme.typography.bodySmall,
                color = colors.chalkDim,
                modifier = Modifier.padding(top = 8.dp),
            )
        }
    }
    FieldError(error)
}

/**
 * Eigene Meldungen mit Aktenzeichen, Datum, Grund und - sobald entschieden -
 * Ergebnis samt Begründung im Wortlaut. Entspricht `loadMyReports` im Web.
 */
@Composable
private fun MyReportsSection(
    reports: List<MyReport>,
    loading: Boolean,
    error: String?,
) {
    val colors = FlexrTheme.colors
    when {
        loading && reports.isEmpty() -> Row(verticalAlignment = Alignment.CenterVertically) {
            CircularProgressIndicator(Modifier.size(14.dp), color = colors.plate, strokeWidth = 1.5.dp)
            Spacer(Modifier.width(8.dp))
            Text(stringResource(R.string.common_loading), style = MaterialTheme.typography.bodySmall, color = colors.chalkDim)
        }
        reports.isEmpty() && error == null -> Text(
            stringResource(R.string.reports_empty),
            style = MaterialTheme.typography.bodySmall,
            color = colors.chalkDim,
        )
        reports.isNotEmpty() -> Column {
            reports.forEachIndexed { index, report ->
                Column(Modifier.fillMaxWidth().padding(vertical = 10.dp)) {
                    Text(
                        text = listOfNotNull(report.reference, report.createdAt?.let(ServerTime::formatDay))
                            .joinToString(" · "),
                        style = MonoStyle,
                        color = colors.chalkDim,
                    )
                    Text(
                        text = report.reason,
                        style = MaterialTheme.typography.bodyMedium,
                        color = colors.chalk,
                        modifier = Modifier.padding(top = 6.dp),
                    )
                    if (report.isOpen) {
                        Text(
                            stringResource(R.string.reports_pending),
                            style = MaterialTheme.typography.bodySmall,
                            color = colors.chalkDim,
                            modifier = Modifier.padding(top = 8.dp),
                        )
                    } else {
                        Text(
                            text = when (report.outcome) {
                                "action_taken" -> stringResource(R.string.reports_action_taken)
                                "no_action" -> stringResource(R.string.reports_no_action)
                                else -> report.outcome.orEmpty()
                            },
                            style = MaterialTheme.typography.bodySmall,
                            color = colors.chalk,
                            modifier = Modifier.padding(top = 8.dp),
                        )
                        report.decisionNote?.takeIf { it.isNotBlank() }?.let { note ->
                            Text(
                                note,
                                style = MaterialTheme.typography.bodySmall,
                                color = colors.chalkDim,
                                modifier = Modifier.padding(top = 2.dp),
                            )
                        }
                    }
                }
                if (index != reports.lastIndex) {
                    HorizontalDivider(color = colors.hairline)
                }
            }
            Text(
                stringResource(R.string.reports_appeal),
                style = MaterialTheme.typography.bodySmall,
                color = colors.chalkDim,
                modifier = Modifier.padding(top = 8.dp),
            )
        }
    }
    FieldError(error)
}

// Ressourcen-Kennungen statt fertiger Texte: aufgeloest wird erst dort, wo
// gezeichnet wird - nur da ist die gewaehlte Sprache bekannt.
private val CONSENT_LABELS = mapOf(
    "sensitive_data" to R.string.consent_sensitive,
    "verification_media" to R.string.consent_verification,
    "terms" to R.string.consent_terms,
)

private val CONSENT_GRUNDLAGE = mapOf(
    "sensitive_data" to R.string.consent_basis_explicit,
    "verification_media" to R.string.consent_basis_explicit,
    "terms" to R.string.consent_basis_contract,
)

// "Sofortiger Leistungsbeginn" erscheint hier gar nicht erst (siehe
// sichtbareConsents oben in ConsentSection): die massgebliche § 10/§ 18
// Abs. 1 Z 1 FAGG-Erklaerung liegt unveraenderlich im CheckoutConsent-
// Datensatz und wirkt fort, solange der Vertrag laeuft - ein Widerruf hier
// haette nichts bewirkt, zeigte aber einen Eintrag samt Knopf, der das
// Gegenteil suggerierte.
private val CONSENT_REVOCABLE = setOf("sensitive_data", "verification_media")

/**
 * Hinweisfeld zum Verifizierungsstand.
 *
 * Solange die Verifizierung offen ist, führt die sichtbare Aktion direkt in
 * den passenden Schritt. Nach erfolgreicher Prüfung reicht der blaue Haken im
 * Profilkopf und das Feld entfällt.
 */
@Composable
private fun VerificationHint(
    status: VerificationStatus,
    onStartVerification: () -> Unit,
) {
    val colors = FlexrTheme.colors
    val tint = if (status == VerificationStatus.SUBMITTED) colors.chalkDim else colors.plate
    val label = stringResource(
        when {
            status == VerificationStatus.SUBMITTED -> R.string.verify_badge_checking
            status.needsDocument -> R.string.verify_badge_confirm_age
            else -> R.string.verify_hint_title
        },
    )
    val description = stringResource(
        when {
            status == VerificationStatus.SUBMITTED -> R.string.verify_badge_reviewing
            status.needsDocument -> R.string.verify_badge_selfie_done
            status == VerificationStatus.REJECTED -> R.string.verify_badge_failed
            else -> R.string.verify_badge_start
        },
    )

    Column(
        Modifier
            .fillMaxWidth()
            .clip(MaterialTheme.shapes.medium)
            .background(tint.copy(alpha = 0.07f))
            .border(1.dp, tint.copy(alpha = 0.35f), MaterialTheme.shapes.medium)
            .padding(14.dp),
    ) {
        Row(verticalAlignment = Alignment.CenterVertically) {
            if (status != VerificationStatus.SUBMITTED) {
                Icon(
                    Icons.Filled.Warning,
                    contentDescription = null,
                    tint = tint,
                    modifier = Modifier.size(15.dp),
                )
                Spacer(Modifier.width(8.dp))
            }
            Text(label, style = MaterialTheme.typography.titleSmall, color = tint)
        }
        Spacer(Modifier.height(6.dp))
        Text(description, style = MaterialTheme.typography.bodySmall, color = colors.chalkDim)

        when {
            // Kein Startknopf, wenn nichts zu starten ist: in Prüfung oder
            // endgültig abgelehnt.
            status != VerificationStatus.SUBMITTED &&
                status != VerificationStatus.REJECTED -> Row(
                Modifier.fillMaxWidth().padding(top = 4.dp),
                horizontalArrangement = Arrangement.End,
            ) {
                TextButton(onClick = onStartVerification) {
                    Text(
                        text = stringResource(
                            if (status.needsDocument) R.string.verify_hint_document else R.string.verify_hint_start,
                        ),
                        color = tint,
                        style = MaterialTheme.typography.labelLarge,
                    )
                }
            }
        }
    }
}

/**
 * Die lange Liste der Rechtstexte liegt hinter einem einzigen verständlichen
 * Einstieg. So bleibt die Profilseite ruhig, ohne notwendige Links zu verlieren.
 */
/**
 * Untermenü "Benachrichtigungen" - vier Anlässe, je getrennt für E-Mail und App.
 *
 * Als Dialog und nicht als weiterer Block im Konto: acht Schalter, die im
 * Alltag niemand anfasst, hätten Profil und Fotos nach unten gedrückt.
 *
 * Die Schalter stehen unter dem App-weiten "Nachrichten erhalten" im Konto -
 * ist das aus, zeigt die App gar nichts an, unabhängig von dieser Auswahl.
 */
@Composable
private fun NotificationSettingsDialog(
    settings: NotificationSettings,
    saving: Boolean,
    onChange: (NotificationSettingsRequestDto) -> Unit,
    onDismiss: () -> Unit,
) {
    val colors = FlexrTheme.colors
    val context = LocalContext.current

    /* Steht als Erstes im Dialog, noch vor jedem Schalter: Ist die App vom
       System schlafen gelegt, nuetzt kein einziger davon etwas - eine
       Chatnachricht kommt dann erst, wenn jemand die App von Hand oeffnet.
       Der Hintergrund steht bei [Akkuoptimierung].

       Neu gelesen bei jeder Rueckkehr aus den Einstellungen (daher der
       Launcher statt eines schlichten startActivity): Wer die Ausnahme dort
       gerade gesetzt hat, soll nicht denselben Hinweis wiederfinden. */
    var akkuAusgenommen by remember { mutableStateOf(Akkuoptimierung.istAusgenommen(context)) }
    val akkuEinstellungen = rememberLauncherForActivityResult(
        ActivityResultContracts.StartActivityForResult(),
    ) { akkuAusgenommen = Akkuoptimierung.istAusgenommen(context) }

    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = MaterialTheme.colorScheme.surface,
        title = { Text(stringResource(R.string.account_notifications_title), style = MaterialTheme.typography.headlineSmall) },
        text = {
            Column(
                Modifier
                    .fillMaxWidth()
                    .heightIn(max = 480.dp)
                    .verticalScroll(rememberScrollState()),
            ) {
                NotificationGroupTitle(stringResource(R.string.notify_closed_app_title))
                if (akkuAusgenommen) {
                    Text(
                        stringResource(R.string.notify_battery_ok),
                        style = MaterialTheme.typography.bodySmall,
                        color = colors.chalkDim,
                    )
                } else {
                    Text(
                        stringResource(R.string.notify_battery_hint),
                        style = MaterialTheme.typography.bodySmall,
                        color = colors.chalkDim,
                    )
                    Spacer(Modifier.height(6.dp))
                    FlexrLinkButton(
                        text = stringResource(R.string.notify_battery_action),
                        onClick = {
                            // Nur die Systemliste laesst sich mit einem
                            // Ergebnis starten; der Rueckfall auf die
                            // App-Detailseite steckt in Akkuoptimierung und
                            // kommt ohne Ergebnis zurueck - dann wird der
                            // Stand beim naechsten Oeffnen des Dialogs
                            // gelesen.
                            runCatching {
                                akkuEinstellungen.launch(
                                    Intent(Settings.ACTION_IGNORE_BATTERY_OPTIMIZATION_SETTINGS),
                                )
                            }.onFailure { Akkuoptimierung.oeffneEinstellungen(context) }
                        },
                    )
                }

                NotificationGroupTitle(stringResource(R.string.notify_match_title))
                NotificationSwitchRow(
                    label = stringResource(R.string.notify_email),
                    hint = stringResource(R.string.notify_match_hint),
                    checked = settings.matchEmail,
                    enabled = !saving,
                ) { onChange(NotificationSettingsRequestDto(notifyMatchEmail = it)) }
                NotificationSwitchRow(
                    label = stringResource(R.string.notify_push),
                    hint = null,
                    checked = settings.matchPush,
                    enabled = !saving,
                ) { onChange(NotificationSettingsRequestDto(notifyMatchPush = it)) }

                NotificationGroupTitle(stringResource(R.string.notify_queue_title))
                NotificationSwitchRow(
                    label = stringResource(R.string.notify_email),
                    hint = stringResource(R.string.notify_queue_hint),
                    checked = settings.queueEmail,
                    enabled = !saving,
                ) { onChange(NotificationSettingsRequestDto(notifyQueueEmail = it)) }
                NotificationSwitchRow(
                    label = stringResource(R.string.notify_push),
                    hint = null,
                    checked = settings.queuePush,
                    enabled = !saving,
                ) { onChange(NotificationSettingsRequestDto(notifyQueuePush = it)) }

                NotificationGroupTitle(stringResource(R.string.notify_inactive_title))
                NotificationSwitchRow(
                    label = stringResource(R.string.notify_email),
                    hint = stringResource(R.string.notify_inactive_hint),
                    checked = settings.inactiveEmail,
                    enabled = !saving,
                ) { onChange(NotificationSettingsRequestDto(notifyInactiveEmail = it)) }
                NotificationSwitchRow(
                    label = stringResource(R.string.notify_push),
                    hint = null,
                    checked = settings.inactivePush,
                    enabled = !saving,
                ) { onChange(NotificationSettingsRequestDto(notifyInactivePush = it)) }

                NotificationGroupTitle(stringResource(R.string.notify_likes_title))
                NotificationSwitchRow(
                    label = stringResource(R.string.notify_email),
                    hint = stringResource(R.string.notify_likes_hint),
                    checked = settings.pendingLikesEmail,
                    enabled = !saving,
                ) { onChange(NotificationSettingsRequestDto(notifyPendingLikesEmail = it)) }
                NotificationSwitchRow(
                    label = stringResource(R.string.notify_push),
                    hint = null,
                    checked = settings.pendingLikesPush,
                    enabled = !saving,
                ) { onChange(NotificationSettingsRequestDto(notifyPendingLikesPush = it)) }

                Spacer(Modifier.height(14.dp))
                Text(
                    stringResource(R.string.notify_legal_hint),
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                    textAlign = TextAlign.Justify,
                )
            }
        },
        confirmButton = {
            TextButton(onClick = onDismiss) {
                Text(stringResource(R.string.common_close), color = colors.plate)
            }
        },
    )
}

@Composable
private fun NotificationGroupTitle(text: String) {
    Spacer(Modifier.height(14.dp))
    Text(
        text = text,
        style = MaterialTheme.typography.titleMedium,
        color = FlexrTheme.colors.chalk,
    )
    Spacer(Modifier.height(8.dp))
}

@Composable
private fun NotificationSwitchRow(
    label: String,
    hint: String?,
    checked: Boolean,
    enabled: Boolean,
    onCheckedChange: (Boolean) -> Unit,
) {
    val colors = FlexrTheme.colors
    Row(
        Modifier
            .fillMaxWidth()
            .toggleable(value = checked, enabled = enabled, role = Role.Switch, onValueChange = onCheckedChange)
            .padding(vertical = 8.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Column(Modifier.weight(1f)) {
            Text(label, style = MaterialTheme.typography.bodyMedium, color = colors.chalk)
            if (hint != null) {
                Text(
                    hint,
                    style = MaterialTheme.typography.bodySmall,
                    color = colors.chalkDim,
                    modifier = Modifier.padding(top = 3.dp),
                )
            }
        }
        Switch(
            checked = checked,
            enabled = enabled,
            onCheckedChange = null,
            colors = SwitchDefaults.colors(
                checkedThumbColor = colors.plateInk,
                checkedTrackColor = colors.plate,
                uncheckedTrackColor = colors.surface3,
                uncheckedBorderColor = colors.steel,
            ),
        )
    }
}

@Composable
private fun LegalAndHelpDialog(
    onOpenLegal: (LegalDocument) -> Unit,
    onDismiss: () -> Unit,
) {
    val colors = FlexrTheme.colors
    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = MaterialTheme.colorScheme.surface,
        title = { Text(stringResource(R.string.account_legal_title), style = MaterialTheme.typography.headlineSmall) },
        text = {
            Column(
                Modifier
                    .fillMaxWidth()
                    .heightIn(max = 480.dp)
                    .verticalScroll(rememberScrollState()),
            ) {
                // Das Ruecktrittsrecht (WIDERRUF) ist Teil dieses Enums und
                // oeffnet damit wie alle anderen Rechtstexte nativ in der
                // LegalScreen, inklusive der eingebetteten
                // Online-Ruecktrittsfunktion (LegalBlock.WithdrawalForm) -
                // kein Custom Tab auf flexr.social/widerruf.html mehr.
                LegalDocument.entries.forEach { document ->
                    LegalHelpRow(
                        label = stringResource(document.titleRes),
                        onClick = { onOpenLegal(document) },
                    )
                }
            }
        },
        confirmButton = {
            TextButton(onClick = onDismiss) {
                Text(stringResource(R.string.common_close), color = colors.plate)
            }
        },
    )
}

@Composable
private fun LegalHelpRow(label: String, onClick: () -> Unit) {
    val colors = FlexrTheme.colors
    Row(
        Modifier
            .fillMaxWidth()
            .clip(RoundedCornerShape(10.dp))
            .clickable(onClick = onClick)
            .padding(vertical = 13.dp, horizontal = 4.dp),
        verticalAlignment = Alignment.CenterVertically,
    ) {
        Text(
            text = label,
            style = MaterialTheme.typography.bodyLarge,
            color = colors.chalk,
            modifier = Modifier.weight(1f),
        )
        Icon(
            Icons.AutoMirrored.Filled.KeyboardArrowRight,
            contentDescription = null,
            tint = colors.chalkDim,
            modifier = Modifier.size(18.dp),
        )
    }
}

/**
 * Auch von der Paywall aus erreichbar - nach Ablauf des Probemonats ist der
 * Konto-Screen nicht mehr navigierbar, die Selbstloeschung muss aber
 * erreichbar bleiben (Punkt 5 der Datenschutzerklaerung). Deshalb internal
 * statt private.
 */
@Composable
internal fun DeleteAccountDialog(
    password: String,
    error: String?,
    isDeleting: Boolean,
    onPasswordChange: (String) -> Unit,
    onConfirm: () -> Unit,
    onDismiss: () -> Unit,
    aboHinweis: String? = null,
) {
    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = MaterialTheme.colorScheme.surface,
        title = { Text(stringResource(R.string.common_delete_account), style = MaterialTheme.typography.headlineSmall) },
        text = {
            Column {
                Text(
                    text = stringResource(R.string.delete_body),
                    style = MaterialTheme.typography.bodyMedium,
                    color = FlexrTheme.colors.chalkDim,
                )
                if (aboHinweis != null) {
                    Spacer(Modifier.height(10.dp))
                    Text(
                        text = aboHinweis,
                        style = MaterialTheme.typography.bodyMedium,
                        fontWeight = FontWeight.SemiBold,
                        color = FlexrTheme.colors.chalk,
                    )
                }
                FlexrPasswordField(
                    value = password,
                    onValueChange = onPasswordChange,
                    label = stringResource(R.string.delete_password_label),
                    placeholder = "••••••••",
                    isError = error != null,
                    supportingText = error,
                )
            }
        },
        confirmButton = {
            TextButton(onClick = onConfirm, enabled = !isDeleting) {
                Text(stringResource(R.string.delete_confirm), color = FlexrTheme.colors.danger)
            }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text(stringResource(R.string.common_cancel), color = FlexrTheme.colors.chalkDim)
            }
        },
    )
}

/** "E-Mail-Adresse ändern" bzw. "Passwort ändern" - beides verlangt das aktuelle Passwort. */
@Composable
private fun CredentialsDialog(
    state: CredentialsDialogState,
    onChange: ((CredentialsDialogState) -> CredentialsDialogState) -> Unit,
    onSave: () -> Unit,
    onDismiss: () -> Unit,
) {
    val email = state.mode == CredentialsMode.EMAIL
    AlertDialog(
        onDismissRequest = onDismiss,
        containerColor = MaterialTheme.colorScheme.surface,
        title = {
            Text(
                stringResource(if (email) R.string.cred_change_email else R.string.cred_change_pw),
                style = MaterialTheme.typography.headlineSmall,
            )
        },
        text = {
            Column {
                if (email) {
                    FlexrTextField(
                        value = state.newEmail,
                        onValueChange = { v -> onChange { it.copy(newEmail = v) } },
                        label = stringResource(R.string.cred_new_email),
                        keyboardType = KeyboardType.Email,
                    )
                }
                FlexrPasswordField(
                    value = state.currentPassword,
                    onValueChange = { v -> onChange { it.copy(currentPassword = v) } },
                    label = stringResource(R.string.cred_current_pw),
                    imeAction = if (email) ImeAction.Done else ImeAction.Next,
                )
                if (!email) {
                    FlexrPasswordField(
                        value = state.newPassword,
                        onValueChange = { v -> onChange { it.copy(newPassword = v) } },
                        label = stringResource(R.string.reset_new_pw),
                        imeAction = ImeAction.Next,
                    )
                    FlexrPasswordField(
                        value = state.newPassword2,
                        onValueChange = { v -> onChange { it.copy(newPassword2 = v) } },
                        label = stringResource(R.string.register_password_repeat),
                    )
                }
                FieldError(state.error)
            }
        },
        confirmButton = {
            TextButton(onClick = onSave, enabled = !state.saving) { Text(stringResource(R.string.cred_save)) }
        },
        dismissButton = {
            TextButton(onClick = onDismiss) {
                Text(stringResource(R.string.common_cancel), color = FlexrTheme.colors.chalkDim)
            }
        },
    )
}
