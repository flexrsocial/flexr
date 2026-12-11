import PhotosUI
import SwiftUI

struct AccountView: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    /// Gehört `MainFlow`: Mit eigenem `@State` gingen ungespeicherte
    /// Profiländerungen bei jedem Tab-Wechsel ohne Hinweis verloren (im Web am
    /// 15.10.2026 behoben).
    @Binding var model: AccountModel?
    let onOpen: (Route) -> Void

    @Environment(AppContainer.self) private var container
    @Environment(AppModel.self) private var appModel

    @State private var showDeleteDialog = false
    @State private var deletePassword = ""
    @State private var consentsExpanded = false
    @State private var blockedUsersExpanded = false
    @State private var myReportsExpanded = false
    @State private var pendingSensitiveRevoke = false
    @State private var notificationDetailsVisible = false
    /// Bildauswahl für „Foto austauschen" und den Knopf im Sichtbarkeitshinweis.
    @State private var replacementPickerVisible = false
    @State private var replacementSelection: PhotosPickerItem?
    @Environment(\.scenePhase) private var scenePhase

    private func radiusBoostHinweis(_ model: AccountModel) -> String? {
        if model.radiusFreeForAll { return s(.accountRadiusFree) }
        guard let bis = model.radiusBoostLastDay else { return nil }
        return s(
            .accountRadiusBoost,
            ServerTime.formatCalendarDay(bis),
            AccountModel.maxRadiusKm,
            ServerTime.formatCalendarDay(bis, plusDays: 1),
            model.freeMaxRadiusKm
        )
    }

    var body: some View {
        Group {
            if let model {
                content(model)
            } else {
                LoadingStateView()
            }
        }
        .task {
            let created = model ?? AccountModel(
                container: container,
                languageStore: languageStore,
                onMessage: { appModel.show($0) }
            )
            model = created
            await created.load()
        }
    }

    @ViewBuilder
    private func content(_ model: AccountModel) -> some View {
        @Bindable var model = model
        // Beim Aufbau festhalten: Ob SwiftUI den Dialog vor oder nach der
        // Knopfaktion schließt (und swapCandidate damit leert), ist nicht
        // zugesichert.
        let swapKandidat = model.swapCandidate

        ScrollViewReader { proxy in
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    profileHeader(model)

                    let isVerified = model.profile?.profile.isVerified == true
                        || model.verificationStatus == .approved
                    // Der Verifiziert-Hinweis verschwindet, sobald er bestätigt
                    // wurde; alle anderen Zustände sind Handlungsaufforderungen und
                    // bleiben stehen.
                    if !isVerified || !model.verifiedHintDismissed {
                        VerificationHint(
                            isVerified: isVerified,
                            status: model.verificationStatus,
                            onDismiss: model.dismissVerifiedHint,
                            onStartVerification: { onOpen(.verification) },
                            onStartDocument: { onOpen(.verificationDocument) }
                        )
                        .padding(.top, 14)
                    }

                    // In der Suche unsichtbar, solange kein Foto freigegeben ist.
                    // Nur für freigeschaltete Konten - die anderen stehen ohnehin
                    // vor der Prüfung.
                    if let profile = model.profile, profile.isAccountActivated,
                       profile.photoVisibility != .visible {
                        SearchVisibilityBanner(visibility: profile.photoVisibility) {
                            withAnimation { proxy.scrollTo(Self.photoAnchor, anchor: .top) }
                            if profile.photoVisibility != .pending,
                               profile.photos.count < ImageProcessor.maxPhotos,
                               !model.isUploadingPhoto {
                                model.pendingReplacement = nil
                                replacementPickerVisible = true
                            }
                        }
                        .padding(.top, 14)
                    }

                    SectionTitle(text: s(.accountSectionProfile)).padding(.top, 26)
                    PostalCodeField(postalCode: $model.postalCode, lookupState: model.plzLookup)
                    GymPicker(
                        state: $model.gymPicker,
                        onQueryChange: model.onGymQueryChange,
                        onSelect: model.onGymSelected,
                        onSuggestRequested: model.openGymSuggestion,
                        isEnabled: model.gymChangeLockedUntil == nil,
                        lockedUntilLabel: model.gymChangeLockedUntil.map(ServerTime.formatDay)
                    )
                    FlexrTextField(
                        text: $model.bio,
                        label: s(.fieldBio),
                        placeholder: s(.fieldBioPlaceholder),
                        isSingleLine: false,
                        maxLines: 5,
                        maxLength: AccountModel.bioMaxLength,
                        showsEmojiPicker: true
                    )

                    radiusSlider(model)

                    FieldError(message: model.saveError)
                    if model.hasUnsavedChanges {
                        HStack(spacing: 8) {
                            Circle()
                                .fill(FlexrColor.plate)
                                .frame(width: 7, height: 7)
                            Text(s(.accountUnsaved))
                                .flexrText(.bodySmall)
                                .foregroundStyle(FlexrColor.plateBright)
                        }
                        .frame(maxWidth: .infinity, alignment: .leading)
                        .padding(.top, 14)
                        FlexrButton(title: s(.accountSave), isLoading: model.isSaving) {
                            Task { await model.saveProfile() }
                        }
                        .padding(.top, 10)
                    } else {
                        FlexrSecondaryButton(title: s(.accountSave), isLoading: model.isSaving) {
                            Task { await model.saveProfile() }
                        }
                        .padding(.top, 16)
                    }

                    photoSection(model)
                    languageSection
                    notificationSection(model)
                    subscriptionSection(model)
                    privacySection(model)
                    credentialsSection(model)
                    accountSection()
                    legalSection()
                }
                .padding(.horizontal, 20)
                .padding(.bottom, 40)
            }
            // Vom Hinweis über dem Deck: gleich zum Fotoraster.
            .onAppear {
                if appModel.scrollToOwnPhotos {
                    appModel.scrollToOwnPhotos = false
                    DispatchQueue.main.asyncAfter(deadline: .now() + 0.2) {
                        withAnimation { proxy.scrollTo(Self.photoAnchor, anchor: .top) }
                    }
                }
            }
        }
        .scrollDismissesKeyboard(.interactively)
        // Zurück in die App: Fotostatus neu holen - die Moderation kann
        // inzwischen entschieden haben.
        .onChange(of: scenePhase) { _, phase in
            if phase == .active { Task { await model.refreshProfile() } }
        }
        .confirmDialog(
            isPresented: Binding(
                get: { model.swapCandidate != nil },
                set: { if !$0 { model.swapCandidate = nil } }
            ),
            title: s(.photoSwapTitle),
            message: s(.photoSwapText, ImageProcessor.minPhotos),
            confirmLabel: s(.photoSwapChoose),
            isDestructive: false
        ) {
            model.confirmSwap(swapKandidat)
            // Erst nach dem Schließen des Dialogs - zwei Präsentationen
            // gleichzeitig lässt SwiftUI nicht zu.
            DispatchQueue.main.asyncAfter(deadline: .now() + 0.35) {
                replacementPickerVisible = true
            }
        }
        .photosPicker(
            isPresented: $replacementPickerVisible,
            selection: $replacementSelection,
            matching: .images,
            photoLibrary: .shared()
        )
        .onChange(of: replacementSelection) { _, item in
            guard let item else { return }
            replacementSelection = nil
            Task {
                if let data = try? await item.loadTransferable(type: Data.self) {
                    await model.onReplacementPicked(data)
                } else {
                    model.pendingReplacement = nil
                    model.photoError = s(.photoReadFailed)
                }
            }
        }

        .onChange(of: model.postalCode) { _, _ in model.postalCodeChanged() }
        .externalPage($model.externalURL)
        .sheet(isPresented: Binding(
            get: { model.gymSuggestion != nil },
            set: { if !$0 { model.closeGymSuggestion() } }
        )) {
            if model.gymSuggestion != nil {
                GymSuggestionSheet(
                    state: Binding(
                        get: { model.gymSuggestion ?? GymSuggestionState() },
                        set: { model.gymSuggestion = $0 }
                    ),
                    onSubmit: { Task { await model.submitGymSuggestion() } },
                    onDismiss: model.closeGymSuggestion
                )
            }
        }
        .sheet(isPresented: $notificationDetailsVisible) {
            NotificationSettingsSheet(model: model)
        }
        .sheet(item: $model.credentialsMode) { mode in
            CredentialsSheet(model: model, mode: mode)
        }
        .sheet(isPresented: $showDeleteDialog) {
            DeleteAccountSheet(
                password: $deletePassword,
                error: model.deleteError,
                isDeleting: model.isDeleting,
                onConfirm: { Task { await model.deleteAccount(password: deletePassword) } },
                onDismiss: { showDeleteDialog = false }
            )
        }
        .onChange(of: model.didDeleteAccount) { _, deleted in
            if deleted { Task { await appModel.logout() } }
        }
        .sheet(isPresented: $model.checkoutSheetVisible) {
            CheckoutConsentSheet(
                immediateStart: $model.checkoutImmediateStart,
                withdrawalAck: $model.checkoutWithdrawalAck,
                error: model.checkoutError,
                isStarting: model.isStartingCheckout,
                onConfirm: { Task { await model.confirmCheckout() } },
                onDismiss: model.closeCheckoutSheet
            )
        }
        // Der Widerruf von „sensitive_data" leert das Deck in beide Richtungen —
        // das ist die einzige Einwilligung, die eine Rückfrage verdient.
        .alert(s(.consentRevokeTitle), isPresented: $pendingSensitiveRevoke) {
            Button(s(.consentRevokeConfirm), role: .destructive) {
                Task { await model.revokeConsent("sensitive_data") }
            }
            Button(s(.commonCancel), role: .cancel) {}
        } message: {
            Text(s(.consentRevokeBody))
        }
    }

    // MARK: - Kopf: Avatar, Name, Verifizierung

    private func profileHeader(_ model: AccountModel) -> some View {
        HStack(spacing: 14) {
            AvatarImage(
                source: PhotoImageSource(model.profile?.ownAvatarURL),
                name: model.profile?.name ?? "?",
                size: 64,
                ringColor: FlexrColor.plateDim,
                accessibilityLabel: s(.accountOwnPhoto)
            )

            VStack(alignment: .leading, spacing: 2) {
                HStack(spacing: 6) {
                    Text(model.profile.map { "\($0.name), \($0.profile.age)" } ?? "—")
                        .flexrText(.titleLarge)
                        .foregroundStyle(FlexrColor.chalk)
                        .lineLimit(1)
                    // Oswald (titleLarge) traegt oberhalb der Versalien mehr
                    // Luft als unterhalb der Grundlinie - an der Zeilenbox
                    // zentriert sitzen beide Abzeichen dadurch sichtbar zu
                    // hoch. Derselbe Versatz wie in der Android-Fassung
                    // (dort per Screenshot vermessen); auf diesem Geraet ohne
                    // Simulator ungeprueft.
                    if model.profile?.profile.isVerified == true {
                        VerifiedBadge().offset(y: 1.5)
                    }
                    if model.profile?.profile.isPremium == true {
                        PremiumBadge().offset(y: 1.5)
                    }
                }
                Text(
                    [
                        model.profile?.profile.city,
                        model.profile?.profile.gymName.isEmpty == false
                            ? model.profile?.profile.gymName : nil,
                    ]
                    .compactMap { $0 }
                    .joined(separator: " · ")
                )
                .flexrText(.bodySmall)
                .foregroundStyle(FlexrColor.chalkDim)
                .lineLimit(1)
            }
            Spacer(minLength: 0)
        }
        .padding(.top, 18)
    }

    /// Ein laufendes Abo wird hier beendet, nicht mehr in einer Statuskarte
    /// unter dem Profilbild (die ist mit ihr entfallen - der Status selbst
    /// steht seither nur noch in der Kopf-Pille, siehe `MembershipPill`).
    /// Analog zu Web (zwischen "Benachrichtigungen" und "Datenschutz &
    /// Sicherheit") und Android (als letzter inhaltlicher Abschnitt vor
    /// "Konto"). Gibt es nichts zu verwalten, bleibt der Abschnitt ganz weg
    /// statt als leere Überschrift dazustehen.
    @ViewBuilder
    private func subscriptionSection(_ model: AccountModel) -> some View {
        if let membership = model.membership, let bis = membership.promoPremiumUntil,
           !membership.hasStripeSubscription {
            // Geschenktes Premium (Prüfungs-Aktion): nichts zu verwalten,
            // nur sagen, bis wann es läuft - es endet von selbst.
            VStack(alignment: .leading, spacing: 0) {
                SectionTitle(text: s(.accountSectionSubscription)).padding(.top, 28)
                Text(s(.accountPromoUntil, ServerTime.formatDay(bis)))
                    .font(.subheadline)
                    .foregroundStyle(FlexrColor.chalkDim)
                    .padding(.vertical, 12)
            }
        } else if let membership = model.membership, membership.hasStripeSubscription || membership.isPremium {
            VStack(alignment: .leading, spacing: 0) {
                SectionTitle(text: s(.accountSectionSubscription)).padding(.top, 28)

                Button {
                    // Gekündigt wird dort, wo gekauft wurde - das ist keine
                    // Bequemlichkeitsfrage: Bei einem Kauf über den App Store
                    // ist Apple der Händler, wir könnten das Abo gar nicht
                    // beenden.
                    if membership.hasStripeSubscription {
                        // Im Browser über Stripe gekauft: unser Portal.
                        model.openBillingPortal()
                    } else {
                        // Über den App Store gekauft: Apples Abo-Verwaltung.
                        Task { await container.storeKit.aboVerwalten() }
                    }
                } label: {
                    SettingsRowLabel(icon: "creditcard", title: s(.accountManageSubscription))
                }
                .buttonStyle(.plain)
            }
        }
    }

    private func radiusSlider(_ model: AccountModel) -> some View {
        @Bindable var model = model
        return VStack(alignment: .leading, spacing: 0) {
            FieldLabel(text: s(.accountRadiusLabel))
            HStack(spacing: 12) {
                // Der Regler endet dort, wo der Server kappt. Ohne Grenze für
                // dieses Konto ist das der volle Ausschlag, mit Grenze die
                // erlaubten Kilometer — ein Regler, der über etwas hinausgeht,
                // das gar nicht gespeichert wird, ist keine Auswahl, sondern
                // eine Falle.
                // Quadratische Skala (RadiusSkala): Der Regler läuft in 0…1,
                // VoiceOver hört trotzdem km.
                Slider(
                    value: Binding(
                        get: {
                            RadiusSkala.position(
                                fromRadius: Int(model.searchRadiusKm),
                                maxKm: model.maxSelectableRadiusKm
                            )
                        },
                        set: {
                            model.searchRadiusKm = Double(
                                RadiusSkala.radius(fromPosition: $0, maxKm: model.maxSelectableRadiusKm)
                            )
                        }
                    ),
                    in: 0...1
                )
                .tint(FlexrColor.plate)
                .accessibilityValue(Text("\(Int(model.searchRadiusKm)) km"))

                Text("\(Int(model.searchRadiusKm)) km")
                    .flexrText(.mono)
                    .foregroundStyle(FlexrColor.chalk)
            }
            if model.isRadiusCapped {
                Text(s(.accountRadiusCapped, model.maxSelectableRadiusKm))
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.plate)
                    .padding(.bottom, 4)
            }
            Text(
                s(.accountRadiusHint)
            )
            .flexrText(.bodySmall)
            .foregroundStyle(FlexrColor.chalkDim)
            // Voller Umkreis für alle (unbefristet) bzw. befristeter Startboost -
            // wie in Web und Android unter dem Regler. Ohne beides kein Hinweis.
            if let hinweis = radiusBoostHinweis(model) {
                Text(hinweis)
                .flexrText(.bodySmall)
                .foregroundStyle(FlexrColor.lime)
                .frame(maxWidth: .infinity, alignment: .leading)
                .padding(.horizontal, 10)
                .padding(.vertical, 8)
                .overlay(
                    RoundedRectangle(cornerRadius: 8)
                        .stroke(FlexrColor.lime.opacity(0.3), lineWidth: 1)
                )
                .padding(.top, 8)
            }
        }
    }

    /// Sprungmarke für den Sichtbarkeitshinweis.
    private static let photoAnchor = "fotos"

    private func photoSection(_ model: AccountModel) -> some View {
        let validCount = model.profile?.validPhotoCount ?? 0
        return VStack(alignment: .leading, spacing: 0) {
            SectionTitle(text: s(.accountSectionPhotos)).padding(.top, 28)
                .id(Self.photoAnchor)
            PhotoGridEditor(
                slots: (model.profile?.photos ?? []).map {
                    PhotoSlot(
                        id: $0.id,
                        source: .remote($0.url),
                        status: $0.status,
                        // Der Server sagt es pro Foto; sonst dieselbe Rechnung
                        // wie im Modell.
                        removable: $0.deletable
                            ?? ($0.status == .rejected || validCount > ImageProcessor.minPhotos)
                    )
                },
                onPhotoPicked: { data in Task { await model.onPhotoPicked(data) } },
                onRemove: model.removePhoto,
                showsStatus: true,
                // Foto ziehen sortiert es um; Position 1 ist das Hauptfoto
                // (Swipe-Karte, Avatar, Chat-Kopf).
                onReorder: model.reorderPhotos
            )
            .padding(.top, 8)

            if model.isUploadingPhoto {
                HStack(spacing: 8) {
                    ProgressView().controlSize(.mini).tint(FlexrColor.plate)
                    Text(s(.photoUploading))
                        .flexrText(.bodySmall)
                        .foregroundStyle(FlexrColor.chalkDim)
                }
                .padding(.top, 8)
            }

            PhotoVisibilityHint(
                statuses: (model.profile?.photos ?? []).map(\.status),
                visibility: model.profile?.photoVisibility ?? .noPhotos
            )
            FieldError(message: model.photoError)
        }
    }

    /// Sprachwahl im Kontobereich — derselbe Regler wie oben in der Kopfzeile,
    /// gleicher Zustand. Er steht bei den Einstellungen, weil man ihn dort sucht.
    private var languageSection: some View {
        VStack(alignment: .leading, spacing: 0) {
            SectionTitle(text: s(.langRowTitle)).padding(.top, 28)
            HStack(alignment: .top) {
                Text(s(.langRowHint))
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalkDim)
                    .frame(maxWidth: .infinity, alignment: .leading)
                LanguageSwitch()
            }
            .padding(.top, 12)
        }
    }

    private func notificationSection(_ model: AccountModel) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            SectionTitle(text: s(.accountSectionNotifications)).padding(.top, 28)
            HStack(spacing: 12) {
                SettingsIcon(name: "bubble.left.fill")
                VStack(alignment: .leading, spacing: 2) {
                    Text(s(.accountNewMessages))
                        .flexrText(.bodyLarge)
                        .foregroundStyle(FlexrColor.chalk)
                    Text(s(.accountMessagesHint))
                        .flexrText(.bodySmall)
                        .foregroundStyle(FlexrColor.chalkDim)
                }
                Spacer(minLength: 12)
                Toggle(
                    s(.accountNewMessages),
                    isOn: Binding(
                        get: { model.notificationsEnabled },
                        set: { enabled in Task { await model.setNotificationsEnabled(enabled) } }
                    )
                )
                .labelsHidden()
                .tint(FlexrColor.plate)
            }
            .padding(.top, 12)

            // Untermenü statt weiterer Schalter an dieser Stelle: sechs
            // Einstellungen, die im Alltag niemand anfasst, hätten Profil und
            // Fotos nach unten gedrückt.
            Button {
                notificationDetailsVisible = true
            } label: {
                SettingsRowLabel(
                    icon: "bell.fill",
                    title: s(.accountNotificationsRow),
                    subtitle: s(.accountNotificationsSub)
                )
            }
            .buttonStyle(.plain)
        }
    }

    /// Einwilligungen einsehen und widerrufen — direkt in der App statt nur
    /// über die Web-App. Art. 7 Abs. 3 DSGVO: Der Widerruf darf nicht schwerer
    /// sein als die Erteilung, und die war bei der Registrierung ein Tippen.
    @ViewBuilder
    private func privacySection(_ model: AccountModel) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            SectionTitle(text: s(.accountSectionPrivacy)).padding(.top, 28)

            Button {
                withAnimation(.easeOut(duration: 0.18)) { consentsExpanded.toggle() }
            } label: {
                SettingsRowLabel(
                    icon: "checkmark.shield",
                    title: s(.accountConsentsTitle),
                    subtitle: s(.accountConsentsRow),
                    chevronRotation: consentsExpanded ? 90 : 0
                )
            }
            .buttonStyle(.plain)

            if consentsExpanded {
                ConsentList(
                    consents: model.consents,
                    isLoading: model.consentsLoading,
                    error: model.consentError,
                    isBusy: model.revokingConsentType != nil || model.grantingConsentType != nil,
                    onRevoke: { consentType in
                        if consentType == "sensitive_data" {
                            pendingSensitiveRevoke = true
                        } else {
                            Task { await model.revokeConsent(consentType) }
                        }
                    },
                    onGrant: { consentType in Task { await model.grantConsent(consentType) } }
                )
            }

            // Blockieren war bis hierher eine Einbahnstraße: das Backend kann
            // eine Blockierung längst zurücknehmen (DELETE /api/blocks/{id}),
            // nur zeigte kein Client das an. Entspricht der Web-Fassung unter
            // "Datenschutz & Sicherheit" (frontend/app/index.html, "loadMyBlocks").
            Button {
                withAnimation(.easeOut(duration: 0.18)) { blockedUsersExpanded.toggle() }
            } label: {
                SettingsRowLabel(
                    icon: "nosign",
                    title: s(.accountBlocksTitle),
                    subtitle: s(.accountBlocksRow),
                    chevronRotation: blockedUsersExpanded ? 90 : 0
                )
            }
            .buttonStyle(.plain)

            if blockedUsersExpanded {
                BlockedUsersList(
                    blockedUsers: model.blockedUsers,
                    isLoading: model.blockedUsersLoading,
                    error: model.blockedUsersError,
                    unblockingUserID: model.unblockingUserID,
                    onUnblock: { userID in Task { await model.unblockUser(userID) } }
                )
            }

            // Die Nutzungsrichtlinien und die Sicherheitsseite versprechen:
            // "Unter 'Meine Meldungen' im Konto-Bereich steht zu jeder Meldung,
            // ob wir eingeschritten sind [...] samt Begründung im Wortlaut."
            // Bis 2.4.11 gab es das nur im Web ("loadMyReports").
            Button {
                withAnimation(.easeOut(duration: 0.18)) { myReportsExpanded.toggle() }
                // Beim Aufklappen frisch holen: Die Entscheidung kann seit dem
                // Öffnen des Kontos gefallen sein.
                if myReportsExpanded { Task { await model.refreshMyReports() } }
            } label: {
                SettingsRowLabel(
                    icon: "flag",
                    title: s(.accountReportsTitle),
                    subtitle: s(.accountReportsRow),
                    chevronRotation: myReportsExpanded ? 90 : 0
                )
            }
            .buttonStyle(.plain)

            if myReportsExpanded {
                MyReportsList(
                    reports: model.myReports,
                    isLoading: model.myReportsLoading,
                    error: model.myReportsError
                )
            }
        }
    }

    private func credentialsSection(_ model: AccountModel) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            SectionTitle(text: s(.credSection)).padding(.top, 28)
            if let profil = model.profile {
                Text(s(.credEmailLabel, profil.email)
                     + (profil.emailVerified ? "" : " · " + s(.credUnconfirmed)))
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalkDim)
                    .padding(.top, 8)
            }
            FlexrSecondaryButton(title: s(.credChangeEmail)) {
                model.openCredentials(.email)
            }
            .padding(.top, 12)
            FlexrSecondaryButton(title: s(.credChangePw)) {
                model.openCredentials(.password)
            }
            .padding(.top, 10)
        }
    }

    private func accountSection() -> some View {
        VStack(alignment: .leading, spacing: 0) {
            SectionTitle(text: s(.commonAccount)).padding(.top, 28)
            FlexrSecondaryButton(title: s(.commonLogout)) {
                Task { await appModel.logout() }
            }
            .padding(.top, 12)
            FlexrDangerButton(title: s(.commonDeleteAccount)) {
                deletePassword = ""
                showDeleteDialog = true
            }
            .padding(.top, 10)
        }
    }

    private func legalSection() -> some View {
        VStack(alignment: .leading, spacing: 0) {
            SectionTitle(text: s(.accountSectionLegal)).padding(.top, 28)
            ForEach(LegalDocument.allCases) { document in
                NavigationRow(title: s(document.titleKey)) { onOpen(.legal(document)) }
            }
        }
    }
}

/// Symbol einer Einstellungszeile: Markenfarbe in einer getönten Kachel, wie
/// die Einstellungsliste im Web (`.settings-row`) und auf Android.
private struct SettingsIcon: View {
    let name: String

    var body: some View {
        Image(systemName: name)
            .font(.system(size: 14, weight: .semibold))
            .foregroundStyle(FlexrColor.plate)
            .frame(width: 32, height: 32)
            .background(
                RoundedRectangle(cornerRadius: 9, style: .continuous)
                    .fill(FlexrColor.plate.opacity(0.1))
            )
            .accessibilityHidden(true)
    }
}

/// Zeile einer Einstellungsliste: Symbol, Titel, Untertitel, Pfeil. Bis
/// 2.4.11 standen hier nur Texte - Web und Android haben seit 15.10.2026
/// eine Liste mit Symbolen.
private struct SettingsRowLabel: View {
    let icon: String
    let title: String
    var subtitle: String?
    /// Aufklappbare Zeilen drehen den Pfeil um 90°.
    var chevronRotation: Double = 0

    var body: some View {
        HStack(spacing: 12) {
            SettingsIcon(name: icon)
            VStack(alignment: .leading, spacing: 2) {
                Text(title)
                    .flexrText(.bodyLarge)
                    .foregroundStyle(FlexrColor.chalk)
                if let subtitle {
                    Text(subtitle)
                        .flexrText(.bodySmall)
                        .foregroundStyle(FlexrColor.chalkDim)
                }
            }
            .frame(maxWidth: .infinity, alignment: .leading)
            Image(systemName: FlexrIcon.forward)
                .font(.system(size: 13, weight: .semibold))
                .foregroundStyle(FlexrColor.chalkDim)
                .rotationEffect(.degrees(chevronRotation))
        }
        .padding(.vertical, 11)
        .contentShape(Rectangle())
    }
}

private struct NavigationRow: View {

    let title: String
    let action: () -> Void

    var body: some View {
        Button(action: action) {
            HStack {
                Text(title)
                    .flexrText(.bodyLarge)
                    .foregroundStyle(FlexrColor.chalk)
                Spacer()
                Image(systemName: FlexrIcon.forward)
                    .font(.system(size: 13, weight: .semibold))
                    .foregroundStyle(FlexrColor.chalkDim)
            }
            .padding(.vertical, 13)
            .padding(.horizontal, 4)
            .contentShape(Rectangle())
        }
        .buttonStyle(.plain)
    }
}

/// Hinweisfeld zum Verifizierungsstand.
///
/// Der Bestätigungs-Hinweis lässt sich mit „Verstanden" dauerhaft wegklicken;
/// steht die Verifizierung noch aus, führt „Zur Verifizierung" direkt in den
/// Ablauf. Beide Aktionen sind sichtbare Schaltflächen statt einer unsichtbar
/// anklickbaren Fläche.
private struct VerificationHint: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    let isVerified: Bool
    let status: VerificationStatus
    let onDismiss: () -> Void
    let onStartVerification: () -> Void
    let onStartDocument: () -> Void

    private var tint: Color {
        if isVerified { return FlexrColor.verified }
        if status == .submitted { return FlexrColor.chalkDim }
        return FlexrColor.plate
    }

    private var label: String {
        if isVerified { return s(.verifyBadgeVerifiedShort) }
        if status == .submitted { return s(.verifyBadgeChecking) }
        if status.needsDocument { return s(.verifyBadgeConfirmAge) }
        return s(.verifyHintTitle)
    }

    private var message: String {
        if isVerified {
            return s(.verifyBadgeVerified)
        }
        switch status {
        case .submitted:
            return s(.verifyBadgeReviewing)
        case .idRequired, .reuploadRequired:
            // Der Ausweisschritt läuft derzeit nur über flexr.social - die App
            // holt ihn in einer eigenen Version nach.
            return s(.verifyBadgeDocumentMissing)
        case .rejected:
            return s(.verifyBadgeFailed)
        default:
            return s(.verifyBadgeStart)
        }
    }

    /// Ein Startknopf ergibt nur Sinn, wenn es etwas zu starten gibt: nicht
    /// während der Prüfung und nicht nach einer endgültigen Ablehnung.
    ///
    /// Der Ausweisschritt gehörte hier bis zum 16.09.2026 dazu — die App konnte
    /// ihn nicht, der Hinweis verwies auf die Webseite. Jetzt kann sie ihn, und
    /// ohne Knopf wäre die Karte für genau diesen Zustand eine Sackgasse.
    private var canStart: Bool {
        !isVerified && status != .submitted && status != .rejected
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 6) {
            HStack(spacing: 8) {
                if isVerified {
                    VerifiedBadge(size: 15)
                } else if status != .submitted {
                    Image(systemName: FlexrIcon.warning)
                        .font(.system(size: 13, weight: .semibold))
                        .foregroundStyle(tint)
                }
                Text(label).flexrText(.titleSmall).foregroundStyle(tint)
            }

            Text(message).flexrText(.bodySmall).foregroundStyle(FlexrColor.chalkDim)

            if isVerified {
                HStack {
                    Spacer()
                    Button(s(.verifyHintUnderstood), action: onDismiss)
                        .flexrText(.labelLarge)
                        .foregroundStyle(tint)
                }
            } else if canStart {
                // Liegt das Selfie schon vor, führt der Knopf direkt zum
                // Ausweis statt über den Selfie-Bildschirm, der dann nur noch
                // meldet, dass es dort nichts zu tun gibt.
                let needsDocument = status.needsDocument
                let labelKey: L = needsDocument ? .verifyHintDocument : .verifyHintStart
                HStack {
                    Spacer()
                    Button(s(labelKey)) {
                        if needsDocument { onStartDocument() } else { onStartVerification() }
                    }
                    .flexrText(.labelLarge)
                    .foregroundStyle(tint)
                }
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(14)
        .flexrSurface(fill: tint.opacity(0.07), border: tint.opacity(0.35))
    }
}

/// Auch vom Premium-Bildschirm aus benutzt - frueher war nach Ablauf des
/// Probemonats der
/// Konto-Screen nicht mehr erreichbar, die Selbstlöschung muss es aber bleiben
/// (Punkt 5 der Datenschutzerklärung). Deshalb nicht privat.
struct DeleteAccountSheet: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    @Binding var password: String
    let error: String?
    let isDeleting: Bool
    let onConfirm: () -> Void
    let onDismiss: () -> Void

    var body: some View {
        NavigationStack {
            ZStack {
                FlexrBackground()
                ScrollView {
                    VStack(alignment: .leading, spacing: 0) {
                        Text(
                            s(.deleteBody)
                        )
                        .flexrText(.bodyMedium)
                        .foregroundStyle(FlexrColor.chalkDim)

                        FlexrPasswordField(
                            text: $password,
                            label: s(.deletePasswordLabel),
                            placeholder: "••••••••",
                            textContentType: .password,
                            isError: error != nil,
                            supportingText: error
                        )

                        Spacer(minLength: 24)
                        FlexrDangerButton(
                            title: s(.deleteConfirm),
                            isEnabled: !isDeleting,
                            isLoading: isDeleting,
                            isSolid: true,
                            action: onConfirm
                        )
                    }
                    .padding(20)
                }
            }
            .navigationTitle(s(.commonDeleteAccount))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(s(.commonCancel), action: onDismiss)
                        .foregroundStyle(FlexrColor.chalkDim)
                }
            }
        }
        .presentationDetents([.medium, .large])
    }
}

/// „E-Mail-Adresse ändern" bzw. „Passwort ändern" - beides verlangt das
/// aktuelle Passwort.
private struct CredentialsSheet: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    @Bindable var model: AccountModel
    let mode: AccountModel.CredentialsMode

    var body: some View {
        NavigationStack {
            ZStack {
                FlexrBackground()
                ScrollView {
                    VStack(alignment: .leading, spacing: 0) {
                        if mode == .email {
                            FlexrTextField(
                                text: $model.credNewEmail,
                                label: s(.credNewEmail),
                                keyboardType: .emailAddress,
                                textContentType: .emailAddress,
                                autocapitalization: .never
                            )
                        }
                        FlexrPasswordField(
                            text: $model.credCurrentPassword,
                            label: s(.credCurrentPw),
                            textContentType: .password
                        )
                        if mode == .password {
                            FlexrPasswordField(
                                text: $model.credNewPassword,
                                label: s(.resetNewPw),
                                textContentType: .newPassword
                            )
                            FlexrPasswordField(
                                text: $model.credNewPassword2,
                                label: s(.registerPasswordRepeat),
                                textContentType: .newPassword
                            )
                        }
                        FieldError(message: model.credError)
                        FlexrButton(
                            title: s(.credSave),
                            isEnabled: !model.credSaving,
                            isLoading: model.credSaving
                        ) {
                            Task { await model.saveCredentials() }
                        }
                        .padding(.top, 22)
                    }
                    .padding(20)
                }
            }
            .navigationTitle(s(mode == .email ? L.credChangeEmail : L.credChangePw))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(s(.commonCancel)) { model.credentialsMode = nil }
                        .foregroundStyle(FlexrColor.chalkDim)
                }
            }
        }
        .presentationDetents([.medium, .large])
    }
}

// MARK: - Einwilligungen

// Textschlüssel statt fertiger Texte: aufgelöst wird erst dort, wo gezeichnet
// wird — nur da ist die gewählte Sprache bekannt.
private let consentLabels: [String: L] = [
    "sensitive_data": .consentSensitive,
    "verification_media": .consentVerification,
    "terms": .consentTerms,
]

private let consentGrundlage: [String: L] = [
    "sensitive_data": .consentBasisExplicit,
    "verification_media": .consentBasisExplicit,
    "terms": .consentBasisContract,
]

/// „Sofortiger Leistungsbeginn" steht bewusst nicht in dieser Aufzählung: Die
/// maßgebliche § 10/§ 18-Abs.-1-Z-1-FAGG-Erklärung liegt unveränderlich im
/// CheckoutConsent-Datensatz und wirkt fort, solange der Vertrag läuft — ein
/// Widerruf hier hätte nichts bewirkt, aber das Gegenteil suggeriert.
private let consentRevocable: Set<String> = ["sensitive_data", "verification_media"]

/// Liste der DSGVO-Einwilligungen mit Sofort-Widerruf (Art. 7 Abs. 3 DSGVO) —
/// angehakt wurde mit einem Tippen, also geht auch der Widerruf mit einem
/// Tippen. Texte und Rechtsgrundlagen sind wortgleich mit Web-App
/// (`frontend/app/index.html`, `CONSENT_TEXT`/`CONSENT_GRUNDLAGE`) und
/// Android (`ConsentSection` in `AccountScreen.kt`).
private struct ConsentList: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    let consents: [ConsentDTO]
    let isLoading: Bool
    let error: String?
    let isBusy: Bool
    let onRevoke: (String) -> Void
    let onGrant: (String) -> Void

    /// Der Server liefert die volle Historie (neueste zuerst) — für den
    /// Nachweis nach Art. 7 Abs. 1 DSGVO nötig, bleibt also in der Datenbank.
    /// Angezeigt wird pro Art aber nur die neueste Zeile: eine wachsende Liste
    /// aus „widerrufen"/„erteilt"-Karten derselben Sache läse sich wie ein
    /// Protokoll statt wie eine Einstellung.
    private var visible: [ConsentDTO] {
        var gesehen = Set<String>()
        return consents
            .filter { $0.consentType != "immediate_start" }
            .filter { gesehen.insert($0.consentType).inserted }
    }

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            if isLoading, visible.isEmpty {
                HStack(spacing: 8) {
                    ProgressView().controlSize(.mini).tint(FlexrColor.plate)
                    Text(s(.commonLoading)).flexrText(.bodySmall).foregroundStyle(FlexrColor.chalkDim)
                }
            } else if visible.isEmpty, error == nil {
                Text(s(.consentNone))
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalkDim)
            } else {
                ForEach(Array(visible.enumerated()), id: \.element.consentType) { index, consent in
                    row(consent)
                    if index != visible.count - 1 { HairlineDivider() }
                }
            }
            FieldError(message: error)
        }
    }

    @ViewBuilder
    private func row(_ consent: ConsentDTO) -> some View {
        VStack(alignment: .leading, spacing: 2) {
            (Text(consentLabels[consent.consentType].map { s($0) } ?? consent.consentType)
                .foregroundStyle(FlexrColor.chalk)
                + Text(consent.active ? "" : s(.consentRevokedSuffix))
                .foregroundStyle(FlexrColor.chalkDim))
                .flexrText(.bodyMedium)
                .frame(maxWidth: .infinity, alignment: .leading)

            Text(details(consent))
                .flexrText(.bodySmall)
                .foregroundStyle(FlexrColor.chalkDim)
                .frame(maxWidth: .infinity, alignment: .leading)

            if consentRevocable.contains(consent.consentType) {
                if consent.active {
                    FlexrLinkButton(
                        title: s(.consentRevokeLink),
                        isEnabled: !isBusy
                    ) { onRevoke(consent.consentType) }
                } else {
                    FlexrLinkButton(
                        title: s(.consentGrantLink),
                        isEnabled: !isBusy
                    ) { onGrant(consent.consentType) }
                }
            }
        }
        .padding(.vertical, 10)
    }

    private func details(_ consent: ConsentDTO) -> String {
        let datum = ServerTime.parse(consent.active ? consent.grantedAt : consent.revokedAt)
            .map(ServerTime.formatDay) ?? "—"
        var text = consent.active
            ? s(.consentGrantedVersion, datum, consent.version)
            : s(.consentRevokedOnDay, datum)
        if let grundlage = consentGrundlage[consent.consentType] { text += " " + s(grundlage) }
        return text
    }
}

/// Verwaltungsliste blockierter Personen mit Aufheben-Knopf. Entspricht der
/// Web-Fassung (`frontend/app/index.html`, "loadMyBlocks"/"unblockUser").
/// Bewusst nur Name, Alter, Vorschaubild und Blockierdatum — kein Bio/Gym/
/// Entfernung, siehe `backend/app/schemas.py::BlockedUserOut`.
private struct BlockedUsersList: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    let blockedUsers: [BlockedUser]
    let isLoading: Bool
    let error: String?
    let unblockingUserID: String?
    let onUnblock: (String) -> Void

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            if isLoading, blockedUsers.isEmpty {
                HStack(spacing: 8) {
                    ProgressView().controlSize(.mini).tint(FlexrColor.plate)
                    Text(s(.commonLoading)).flexrText(.bodySmall).foregroundStyle(FlexrColor.chalkDim)
                }
            } else if blockedUsers.isEmpty, error == nil {
                Text(
                    s(.blocksEmpty)
                )
                .flexrText(.bodySmall)
                .foregroundStyle(FlexrColor.chalkDim)
            } else {
                ForEach(Array(blockedUsers.enumerated()), id: \.element.id) { index, user in
                    row(user)
                    if index != blockedUsers.count - 1 { HairlineDivider() }
                }
                // Blockieren löst ein Match nicht auf, es blendet es nur aus -
                // nach dem Aufheben sind Match und Chatverlauf wieder da
                // (dieselbe Klarstellung wie in der Web-Fassung).
                Text(
                    s(.blocksNote)
                )
                .flexrText(.bodySmall)
                .foregroundStyle(FlexrColor.chalkDim)
                .padding(.top, 8)
            }
            FieldError(message: error)
        }
    }

    @ViewBuilder
    private func row(_ user: BlockedUser) -> some View {
        HStack(spacing: 12) {
            AvatarImage(
                source: PhotoImageSource(user.photoUrl),
                name: user.name,
                size: 44,
                accessibilityLabel: s(.commonProfilePhotoOf, user.name)
            )
            VStack(alignment: .leading, spacing: 2) {
                Text(user.name + (user.age.map { ", \($0)" } ?? ""))
                    .flexrText(.bodyMedium)
                    .foregroundStyle(FlexrColor.chalk)
                Text(
                    user.blockedAt.map { s(.blocksBlockedSince, ServerTime.formatDay($0)) }
                        ?? s(.blocksBlocked)
                )
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalkDim)
            }
            Spacer()
            FlexrLinkButton(
                title: s(.blocksUnblock),
                isEnabled: unblockingUserID == nil
            ) { onUnblock(user.userId) }
        }
        .padding(.vertical, 10)
    }
}

/// Eigene Meldungen mit Aktenzeichen, Datum, Grund und - sobald entschieden -
/// Ergebnis samt Begründung im Wortlaut. Entspricht `loadMyReports` im Web.
private struct MyReportsList: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    let reports: [MyReport]
    let isLoading: Bool
    let error: String?

    var body: some View {
        VStack(alignment: .leading, spacing: 0) {
            if isLoading, reports.isEmpty {
                HStack(spacing: 8) {
                    ProgressView().controlSize(.mini).tint(FlexrColor.plate)
                    Text(s(.commonLoading)).flexrText(.bodySmall).foregroundStyle(FlexrColor.chalkDim)
                }
            } else if reports.isEmpty, error == nil {
                Text(s(.reportsEmpty))
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalkDim)
            } else if !reports.isEmpty {
                ForEach(Array(reports.enumerated()), id: \.element.id) { index, report in
                    row(report)
                    if index != reports.count - 1 { HairlineDivider() }
                }
                Text(s(.reportsAppeal))
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalkDim)
                    .padding(.top, 8)
            }
            FieldError(message: error)
        }
    }

    @ViewBuilder
    private func row(_ report: MyReport) -> some View {
        VStack(alignment: .leading, spacing: 0) {
            Text(report.createdAt.map { "\(report.reference) · \(ServerTime.formatDay($0))" } ?? report.reference)
                .flexrText(.mono)
                .foregroundStyle(FlexrColor.chalkDim)
            Text(report.reason)
                .flexrText(.bodyMedium)
                .foregroundStyle(FlexrColor.chalk)
                .padding(.top, 6)
            if report.isOpen {
                Text(s(.reportsPending))
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalkDim)
                    .padding(.top, 8)
            } else {
                Text(outcomeText(report.outcome))
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalk)
                    .padding(.top, 8)
                if let note = report.decisionNote, !note.isEmpty {
                    Text(note)
                        .flexrText(.bodySmall)
                        .foregroundStyle(FlexrColor.chalkDim)
                        .padding(.top, 2)
                }
            }
        }
        .frame(maxWidth: .infinity, alignment: .leading)
        .padding(.vertical, 10)
    }

    private func outcomeText(_ outcome: String?) -> String {
        switch outcome {
        case "action_taken": return s(.reportsActionTaken)
        case "no_action": return s(.reportsNoAction)
        default: return outcome ?? ""
        }
    }
}

// MARK: - Erklärungen vor dem Checkout

/// Zwei getrennte, nicht vorangekreuzte Erklärungen vor jedem Wechsel zu
/// Stripe (§ 10 und § 18 Abs. 1 Z 1 FAGG) — ohne beide antwortet das Backend
/// mit `422 field required` (`backend/app/schemas.py:CheckoutRequest`).
/// Wortlaut identisch mit Web-App (`immediateStartOverlay` in
/// `frontend/app/index.html`) und Android (`CheckoutDialog`). Bewusst ein Blatt
/// und kein `alert`: Ein Alert trägt keine zwei antippbaren Kästchen mit
/// mehrzeiligem Fließtext. Nicht privat — die Paywall nutzt denselben Weg.
struct CheckoutConsentSheet: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    @Binding var immediateStart: Bool
    @Binding var withdrawalAck: Bool
    let error: String?
    let isStarting: Bool
    let onConfirm: () -> Void
    let onDismiss: () -> Void

    var body: some View {
        NavigationStack {
            ZStack {
                FlexrBackground()
                ScrollView {
                    VStack(alignment: .leading, spacing: 0) {
                        CheckoutConsentRow(
                            isOn: $immediateStart,
                            text: s(.checkoutConsentImmediate)
                        )
                        CheckoutConsentRow(
                            isOn: $withdrawalAck,
                            text: s(.checkoutConsentWithdrawal)
                        )

                        FieldError(message: error)

                        Spacer(minLength: 24)
                        FlexrButton(
                            title: s(.checkoutContinue),
                            isEnabled: !isStarting,
                            isLoading: isStarting,
                            action: onConfirm
                        )
                    }
                    .padding(20)
                }
            }
            .navigationTitle(s(.checkoutTitle))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .cancellationAction) {
                    Button(s(.commonCancel), action: onDismiss)
                        .foregroundStyle(FlexrColor.chalkDim)
                }
            }
        }
        .presentationDetents([.medium, .large])
    }
}

/// Eine der beiden Checkout-Erklärungen — gleiches Muster wie `ConsentCheckbox`
/// in RegisterView.swift, nur ohne eingebetteten Rechtstext-Link.
private struct CheckoutConsentRow: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    @Binding var isOn: Bool
    let text: String

    var body: some View {
        HStack(alignment: .top, spacing: 10) {
            Button { isOn.toggle() } label: {
                ZStack {
                    RoundedRectangle(cornerRadius: 5, style: .continuous)
                        .fill(isOn ? FlexrColor.plate : .clear)
                    RoundedRectangle(cornerRadius: 5, style: .continuous)
                        .strokeBorder(isOn ? FlexrColor.plate : FlexrColor.steel, lineWidth: 1.5)
                    if isOn {
                        Image(systemName: FlexrIcon.check)
                            .font(.system(size: 12, weight: .bold))
                            .foregroundStyle(FlexrColor.plateInk)
                    }
                }
                .frame(width: 22, height: 22)
            }
            .buttonStyle(.plain)
            .accessibilityAddTraits(isOn ? [.isSelected] : [])

            Text(text)
                .flexrText(.bodyMedium)
                .foregroundStyle(FlexrColor.chalk)
                .frame(maxWidth: .infinity, alignment: .leading)
                .contentShape(Rectangle())
                .onTapGesture { isOn.toggle() }
        }
        .padding(.vertical, 8)
    }
}

/// Untermenü „Benachrichtigungen" — vier Anlässe, je getrennt für E-Mail und App.
///
/// Die Schalter stehen unter dem App-weiten „Neue Nachrichten" im Konto: ist
/// das aus, zeigt die App gar nichts an, unabhängig von dieser Auswahl.
private struct NotificationSettingsSheet: View {
    @Environment(LanguageStore.self) private var languageStore
    private var s: FlexrStrings { languageStore.strings }

    let model: AccountModel
    @Environment(\.dismiss) private var dismiss
    /// Stellung, die gerade zum Server unterwegs ist. Ohne sie las der
    /// Schalter weiter den alten Serverstand: Er sprang beim Antippen um,
    /// sofort wieder zurück und erst mit der Antwort erneut um.
    @State private var unterwegs: [String: Bool] = [:]

    var body: some View {
        NavigationStack {
            ScrollView {
                VStack(alignment: .leading, spacing: 0) {
                    SectionTitle(text: s(.notifyMatchTitle)).padding(.top, 20)
                    row(
                        s(.notifyEmail),
                        hint: s(.notifyMatchHint),
                        key: "matchEmail",
                        isOn: model.notifications.matchEmail
                    ) { NotificationSettingsRequestDTO(notifyMatchEmail: $0) }
                    row(s(.notifyPush), hint: nil, key: "matchPush",
                        isOn: model.notifications.matchPush) {
                        NotificationSettingsRequestDTO(notifyMatchPush: $0)
                    }

                    SectionTitle(text: s(.notifyQueueTitle)).padding(.top, 26)
                    row(
                        s(.notifyEmail),
                        hint: s(.notifyQueueHint),
                        key: "queueEmail",
                        isOn: model.notifications.queueEmail
                    ) { NotificationSettingsRequestDTO(notifyQueueEmail: $0) }
                    row(s(.notifyPush), hint: nil, key: "queuePush",
                        isOn: model.notifications.queuePush) {
                        NotificationSettingsRequestDTO(notifyQueuePush: $0)
                    }

                    SectionTitle(text: s(.notifyInactiveTitle)).padding(.top, 26)
                    row(
                        s(.notifyEmail),
                        hint: s(.notifyInactiveHint),
                        key: "inactiveEmail",
                        isOn: model.notifications.inactiveEmail
                    ) { NotificationSettingsRequestDTO(notifyInactiveEmail: $0) }
                    row(s(.notifyPush), hint: nil, key: "inactivePush",
                        isOn: model.notifications.inactivePush) {
                        NotificationSettingsRequestDTO(notifyInactivePush: $0)
                    }

                    SectionTitle(text: s(.notifyLikesTitle)).padding(.top, 26)
                    row(
                        s(.notifyEmail),
                        hint: s(.notifyLikesHint),
                        key: "pendingLikesEmail",
                        isOn: model.notifications.pendingLikesEmail
                    ) { NotificationSettingsRequestDTO(notifyPendingLikesEmail: $0) }
                    row(s(.notifyPush), hint: nil, key: "pendingLikesPush",
                        isOn: model.notifications.pendingLikesPush) {
                        NotificationSettingsRequestDTO(notifyPendingLikesPush: $0)
                    }

                    Text(
                        s(.notifyLegalHint)
                    )
                    .flexrText(.bodySmall)
                    .foregroundStyle(FlexrColor.chalkDim)
                    .padding(.top, 24)
                }
                .padding(.horizontal, 20)
                .padding(.bottom, 32)
            }
            .background(FlexrColor.ink.ignoresSafeArea())
            .navigationTitle(s(.accountSectionNotifications))
            .navigationBarTitleDisplayMode(.inline)
            .toolbar {
                ToolbarItem(placement: .confirmationAction) {
                    Button(s(.commonDone)) { dismiss() }.tint(FlexrColor.plate)
                }
            }
        }
    }

    private func row(
        _ label: String,
        hint: String?,
        key: String,
        isOn: Bool,
        request: @escaping (Bool) -> NotificationSettingsRequestDTO
    ) -> some View {
        HStack {
            VStack(alignment: .leading, spacing: 2) {
                Text(label)
                    .flexrText(.bodyLarge)
                    .foregroundStyle(FlexrColor.chalk)
                if let hint {
                    Text(hint)
                        .flexrText(.bodySmall)
                        .foregroundStyle(FlexrColor.chalkDim)
                }
            }
            Spacer(minLength: 12)
            Toggle(
                // Unsichtbar, aber für VoiceOver der Name des Schalters.
                hint.map { "\(label) – \($0)" } ?? label,
                isOn: Binding(
                    get: { unterwegs[key] ?? isOn },
                    // Es wird immer nur das eine geänderte Feld geschickt, damit
                    // ein Schalter nie die Stellung der übrigen mit einem
                    // veralteten Stand überschreibt.
                    set: { neu in
                        unterwegs[key] = neu
                        Task {
                            await model.updateNotificationSetting(request(neu))
                            unterwegs[key] = nil
                        }
                    }
                )
            )
            .labelsHidden()
            .tint(FlexrColor.plate)
            .disabled(model.isSavingNotifications)
        }
        .padding(.vertical, 10)
    }
}
