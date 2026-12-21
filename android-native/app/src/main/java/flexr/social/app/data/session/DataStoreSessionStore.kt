package flexr.social.app.data.session

import android.content.Context
import androidx.datastore.core.DataStore
import androidx.datastore.preferences.core.Preferences
import androidx.datastore.preferences.core.booleanPreferencesKey
import androidx.datastore.preferences.core.edit
import androidx.datastore.preferences.core.longPreferencesKey
import androidx.datastore.preferences.core.stringPreferencesKey
import androidx.datastore.preferences.preferencesDataStore
import dagger.hilt.android.qualifiers.ApplicationContext
import kotlinx.coroutines.flow.Flow
import kotlinx.coroutines.flow.first
import kotlinx.coroutines.flow.map
import java.util.UUID
import javax.inject.Inject
import javax.inject.Singleton

private val Context.sessionDataStore: DataStore<Preferences> by preferencesDataStore(name = "flexr_session")

/**
 * [SessionStore] auf Basis von DataStore. Bewusst DataStore statt Room —
 * es sind wenige Schlüssel-Wert-Paare, keine relationalen Daten.
 * Vom Cloud-Backup ausgenommen (siehe res/xml/data_extraction_rules.xml).
 */
@Singleton
class DataStoreSessionStore @Inject constructor(
    @param:ApplicationContext private val context: Context,
) : SessionStore {

    private object Keys {
        val TOKEN = stringPreferencesKey("access_token")
        val DEVICE_ID = stringPreferencesKey("device_id")
        val USER_ID = stringPreferencesKey("user_id")
        val NOTIFICATIONS_ENABLED = booleanPreferencesKey("notifications_enabled")
        val NOTIFICATION_PERMISSION_ASKED = booleanPreferencesKey("notification_permission_asked")
        val LAST_NOTIFIED_MESSAGE = stringPreferencesKey("last_notified_message_id")
        val PUSH_TOKEN = stringPreferencesKey("push_token")
        val VERIFIED_HINT_DISMISSED = booleanPreferencesKey("verified_hint_dismissed")
        val RESTORE_KEY_ID = stringPreferencesKey("restore_key_credential_id")
        val RESTORE_KEY_SYNCED_AT = longPreferencesKey("has_synced_restore_credential_at")
        val RESTORE_ATTEMPTED = booleanPreferencesKey("restore_attempted")
    }

    override val token: Flow<String?> = context.sessionDataStore.data.map { it[Keys.TOKEN] }

    override val isLoggedIn: Flow<Boolean> = token.map { !it.isNullOrBlank() }

    override val userId: Flow<String?> = context.sessionDataStore.data.map { it[Keys.USER_ID] }

    override val notificationsEnabled: Flow<Boolean> =
        context.sessionDataStore.data.map { it[Keys.NOTIFICATIONS_ENABLED] ?: true }

    override val verifiedHintDismissed: Flow<Boolean> =
        context.sessionDataStore.data.map { it[Keys.VERIFIED_HINT_DISMISSED] ?: false }

    override suspend fun setVerifiedHintDismissed() {
        context.sessionDataStore.edit { it[Keys.VERIFIED_HINT_DISMISSED] = true }
    }

    override suspend fun currentToken(): String? = context.sessionDataStore.data.first()[Keys.TOKEN]

    override suspend fun saveToken(token: String) {
        context.sessionDataStore.edit { it[Keys.TOKEN] = token }
    }

    override suspend fun saveUserId(userId: String) {
        context.sessionDataStore.edit { it[Keys.USER_ID] = userId }
    }

    override suspend fun clear() {
        context.sessionDataStore.edit { prefs ->
            prefs.remove(Keys.TOKEN)
            prefs.remove(Keys.USER_ID)
            prefs.remove(Keys.LAST_NOTIFIED_MESSAGE)
            // Bestätigter Hinweis gilt pro Konto — beim Abmelden zurücksetzen.
            prefs.remove(Keys.VERIFIED_HINT_DISMISSED)
            // Restore Key gehoert zur Sitzung; RESTORE_ATTEMPTED bleibt.
            prefs.remove(Keys.RESTORE_KEY_ID)
            prefs.remove(Keys.RESTORE_KEY_SYNCED_AT)
            // Die Geräte-ID bleibt bewusst erhalten: sie ist an das Gerät gebunden
            // (Mehrfachkonto-Erkennung / Ban-Evasion-Schutz im Backend) und darf
            // sich durch ein simples Ausloggen nicht ändern.
        }
    }

    override suspend fun setNotificationsEnabled(enabled: Boolean) {
        context.sessionDataStore.edit { it[Keys.NOTIFICATIONS_ENABLED] = enabled }
    }

    override suspend fun notificationPermissionAsked(): Boolean =
        context.sessionDataStore.data.first()[Keys.NOTIFICATION_PERMISSION_ASKED] ?: false

    override suspend fun setNotificationPermissionAsked() {
        context.sessionDataStore.edit { it[Keys.NOTIFICATION_PERMISSION_ASKED] = true }
    }

    override suspend fun pushToken(): String? =
        context.sessionDataStore.data.first()[Keys.PUSH_TOKEN]

    override suspend fun setPushToken(token: String?) {
        context.sessionDataStore.edit {
            if (token == null) it.remove(Keys.PUSH_TOKEN) else it[Keys.PUSH_TOKEN] = token
        }
    }

    override suspend fun lastNotifiedMessageId(): String? =
        context.sessionDataStore.data.first()[Keys.LAST_NOTIFIED_MESSAGE]

    override suspend fun setLastNotifiedMessageId(id: String) {
        context.sessionDataStore.edit { it[Keys.LAST_NOTIFIED_MESSAGE] = id }
    }

    override suspend fun restoreKeyCredentialId(): String? =
        context.sessionDataStore.data.first()[Keys.RESTORE_KEY_ID]

    override suspend fun restoreKeySyncedAt(): Long? =
        context.sessionDataStore.data.first()[Keys.RESTORE_KEY_SYNCED_AT]

    override suspend fun saveRestoreKey(credentialId: String, syncedAt: Long) {
        context.sessionDataStore.edit {
            it[Keys.RESTORE_KEY_ID] = credentialId
            it[Keys.RESTORE_KEY_SYNCED_AT] = syncedAt
        }
    }

    override suspend fun clearRestoreKey() {
        context.sessionDataStore.edit {
            it.remove(Keys.RESTORE_KEY_ID)
            it.remove(Keys.RESTORE_KEY_SYNCED_AT)
        }
    }

    override suspend fun restoreAttempted(): Boolean =
        context.sessionDataStore.data.first()[Keys.RESTORE_ATTEMPTED] ?: false

    override suspend fun setRestoreAttempted() {
        context.sessionDataStore.edit { it[Keys.RESTORE_ATTEMPTED] = true }
    }

    override suspend fun deviceId(): String {
        context.sessionDataStore.data.first()[Keys.DEVICE_ID]?.let { return it }
        val generated = UUID.randomUUID().toString()
        context.sessionDataStore.edit { it[Keys.DEVICE_ID] = generated }
        return generated
    }
}
