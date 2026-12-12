import Foundation

enum PhotoStatus: String, Codable, Sendable {
    case pending, approved, rejected

    init(raw: String?) {
        switch raw?.lowercased() {
        case "approved": self = .approved
        case "rejected": self = .rejected
        default: self = .pending
        }
    }
}

enum Gender: String, CaseIterable, Codable, Sendable {
    case mann, frau

    var apiValue: String { rawValue }

    /// Beschriftung als Textschlüssel — aufgelöst wird erst dort, wo gezeichnet
    /// wird; nur da ist die gewählte Sprache bekannt.
    var labelKey: L {
        switch self {
        case .mann: .genderMale
        case .frau: .genderFemale
        }
    }

    init(raw: String?) {
        self = raw?.lowercased() == "frau" ? .frau : .mann
    }
}

struct Photo: Identifiable, Hashable, Sendable {
    let id: String
    let url: String
    let thumbURL: String?
    let position: Int
    let status: PhotoStatus
    /// Vom Server: darf jetzt gelöscht werden? nil = unbekannt (älteres Backend).
    var deletable: Bool? = nil

    /// Für kleine Avatare: Thumbnail bevorzugen, sonst Vollbild (Bestandsfotos).
    var avatarURL: String { thumbURL ?? url }
}

struct Profile: Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let age: Int
    let city: String
    let gender: Gender
    let gym: String
    let bio: String?
    let isOnline: Bool
    let isVerified: Bool
    /// Premium-Abzeichen neben dem Namen, analog zum Verifiziert-Haken.
    let isPremium: Bool
    let distanceKm: Int?
    let photos: [Photo]

    /// Gym wird als volles Label „Name — Straße 1, 1100 Wien" gespeichert.
    var gymName: String {
        gym.components(separatedBy: " — ").first ?? gym
    }

    var primaryPhoto: Photo? { photos.first }
}

/// Sichtbarkeit in der Suche wegen der Fotos (MyProfileOut.photo_visibility).
enum PhotoVisibility: String, Sendable {
    case visible, pending, rejected
    /// Nicht `.none` - das verwechselt Swift zu leicht mit `Optional.none`.
    case noPhotos = "none"
}

struct MyProfile: Hashable, Sendable {
    let profile: Profile
    let plz: String
    let birthdate: Date?
    let searchRadiusKm: Int
    let messagingMutedUntil: Date?
    /// Karenz zwischen zwei Gym-Wechseln (siehe Backend GYM_CHANGE_COOLDOWN_DAYS):
    /// der Suchumkreis wird ab der Gym-Adresse berechnet, ohne Sperre liesse sich
    /// der mit FLEXR Premium bezahlte groessere Radius durch haeufiges Wechseln
    /// umgehen. Nil, solange gerade kein Wechsel gesperrt ist.
    var gymChangeLockedUntil: Date? = nil
    /// Adresse, an die die Bestätigungsmail ging — der Verifizierungsablauf
    /// zeigt sie an, damit der Nutzer weiß, wo er nachsehen muss.
    var email: String = ""
    var emailVerified: Bool = true
    /// Alters- und Identitätsprüfung. Bestandskonten liefern
    /// `verificationRequired == false`; die Vorgaben sind so gewählt, dass ein
    /// älteres Backend ohne diese Felder ein nutzbares Konto ergibt.
    var verificationRequired: Bool = false
    var isAccountActivated: Bool = true
    var ageVerified: Bool = false
    /// Schalterstellung unter „Benachrichtigungen" im Konto.
    var notifications: NotificationSettings = NotificationSettings()
    /// Am Profil hinterlegte Sprache („de" oder „en").
    ///
    /// Nicht die Sprache der Oberfläche — die kommt aus dem `LanguageStore`
    /// und gehört dem Gerät. Diese hier sagt, in welcher Sprache der Server
    /// seine E-Mails schreibt; beide werden beim Anmelden abgeglichen
    /// (`AppModel.syncLanguage`).
    var language: String = "de"
    /// Vom Server bestimmtes eigenes Bild (MyProfileOut.avatar_url).
    var serverAvatarURL: String? = nil
    /// MyProfileOut.photo_visibility; nil bei einem älteren Backend.
    var serverPhotoVisibility: String? = nil

    var id: String { profile.id }
    var name: String { profile.name }
    var photos: [Photo] { profile.photos }

    /// Das eigene Bild für Avatare. Die Selbstansicht enthält auch abgelehnte
    /// Fotos - deren Datei ist gelöscht, photos.first zeigte dann ein leeres
    /// Bild. Freigegebene zuerst, sonst ein noch wartendes.
    var ownAvatarURL: String? {
        serverAvatarURL ?? (photos.first { $0.status == .approved }
            ?? photos.first { $0.status != .rejected })?.avatarURL
    }

    /// Fotos, die für die Mindestanzahl zählen - abgelehnte nicht.
    var validPhotoCount: Int { photos.filter { $0.status != .rejected }.count }

    /// Erscheint das Profil seiner Fotos wegen in der Suche? Das Deck zeigt nur
    /// Profile mit mindestens drei freigegebenen Fotos (seit 15.10.2026). Vom
    /// Server, sonst aus den Fotos gerechnet - dieselbe Regel.
    var photoVisibility: PhotoVisibility {
        if let serverPhotoVisibility, let wert = PhotoVisibility(rawValue: serverPhotoVisibility) {
            return wert
        }
        let minimum = 3  // wie backend models.MIN_PHOTOS / ImageProcessor.minPhotos
        if photos.filter({ $0.status == .approved }).count >= minimum { return .visible }
        if validPhotoCount >= minimum { return .pending }
        return photos.contains(where: { $0.status == .rejected }) ? .rejected : .noPhotos
    }

    /// Aktive Chat-Sperre („Abmahnung"), sonst nil.
    func activeMuteUntil(now: Date = Date()) -> Date? {
        guard let messagingMutedUntil, messagingMutedUntil > now else { return nil }
        return messagingMutedUntil
    }

    /// Naechster erlaubter Gym-Wechsel, solange die Karenz noch laeuft - sonst nil.
    func activeGymLockUntil(now: Date = Date()) -> Date? {
        guard let gymChangeLockedUntil, gymChangeLockedUntil > now else { return nil }
        return gymChangeLockedUntil
    }
}

/// Vier Anlässe, je getrennt für E-Mail und App.
///
/// Ob eine App-Benachrichtigung überhaupt entsteht, entscheidet der Server —
/// die Schalter hier zeigen dieselbe Einstellung, sie sind keine zweite Regel
/// daneben.
struct NotificationSettings: Hashable, Sendable {
    var matchEmail: Bool = true
    var matchPush: Bool = true
    var queueEmail: Bool = true
    var queuePush: Bool = true
    var inactiveEmail: Bool = true
    var inactivePush: Bool = true
    var pendingLikesEmail: Bool = true
    var pendingLikesPush: Bool = true
}

/// Eine vom Server bereitgelegte, noch nicht angezeigte Benachrichtigung.
struct PushNotification: Identifiable, Hashable, Sendable {
    let id: String
    let topic: String
    let title: String
    let body: String
    let target: String?
}

/// Was dieses Konto darf.
///
/// Die Nutzung von FLEXR ist dauerhaft kostenlos — es gibt keinen Zustand mehr,
/// in dem ein freigeschaltetes Konto die App nicht benutzen darf. Was Premium
/// zusätzlich kann und wo die Grenzen des kostenlosen Kontos liegen,
/// entscheidet ausschließlich der Server.
/// Öffentlicher Stand der Premium-Aktion (erste N geprüfte Konten bekommen
/// Premium geschenkt, backend/app/promo.py). Grundlage für das Siegel mit
/// Livezähler auf Registrierung und Freischalt-Bildschirm.
struct PromoStatus: Hashable, Sendable {
    let active: Bool
    let slotsTotal: Int
    let slotsLeft: Int
    let months: Int

    /// Siegel zeigen? Ohne laufende Aktion verschwindet es von selbst.
    var visible: Bool { active && slotsLeft > 0 && slotsTotal > 0 && months > 0 }

    /// Restplätze, nie mehr als insgesamt (falls die Grenze gesenkt wurde).
    var left: Int { min(max(slotsLeft, 0), max(slotsTotal, 0)) }

    /// Anteil freier Plätze für den Balken, mindestens ein Strich.
    var fraction: Double {
        guard slotsTotal > 0 else { return 0 }
        return min(max(Double(left) / Double(slotsTotal), 0.02), 1)
    }
}

struct Membership: Hashable, Sendable {
    /// Läuft ein Premium-Abo? Nur wahr, wenn Premium scharf geschaltet ist.
    let isPremium: Bool
    /// Darf **diese App** einen Abschluss anbieten? Nein — der Server meldet
    /// das jeder App so, weil ein Kauf außerhalb des App Store gegen App
    /// Review Guideline 3.1.1 verstieße (siehe `backend/app/clients.py`).
    /// Das Feld bleibt trotzdem stehen, statt fest auf `false` verdrahtet zu
    /// werden: Es ist der Server, der das entscheidet, nicht die App.
    let premiumEnabled: Bool
    /// Gelten die Grenzen des kostenlosen Kontos? Die hängen am Konto, nicht
    /// am Gerät — hier ist also sehr wohl `true`, seit Premium läuft.
    let limitsActive: Bool
    /// Darf in dieser App über den App Store gekauft werden? Das ist der
    /// Kaufweg der iOS-App; `premiumEnabled` (Stripe) ist hier immer falsch.
    let storePurchaseAvailable: Bool
    /// Produktkennung im App Store. Preis und Text kommen von dort.
    let storeProductID: String?
    /// Trägt FLEXR das Beta-Abzeichen? Seit 17.09.2026 ein eigener Schalter
    /// des Servers: Vorher hing es daran, dass Premium noch nicht kaufbar war.
    let betaActive: Bool
    /// Ein Stripe-Abo, das gekündigt werden können muss.
    let hasStripeSubscription: Bool
    /// Geschenktes Premium (Aktion "Premium nach bestandener Prüfung", seit
    /// 12.12.2026): bis wann. Dann gibt es nichts zu kündigen.
    var promoPremiumUntil: Date? = nil
    let priceCents: Int
    let currency: String
    let freeDailyLikes: Int
    let freeOpenChats: Int
    let freeMaxRadiusKm: Int
    let maxRadiusKm: Int
    /// Startboost (bis 31.12.2026): letzter Tag mit vollem Umkreis ohne
    /// Premium, als UTC-Mitternacht (`ServerTime.parseDate`); sonst nil.
    let radiusBoostLastDay: Date?
    /// Voller Umkreis unbefristet für alle, ohne Datum (radius_free_for_all).
    let radiusFreeForAll: Bool
    /// nil = unbegrenzt (Beta oder Premium).
    let likesRemaining: Int?
    let openChatsRemaining: Int?
    let nextLikeAt: Date?

    /// Kopie mit neuem Restkontingent — für die Nachführung nach einem Swipe
    /// oder einem zurückgenommenen Swipe, siehe
    /// `BillingRepository.updateLikesRemaining(_:)`. Alle Felder sind `let`,
    /// damit niemand versehentlich am Zustand dreht; das hier ist der eine
    /// vorgesehene Weg.
    func withLikesRemaining(_ remaining: Int?) -> Membership {
        Membership(
            isPremium: isPremium,
            premiumEnabled: premiumEnabled,
            limitsActive: limitsActive,
            storePurchaseAvailable: storePurchaseAvailable,
            storeProductID: storeProductID,
            betaActive: betaActive,
            hasStripeSubscription: hasStripeSubscription,
            promoPremiumUntil: promoPremiumUntil,
            priceCents: priceCents,
            currency: currency,
            freeDailyLikes: freeDailyLikes,
            freeOpenChats: freeOpenChats,
            freeMaxRadiusKm: freeMaxRadiusKm,
            maxRadiusKm: maxRadiusKm,
            radiusBoostLastDay: radiusBoostLastDay,
            radiusFreeForAll: radiusFreeForAll,
            likesRemaining: remaining,
            openChatsRemaining: openChatsRemaining,
            nextLikeAt: nextLikeAt
        )
    }
}

struct Message: Identifiable, Hashable, Sendable {
    let id: String
    let matchID: String
    let senderID: String
    let content: String
    let createdAt: Date
    let readAt: Date?
    let wasCensored: Bool
}

struct MatchSummary: Identifiable, Hashable, Sendable {
    let matchID: String
    let profile: Profile
    let lastMessage: Message?
    let unreadCount: Int
    let isOnline: Bool
    /// Bleibt nach „Chatverlauf leeren" true (der Chat bleibt gelistet, nur
    /// leer) und wird erst durch „Chat löschen" false, bis erneut eine
    /// Nachricht eintrifft.
    var inChats: Bool = false

    var id: String { matchID }
}

struct Gym: Identifiable, Hashable, Sendable {
    let id: String
    let name: String
    let street: String
    let houseNumber: String
    let plz: String
    let city: String
    let label: String

    var addressLine: String {
        [
            "\(street) \(houseNumber)".trimmingCharacters(in: .whitespaces),
            "\(plz) \(city)".trimmingCharacters(in: .whitespaces),
        ]
        .filter { !$0.isEmpty }
        .joined(separator: ", ")
    }
}

/// Stand der Alters- und Identitätsprüfung.
///
/// `idRequired` und `reuploadRequired` gehören zum Ausweisschritt, den diese App
/// noch nicht selbst anbietet — siehe VerificationHint in AccountView.swift.
enum VerificationStatus: String, Sendable {
    case none, inProgress, idRequired, reuploadRequired, submitted, approved, rejected

    init(raw: String?) {
        switch raw?.lowercased() {
        case "in_progress": self = .inProgress
        case "id_required": self = .idRequired
        case "reupload_required": self = .reuploadRequired
        case "submitted": self = .submitted
        case "approved": self = .approved
        case "rejected": self = .rejected
        default: self = .none
        }
    }

    /// Der Ausweisschritt steht noch aus.
    var needsDocument: Bool { self == .idRequired || self == .reuploadRequired }
}

/// Was der Server als Nächstes erwartet.
///
/// Der Status allein reicht nicht: `pending` heißt je nach Vorgang „Selfie
/// aufnehmen" oder „Ausweis nachreichen". Ohne dieses Feld kann die App den
/// Nutzer nicht führen.
enum VerificationNextStep: Sendable {
    case selfie, document, wait, none

    init(raw: String?) {
        switch raw {
        case "selfie": self = .selfie
        case "document": self = .document
        case "wait": self = .wait
        default: self = .none
        }
    }
}

/// Antwort auf „Link erneut senden": Adresse und Gültigkeitsdauer, damit der
/// Nutzer weiß, wo er nachsehen muss und wie lange der Link trägt.
struct EmailResendInfo: Sendable {
    let email: String
    let validHours: Int
}

/// Eingelöster Aktivierungslink.
struct EmailConfirmation: Sendable {
    let email: String
    let name: String
    let confirmed: Bool
}

/// Eine zur Auswahl stehende Ausweisart.
struct VerificationDocumentType: Hashable, Sendable {
    let value: String
    let label: String
    /// Braucht die Art eine Rückseite? Reisepass etwa nicht.
    let needsBack: Bool
}

struct VerificationState: Sendable {
    let status: VerificationStatus
    let prompts: [String]
    let nextStep: VerificationNextStep
    /// Sachlicher Grund aus dem festen Katalog, wenn etwas nachzuholen ist.
    let reason: String?
    let verificationRequired: Bool
    let accountActivated: Bool
    let emailVerified: Bool
    let documentTypes: [VerificationDocumentType]
}

/// Ergebnis eines Swipes.
struct SwipeOutcome: Sendable {
    let matched: Bool
    /// Verbleibende Likes nach diesem Swipe; nil = unbegrenzt.
    let likesRemaining: Int?
}

/// Ergebnis eines zurückgenommenen Swipes.
struct RewindOutcome: Sendable {
    let toUserID: String
    let likesRemaining: Int?
}

/// Wer mich geliket hat, ohne dass ich schon zurückgeswipet hätte.
///
/// Ohne Premium ist [profiles] leer und [premiumRequired] wahr — [count] stimmt
/// trotzdem. Das ist Absicht: „3 Leute warten auf dich" ist die ehrliche
/// Antwort und zugleich der beste Grund, sich Premium anzusehen.
struct IncomingLikes: Sendable {
    let count: Int
    let profiles: [Profile]
    let premiumRequired: Bool
}

/// Bestätigung einer abgegebenen Meldung. Das Aktenzeichen macht sie für den
/// Melder nachverfolgbar (Art. 16 Abs. 4 DSA).
struct ReportAck: Sendable {
    let reference: String
    let message: String
}

/// Bestätigung einer erklärten Rücktrittserklärung (§ 13a FAGG).
/// `declarationText` ist der aufgezeichnete Wortlaut - er muss auch dann
/// sichtbar bleiben, wenn `confirmationSent` false ist, weil dann keine
/// Bestätigungsmail als Nachweis nachkommt.
struct WithdrawalAck: Sendable {
    let reference: String
    let declarationText: String
    let confirmationSent: Bool
    let message: String
}

/// Begründete Mitteilung zu einer Beschränkung des eigenen Kontos (Art. 17 DSA)
/// — Grund, Dauer und der Weg zum Widerspruch.
struct ModerationNotice: Sendable {
    let reason: String
    let mutedUntil: Date?
    let appealHint: String
}

/// Blockierte Person für die Verwaltungsliste im Konto. Bewusst nur Name,
/// Alter und Vorschaubild — kein Bio/Gym/Entfernung, siehe
/// `backend/app/schemas.py::BlockedUserOut`.
struct BlockedUser: Identifiable, Sendable {
    let userId: String
    let name: String
    let age: Int?
    let photoUrl: String?
    let blockedAt: Date?

    var id: String { userId }
}

/// Eine eigene Meldung mit ihrem Stand. Die Nutzungsrichtlinien versprechen
/// diese Ansicht ("Meine Meldungen" im Konto-Bereich, Art. 16 Abs. 5 DSA);
/// bis 2.4.11 gab es sie nur im Web.
struct MyReport: Identifiable, Sendable {
    let reference: String
    let createdAt: Date?
    let reason: String
    let isOpen: Bool
    let outcome: String?
    let decisionNote: String?

    var id: String { reference }
}
