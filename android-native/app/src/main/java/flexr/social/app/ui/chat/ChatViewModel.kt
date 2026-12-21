package flexr.social.app.ui.chat

import flexr.social.app.core.review.ReviewPrompter
import androidx.lifecycle.SavedStateHandle
import androidx.lifecycle.ViewModel
import androidx.lifecycle.viewModelScope
import dagger.hilt.android.lifecycle.HiltViewModel
import flexr.social.app.R
import flexr.social.app.core.locale.AppStrings
import flexr.social.app.core.network.FlexrApiException
import flexr.social.app.data.repository.MatchRepository
import flexr.social.app.data.repository.MessageRepository
import flexr.social.app.data.repository.ProfileRepository
import flexr.social.app.data.repository.SafetyRepository
import flexr.social.app.domain.model.MatchSummary
import flexr.social.app.domain.model.Message
import flexr.social.app.push.ChatNotifications
import kotlinx.coroutines.Job
import kotlinx.coroutines.channels.Channel
import kotlinx.coroutines.delay
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.MutableStateFlow
import kotlinx.coroutines.flow.SharingStarted
import kotlinx.coroutines.flow.StateFlow
import kotlinx.coroutines.flow.asStateFlow
import kotlinx.coroutines.flow.map
import kotlinx.coroutines.flow.receiveAsFlow
import kotlinx.coroutines.flow.stateIn
import kotlinx.coroutines.flow.update
import kotlinx.coroutines.isActive
import kotlinx.coroutines.launch
import java.time.Instant
import javax.inject.Inject

data class ChatUiState(
    val draft: String = "",
    val isSending: Boolean = false,
    val isLoading: Boolean = true,
    val mutedUntil: Instant? = null,
    /** Begründung und Widerspruchshinweis zur Sperre (Art. 17 DSA). */
    val muteReason: String? = null,
    val appealHint: String? = null,
) {
    val canSend: Boolean get() = draft.isNotBlank() && !isSending && mutedUntil == null
}

sealed interface ChatEvent {
    /**
     * [sticky]: true nur fuer die Empfangsbestaetigung mit Aktenzeichen einer
     * Profilmeldung (Art. 16 Abs. 4 DSA) - siehe `showStickyMessage` in
     * `FlexrApp.kt`.
     */
    data class Message(val text: String, val sticky: Boolean = false) : ChatEvent

    /** Jetzt ist ein guter Moment für die Bewertungsabfrage (ReviewPrompter). */
    data object AskForReview : ChatEvent
    data object Closed : ChatEvent
}

/**
 * Ein Chatverlauf.
 *
 * Die Nachrichten kommen aus dem lokalen Bestand und werden im Vordergrund
 * regelmäßig aufgefrischt. Beim Abrufen markiert
 * der Server die Nachrichten der Gegenseite zugleich als gelesen.
 */
@HiltViewModel
class ChatViewModel @Inject constructor(
    savedStateHandle: SavedStateHandle,
    private val messageRepository: MessageRepository,
    private val matchRepository: MatchRepository,
    private val safetyRepository: SafetyRepository,
    private val profileRepository: ProfileRepository,
    private val strings: AppStrings,
    private val reviewPrompter: ReviewPrompter,
    private val chatNotifications: ChatNotifications,
) : ViewModel() {

    val matchId: String = checkNotNull(savedStateHandle["matchId"])

    private val _uiState = MutableStateFlow(ChatUiState())
    val uiState: StateFlow<ChatUiState> = _uiState.asStateFlow()

    private val _events = Channel<ChatEvent>(Channel.BUFFERED)
    val events: Flow<ChatEvent> = _events.receiveAsFlow()

    val messages: StateFlow<List<Message>> = messageRepository.messages(matchId)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), emptyList())

    val match: StateFlow<MatchSummary?> = matchRepository.match(matchId)
        .stateIn(viewModelScope, SharingStarted.WhileSubscribed(5_000), null)

    val ownUserId: StateFlow<String?> = profileRepository.myProfile
        .map { it?.id }
        .stateIn(
            viewModelScope,
            SharingStarted.WhileSubscribed(5_000),
            profileRepository.myProfile.value?.id,
        )

    private var pollJob: Job? = null

    init {
        refreshMuteState()
        viewModelScope.launch { matchRepository.markRead(matchId) }
    }

    /**
     * Abgleich starten - aufgerufen, wenn der Chat sichtbar wird.
     *
     * Bewusst nicht mehr aus `init` heraus: Der Poll lief dann im
     * `viewModelScope` weiter, solange der Bildschirm im Rueckstapel lag oder
     * die App im Hintergrund war. Er markierte dabei Nachrichten als gelesen,
     * die niemand angesehen hatte - eine Lesebestaetigung fuer ein
     * ungeoeffnetes Fenster. Die iOS-Fassung bindet den Poll seit jeher an die
     * Sichtbarkeit der Ansicht.
     */
    fun startPolling() {
        chatNotifications.onChatVisible(matchId)
        pollJob?.cancel()
        pollJob = viewModelScope.launch {
            while (isActive) {
                runCatching { messageRepository.refresh(matchId) }
                    .onSuccess {
                        _uiState.update { it.copy(isLoading = false) }
                        matchRepository.markRead(matchId)
                    }
                    .onFailure { _uiState.update { it.copy(isLoading = false) } }
                delay(POLL_INTERVAL_MS)
            }
        }
    }

    /** Abgleich anhalten - aufgerufen, wenn der Chat aus dem Blick geraet. */
    fun stopPolling() {
        chatNotifications.onChatHidden(matchId)
        pollJob?.cancel()
        pollJob = null
    }

    override fun onCleared() {
        pollJob?.cancel()
        super.onCleared()
    }

    /**
     * Chat-Sperre kann während der Sitzung verhängt worden sein — beim Öffnen
     * des Chats den Profilstand nachziehen.
     */
    private fun refreshMuteState() {
        viewModelScope.launch {
            val profile = runCatching { profileRepository.refresh() }.getOrNull()
                ?: profileRepository.myProfile.value
            val until = profile?.activeMuteUntil()
            _uiState.update { it.copy(mutedUntil = until) }
            // Art. 17 DSA: Zur Sperre gehört die Begründung samt Widerspruchsweg.
            if (until != null) {
                val notice = runCatching { safetyRepository.moderationNotice() }.getOrNull()
                _uiState.update {
                    it.copy(muteReason = notice?.reason, appealHint = notice?.appealHint)
                }
            } else {
                _uiState.update { it.copy(muteReason = null, appealHint = null) }
            }
        }
    }

    fun onDraftChange(value: String) = _uiState.update { it.copy(draft = value.take(MAX_LENGTH)) }

    fun send() {
        val state = _uiState.value
        val content = state.draft.trim()
        if (content.isEmpty() || state.isSending) return
        if (state.mutedUntil != null) return

        val senderId = profileRepository.myProfile.value?.id ?: return
        _uiState.update { it.copy(draft = "", isSending = true) }

        viewModelScope.launch {
            runCatching { messageRepository.send(matchId, senderId, content) }
                .onSuccess {
                    _uiState.update { it.copy(isSending = false) }
                    if (reviewPrompter.registerSentMessage()) _events.send(ChatEvent.AskForReview)
                    runCatching { matchRepository.refresh() }
                }
                .onFailure { throwable ->
                    val apiError = throwable as? FlexrApiException
                    // Getippten Text nicht verlieren.
                    _uiState.update {
                        it.copy(
                            isSending = false,
                            draft = content,
                            mutedUntil = apiError?.mutedUntil ?: it.mutedUntil,
                            muteReason = apiError?.moderationReason ?: it.muteReason,
                            appealHint = apiError?.appealHint ?: it.appealHint,
                        )
                    }
                    if (apiError?.mutedUntil == null) {
                        if (apiError?.statusCode == 403) refreshMuteState()
                        _events.send(
                            ChatEvent.Message(
                                apiError?.message ?: strings.get(R.string.chat_send_failed),
                            ),
                        )
                    }
                }
        }
    }

    /** Bewertungsdialog von Google Play zeigen (entscheidet Play selbst, ob er erscheint). */
    fun askForReview(activity: android.app.Activity) {
        viewModelScope.launch { reviewPrompter.launch(activity) }
    }

    /** Verlauf leeren — nur für die eigene Seite. */
    fun clearHistory() {
        viewModelScope.launch {
            runCatching { messageRepository.clearHistory(matchId) }
                .onSuccess {
                    _events.send(ChatEvent.Message(strings.get(R.string.chat_cleared)))
                    runCatching { matchRepository.refresh() }
                }
                .onFailure { _events.send(ChatEvent.Message(it.message ?: strings.get(R.string.chat_clear_failed))) }
        }
    }

    /**
     * Chat löschen: anders als "Match auflösen" (MatchProfileViewModel.unmatch)
     * bleibt das Match bestehen - der Chat verschwindet nur aus dem
     * "Chats"-Tab, bis erneut eine Nachricht eintrifft.
     */
    fun deleteChat() {
        viewModelScope.launch {
            runCatching { matchRepository.deleteChat(matchId) }
                .onSuccess {
                    _events.send(ChatEvent.Message(strings.get(R.string.chat_deleted)))
                    _events.send(ChatEvent.Closed)
                }
                .onFailure { _events.send(ChatEvent.Message(it.message ?: strings.get(R.string.common_delete_failed))) }
        }
    }

    fun report(reason: String) {
        val userId = match.value?.profile?.id ?: return
        viewModelScope.launch {
            runCatching { safetyRepository.report(userId, reason) }
                // Art. 16 Abs. 4 DSA: Der Melder bekommt die Bestätigung mit
                // Aktenzeichen zu sehen, nicht nur ein "danke".
                .onSuccess { _events.send(ChatEvent.Message(it.message, sticky = true)) }
                .onFailure { _events.send(ChatEvent.Message(it.message ?: strings.get(R.string.report_failed))) }
        }
    }

    fun block() {
        val profile = match.value?.profile ?: return
        viewModelScope.launch {
            runCatching { safetyRepository.block(profile.id) }
                .onSuccess {
                    matchRepository.removeLocally(matchId)
                    _events.send(ChatEvent.Message(strings.get(R.string.block_done, profile.name)))
                    _events.send(ChatEvent.Closed)
                }
                .onFailure { _events.send(ChatEvent.Message(it.message ?: strings.get(R.string.block_failed))) }
        }
    }

    companion object {
        /** Serverseitiges Limit einer Nachricht — die Oberfläche kappt mit. */
        const val MAX_LENGTH = 2_000

        private const val POLL_INTERVAL_MS = 4_000L
    }
}
