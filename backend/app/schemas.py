from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator, model_validator

from .age import is_plausible_birthdate
from .geo import PLZ_PATTERN

# Spannweite des Umkreis-Reglers. Benannt statt an jeder Stelle als Zahl:
# ``premium.max_radius_km()`` kappt gegen dieselbe Obergrenze, und die
# Oberflaeche stellt den Regler danach. Bis 13.10.2026 waren es 250 km, bis
# 07.11.2026 580 km (ganz Oesterreich). Seit dem Start in Deutschland 1100 km:
# Die weiteste Strecke innerhalb von Oesterreich und Deutschland, Sylt (List)
# bis Bad Radkersburg, misst rund 1076 km Luftlinie - mit 1100 km erreicht
# jeder Punkt jeden anderen.
MIN_SEARCH_RADIUS_KM = 2
MAX_SEARCH_RADIUS_KM = 1100

#: Die Sprache, in der ein Client gerade laeuft. Sie steht am Nutzerprofil
#: (``User.language``) und entscheidet, in welcher Sprache der Server E-Mails
#: verschickt - die entstehen zum Teil ohne Client (Tagesjob, Stripe-Webhook,
#: Admin-Bereich). Mehr als diese beiden Sprachen gibt es nicht, siehe
#: frontend/i18n.js.
Language = Literal["de", "en"]


def _strip(v):
    """Umgebende Leerzeichen entfernen, bevor die Längengrenzen greifen.

    Sonst kommt " " an min_length=1 vorbei: Der Name landet leer im Profil und
    eine Chatnachricht als leere Blase im Verlauf, die auch noch als ungelesen
    zählt. Beide Clients schneiden zwar selbst zu, aber die Grenze gehört an
    den Server - er ist die einzige Stelle, die jeder Client passieren muss.
    """
    return v.strip() if isinstance(v, str) else v


def _einzeilig(v):
    """Fuer Namen: Umbrueche und mehrfache Leerzeichen zu einem Leerzeichen.

    Der Name steht in Mail-Betreffs, Benachrichtigungen und Listen - ueberall
    dort ist er genau eine Zeile.
    """
    return " ".join(v.split()) if isinstance(v, str) else v


def _check_new_password(v):
    """Neue Passwoerter: bcrypt wertet nur die ersten 72 Bytes aus. Laengere
    Passwoerter wuerden stillschweigend gekuerzt - dann sagen wir es lieber."""
    if isinstance(v, str) and len(v.encode("utf-8")) > 72:
        raise ValueError("Das Passwort darf höchstens 72 Bytes lang sein.")
    return v


def _normalize_email(v):
    """E-Mail-Adressen in einer Schreibweise speichern und nachschlagen.

    EmailStr senkt nur die Domain ab, der lokale Teil behielte seine
    Grossbuchstaben: "Max@x.at" und "max@x.at" waeren zwei Konten, und wer sich
    mit anderer Schreibweise anmeldet als bei der Registrierung (Handytastaturen
    schreiben den ersten Buchstaben gern gross), kaeme nicht mehr hinein.
    """
    return v.strip().lower() if isinstance(v, str) else v


class RegisterRequest(BaseModel):
    email: EmailStr
    _email_norm = field_validator("email", mode="before")(_normalize_email)
    password: str = Field(min_length=8)
    _password_len = field_validator("password")(_check_new_password)
    name: str = Field(min_length=1, max_length=100)
    # Geburtsdatum statt Alter - das Alter wird serverseitig laufend berechnet.
    birthdate: date
    # Adresse: city ist der amtliche Ortsname zur PLZ. Der Client holt ihn über
    # GET /api/geo/plz/{plz}; maßgeblich ist ohnehin, was der Server daraus
    # macht (siehe routers/auth.py) - keine feste Städteliste, ganz Österreich
    # und Deutschland.
    plz: str = Field(pattern=PLZ_PATTERN, description="Postleitzahl: 4 Ziffern (Österreich) oder 5 (Deutschland)")
    city: str = Field(min_length=1, max_length=100)
    gender: Literal["mann", "frau"]
    gym: str
    bio: Optional[str] = Field(default=None, max_length=280)

    # Ausdrückliche Einwilligung nach Art. 9 Abs. 2 lit. a DSGVO - muss aktiv
    # angehakt werden, ein Default von True wäre unwirksam.
    consent_sensitive_data: bool = Field(
        description="Einwilligung zur Verarbeitung der sexuellen Orientierung (Art. 9 Abs. 2 lit. a DSGVO)"
    )
    # Früher Pflichtfeld ("ich verliere mein Rücktrittsrecht"), seit 15.08.2026
    # gegenstandslos: Die Registrierung begründet keinen entgeltlichen Vertrag,
    # es gibt also kein Rücktrittsrecht, auf das verzichtet werden könnte.
    #
    # Das Feld bleibt entgegennahmefähig, damit die ausgelieferten Android- und
    # iOS-Fassungen weiter registrieren können - sie schicken es noch mit. Der
    # Wert wird ignoriert und nirgends gespeichert.
    consent_withdrawal_waiver: Optional[bool] = Field(
        default=None,
        deprecated=True,
        description=(
            "Wird nicht mehr ausgewertet. Bleibt nur, damit ältere App-Fassungen "
            "weiter registrieren können."
        ),
    )

    # Sprache, in der der Client gerade laeuft. Optional, damit die
    # ausgelieferten Android- und iOS-Fassungen weiter registrieren koennen -
    # sie schicken das Feld noch nicht. Ohne Angabe bleibt es bei Deutsch.
    language: Optional[Language] = None

    _trim = field_validator("bio", mode="before")(_strip)
    _name_einzeilig = field_validator("name", mode="before")(_einzeilig)

    @field_validator("birthdate")
    @classmethod
    def _plausible_birthdate(cls, v: date) -> date:
        """Nur die formale Plausibilität (kein Datum in der Zukunft, kein
        unrealistisches Alter). Die 18-Jahres-Grenze prüft der Router - sie
        muss den Versuch protokollieren und mit einer eigenen Antwort
        beantworten können (siehe routers/auth.py)."""
        if not is_plausible_birthdate(v):
            raise ValueError("Bitte ein gültiges Geburtsdatum angeben.")
        return v

    @field_validator("consent_sensitive_data")
    @classmethod
    def _require_sensitive_data_consent(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Einwilligung zur Verarbeitung sensibler Daten ist erforderlich.")
        return v



class AgeCheckRequest(BaseModel):
    """Vorabprüfung des Geburtsdatums im Registrierungsformular. Verbindlich
    ist trotzdem die Prüfung in POST /api/auth/register - dieser Endpunkt
    verbessert nur die Führung durch das Formular."""

    birthdate: date


class AgeCheckResponse(BaseModel):
    eligible: bool
    age: Optional[int] = None
    message: Optional[str] = None
    # Was danach ansteht - der Client zeigt daraufhin den Hinweis auf die
    # Alters-/Identitätsprüfung an, bevor irgendein Bild aufgenommen wird.
    verification_required: bool = True


class LoginRequest(BaseModel):
    email: EmailStr
    password: str = Field(max_length=500)
    _email_norm = field_validator("email", mode="before")(_normalize_email)


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class PhotoOut(BaseModel):
    id: str
    url: str
    thumb_url: Optional[str] = None
    position: int
    status: str
    # Nur in der Selbstansicht gesetzt (MyProfileOut): Darf dieses Foto jetzt
    # geloescht werden? Die Clients fragen hier statt die Mindestanzahl selbst
    # nachzurechnen - dreimal nachgebaut war die Regel dreimal falsch
    # (abgelehnte Fotos zaehlten mit, siehe Commit a3e3c3a).
    deletable: Optional[bool] = None

    model_config = ConfigDict(from_attributes=True)


class PresignPhotoRequest(BaseModel):
    content_type: Literal["image/jpeg", "image/png", "image/webp"]


class HandoffOut(BaseModel):
    """Einmal-Link "am Handy weitermachen" samt QR-Code (geraetewechsel.py)."""

    link: str
    qr: str  # SVG als Data-URI
    expires_at: datetime
    ttl_minutes: int


class HandoffRedeemRequest(BaseModel):
    token: str = Field(min_length=20, max_length=128)


class PresignPhotoResponse(BaseModel):
    upload_url: str
    object_key: str


class AddPhotoRequest(BaseModel):
    object_key: str
    thumb_object_key: Optional[str] = None


class ProfileOut(BaseModel):
    id: str
    name: str
    age: int
    city: str
    gender: str
    gym: str
    bio: Optional[str]
    is_online: bool = False
    is_verified: bool = False
    # Premium-Abzeichen neben dem Namen, analog zum Verifiziert-Haken. Nur
    # wahr, solange Premium ueberhaupt scharf geschaltet ist - waehrend der
    # Beta traegt niemand eines (siehe User.is_premium).
    is_premium: bool = False
    # Entfernung zum anfragenden Nutzer in km (nur im Swipe-Deck gesetzt)
    distance_km: Optional[int] = None
    photos: list[PhotoOut] = []

    model_config = ConfigDict(from_attributes=True)


class MyProfileOut(ProfileOut):
    """Eigene Profilansicht (/me) - enthält zusätzlich die PLZ, die anderen
    Nutzern nicht angezeigt wird (dort nur der Ort)."""

    plz: str
    birthdate: date
    # Solange gesetzt: das Gym laesst sich noch nicht wieder aendern (siehe
    # User.gym_change_locked_until). None = Wechsel gerade erlaubt.
    gym_change_locked_until: Optional[datetime] = None
    # Nur in der eigenen Ansicht: Der Nutzer muss sehen, an welche Adresse die
    # Bestätigungsmail ging - sonst bemerkt er einen Tippfehler nie. In
    # ProfileOut (Fremdansicht) hat sie nichts verloren.
    email: EmailStr
    search_radius_km: int = 20
    # Alters-/Identitätsprüfung: Muss dieses Konto sie durchlaufen, und ist es
    # bereits freigeschaltet? Nur lesbar - gesetzt wird ausschließlich
    # serverseitig nach der Admin-Entscheidung.
    verification_required: bool = False
    is_account_activated: bool = True
    age_verified: bool = False
    # E-Mail-Bestätigung. Steht vor der Alters- und Identitätsprüfung, siehe
    # app/email_verification.py.
    email_verified: bool = False
    phone: Optional[str] = None
    phone_verified: bool = False
    # Befristete Chat-Sperre: bis wann darf der Nutzer keine Nachrichten senden
    # (None oder Vergangenheit = keine aktive Sperre)
    messaging_muted_until: Optional[datetime] = None
    # Schalterstellung für "Benachrichtigungen" im Profil. Fährt in der eigenen
    # Ansicht mit, damit die Oberfläche sie ohne zweiten Abruf zeichnen kann.
    notify_match_email: bool = True
    notify_match_push: bool = True
    notify_queue_email: bool = True
    notify_queue_push: bool = True
    notify_inactive_email: bool = True
    notify_inactive_push: bool = True
    notify_pending_likes_email: bool = True
    notify_pending_likes_push: bool = True
    # Damit ein frisch gestarteter Client sieht, was am Profil hinterlegt ist,
    # und den Regler danach stellen kann.
    language: str = "de"

    # Vom Server abgeleitet, damit Web, Android und iOS nicht jeder fuer sich
    # nachbauen, welches Foto das eigene Bild ist und wie viele es braucht.
    avatar_url: Optional[str] = None
    min_photos: int = 3
    max_photos: int = 6
    # Erscheint das Profil seiner Fotos wegen in der Suche? Das Deck zeigt nur
    # Profile mit mindestens MIN_PHOTOS freigegebenen Fotos (seit 15.10.2026;
    # swipes.genug_fotos_condition). "visible"; "pending" (genug gueltige,
    # aber noch nicht alle freigegeben); "rejected" (zu wenige gueltige, weil
    # welche abgelehnt wurden - Ersatz hochladen); "none" (zu wenige
    # hochgeladen).
    # Bis zum 14.10.2026 stand das nur klein unter dem Fotoraster - wer nach
    # der Freischaltung noch auf die Fotofreigabe wartete oder eine Ablehnung
    # bekam, swipte, ohne zu wissen, dass ihn selbst niemand sieht. Die
    # Clients zeigen daraus einen deutlichen Hinweis über dem Deck.
    photo_visibility: Literal["visible", "pending", "rejected", "none"] = "none"

    @model_validator(mode="after")
    def _foto_regeln(self):
        from .models import MAX_PHOTOS, MIN_PHOTOS

        self.min_photos = MIN_PHOTOS
        self.max_photos = MAX_PHOTOS
        gueltige = [p for p in self.photos if p.status != "rejected"]
        for foto in self.photos:
            # Abgelehnt: Datei ist schon weg, darf immer raus. Sonst nur,
            # solange danach noch genug gueltige Fotos bleiben.
            foto.deletable = foto.status == "rejected" or len(gueltige) > MIN_PHOTOS
        eigenes = next((p for p in self.photos if p.status == "approved"), None) or (
            gueltige[0] if gueltige else None
        )
        self.avatar_url = (eigenes.thumb_url or eigenes.url) if eigenes else None
        freigegeben = sum(1 for p in self.photos if p.status == "approved")
        if freigegeben >= MIN_PHOTOS:
            self.photo_visibility = "visible"
        elif len(gueltige) >= MIN_PHOTOS:
            self.photo_visibility = "pending"
        elif any(p.status == "rejected" for p in self.photos):
            self.photo_visibility = "rejected"
        else:
            self.photo_visibility = "none"
        return self


class NotificationSettingsUpdate(BaseModel):
    """Einzelne Schalter unter "Benachrichtigungen".

    Alle Felder optional: die Oberfläche schickt genau den einen Schalter, den
    der Nutzer umgelegt hat, und überschreibt die übrigen nicht mit einem
    veralteten Stand.
    """

    notify_match_email: Optional[bool] = None
    notify_match_push: Optional[bool] = None
    notify_queue_email: Optional[bool] = None
    notify_queue_push: Optional[bool] = None
    notify_inactive_email: Optional[bool] = None
    notify_inactive_push: Optional[bool] = None
    notify_pending_likes_email: Optional[bool] = None
    notify_pending_likes_push: Optional[bool] = None


class ReorderPhotosRequest(BaseModel):
    """Neue Reihenfolge als vollständige Liste der eigenen Foto-IDs."""

    photo_ids: list[str] = Field(min_length=1, max_length=6)


class PushNotificationOut(BaseModel):
    id: str
    topic: str
    title: str
    body: str
    target: Optional[str] = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class MarkDeliveredRequest(BaseModel):
    ids: list[str] = Field(min_length=1, max_length=50)


class UpdateProfileRequest(BaseModel):
    """Editierbare Profilfelder. PLZ und Ort müssen gemeinsam kommen; welcher
    Ort gespeichert wird, entscheidet aber die PLZ (siehe routers/profiles.py).
    Das Geburtsdatum ist bewusst nicht änderbar."""

    plz: Optional[str] = Field(default=None, pattern=PLZ_PATTERN)
    city: Optional[str] = Field(default=None, min_length=1, max_length=100)
    gym: Optional[str] = None
    bio: Optional[str] = Field(default=None, max_length=280)
    search_radius_km: Optional[int] = Field(
        default=None, ge=MIN_SEARCH_RADIUS_KM, le=MAX_SEARCH_RADIUS_KM
    )
    # Kein Profilfeld im engeren Sinn, aber derselbe Weg: Der Sprachregler in
    # der Oberflaeche schreibt die Wahl hierher, damit der Server weiss, in
    # welcher Sprache er mailen soll.
    language: Optional[Language] = None

    # Eine Bio aus lauter Leerzeichen ist eine leere Bio - und die bedeutet
    # serverseitig "Bio entfernen" (siehe routers/profiles.py).
    _trim = field_validator("bio", mode="before")(_strip)


class PasswordForgotRequest(BaseModel):
    email: EmailStr
    _email_norm = field_validator("email", mode="before")(_normalize_email)
    language: Optional[Language] = None


class PasswordResetRequest(BaseModel):
    token: str = Field(min_length=10, max_length=200)
    new_password: str = Field(min_length=8)
    _password_len = field_validator("new_password")(_check_new_password)


class PasswordChangeRequest(BaseModel):
    current_password: str = Field(max_length=500)
    new_password: str = Field(min_length=8)
    _password_len = field_validator("new_password")(_check_new_password)


class EmailChangeRequest(BaseModel):
    new_email: EmailStr
    password: str = Field(max_length=500)
    _email_norm = field_validator("new_email", mode="before")(_normalize_email)


class RestoreKeyOptionsResponse(BaseModel):
    """WebAuthn-Optionen als fertiger JSON-Text - die App reicht ihn
    unveraendert an den Credential Manager weiter (requestJson)."""

    request_json: str


class RestoreKeyRegisterRequest(BaseModel):
    registration_response_json: str = Field(..., min_length=2, max_length=20000)


class RestoreKeyRegisterResponse(BaseModel):
    credential_id: str


class RestoreKeyLoginRequest(BaseModel):
    authentication_response_json: str = Field(..., min_length=2, max_length=20000)


class RestoreKeyDeleteRequest(BaseModel):
    credential_id: Optional[str] = Field(None, max_length=2000)


class OkResponse(BaseModel):
    ok: bool = True


class DeleteAccountRequest(BaseModel):
    """Selbstlöschung: erneute Passworteingabe als Bestätigung."""

    password: str = Field(max_length=500)


class PromoStatus(BaseModel):
    """Öffentlicher Stand der Premium-Aktion für das Siegel auf Landingpage
    und Web-App (app/promo.py). ``slots_left`` ist die echte Restzahl -
    Entscheidung des Betreibers vom 12.12.2026."""

    active: bool
    slots_total: int
    slots_left: int
    months: int


class MembershipStatus(BaseModel):
    """Was dieses Konto darf - die einzige Quelle fuer die Oberflaeche.

    Die Clients rechnen bewusst *nichts* selbst aus: Grenzen, Restzahlen und
    Preis kommen fertig von hier. Sonst muessten Web-App, Android und iOS
    dieselbe Formel dreimal gleich treffen und beim naechsten Aendern der
    Zahlen dreimal gleich nachgezogen werden.
    """

    # Laeuft ein Premium-Abo? (Nur wahr, wenn Premium ueberhaupt scharf ist.)
    is_premium: bool
    # Geschenktes Premium aus der Pruefungs-Aktion (app/promo.py): bis wann.
    # Dann gibt es nichts zu kuendigen - die Clients zeigen kein Abo-Verwalten.
    promo_premium_until: Optional[datetime] = None
    # Ob dieser Client Preis, Vorteile und Abo-Knoepfe zeigen soll.
    #
    # **Pro Anfrage verschieden**, seit Premium scharf ist: In den Apps ist es
    # immer False, im Browser folgt es ``settings.premium_enabled``. Der Grund
    # steht in ``clients.py`` - ein Abschluss-Knopf, der aus einer App in einen
    # Stripe-Checkout fuehrt, verstoesst gegen die Regeln beider Stores.
    #
    # Die Apps sehen dadurch dieselbe Oberflaeche wie zuvor in der Beta. Die
    # Grenzen des kostenlosen Kontos gelten fuer sie trotzdem - sie haengen am
    # Konto, nicht am Geraet. App-Fassungen ab dieser Umstellung zeigen sie anhand
    # von ``limits_active``; aeltere halten ihr Konto weiter faelschlich fuer
    # unbegrenzt und melden erst beim Anstossen an die Grenze, was Sache ist.
    # Das ist der Preis dafuer, veroeffentlichte Fassungen nicht nachtraeglich
    # regelwidrig werden zu lassen.
    premium_enabled: bool
    # Gelten die Grenzen des kostenlosen Kontos? Fuer alle Clients gleich.
    limits_active: bool
    # Darf **dieser** Client einen Abschluss ueber Stripe anbieten? Nur im
    # Browser, und nur solange Premium scharf ist. POST /api/billing/checkout
    # prueft dasselbe noch einmal selbst.
    checkout_available: bool
    # Darf dieser Client ueber den Store kaufen - StoreKit in der iOS-App,
    # Play Billing in der Android-App? Das Gegenstueck zu checkout_available:
    # Genau einer der beiden ist wahr, nie beide. Falsch bleiben beide, solange
    # Premium aus ist oder der Server keine Store-Zugangsdaten hat.
    store_purchase_available: bool = False
    # Die Kennung des Abo-Produkts in dem Store, aus dem dieser Client kommt.
    # Der Client laedt damit Preis und Beschreibung beim Store selbst - der
    # Preis steht nirgends im Client und auch nicht in unserer Antwort, weil
    # Apple und Google ihre eigenen Preispunkte, Waehrungen und Steuersaetze
    # rechnen.
    store_product_id: Optional[str] = None
    # Traegt FLEXR noch das Beta-Abzeichen? Seit dem Scharfschalten von Premium
    # ein eigener Schalter (``settings.beta_active``) - bis dahin hatten die
    # Oberflaechen "Beta" daraus abgeleitet, dass Premium noch nicht kaufbar
    # war, und haetten es beim Scharfschalten stillschweigend abgelegt.
    beta_active: bool
    # Ein Abo aus der Zeit vor der Umstellung bzw. ein laufendes Premium-Abo,
    # das gekuendigt werden koennen muss - unabhaengig von premium_enabled.
    has_stripe_subscription: bool

    # Preis, damit "10 €" nirgends im Client fest steht.
    price_cents: int
    currency: str

    # Grenzen des Standardkontos. Immer gefuellt, damit die Oberflaeche sie
    # auch waehrend der Beta schon erklaeren kann ("ab dem Ende der Beta ...").
    free_daily_likes: int
    free_open_chats: int
    free_max_radius_km: int
    max_radius_km: int
    # Startboost: letzter Tag, an dem dieses Konto ohne Premium den vollen
    # Umkreis hat (premium.radius_boost_last_day). Gesetzt nur, solange der
    # Boost laeuft und dem Konto etwas bringt - die Web-App zeigt dann unter
    # dem Regler den Hinweis, ab wann wieder ``free_max_radius_km`` gilt.
    # Ab dem Folgetag ``None``, und ``max_radius_km`` faellt von selbst zurueck.
    radius_boost_last_day: Optional[date] = None
    # Voller Umkreis unbefristet fuer alle (settings.radius_free_for_all,
    # seit 07.11.2026). Dann ohne Datum - die Clients sagen "derzeit fuer alle
    # frei" statt "bis ...". Aeltere Clients kennen das Feld nicht.
    radius_free_for_all: bool = False

    # Verbrauch. ``None`` heisst unbegrenzt - waehrend der Beta immer, mit
    # Premium immer, sonst nie.
    likes_remaining: Optional[int] = None
    open_chats_remaining: Optional[int] = None
    next_like_at: Optional[datetime] = None

    # ---- Nur noch fuer alte Clients -------------------------------------
    #
    # Die Android-App 2.5.5 liest ``trial_ends_at`` und ``is_active`` als
    # PFLICHTfelder (Dtos.kt) - fehlen sie, scheitert schon das Parsen der
    # Antwort und die App steht ohne Statusinformation da. Sie bleiben deshalb
    # in der Antwort stehen, obwohl der Server sie nirgends mehr auswertet:
    #
    #   is_subscribed    - wie has_stripe_subscription
    #   trial_ends_at    - der Rest der alten Spalte, ohne Bedeutung
    #   is_active        - immer True; es gibt keine Bezahlwand mehr
    #   billing_enabled  - wie premium_enabled
    #
    # Entfernen, sobald keine App-Fassung vor 2.6.0 mehr im Umlauf ist.
    is_subscribed: bool
    trial_ends_at: datetime
    is_active: bool = True
    billing_enabled: bool


class PushTokenRequest(BaseModel):
    """Geraetetoken fuer echte Push-Zustellung.

    Der Token **ist** der Schalter: Wer Benachrichtigungen abschaltet, meldet
    ihn ab (DELETE), und der Server hat dann niemanden, dem er zustellen
    koennte. Kein zusaetzliches Flag am Konto - zwei Quellen fuer dieselbe
    Frage laufen frueher oder spaeter auseinander.
    """

    platform: Literal["android", "ios", "web"]
    # Bei "web" der Endpunkt aus PushSubscription.toJSON().
    token: str = Field(min_length=10, max_length=1024)
    # Nur bei "web" - die Schluessel aus PushSubscription.toJSON().keys.
    p256dh: str | None = Field(default=None, max_length=128)
    auth: str | None = Field(default=None, max_length=64)

    @model_validator(mode="after")
    def _web_braucht_schluessel(self):
        if self.platform == "web":
            if not (self.p256dh and self.auth):
                raise ValueError("Web-Push-Abo ohne Schluessel.")
            from .webpush import endpoint_allowed

            if not endpoint_allowed(self.token):
                raise ValueError("Unbekannter Push-Dienst.")
        return self


class AppleTransactionRequest(BaseModel):
    """Eine signierte StoreKit-Transaktion, wie die iOS-App sie erhaelt.

    Absichtlich nur dieses eine Feld: Alles andere - Produkt, Ablauf,
    Umgebung, Kaeufer - steht signiert *im* Beleg. Wuerde der Client es
    daneben mitschicken, waere die naechstliegende Frage, welchem von beiden
    der Server glaubt; die Antwort kann nur "dem Beleg" lauten, also gibt es
    das andere gar nicht erst.
    """

    signed_transaction: str = Field(min_length=20, max_length=20000)


class GooglePurchaseRequest(BaseModel):
    """Der Kauf-Token aus Play Billing. Auch er sagt fuer sich genommen
    nichts - der Server fragt damit bei Google nach (siehe store_billing.py)."""

    purchase_token: str = Field(min_length=10, max_length=4000)


class StorePurchaseResult(BaseModel):
    """Was nach dem Einreichen eines Belegs gilt.

    Der Client zeichnet daraufhin sofort neu, statt auf den naechsten Abruf
    von /api/billing/status zu warten - zwischen Kauf und Abzeichen soll
    nichts liegen.
    """

    is_premium: bool
    # Bis wann die Store-Berechtigung reicht (inkl. Kulanzfrist). None, wenn
    # gerade keine laeuft - etwa nach einer Rueckerstattung.
    premium_until: Optional[datetime] = None


class SwipeRequest(BaseModel):
    to_user_id: str
    action: Literal["like", "pass"]


class SwipeResult(BaseModel):
    matched: bool
    # Rest des Like-Kontingents nach diesem Swipe; None = unbegrenzt. Kommt
    # gleich mit zurueck, damit die Oberflaeche den Zaehler ohne zweiten
    # Aufruf mitfuehren kann.
    likes_remaining: Optional[int] = None


class RewindResult(BaseModel):
    """Ergebnis von POST /api/swipes/rewind."""

    to_user_id: str
    likes_remaining: Optional[int] = None


class IncomingLikesOut(BaseModel):
    """Wer dich geliket hat.

    ``count`` steht auch ohne Premium zur Verfuegung - die Zahl darf jeder
    sehen, die Profile nicht. ``premium_required`` sagt der Oberflaeche, ob sie
    die Liste oder die Werbung dafuer zeigen soll.
    """

    count: int
    profiles: list[ProfileOut] = []
    premium_required: bool = False


class MessageOut(BaseModel):
    id: str
    match_id: str
    sender_id: str
    content: str
    created_at: datetime
    read_at: Optional[datetime]
    # True wenn in dieser Nachricht Links/Kontaktdaten zensiert wurden. Für den
    # Empfänger ist content bereits die zensierte Fassung; der Absender sieht sein
    # Original und dazu diesen Hinweis.
    was_censored: bool = False

    model_config = ConfigDict(from_attributes=True)


class SendMessageRequest(BaseModel):
    content: str = Field(min_length=1, max_length=2000)

    _trim = field_validator("content", mode="before")(_strip)


class MatchOut(BaseModel):
    match_id: str
    profile: ProfileOut
    last_message: Optional[MessageOut] = None
    unread_count: int = 0
    is_online: bool = False
    # Ob dieses Match unter "Chats" erscheinen soll: true, sobald es (nach
    # einem eventuellen "Chat löschen") mindestens eine Nachricht gibt. Anders
    # als last_message bleibt das nach "Chatverlauf leeren" weiterhin true -
    # der Chat soll dabei sichtbar bleiben, nur eben mit leerem Inhalt.
    in_chats: bool = False


# ---------- Gyms ----------

class GymOut(BaseModel):
    id: str
    name: str
    street: str
    house_number: str
    plz: str
    city: str
    label: str


class GymSuggestRequest(BaseModel):
    """Nutzer-Vorschlag für ein fehlendes Gym."""

    name: str = Field(min_length=2, max_length=120)
    street: str = Field(min_length=2, max_length=120)
    house_number: str = Field(min_length=1, max_length=20)
    plz: str = Field(pattern=PLZ_PATTERN)
    city: Optional[str] = Field(default=None, max_length=100)


# ---------- Geo ----------

class PlzLookupOut(BaseModel):
    plz: str
    city: str


# ---------- E-Mail-Bestätigung ----------

class EmailConfirmRequest(BaseModel):
    token: str = Field(min_length=16, max_length=200)

    _trim = field_validator("token", mode="before")(_strip)


class EmailConfirmResponse(BaseModel):
    """Bestätigte Adresse und Name - die Seite begrüßt den Nutzer damit."""

    email: EmailStr
    name: str
    confirmed: bool = True


class EmailResendResponse(BaseModel):
    email: EmailStr
    valid_hours: int


# ---------- Alters- und Identitätsprüfung ----------

class VerificationSelfieIn(BaseModel):
    prompt: str
    object_key: str


class VerificationSubmitRequest(BaseModel):
    # Der Server verlangt genau ein Selfie (siehe routers/verification.py). Die
    # Obergrenze bleibt bei 3, damit eine ältere App-Version die verständliche
    # Fehlermeldung aus dem Router bekommt statt eines nackten 422.
    selfies: list[VerificationSelfieIn] = Field(min_length=1, max_length=3)


class VerificationStatusOut(BaseModel):
    """Statusantwort für den Nutzer.

    ``status`` behält die bisherigen Werte bei (ältere App-Versionen kennen sie
    bereits); ``id_required`` und ``reupload_required`` sind neu. ``next_step``
    sagt dem Client, was als Nächstes zu tun ist, ohne dass er die Statuswerte
    interpretieren muss.
    """

    status: Literal[
        "none", "in_progress", "id_required", "reupload_required",
        "submitted", "approved", "rejected",
    ]
    prompts: Optional[list[str]] = None
    next_step: Optional[Literal["selfie", "document", "wait", "none"]] = None
    # Sachlicher Grund, wenn eine neue Aufnahme nötig ist oder abgelehnt wurde.
    # Fester Katalogtext, kein Freitext des Prüfers.
    reason: Optional[str] = None
    # Muss dieses Konto die Prüfung bestehen, bevor es nutzbar wird?
    verification_required: bool = False
    account_activated: bool = True
    # Steht vor allem anderen: Ohne bestätigte Adresse lehnt /start ab. Bewusst
    # ein eigenes Feld statt eines neuen next_step-Wertes - ausgelieferte
    # App-Versionen kennen den Wert nicht und würden ihn als "none" lesen.
    email_verified: bool = True
    # Zugelassene Dokumenttypen und ob eine Rückseite gebraucht wird -
    # damit der Client keine eigene Liste pflegen muss.
    document_types: Optional[list[dict]] = None


class VerificationDocumentPresignRequest(BaseModel):
    content_type: Literal["image/jpeg", "image/png", "image/webp"]
    # Vom Client gemeldete Dateigröße. Die verbindliche Prüfung passiert nach
    # dem Upload gegen das tatsächliche Objekt (storage.inspect_uploaded_image).
    byte_size: int = Field(gt=0)


class VerificationDocumentSubmitRequest(BaseModel):
    document_type: Literal["id_card", "passport", "drivers_license"]
    front_object_key: str
    back_object_key: Optional[str] = None


class AdminVerificationOut(BaseModel):
    id: str
    user_id: str
    user_name: str
    user_email: str
    # Für den Abgleich mit dem Ausweis: angegebenes Geburtsdatum und das daraus
    # errechnete Alter.
    user_birthdate: date
    user_age: int
    user_registered_at: datetime
    prompts: list[str]
    selfie_urls: list[dict]  # [{"prompt": ..., "url": ...}] - kurzlebige Signed URLs
    profile_photo_urls: list[str]
    # Dieselben Fotos mit Moderationsstand ([{"id", "url", "status"}]). Bis
    # zum 15.10.2026 zeigte die Pruefansicht nur die Bilder: Man bestaetigte
    # "Selfie passt zu den Profilfotos", schaltete frei - und die Fotos blieben
    # "in Pruefung", das Konto damit in jeder Suche unsichtbar.
    profile_photos: list[dict] = []
    document_type: Optional[str] = None
    # [{"side": "front"|"back", "url": ...}] - kurzlebige Signed URLs, nie öffentlich
    document_urls: list[dict] = []
    created_at: datetime
    submitted_at: Optional[datetime] = None


class AdminVerificationApproveRequest(BaseModel):
    """Prüfcheckliste. Freigabe ist erst möglich, wenn der Prüfer jeden Punkt
    ausdrücklich bestätigt hat - der Server verlässt sich dabei nicht auf die
    Oberfläche, sondern lehnt unvollständige Bestätigungen ab."""

    selfie_matches_profile_photos: bool
    selfie_matches_document: bool
    document_shows_min_age: bool
    document_dob_matches_registration: bool
    document_legible: bool
    document_plausible: bool
    # Kein Punkt der Checkliste: Noch nicht freigegebene Profilfotos gleich
    # mit freigeben. Der Pruefer hat sie in derselben Ansicht vor sich und
    # bestaetigt ohnehin, dass sie die Person des Selfies zeigen. Ohne das
    # blieben sie in der Fotowarteschlange, und das frisch freigeschaltete
    # Konto erschiene in keiner Suche. Vorgabe aus: aeltere Admin-Tools
    # schicken das Feld nicht.
    approve_pending_photos: bool = False

    @model_validator(mode="after")
    def _all_confirmed(self):
        missing = [
            name for name, value in self.model_dump(exclude={"approve_pending_photos"}).items()
            if not value
        ]
        if missing:
            raise ValueError(
                "Alle Punkte der Prüfcheckliste müssen bestätigt sein: "
                + ", ".join(missing)
            )
        return self


REVIEW_REASONS = Literal[
    "document_unreadable",
    "details_not_visible",
    "person_mismatch",
    "dob_mismatch",
    "underage",
    "document_unsuitable",
    "selfie_unusable",
    "other",
]


class AdminVerificationRejectRequest(BaseModel):
    reason_code: REVIEW_REASONS


class AdminVerificationReuploadRequest(BaseModel):
    reason_code: REVIEW_REASONS
    # True, wenn auch die Selfies neu aufgenommen werden müssen. Die alten
    # Aufnahmen werden dann gelöscht und der Selfie-Schritt beginnt von vorn.
    redo_selfie: bool = False


class AdminVerificationDecisionOut(BaseModel):
    status: str
    # False, wenn nach der Entscheidung noch Aufnahmen im Storage liegen. Der
    # Vorgang gilt dann als nicht abgeschlossen und wird erneut aufgeräumt.
    documents_deleted: bool = True
    cleanup_pending: bool = False


class ReportRequest(BaseModel):
    reported_user_id: str
    reason: str = Field(min_length=3, max_length=500)


class ReportAck(BaseModel):
    """Empfangsbestätigung nach Art. 16 Abs. 4 DSA: Der Melder bekommt ein
    Aktenzeichen und weiß, wann und wie er von der Entscheidung erfährt."""

    reported: bool = True
    reference: str
    created_at: datetime
    message: str


class ModerationNotice(BaseModel):
    """Begründete Mitteilung zu einer Maßnahme gegen das eigene Konto
    (Art. 17 DSA) - inklusive Hinweis auf den Rechtsbehelf."""

    action: str                     # ModerationAction
    reason: str
    action_at: datetime
    muted_until: Optional[datetime] = None
    appeal_hint: str


class BlockRequest(BaseModel):
    user_id: str


class BlockedUserOut(BaseModel):
    """Blockierte Person für die Verwaltungsliste im Konto.

    Bewusst nur das Nötigste, um die Person wiederzuerkennen: Name, Alter und
    ein Vorschaubild. Bio, Gym und Entfernung gehören nicht dazu - wer jemanden
    blockiert hat, soll dessen Profil nicht weiter einsehen können, nur die
    Blockierung zurücknehmen können.
    """

    user_id: str
    name: str
    age: Optional[int] = None
    photo_url: Optional[str] = None
    blocked_at: Optional[datetime] = None


# ---------- Admin ----------

class AdminLoginRequest(BaseModel):
    email: EmailStr
    _email_norm = field_validator("email", mode="before")(_normalize_email)
    password: str = Field(max_length=500)
    totp_code: Optional[str] = None


class AdminTokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class AdminTotpSetupResponse(BaseModel):
    secret: str
    otpauth_url: str
    qr_code_png_base64: str


class AdminTotpConfirmRequest(BaseModel):
    totp_code: str


class AdminTotpDisableRequest(BaseModel):
    totp_code: str


class AdminTotpStatusResponse(BaseModel):
    totp_enabled: bool


class AdminUserListItem(BaseModel):
    id: str
    email: str
    name: str
    age: int
    city: str
    is_subscribed: bool
    # Premium aus App Store/Play Store - is_subscribed kennt nur Stripe.
    has_store_premium: bool = False
    has_promo_premium: bool = False
    is_banned: bool
    is_verified: bool = False
    is_active: bool
    # Alters-/Identitätsprüfung
    verification_required: bool = False
    is_account_activated: bool = True
    age_verified: bool = False
    created_at: datetime
    photo_count: int
    # Selbstlöschung: gesetzt, solange die 30-tägige Karenzzeit läuft. Ohne
    # dieses Feld sah ein solches Konto in der Liste aus wie jedes andere -
    # eine Meldung dazu wäre gegen ein längst deaktiviertes Profil bearbeitet
    # worden.
    deleted_at: Optional[datetime] = None
    # True, wenn der jüngste Verifizierungsversuch mit "endgültig abgelehnt"
    # endete (und seither kein neuer Anlauf gestartet wurde). Ohne dieses Feld
    # verschwanden solche Konten unmarkiert in der allgemeinen Nutzerliste -
    # das Verifications-Panel filtert sie längst aus seinen Tabs heraus.
    verification_rejected: bool = False


class AdminUserDetailOut(BaseModel):
    id: str
    email: str
    name: str
    age: int
    plz: str
    city: str
    gender: str
    interest: str
    gym: str
    bio: Optional[str]
    is_subscribed: bool
    has_store_premium: bool = False
    store_premium_until: Optional[datetime] = None
    # Geschenktes Premium aus der Pruefungs-Aktion (app/promo.py)
    promo_premium_until: Optional[datetime] = None
    has_promo_premium: bool = False
    is_banned: bool
    is_verified: bool = False
    is_active: bool
    # Alters-/Identitätsprüfung
    verification_required: bool = False
    is_account_activated: bool = True
    age_verified: bool = False
    age_verified_at: Optional[datetime] = None
    verification_method: Optional[str] = None
    activated_at: Optional[datetime] = None
    messaging_muted_until: Optional[datetime] = None
    # Begründung der laufenden Maßnahme (Art. 17 DSA)
    moderation_action: Optional[str] = None
    moderation_reason: Optional[str] = None
    moderation_action_at: Optional[datetime] = None
    created_at: datetime
    trial_ends_at: datetime
    stripe_customer_id: Optional[str]
    phone: Optional[str] = None
    phone_verified: bool = False
    photos: list[PhotoOut] = []
    # Selbstlöschung durch den Nutzer; das Konto verschwindet nach Ablauf der
    # Karenzzeit endgültig (cleanup.purge_deleted_users).
    deleted_at: Optional[datetime] = None
    purge_at: Optional[datetime] = None
    # Geräteprüfung: [{device_id, user_agent, last_seen, shared_with: [Namen]}]
    devices: list[dict] = []
    verification_rejected: bool = False

    model_config = ConfigDict(from_attributes=True)


class AdminMuteRequest(BaseModel):
    """Befristete Chat-Sperre setzen: Dauer in Tagen und/oder Stunden.
    Die Begründung sieht der Betroffene im Chat (Art. 17 DSA)."""

    days: int = Field(default=0, ge=0, le=365)
    hours: int = Field(default=0, ge=0, le=8760)
    reason: str = Field(min_length=3, max_length=500)

    @model_validator(mode="after")
    def _at_least_one(self):
        if self.days == 0 and self.hours == 0:
            raise ValueError("Sperrdauer muss größer als 0 sein.")
        return self


class AdminGymOut(BaseModel):
    id: str
    name: str
    street: str
    house_number: str
    plz: str
    city: str
    status: str
    created_at: Optional[datetime] = None
    # Konten, die dieses Studio im Profil haben (nur in der Liste befuellt).
    member_count: int = 0


class AdminGymUpdate(BaseModel):
    """Korrektur eines Gym-Eintrags durch den Admin (z. B. Rechtschreibung),
    bevor er freigegeben wird. Alle Felder optional - nur Angegebenes wird
    geändert."""

    name: Optional[str] = Field(default=None, min_length=2, max_length=120)
    street: Optional[str] = Field(default=None, max_length=120)
    house_number: Optional[str] = Field(default=None, max_length=20)
    plz: Optional[str] = Field(default=None, pattern=PLZ_PATTERN)
    city: Optional[str] = Field(default=None, max_length=100)


class AdminFlaggedMessageOut(BaseModel):
    id: str
    sender_id: str
    sender_name: str
    content: str               # Original des Absenders
    display_content: str       # das, was der Empfänger tatsächlich gesehen hat
    was_censored: bool         # wurde ein Link/Kontakt für den Empfänger entfernt?
    delivered: bool = True     # Nachrichten werden zugestellt (kein Auto-Block)
    read_at: Optional[datetime] = None  # vom Empfänger gelesen (None = ungelesen)
    flag_reason: Optional[str]
    created_at: datetime
    # Das Match wurde aufgelöst, bevor jemand geprüft hat - die Nachricht steht
    # nur noch für die Moderation da und verschwindet mit "OK".
    chat_dissolved: bool = False


class AdminStats(BaseModel):
    # Zählt nur lebende Konten - deckungsgleich mit new_today, das
    # selbstgelöschte Konten schon immer ausgenommen hat. Die in der
    # Karenzzeit stehenden Konten stehen daneben in deleted_users.
    total_users: int
    active_subscriptions: int
    # Frueher "Konten im laufenden Probemonat". Den gibt es seit dem
    # 10.09.2026 nicht mehr; gezaehlt werden jetzt die Standardkonten, also
    # die Gegenzahl zu active_subscriptions.
    free_users: int
    banned_users: int
    # Konten in der 30-tägigen Karenzzeit nach Selbstlöschung
    deleted_users: int = 0
    # Offene Aufgaben (Aufgaben-Panel im Dashboard)
    pending_photos: int
    open_reports: int
    open_notices: int = 0
    pending_verifications: int = 0
    # Entschiedene Prüfungen, bei denen das Löschen der Aufnahmen noch aussteht
    pending_verification_cleanups: int = 0
    flagged_messages: int = 0
    pending_gyms: int = 0
    # Registriert, aber die Prüfung nie begonnen (kein Selfie eingereicht) -
    # die Stelle, an der die meisten abbrechen (seit 11.12.2026).
    verification_not_started: int = 0
    # Aktion "Premium nach bestandener Pruefung" (app/promo.py)
    promo_premium_active: int = 0
    promo_slots_left: int = 0
    # Zugriffe
    active_today: int = 0
    new_today: int = 0


class AdminAccessPoint(BaseModel):
    day: str
    count: int


class AdminCountryStat(BaseModel):
    country: str
    count: int


class AdminAccessStats(BaseModel):
    daily: list[AdminAccessPoint]        # tagesaktive Nutzer je Tag (letzte N Tage)
    countries: list[AdminCountryStat]    # Länderverteilung (heute aktive Nutzer)


class AdminReportOut(BaseModel):
    id: str
    reference: str
    reporter_id: str
    reporter_name: str
    reported_id: str
    reported_name: str
    reason: str
    created_at: datetime
    # Chat-Auszug zum Zeitpunkt der Meldung: [{"from": "reporter"|"reported",
    # "content": ..., "created_at": ...}]. Leer, wenn es keinen Chat gab.
    evidence: list[dict] = []


class AdminReportDecisionRequest(BaseModel):
    """Entscheidung über eine Meldung. Der Text geht wörtlich an den Melder,
    deshalb ist er Pflicht (Art. 16 Abs. 5 DSA)."""

    outcome: Literal["no_action", "action_taken"]
    decision_note: str = Field(min_length=3, max_length=500)


class AdminModerationRequest(BaseModel):
    """Begründung einer Maßnahme (Art. 17 DSA). Ohne Begründung keine Sperre."""

    reason: str = Field(min_length=3, max_length=500)


class PhotoModerationOut(BaseModel):
    id: str
    url: str
    status: str
    position: int
    user_id: str
    user_name: str
    user_email: str


# ---------------------------------------------------------------------------
# Online-Rücktrittsfunktion (§ 13a FAGG)
# ---------------------------------------------------------------------------


class WithdrawalRequest(BaseModel):
    """Rücktrittserklärung über die öffentliche Funktion.

    Bewusst niedrigschwellig: § 13a FAGG verlangt, dass der Rücktritt ohne
    unnötige Hürden erklärt werden kann. Pflicht sind deshalb nur Name und eine
    elektronische Adresse für die Bestätigung - die Bezeichnung des Vertrags
    darf auch ungenau sein, solange sich der Vorgang zuordnen lässt.
    """

    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    contract_reference: Optional[str] = Field(default=None, max_length=200)
    message: Optional[str] = Field(default=None, max_length=1000)
    # Der zweite, getrennte Schritt: erst nach dem Bestätigungsknopf wird
    # erklärt. Ein Formular allein ist noch keine Erklärung.
    confirmed: bool
    # Clientseitig einmal pro Formularaufruf erzeugt (UUID). Doppelte Klicks
    # auf "Widerruf bestätigen" senden denselben Wert erneut - der Server
    # erkennt daran den Zweitversuch und legt keine zweite Erklärung an.
    request_id: Optional[str] = Field(default=None, max_length=64)
    # Sprache der Formularseite, ueber die die Erklaerung kam (/widerruf.html
    # oder /en/widerruf.html). Der Ruecktritt steht ausdruecklich auch Leuten
    # ohne Konto offen - es gibt also kein Profil, aus dem sich die Sprache
    # ablesen liesse. Wer angemeldet ist, dessen Profilsprache geht vor.
    language: Optional[Language] = None

    _trim = field_validator("name", "contract_reference", "message", mode="before")(_strip)

    @field_validator("confirmed")
    @classmethod
    def _require_confirmation(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Bitte den Rücktritt im zweiten Schritt bestätigen.")
        return v


class WithdrawalAck(BaseModel):
    reference: str
    received_at: datetime
    declaration_text: str
    confirmation_sent: bool
    message: str
    status: str


class WithdrawalStatus(BaseModel):
    """Öffentlicher, serverseitig maßgeblicher Stichtag-Status.

    Das Frontend (statisches HTML ohne eigenen Server) fragt das ab, statt
    sich auf die Uhr im Browser zu verlassen - die lässt sich verstellen, die
    Serverzeit in Europe/Vienna ist die rechtlich maßgebliche."""

    legally_required: bool
    effective_date: str


class CancellationRequest(BaseModel):
    """Kündigung über den Kündigungsbutton (§ 312k Abs. 3 BGB).

    Abgefragt wird genau, was das Gesetz für die Bestätigungsseite vorsieht:
    Art der Kündigung (bei außerordentlicher mit Grund), Angaben zur
    Identifizierung, Bezeichnung des Vertrags, Zeitpunkt und eine
    elektronische Adresse für die Bestätigung. Mehr nicht - jede weitere
    Pflichtangabe wäre eine unzulässige Hürde.
    """

    kind: Literal["ordentlich", "ausserordentlich"] = "ordentlich"
    reason: Optional[str] = Field(default=None, max_length=1000)
    name: str = Field(min_length=1, max_length=120)
    email: EmailStr
    contract_reference: Optional[str] = Field(default=None, max_length=200)
    # Leer = zum nächstmöglichen Zeitpunkt (§ 312k Abs. 3 Nr. 4 BGB).
    requested_end: Optional[date] = None
    # Der Knopf "Jetzt kündigen" - erst er macht das Formular zur Erklärung.
    confirmed: bool
    request_id: Optional[str] = Field(default=None, max_length=64)
    language: Optional[Language] = None

    _trim = field_validator("name", "contract_reference", "reason", mode="before")(_strip)

    @field_validator("confirmed")
    @classmethod
    def _require_confirmation(cls, v: bool) -> bool:
        if not v:
            raise ValueError("Bitte mit „Jetzt kündigen“ bestätigen.")
        return v

    @model_validator(mode="after")
    def _grund_bei_ausserordentlich(self):
        if self.kind == "ausserordentlich" and not self.reason:
            raise ValueError("Bei einer außerordentlichen Kündigung bitte den Grund angeben.")
        return self


class CancellationAck(BaseModel):
    reference: str
    received_at: datetime
    declaration_text: str
    confirmation_sent: bool
    effective_at: Optional[datetime] = None
    message: str
    status: str


# ---------------------------------------------------------------------------
# Meldeverfahren nach Art. 16 DSA
# ---------------------------------------------------------------------------

#: Kategorien, bei denen Art. 16 Abs. 3 DSA die Angabe von Name und E-Mail
#: nicht verlangt (Straftaten nach Art. 3-7 der Richtlinie 2011/93/EU).
ANONYMOUS_NOTICE_CATEGORIES = {"csam"}


class NoticeRequest(BaseModel):
    """Meldung über das öffentliche Formular - auch ohne Konto möglich."""

    category: Literal[
        "csam", "minor", "trafficking", "threat", "sexual_content",
        "impersonation", "fraud", "hate", "ip_infringement",
        "data_protection", "other_illegal",
    ]
    # Art. 16 Abs. 2 lit. a - eine Begründung, die eine Prüfung erlaubt.
    # 30 Zeichen Untergrenze: "ist illegal" ist keine hinreichend präzise
    # Meldung und würde die Prüfung nur blockieren.
    explanation: str = Field(min_length=30, max_length=5000)
    # Art. 16 Abs. 2 lit. b - genaue Fundstelle.
    content_reference: str = Field(min_length=3, max_length=500)
    reporter_name: Optional[str] = Field(default=None, max_length=120)
    reporter_email: Optional[EmailStr] = None
    # Art. 16 Abs. 2 lit. d - Erklärung in gutem Glauben.
    good_faith: bool
    # Sprache der Formularseite (/meldung.html oder /en/meldung.html) - wie bei
    # WithdrawalRequest: melden kann jeder, auch ohne Konto.
    language: Optional[Language] = None

    _trim = field_validator(
        "explanation", "content_reference", "reporter_name", mode="before"
    )(_strip)

    @field_validator("good_faith")
    @classmethod
    def _require_good_faith(cls, v: bool) -> bool:
        if not v:
            raise ValueError(
                "Ohne die Erklärung, dass die Angaben nach bestem Wissen richtig "
                "und vollständig sind, können wir die Meldung nicht bearbeiten."
            )
        return v

    @model_validator(mode="after")
    def _require_contact_unless_exempt(self):
        """Kontaktangaben sind Pflicht - außer in den Fällen des Art. 16 Abs. 3.

        Ohne Adresse gibt es weder Empfangsbestätigung noch Entscheidung; der
        Melder soll das nicht versehentlich wählen. Bei Darstellungen sexuellen
        Kindesmissbrauchs verlangt der DSA die Identifizierung ausdrücklich
        nicht, dort bleibt das Feld frei.
        """
        if self.category in ANONYMOUS_NOTICE_CATEGORIES:
            return self
        if not self.reporter_name or not self.reporter_email:
            raise ValueError(
                "Für diese Kategorie brauchen wir Name und E-Mail-Adresse, damit "
                "wir dir den Eingang und die Entscheidung mitteilen können."
            )
        return self


class NoticeAck(BaseModel):
    reference: str
    created_at: datetime
    acknowledgement_sent: bool
    message: str


class AdminNoticeOut(BaseModel):
    id: str
    reference: str
    category: str
    explanation: str
    content_reference: str
    reporter_name: Optional[str] = None
    reporter_email: Optional[str] = None
    created_at: datetime
    decided_at: Optional[datetime] = None
    outcome: Optional[str] = None


class AdminNoticeDecisionRequest(BaseModel):
    """Entscheidung über eine Meldung samt Begründung (Art. 16 Abs. 5 DSA)."""

    outcome: Literal["action_taken", "no_action", "forwarded", "insufficient"]
    decision_reason: str = Field(min_length=10, max_length=5000)
    decision_automated: bool = False


# ---------------------------------------------------------------------------
# Meldungen aus Nutzersicht (Art. 16 Abs. 5 DSA)
# ---------------------------------------------------------------------------


class MyReportOut(BaseModel):
    """Eine eigene Meldung mit ihrem Stand.

    Bis 15.08.2026 versprach frontend/sicherheit.html eine Ansicht "Meine
    Meldungen" im Konto-Bereich, die es nicht gab: Der Melder erfuhr das
    Ergebnis nirgends. Dieses Schema ist die Grundlage dafür.
    """

    reference: str
    created_at: datetime
    reason: str
    status: Literal["open", "decided"]
    outcome: Optional[str] = None
    decision_note: Optional[str] = None
    decided_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Einwilligungen (Art. 7 DSGVO)
# ---------------------------------------------------------------------------


class ConsentOut(BaseModel):
    consent_type: str
    version: str
    granted_at: datetime
    revoked_at: Optional[datetime] = None
    active: bool


class ConsentRevokeRequest(BaseModel):
    consent_type: Literal["sensitive_data", "verification_media"]


class ConsentGrantRequest(BaseModel):
    """Widerruf einer Einwilligung rückgängig machen (erneut erteilen).
    Nur für dieselben Arten wie ConsentRevokeRequest - Art. 7 Abs. 3 DSGVO
    verlangt nur, dass der Widerruf nicht schwerer ist als die Erteilung,
    nicht, dass es überhaupt einen Weg zurück geben muss. Den bieten wir hier
    zusätzlich an, weil ein Widerruf von sensitive_data sonst dauerhaft ein
    leeres Deck bedeutet, ohne dass sich das Konto anders reparieren ließe."""

    consent_type: Literal["sensitive_data", "verification_media"]


class CheckoutRequest(BaseModel):
    """Vor dem Wechsel zur Stripe-Checkout-Seite eingeholte zwei getrennte,
    nicht vorangekreuzte Erklärungen. Beide müssen aktiv bestätigt werden -
    sonst kann kein Checkout gestartet werden. Absichtlich zwei eigene Felder
    statt einer gemeinsamen Checkbox: Die eine ist ein Verlangen (§ 10 FAGG),
    die andere eine Kenntnisnahme (§ 18 Abs. 1 Z 1 FAGG) - unterschiedliche
    Erklärungen, unterschiedliche Rechtsfolgen."""

    immediate_start: bool = Field(
        description=(
            "Ich stimme ausdrücklich zu, dass FLEXR bereits vor Ablauf der "
            "14-tägigen Rücktrittsfrist mit der Erbringung der "
            "kostenpflichtigen Dienstleistung beginnt."
        )
    )
    withdrawal_ack: bool = Field(
        description=(
            "Ich bestätige, dass ich zur Kenntnis genommen habe, dass mein "
            "Rücktrittsrecht nach vollständiger Vertragserfüllung durch "
            "FLEXR erlischt, wenn die gesetzlichen Voraussetzungen dafür "
            "erfüllt sind."
        )
    )

    @field_validator("immediate_start")
    @classmethod
    def _erklaerung_erforderlich(cls, v: bool) -> bool:
        if not v:
            raise ValueError(
                "Ohne diese Erklärung kann der kostenpflichtige Zugang nicht "
                "sofort beginnen."
            )
        return v

    @field_validator("withdrawal_ack")
    @classmethod
    def _kenntnisnahme_erforderlich(cls, v: bool) -> bool:
        if not v:
            raise ValueError(
                "Ohne diese Kenntnisnahme kann der Checkout nicht gestartet werden."
            )
        return v


class AdminPhotoRejectRequest(BaseModel):
    """Ablehnung eines Profilfotos mit Grund (Art. 17 DSA).

    Feste Gründe statt Freitext: Die Begründung soll konkret sein, ohne dass
    lose Notizen zu Personen entstehen. ``note`` ergänzt nur den Fall "other".
    """

    reason: Literal[
        "no_person", "not_account_holder", "multiple_people", "nudity",
        "violence", "minor", "contact_details", "third_party_rights",
        "unusable", "other",
    ]
    note: Optional[str] = Field(default=None, max_length=300)

    _trim = field_validator("note", mode="before")(_strip)
