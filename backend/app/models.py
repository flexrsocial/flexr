import enum
import uuid
from datetime import datetime, timedelta

from sqlalchemy import (
    Boolean,
    Column,
    Date,
    DateTime,
    Enum,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
    false,
)
from sqlalchemy.orm import relationship

from .age import age_on
from .config import settings
from .database import Base
from .timeutil import utcnow


def gen_uuid() -> str:
    return str(uuid.uuid4())


class Gender(str, enum.Enum):
    mann = "mann"
    frau = "frau"


class PhotoStatus(str, enum.Enum):
    pending = "pending"
    approved = "approved"
    rejected = "rejected"


class GymStatus(str, enum.Enum):
    approved = "approved"
    pending = "pending"    # von Nutzern vorgeschlagen, wartet auf Admin-Freigabe
    rejected = "rejected"


class ReportOutcome(str, enum.Enum):
    """Ergebnis einer Meldung, das dem Melder mitgeteilt wird (Art. 16 DSA)."""

    no_action = "no_action"      # geprüft, kein Verstoß festgestellt
    action_taken = "action_taken"  # Inhalt entfernt bzw. Konto gesperrt


class ModerationAction(str, enum.Enum):
    """Maßnahme gegen ein Konto - Grundlage der Begründung nach Art. 17 DSA."""

    mute = "mute"  # befristete Chat-Sperre
    ban = "ban"    # Kontosperre


class ModerationSource(str, enum.Enum):
    """Woher die Maßnahme kommt - Art. 17 Abs. 3 lit. b und c DSA verlangen die
    Angabe, ob eine Meldung zugrunde lag und ob dabei automatisiert erkannt
    wurde."""

    user_notice = "user_notice"        # Meldung eines Nutzers bzw. über das Formular
    own_initiative = "own_initiative"  # eigene Moderation ohne Meldung
    authority = "authority"            # behördliche Anordnung


class ModerationBasis(str, enum.Enum):
    """Rechtsgrund der Maßnahme - Art. 17 Abs. 3 lit. d und e DSA unterscheiden
    zwischen rechtswidrigem Inhalt (Gesetzesstelle) und Vertragsverstoß
    (konkrete Regel der Nutzungsrichtlinien)."""

    illegal_content = "illegal_content"  # Verstoß gegen geltendes Recht
    terms = "terms"                      # Verstoß gegen die Nutzungsrichtlinien


class PhotoRejectionReason(str, enum.Enum):
    """Feste Ablehnungsgründe für Profilfotos.

    Vorher wurde ein Foto kommentarlos abgelehnt - der Nutzer sah nur, dass es
    verschwunden war. Art. 17 DSA verlangt für jede Beschränkung
    nutzergenerierter Inhalte eine Begründung, die die tatsächlichen Umstände
    benennt. Eine feste Liste statt Freitext, damit die Begründung immer
    konkret ist und keine losen Notizen zu Personen entstehen.
    """

    no_person = "no_person"                  # keine Person erkennbar
    not_account_holder = "not_account_holder"  # zeigt offenkundig eine andere Person
    multiple_people = "multiple_people"      # mehrere Personen, Zuordnung unklar
    nudity = "nudity"                        # sexuell explizite Darstellung
    violence = "violence"                    # Gewalt- oder Hassdarstellung
    minor = "minor"                          # zeigt offenkundig eine minderjährige Person
    contact_details = "contact_details"      # Kontaktdaten/Links im Bild
    third_party_rights = "third_party_rights"  # fremdes Bildmaterial, Werbung
    unusable = "unusable"                    # unscharf, zu dunkel, Bildschirmfoto
    other = "other"                          # sonstiger Grund


class ConsentType(str, enum.Enum):
    """Einwilligungsarten, die getrennt nachgewiesen werden müssen.

    Ausdrücklich KEINE Einwilligung ist die Annahme der AGB - sie ist
    Vertragsschluss. Sie steht hier trotzdem, weil auch die akzeptierte
    Vertragsfassung nachweisbar sein muss (siehe legal.TERMS_VERSION).
    """

    sensitive_data = "sensitive_data"          # Art. 9 Abs. 2 lit. a DSGVO
    verification_media = "verification_media"  # Selfie + Ausweisaufnahme
    immediate_start = "immediate_start"        # § 10 FAGG, ausdrückliches Verlangen
    terms = "terms"                            # angenommene AGB-Fassung (kein Consent i.S.d. DSGVO)


class NoticeCategory(str, enum.Enum):
    """Meldekategorien des öffentlichen Verfahrens nach Art. 16 DSA."""

    csam = "csam"                          # Darstellung sexuellen Kindesmissbrauchs
    minor = "minor"                        # mutmaßlich minderjährige Person
    trafficking = "trafficking"            # Menschenhandel, sexuelle Ausbeutung
    threat = "threat"                      # Drohung, Gefahr für Leib und Leben
    sexual_content = "sexual_content"      # nicht einvernehmliche intime Aufnahmen
    impersonation = "impersonation"        # Identitätsmissbrauch, fremde Fotos
    fraud = "fraud"                        # Betrug, Erpressung, Scam
    hate = "hate"                          # Hass, Verhetzung, Diskriminierung
    ip_infringement = "ip_infringement"    # Urheber-/Kennzeichenrecht
    data_protection = "data_protection"    # Verstoß gegen Datenschutzrecht
    other_illegal = "other_illegal"        # sonstiger mutmaßlich rechtswidriger Inhalt


class NoticeOutcome(str, enum.Enum):
    """Ergebnis einer Meldung, das dem Melder mitgeteilt wird."""

    action_taken = "action_taken"    # Inhalt entfernt bzw. Konto beschränkt
    no_action = "no_action"          # geprüft, kein Verstoß festgestellt
    forwarded = "forwarded"          # an eine Behörde weitergegeben
    insufficient = "insufficient"    # Angaben reichen zur Prüfung nicht aus


class VerificationStatus(str, enum.Enum):
    """Zustände der Alters- und Identitätsprüfung (eine Prüfung, mehrere Schritte).

    Die Namen der Bestandswerte bleiben unverändert - sie stehen so im
    Postgres-Enum und in den ausgelieferten Apps. ``submitted`` ist der
    "pending_review"-Zustand, ``in_progress`` der Selfie-Schritt.
    """

    in_progress = "in_progress"            # Anweisung ausgegeben, Selfie noch nicht eingereicht
    id_required = "id_required"            # Selfies da, Lichtbildausweis fehlt noch
    reupload_required = "reupload_required"  # Admin fordert eine neue Aufnahme an
    submitted = "submitted"                # alles eingereicht, wartet auf manuelle Prüfung
    approved = "approved"
    rejected = "rejected"


# Schritte, in denen der Nutzer noch etwas beitragen muss
VERIFICATION_OPEN_STATES = (
    VerificationStatus.in_progress,
    VerificationStatus.id_required,
    VerificationStatus.reupload_required,
    VerificationStatus.submitted,
)


class VerificationDocumentType(str, enum.Enum):
    """Zugelassene amtliche Lichtbildausweise."""

    id_card = "id_card"            # Personalausweis
    passport = "passport"          # Reisepass
    drivers_license = "drivers_license"  # Führerschein


# Ausweise, bei denen die Rückseite für die Prüfung gebraucht wird.
#
# Seit 9.8.2026 ist die Liste leer: Foto, Geburtsdatum und Gültigkeit stehen bei
# allen drei zugelassenen Dokumenten auf der Vorder- bzw. Datenseite, und der
# Prüfer braucht für die Altersprüfung nichts von der Rückseite. Eine Aufnahme
# anzufordern, die niemand ansieht, wäre überschüssige Datenerhebung.
#
# Der Mechanismus bleibt: needs_back kommt weiter vom Server, Web und App
# richten sich danach - ein Dokumenttyp mit Rückseite ließe sich also ohne
# Client-Änderung wieder aufnehmen.
DOCUMENT_TYPES_WITH_BACK: tuple[VerificationDocumentType, ...] = ()


class VerificationReviewReason(str, enum.Enum):
    """Feste Prüfgründe für Ablehnung/Neu-Upload - bewusst eine kurze Liste
    statt Freitext, damit keine sensiblen Notizen zum Ausweis entstehen."""

    document_unreadable = "document_unreadable"        # Dokument unleserlich
    details_not_visible = "details_not_visible"        # notwendige Angaben nicht sichtbar
    person_mismatch = "person_mismatch"                # Person stimmt nicht überein
    dob_mismatch = "dob_mismatch"                      # DOB stimmt nicht überein
    underage = "underage"                              # unter 18
    document_unsuitable = "document_unsuitable"        # Dokument ungeeignet
    selfie_unusable = "selfie_unusable"                # Selfies nicht verwertbar
    other = "other"                                    # sonstiger Prüfgrund


# Legacy-Liste aus dem Prototyp - dient nur noch als Seed für die gyms-Tabelle
# (bestehende Profile referenzieren diese Namen). Die eigentliche Gym-Liste
# lebt in der Tabelle Gym (OSM-Import + freigegebene Nutzer-Vorschläge).
GYM_CHOICES = [
    "John Harris Fitness",
    "Holmes Place",
    "FitInn",
    "Clever Fit",
    "McFit",
    "Fitness First",
    "Kraftwerk Gym",
    "Iron Gym Wien",
    "USI Wien",
    "Anderes Studio",
]

# Karenz zwischen zwei Gym-Wechseln (siehe User.gym_changed_at). Der
# Suchumkreis wird ab der Adresse des eingetragenen Gyms berechnet
# (gym_geo.py) - ohne Karenz liesse sich der groessere, kostenpflichtige
# FLEXR-Premium-Radius umgehen, indem der Mittelpunkt per Gym-Wechsel
# einfach mitwandert statt fuer Premium zu zahlen.
GYM_CHANGE_COOLDOWN_DAYS = 90


def gym_label(name: str, street: str, house_number: str, plz: str, city: str) -> str:
    """Anzeigename inkl. Adresse, z. B. "FITINN — Johnstraße 65, 1150 Wien".

    Als freie Funktion statt nur als ``Gym.label``-Property, damit sie auch
    dort verwendbar ist, wo nur einzelne Spalten (nicht ein geladenes
    ``Gym``-Objekt) vorliegen - siehe gym_geo._approved_gym_rows(), die aus
    Cache-Gruenden gezielt Spalten statt ganzer Zeilen abfragt.
    """
    addr = f"{street} {house_number}".strip()
    place = f"{plz} {city}".strip()
    parts = [p for p in (addr, place) if p]
    return f"{name} — {', '.join(parts)}" if parts else name


def relabel_profiles(db, old_label: str, new_label: str) -> int:
    """Profile auf ein geaendertes Gym-Label umschreiben.

    User.gym haelt das volle Label, und Umkreissuche (gym_geo) wie
    Profilpruefung (routers/gyms.gym_exists_for_profile) vergleichen es
    zeichengenau mit Gym.label. Aendert sich Adresse, PLZ oder Ort eines
    Studios, fielen seine Mitglieder sonst stillschweigend aus der Suche.
    """
    if not old_label or old_label == new_label:
        return 0
    return (
        db.query(User)
        .filter(User.gym == old_label)
        .update({User.gym: new_label}, synchronize_session=False)
    )


def gym_profile_values(db, gym) -> set[str]:
    """Profilwerte (User.gym), die auf genau dieses Studio zeigen.

    Profile halten normalerweise das volle Label. Der blosse Name gilt als
    Profil-Gym ebenfalls (routers/gyms.gym_exists_for_profile), zaehlt hier
    aber nur, wenn kein anderes freigegebenes/offenes Studio so heisst - sonst
    traefe z. B. die Ablehnung eines vorgeschlagenen "McFit" alle Bestands-
    profile mit dem Legacy-Eintrag "McFit".
    """
    values = {gym.label}
    andere = (
        db.query(Gym.id)
        .filter(
            Gym.id != gym.id,
            Gym.name == gym.name,
            Gym.status.in_([GymStatus.approved, GymStatus.pending]),
        )
        .first()
    )
    if andere is None:
        values.add(gym.name)
    return values


def gym_members(db, gym) -> list["User"]:
    """Nicht geloeschte Konten, deren Profil-Gym dieses Studio ist - fuer die
    Mails bei Freigabe/Ablehnung und die Anzeige im Admin-Dashboard."""
    return (
        db.query(User)
        .filter(User.gym.in_(gym_profile_values(db, gym)), User.deleted_at.is_(None))
        .all()
    )


class Gym(Base):
    """Fitnessstudios in Österreich und Deutschland: Basisdaten aus OpenStreetMap (Name,
    Straße, Hausnummer, PLZ), ergänzt um Nutzer-Vorschläge, die nach
    Admin-Freigabe in die Auswahlliste aufgenommen werden."""

    __tablename__ = "gyms"

    id = Column(String, primary_key=True, default=gen_uuid)
    name = Column(String, nullable=False, index=True)
    street = Column(String, nullable=False, default="")
    house_number = Column(String, nullable=False, default="")
    plz = Column(String(5), nullable=False, default="", index=True)
    city = Column(String, nullable=False, default="")
    status = Column(Enum(GymStatus), nullable=False, default=GymStatus.pending)
    suggested_by = Column(
        String, ForeignKey("users.id", ondelete="SET NULL"), nullable=True
    )
    created_at = Column(DateTime, default=utcnow)

    @property
    def label(self) -> str:
        return gym_label(self.name, self.street, self.house_number, self.plz, self.city)

class User(Base):
    __tablename__ = "users"

    id = Column(String, primary_key=True, default=gen_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)

    name = Column(String, nullable=False)
    # Geburtsdatum statt festem Alter - das Alter wird daraus laufend berechnet
    # und bleibt so in allen Profilen automatisch aktuell.
    birthdate = Column(Date, nullable=False)
    # Adresse: city ist der amtliche Ortsname zur PLZ (app/data/plz_cities.json,
    # siehe geo.py) - keine feste Städteliste, ganz Österreich und
    # Deutschland sind abgedeckt (4- bzw. 5-stellige PLZ).
    plz = Column(String(5), nullable=False)
    city = Column(String, nullable=False)  # aus der PLZ abgeleiteter Ortsname
    gender = Column(Enum(Gender), nullable=False)
    interest = Column(Enum(Gender), nullable=False)  # sucht Mann oder Frau
    gym = Column(String, nullable=False)  # muss einer der GYM_CHOICES sein
    # Zeitpunkt des letzten tatsaechlichen Gym-Wechsels ueber /api/profiles/me
    # (siehe GYM_CHANGE_COOLDOWN_DAYS). NULL fuer Bestandskonten und fuer
    # Konten, die ihr Gym seit der Registrierung nie geaendert haben - die
    # Erstwahl bei der Registrierung zaehlt nicht als Wechsel.
    gym_changed_at = Column(DateTime, nullable=True)
    bio = Column(String(280), nullable=True)

    created_at = Column(DateTime, default=utcnow)

    # Rest des alten Probemonats. Seit der Umstellung auf FLEXR Premium
    # (10.09.2026) ist die Plattform dauerhaft kostenlos - es gibt keinen
    # Probemonat mehr und niemanden, der nach dessen Ablauf ausgesperrt wuerde.
    # Die Spalte bleibt nur stehen, damit die Tabelle nicht angefasst werden
    # muss; **ausgewertet wird sie nirgends**. Wer hier wieder etwas hineinliest,
    # baut die abgeschaffte Bezahlwand versehentlich neu auf.
    trial_ends_at = Column(DateTime, default=utcnow)

    # Stripe-Abo (Kauf im Browser). Fuer Kaeufe in den Apps gibt es einen
    # zweiten Weg, siehe StoreSubscription und store_premium_until darunter.
    is_subscribed = Column(Boolean, default=False)
    stripe_customer_id = Column(String, nullable=True)
    stripe_subscription_id = Column(String, nullable=True)
    # Zeitpunkt (Stripe "created") des juengsten angewandten Abo-Ereignisses.
    # Stripe stellt nicht in Reihenfolge zu - aeltere Ereignisse werden
    # verworfen (siehe routers/billing._subscription_event_applies).
    stripe_event_at = Column(DateTime, nullable=True)

    # Laufzeitende eines im App Store oder Play Store gekauften Abos.
    #
    # Bewusst als Spalte am Konto und nicht als Abfrage ueber
    # ``store_subscriptions``: ``is_premium`` wird bei jeder Profilausgabe
    # gelesen - im Deck also bis zu 50-mal pro Anfrage. Eine Unterabfrage je
    # Profil waere an dieser Stelle teuer und ueberraschend. Die Tabelle
    # bleibt der Nachweis, diese Spalte ist die schnelle Antwort; geschrieben
    # wird sie ausschliesslich von ``store_billing.apply_subscription()``.
    #
    # Warum ein Zeitpunkt und kein Ja/Nein: Ein Store-Abo endet nicht mit
    # einem Ereignis, sondern laeuft ab. Bleibt eine Benachrichtigung einmal
    # aus (Apple und Google stellen sie nicht garantiert zu), erlischt die
    # Berechtigung hier trotzdem von selbst, statt auf ewig offen zu stehen.
    store_premium_until = Column(DateTime, nullable=True)

    # Geschenktes Premium aus der Aktion "3 Monate Premium nach bestandener
    # Prüfung, erste 100 Konten" (seit 11.12.2026, app/promo.py). Läuft wie
    # ein Store-Abo einfach ab - ohne Kündigung, ohne Folgekosten. Der
    # Nachweis, wer es bekam (und damit die Zählung), steht in promo_grants.
    promo_premium_until = Column(DateTime, nullable=True)

    # Nachweis-Zeitstempel der ausdrücklichen Einwilligung nach Art. 9 Abs. 2
    # lit. a DSGVO zur Verarbeitung der aus gender/interest ableitbaren sexuellen
    # Orientierung. Die versionierte Fassung steht zusätzlich in ``consents``;
    # dieses Feld bleibt als schneller Zugriff und für Bestandskonten.
    sensitive_data_consent_at = Column(DateTime, nullable=False)

    # Frühere "Verzicht auf das Rücktrittsrecht"-Erklärung (§ 18 Abs. 1 Z 11
    # FAGG), die bei jeder Registrierung erzwungen wurde.
    #
    # Am 15.08.2026 aufgegeben: Bei der Registrierung entsteht überhaupt kein
    # entgeltlicher Vertrag - es wird kein Zahlungsmittel erhoben, und der
    # Probemonat wandelt sich nicht von selbst in ein Abo um (siehe
    # routers/billing.py). Ohne entgeltlichen Vertrag gibt es kein
    # Rücktrittsrecht, auf das man verzichten könnte; die Erklärung war
    # gegenstandslos und in ihrer Formulierung irreführend.
    #
    # Die Spalte bleibt für Bestandskonten erhalten, ist aber nullable und wird
    # bei neuen Registrierungen nicht mehr gesetzt.
    withdrawal_waiver_consent_at = Column(DateTime, nullable=True)

    is_banned = Column(Boolean, default=False, nullable=False)

    # Befristete Chat-Sperre ("Abmahnung"): der Nutzer kann sich weiter einloggen
    # und Chats lesen, aber bis zu diesem Zeitpunkt keine Nachrichten senden.
    # NULL = keine Sperre.
    messaging_muted_until = Column(DateTime, nullable=True)

    # Art. 17 DSA: Jede Beschränkung braucht eine Begründung für den Betroffenen.
    # Gilt für die letzte verhängte Maßnahme; wird beim Aufheben geleert.
    #
    # Bis 15.08.2026 bestand die Begründung aus einem einzigen Freitextfeld.
    # Art. 17 Abs. 3 DSA verlangt aber mehr als einen Satz: Umfang der Maßnahme,
    # die zugrunde liegenden Tatsachen, ob eine Meldung Anlass war, ob dabei
    # automatisiert erkannt wurde, und die konkrete Rechts- bzw. AGB-Grundlage.
    # Deshalb die zusätzlichen Felder - moderation_reason bleibt die
    # Zusammenfassung in einem Satz.
    moderation_action = Column(String(20), nullable=True)  # ModerationAction
    moderation_reason = Column(String(500), nullable=True)
    moderation_action_at = Column(DateTime, nullable=True)
    # Was genau beschränkt wurde ("Senden von Nachrichten", "gesamtes Konto").
    moderation_scope = Column(String(200), nullable=True)
    # Die tatsächlichen Umstände, auf die sich die Entscheidung stützt.
    moderation_facts = Column(String(1000), nullable=True)
    moderation_source = Column(String(20), nullable=True)   # ModerationSource
    # Ob bei der Erkennung ein automatisiertes Mittel beteiligt war. Bei FLEXR
    # sind das die Filter aus safety_checks.py - die Entscheidung selbst trifft
    # immer ein Mensch.
    moderation_automated = Column(Boolean, default=False, nullable=False)
    moderation_basis = Column(String(20), nullable=True)    # ModerationBasis
    # Fundstelle: Gesetzesstelle bei rechtswidrigem Inhalt, sonst der Abschnitt
    # der Nutzungsrichtlinien.
    moderation_basis_detail = Column(String(300), nullable=True)

    # Selbstlöschung: Konto wird sofort deaktiviert (Login gesperrt, unsichtbar),
    # nach 30 Tagen Karenz endgültig gelöscht (siehe Datenschutzerklärung Punkt 5).
    deleted_at = Column(DateTime, nullable=True)

    # Foto-Verifizierung (blauer Haken) - wird nach manueller Prüfung der
    # Verifizierungs-Selfies gegen die Profilfotos gesetzt.
    is_verified = Column(Boolean, default=False, nullable=False)

    # Prüfkonto für Google und Apple (appreview@flexr.social): Das Konto kann
    # die App vollständig benutzen, erscheint aber bei niemandem sonst - weder
    # im Deck noch unter "Wer dich geliket hat" noch in der Like-Erinnerung.
    # Echte Nutzer sollen nicht auf ein Konto wischen, hinter dem Prüfer
    # sitzen, und die Likes der Prüfer nicht als Interesse gemeldet bekommen.
    # Gesetzt wird es über scripts/activate_review_account.py, nicht über die
    # API. Bestehende Matches bleiben davon unberührt.
    hidden_from_others = Column(Boolean, default=False, nullable=False, server_default=false())

    # E-Mail-Bestätigung per Aktivierungslink. Steht vor der Alters- und
    # Identitätsprüfung: Ein Mensch soll keine Ausweisaufnahme begutachten,
    # solange nicht feststeht, dass die Adresse überhaupt dem Nutzer gehört -
    # und ein Tippfehler soll auffallen, solange der Nutzer noch weiß, was er
    # eingegeben hat ("Passwort vergessen" schickt an diese Adresse). Bestandskonten setzt
    # die Migration auf den Zeitpunkt der Umstellung.
    email_verified_at = Column(DateTime, nullable=True)

    # Zeitpunkt des letzten Passwortwechsels (Zuruecksetzen per Mail oder
    # Aendern im Konto). Zugriffstoken, die davor ausgestellt wurden, gelten
    # nicht mehr - wer ein Passwort zuruecksetzt, weil jemand anderes es
    # kennt, soll dessen offene Sitzungen damit gleich mit beenden.
    password_changed_at = Column(DateTime, nullable=True)

    # Kontobezogene Bremse gegen Passwort-Raten, zusaetzlich zur IP-Grenze
    # (10/Minute) - die haelt einen Angreifer mit vielen IPs nicht auf. Siehe
    # routers/auth.LOGIN_LOCKOUT_*.
    failed_login_attempts = Column(Integer, nullable=False, default=0, server_default="0")
    login_locked_until = Column(DateTime, nullable=True)

    # ---- Alters- und Identitätsprüfung (manuell, siehe VerificationRequest) ----
    # Muss dieses Konto die Prüfung durchlaufen, bevor es nutzbar wird? Neue
    # Registrierungen: ja. Bestandskonten werden von der Migration auf False
    # gesetzt und können vom Admin gezielt nachgefordert werden (siehe
    # POST /api/admin/users/{id}/require-verification).
    verification_required = Column(Boolean, default=True, nullable=False)
    # Wann die Prüfung (zuletzt) verlangt wurde. Bei neuen Registrierungen der
    # Zeitpunkt der Anmeldung, bei Bestandskonten der Zeitpunkt der Nachforderung
    # durch den Admin. Entscheidungen, die davor gefallen sind, blockieren einen
    # neu angeforderten Durchlauf nicht (siehe routers/verification.py).
    verification_required_at = Column(DateTime, nullable=True)
    # Zeitpunkt der Freischaltung. Solange NULL und verification_required True,
    # ist das Konto angelegt, aber nicht benutzbar (kein Deck, kein Chat, für
    # andere unsichtbar).
    activated_at = Column(DateTime, nullable=True)
    # Ergebnis der Altersprüfung. Wird ausschließlich serverseitig nach
    # Admin-Freigabe gesetzt - nie aus einem Client-Feld übernommen.
    age_verified = Column(Boolean, default=False, nullable=False)
    age_verified_at = Column(DateTime, nullable=True)
    # Wie geprüft wurde. Aktuell nur "manual_id": manuelle Sichtprüfung eines
    # vorgelegten Lichtbildausweises - ausdrücklich kein KYC-Verfahren.
    verification_method = Column(String(20), nullable=True)

    # Telefonprüfung (SMS-OTP): Nummer wird erst nach bestätigtem Code gesetzt.
    phone = Column(String, nullable=True)
    phone_verified_at = Column(DateTime, nullable=True)

    # Wird bei authentifizierten Requests (gedrosselt) aktualisiert - Basis für
    # die Online-Anzeige bei Matches.
    last_seen_at = Column(DateTime, nullable=True)

    # Wie last_seen_at, aber ausdrücklich OHNE die Hintergrundabfragen der
    # nativen Apps (die schicken X-Flexr-Background: 1, siehe security.py).
    # last_seen_at taugt deshalb nicht als Grundlage für die
    # Inaktivitäts-Erinnerung: der WorkManager-Poller frischt es alle paar
    # Stunden auf, ohne dass der Mensch die App je geöffnet hätte - die
    # "7 Tage ohne Login"-Mail wäre nie fällig geworden.
    last_active_at = Column(DateTime, nullable=True)

    # ---- Sprache ----
    # Bis zum 11.09.2026 lebte die Sprachwahl nur im Client (localStorage
    # `flexr_lang` im Web, LanguageStore in Android und iOS). Fuer die
    # Oberflaeche reicht das - der Server verschickt aber E-Mails, und die
    # entstehen ohne den Client: die Inaktivitaets-Erinnerung aus dem
    # Tagesjob, die Moderationsmitteilung aus dem Admin-Bereich, die
    # Zahlungsmail aus einem Stripe-Webhook. Damit die in der Sprache des
    # Empfaengers ankommen, muss sie am Nutzer stehen.
    #
    # "de" als server_default, nicht NULL: Bestandskonten haben nie eine
    # Sprache gemeldet, und Deutsch ist die Ausgangssprache (dieselbe Vorgabe
    # wie in frontend/i18n.js). Ein NULL haette jede Abfrage zu einem
    # `or "de"` gezwungen.
    language = Column(String(2), nullable=False, server_default="de", default="de")

    # ---- Benachrichtigungen (pro Thema getrennt nach Kanal schaltbar) ----
    # Voreinstellung an: es sind die drei Ereignisse, wegen derer jemand die
    # App überhaupt installiert. Abschalten geht im Profil unter
    # "Benachrichtigungen".
    notify_match_email = Column(Boolean, nullable=False, default=True)
    notify_match_push = Column(Boolean, nullable=False, default=True)
    notify_queue_email = Column(Boolean, nullable=False, default=True)
    notify_queue_push = Column(Boolean, nullable=False, default=True)
    notify_inactive_email = Column(Boolean, nullable=False, default=True)
    notify_inactive_push = Column(Boolean, nullable=False, default=True)
    notify_pending_likes_email = Column(Boolean, nullable=False, default=True)
    notify_pending_likes_push = Column(Boolean, nullable=False, default=True)

    # Radius der Umkreissuche. Mittelpunkt ist die Adresse des eingetragenen
    # Gyms (siehe gym_geo.py) - so tauchen auch Leute aus nahegelegenen
    # Studios auf, nicht nur die aus dem eigenen.
    search_radius_km = Column(Integer, nullable=False, default=20)

    # order_by ist Pflicht, nicht Kosmetik: Web und App nehmen photos[0] als
    # Hauptfoto (Karte, Avatar, Chat-Kopf). Ohne feste Sortierung liefert die
    # DB die Zeilen in beliebiger Reihenfolge - das Hauptfoto würde nach jedem
    # Schreibzugriff springen.
    photos = relationship(
        "Photo",
        back_populates="user",
        cascade="all, delete-orphan",
        order_by="(Photo.position, Photo.id)",
    )

    @property
    def age(self) -> int:
        return age_on(self.birthdate)

    @property
    def valid_photos(self) -> list["Photo"]:
        """Die Fotos, die zählen: alle außer abgelehnten. Deren Datei ist schon
        gelöscht, der Eintrag steht nur als Begründungsnachweis (Art. 17 DSA)."""
        return [p for p in self.photos if p.status != PhotoStatus.rejected]

    @property
    def is_account_activated(self) -> bool:
        """Konto freigeschaltet? Bestandskonten (verification_required False)
        sind es unverändert; neue Konten erst nach bestandener Prüfung."""
        return not self.verification_required or self.activated_at is not None

    @property
    def has_store_premium(self) -> bool:
        """Laeuft ein im App Store oder Play Store gekauftes Abo?

        Der Zeitpunkt in ``store_premium_until`` traegt die Antwort; hier wird
        nur gegen die Uhr geprueft. Apple und Google verlaengern jeweils kurz
        vor Ablauf - die Spalte steht also im Normalbetrieb immer ein Stueck in
        der Zukunft.
        """
        return (
            self.store_premium_until is not None
            and self.store_premium_until > utcnow()
        )

    @property
    def gym_change_locked_until(self) -> datetime | None:
        """Naechster erlaubter Gym-Wechsel - None, wenn gerade keine Sperre
        aktiv ist (noch nie gewechselt oder die Karenz ist abgelaufen).

        Wird auch in die Profilausgabe uebernommen, damit Web/Android/iOS das
        Gym-Feld waehrend der Karenz sperren und das Datum anzeigen koennen,
        statt den Nutzer erst beim Speichern mit einer Fehlermeldung zu
        ueberraschen.
        """
        if self.gym_changed_at is None:
            return None
        locked_until = self.gym_changed_at + timedelta(days=GYM_CHANGE_COOLDOWN_DAYS)
        return locked_until if locked_until > utcnow() else None

    @property
    def is_premium(self) -> bool:
        """Laeuft fuer dieses Konto ein FLEXR-Premium-Abo?

        Drei moegliche Quellen, die sich gegenseitig nicht ausschliessen:
        Stripe (Kauf im Browser), App Store und Play Store (Kauf in der App).
        Welche es ist, aendert an den Vorteilen nichts - deshalb faellt die
        Unterscheidung hier weg und lebt nur dort weiter, wo sie zaehlt:
        beim Kuendigen (jeder Weg wird dort gekuendigt, wo er gekauft wurde).

        Nur wahr, wenn Premium ueberhaupt scharf geschaltet ist: Solange der
        Schalter aus ist, hat *niemand* Premium - und braucht es auch nicht,
        weil dann fuer alle alles unbegrenzt ist. Sonst haetten Konten mit
        einem Abo ein Abzeichen und Vorteile, die die anderen mangels Grenzen
        gar nicht vermissen koennen.
        """
        if not settings.premium_enabled:
            return False
        return bool(self.is_subscribed) or self.has_store_premium or self.has_promo_premium

    @property
    def has_promo_premium(self) -> bool:
        """Läuft geschenktes Premium aus der Prüfungs-Aktion (app/promo.py)?"""
        return self.promo_premium_until is not None and self.promo_premium_until > utcnow()

    @property
    def is_messaging_muted(self) -> bool:
        return (
            self.messaging_muted_until is not None
            and self.messaging_muted_until > utcnow()
        )

    @property
    def phone_verified(self) -> bool:
        return self.phone_verified_at is not None

    @property
    def email_verified(self) -> bool:
        return self.email_verified_at is not None

    @property
    def is_online(self) -> bool:
        """Online = in den letzten 5 Minuten aktiv gewesen. Property statt
        Methode, damit Pydantic das Feld direkt in ProfileOut übernehmen kann."""
        return (
            self.last_seen_at is not None
            and utcnow() - self.last_seen_at < timedelta(minutes=5)
        )


# Wie viele Profilfotos ein Konto haben muss und haben darf.
#
# Die Untergrenze ist eine Produktentscheidung, keine Einstellung: Ein einzelnes
# Foto sagt zu wenig ueber eine Person und laesst sich zu leicht irgendwo
# abgreifen. Drei Aufnahmen sind die Mindestanforderung beim Anlegen eines
# Kontos - und weil ein danach geloeschtes Foto die Anforderung sonst sofort
# wieder aushebeln wuerde, gilt sie durchgehend fuer das Konto (siehe
# delete_photo und den Start der Verifizierung).
#
# Bestandskonten mit weniger Fotos bleiben nutzbar; sie stossen erst an die
# Grenze, wenn sie ein Foto loeschen oder die Pruefung starten wollen.
MIN_PHOTOS = 3
MAX_PHOTOS = 6


class Photo(Base):
    __tablename__ = "photos"

    id = Column(String, primary_key=True, default=gen_uuid)
    # index=True: jede Profilansicht, jeder Upload/Löschen-Check fragt nach
    # allen Fotos eines Nutzers (siehe routers/profiles.py) - ohne Index ein
    # Sequential Scan über die gesamte Tabelle bei jeder dieser Abfragen.
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    url = Column(Text, nullable=False)  # Objekt-Storage-URL, nicht Base64
    # Quadratisches Thumbnail (256px, clientseitig beim Upload erzeugt) für
    # kleine Avatare (Match-Liste, Chat-Header) - Fallback auf url wenn NULL.
    thumb_url = Column(Text, nullable=True)
    position = Column(Integer, default=0)  # 0-4, Reihenfolge
    status = Column(Enum(PhotoStatus), nullable=False, default=PhotoStatus.pending)

    # Art. 17 DSA: Auch die Ablehnung eines einzelnen Fotos ist eine
    # Beschränkung nutzergenerierten Inhalts und braucht eine Begründung.
    # Vorher verschwand ein abgelehntes Foto kommentarlos.
    rejection_reason = Column(String(40), nullable=True)  # PhotoRejectionReason
    rejection_note = Column(String(300), nullable=True)   # Ergänzung bei "other"
    rejected_at = Column(DateTime, nullable=True)

    user = relationship("User", back_populates="photos")


class Swipe(Base):
    __tablename__ = "swipes"
    __table_args__ = (UniqueConstraint("from_user_id", "to_user_id", name="uq_swipe_pair"),)

    id = Column(String, primary_key=True, default=gen_uuid)
    from_user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # index=True: der Unique-Constraint oben deckt Abfragen nach from_user_id
    # bereits ab (führende Spalte des zusammengesetzten Index), aber "wer hat
    # mich geliket" (routers/swipes.py:incoming_likes, email_jobs.py) filtert
    # nach to_user_id allein - ohne eigenen Index dort ein Sequential Scan.
    to_user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    action = Column(String, nullable=False)  # "like" | "pass"
    created_at = Column(DateTime, default=utcnow)
    # Gesetzt auf dem Like der anderen Person, wenn der Empfaenger das Match
    # aufloest (routers/matches.py:unmatch). Der Like bleibt fuer das Deck
    # und ein erneutes Match bestehen, zaehlt aber nicht mehr als offener
    # Like ("Jemand hat dich geliked", Like-Erinnerung) - sonst stand direkt
    # nach dem Aufloesen "1 Person hat dich geliked" da, und das war
    # erkennbar die gerade aufgeloeste.
    hidden_in_incoming = Column(Boolean, nullable=False, default=False, server_default=false())


class Match(Base):
    __tablename__ = "matches"
    __table_args__ = (UniqueConstraint("user_a_id", "user_b_id", name="uq_match_pair"),)

    id = Column(String, primary_key=True, default=gen_uuid)
    user_a_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    # index=True: routers/matches.py:get_matches filtert mit
    # or_(user_a_id == ..., user_b_id == ...) - ohne eigenen Index auf
    # user_b_id (der Unique-Constraint deckt nur user_a_id als führende
    # Spalte ab) erzwingt die OR-Hälfte einen Sequential Scan.
    user_b_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow)

    # "Chatverlauf leeren" wirkt nur für die leerende Seite: Nachrichten vor
    # diesem Zeitpunkt werden für den jeweiligen Nutzer ausgeblendet, für die
    # andere Seite bleibt der Verlauf erhalten.
    user_a_cleared_at = Column(DateTime, nullable=True)
    user_b_cleared_at = Column(DateTime, nullable=True)

    def cleared_at_for(self, user_id: str):
        return self.user_a_cleared_at if user_id == self.user_a_id else self.user_b_cleared_at

    def set_cleared_at(self, user_id: str, ts) -> None:
        if user_id == self.user_a_id:
            self.user_a_cleared_at = ts
        else:
            self.user_b_cleared_at = ts

    # "Chat löschen" (anders als "Match auflösen"): blendet die Unterhaltung
    # nur für die löschende Seite aus der Chats-Übersicht aus. Match, Swipe und
    # die Nachrichten selbst bleiben bestehen - für die andere Seite ändert
    # sich nichts. Schreibt eine neue Nachricht danach jemand (egal wer), taucht
    # der Chat für die löschende Seite automatisch wieder auf (siehe
    # ``in_chats`` in routers/matches.py), so wie man es von anderen Messengern
    # kennt.
    user_a_chat_deleted_at = Column(DateTime, nullable=True)
    user_b_chat_deleted_at = Column(DateTime, nullable=True)

    def chat_deleted_at_for(self, user_id: str):
        return self.user_a_chat_deleted_at if user_id == self.user_a_id else self.user_b_chat_deleted_at

    def set_chat_deleted_at(self, user_id: str, ts) -> None:
        if user_id == self.user_a_id:
            self.user_a_chat_deleted_at = ts
        else:
            self.user_b_chat_deleted_at = ts


class Message(Base):
    __tablename__ = "messages"

    id = Column(String, primary_key=True, default=gen_uuid)
    # Leer nur bei einer automatisch markierten Nachricht, deren Match aufgelöst
    # wurde, bevor die Moderation sie gesehen hat (routers/matches.unmatch). Sie
    # gehört zu keinem Chat mehr, niemand außer dem Adminportal sieht sie, und
    # sie verschwindet mit der Prüfung bzw. nach FLAGGED_MESSAGE_UNMATCHED_DAYS
    # (cleanup.purge_unmatched_flagged_messages).
    match_id = Column(String, ForeignKey("matches.id", ondelete="CASCADE"), nullable=True, index=True)
    sender_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    content = Column(String(2000), nullable=False)
    created_at = Column(DateTime, default=utcnow)
    read_at = Column(DateTime, nullable=True)

    # Automatische Sicherheitsprüfung: auffällige Nachrichten werden zugestellt,
    # aber fürs Admin-Review markiert (kein Auto-Block wegen False Positives).
    is_flagged = Column(Boolean, default=False, nullable=False)
    flag_reason = Column(String, nullable=True)

    # Chat-Schutzfunktion: content ist das Original (Absender + Admin sehen es),
    # display_content ist die für den Empfänger zensierte Fassung (Links/Kontakt-
    # daten ersetzt). was_censored = ob überhaupt etwas ersetzt wurde.
    display_content = Column(String(2000), nullable=True)
    was_censored = Column(Boolean, default=False, nullable=False)


class EmailVerification(Base):
    """Offene E-Mail-Bestätigung: Zufallstoken, nur als Hash gespeichert.

    Der Token steht im Aktivierungslink und ist damit nichts anderes als ein
    Passwort auf Zeit - er wird deshalb wie der SMS-Code behandelt und nie im
    Klartext abgelegt. Pro Konto gibt es höchstens einen offenen Vorgang; ein
    neuer Versand ersetzt den alten, damit ein abgefangener älterer Link nicht
    parallel gültig bleibt.
    """

    __tablename__ = "email_verifications"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    # Die Adresse wird mitgeführt: Ändert sie sich später, ist ein noch offener
    # Link für die alte Adresse wertlos und darf nicht mehr greifen.
    email = Column(String, nullable=False)
    token_hash = Column(String, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=utcnow)


class PasswordReset(Base):
    """Offenes Zuruecksetzen des Passworts: Zufallstoken, nur als Hash.

    Gleiches Muster wie EmailVerification - der Link ist ein Passwort auf
    Zeit. Kuerzere Laufzeit (siehe password_reset.TOKEN_TTL_MINUTES), weil er
    mehr kann als eine Adresse bestaetigen, und hoechstens ein offener Vorgang
    pro Konto.
    """

    __tablename__ = "password_resets"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String, nullable=False, index=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=utcnow)


class DeviceHandoff(Base):
    """Einmal-Link "am Handy weitermachen" (QR-Code im Pruefbildschirm).

    Wer sich am Rechner registriert, hat dort meist keine Kamera fuer das
    Selfie. Der QR-Code traegt einen Zufallstoken, der das Handy ohne
    Passworteingabe anmeldet - deshalb gleiche Sorgfalt wie beim
    Passwort-Reset: nur der Hash wird gespeichert, kurze Laufzeit
    (geraetewechsel.TOKEN_TTL_MINUTES), beim Einloesen geloescht, und nur
    fuer Konten, die noch in der Pruefung stecken.
    """

    __tablename__ = "device_handoffs"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    token_hash = Column(String, nullable=False, unique=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=utcnow)


class RestoreCredential(Base):
    """Restore Key der Android-App (Credential Manager, "Restore Credentials").

    Ein WebAuthn-Schluessel, den die App nach dem Anmelden still anlegt. Der
    private Teil bleibt auf dem Geraet und wandert beim Geraetewechsel mit
    (Geraet-zu-Geraet-Uebertragung oder Ende-zu-Ende-verschluesseltes
    Google-Backup); hier liegt nur der oeffentliche Schluessel. Damit meldet
    die App den Nutzer auf dem neuen Geraet ohne Passwort an - siehe
    restore_keys.py.

    Bewusst getrennt von Passkeys (die es bei FLEXR nicht gibt): Ein Restore
    Key ist kein sichtbares Anmeldeverfahren und wird ohne
    Nutzerbestaetigung (uv) eingeloest.
    """

    __tablename__ = "restore_credentials"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    #: WebAuthn-Credential-ID, base64url ohne Auffuellung.
    credential_id = Column(String, nullable=False, unique=True)
    #: Oeffentlicher Schluessel als COSE-Key, base64url.
    public_key = Column(Text, nullable=False)
    sign_count = Column(Integer, nullable=False, default=0)
    #: Geraete-ID (X-Device-Id) des Geraets, das den Schluessel angelegt hat -
    #: ein Geraet hat je Konto hoechstens einen.
    device_id = Column(String, nullable=True, index=True)
    created_at = Column(DateTime, default=utcnow, nullable=False)
    last_used_at = Column(DateTime, nullable=True)


class RestoreChallenge(Base):
    """Einmal-Challenge fuer Anlegen oder Einloesen eines Restore Keys.

    Kurz gueltig (restore_keys.CHALLENGE_TTL), beim Pruefen geloescht - eine
    abgefangene Antwort laesst sich dadurch nicht ein zweites Mal einloesen.
    """

    __tablename__ = "restore_challenges"

    id = Column(String, primary_key=True, default=gen_uuid)
    challenge = Column(String, nullable=False, unique=True)
    #: "register" oder "login"
    purpose = Column(String, nullable=False)
    #: Nur beim Anlegen: das Konto, fuer das der Schluessel entsteht.
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=True, index=True)
    expires_at = Column(DateTime, nullable=False)
    created_at = Column(DateTime, default=utcnow)


class UserDevice(Base):
    """Geräteprüfung: Client erzeugt eine zufällige Geräte-ID (localStorage) und
    sendet sie bei Registrierung/Login mit. Dient der Erkennung von
    Mehrfachkonten und blockiert Neuregistrierungen von Geräten gesperrter
    Nutzer (Ban-Evasion-Schutz, wie bei Tinder)."""

    __tablename__ = "user_devices"
    __table_args__ = (UniqueConstraint("user_id", "device_id", name="uq_user_device"),)

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    device_id = Column(String, nullable=False, index=True)
    user_agent = Column(String, nullable=True)
    first_seen = Column(DateTime, default=utcnow)
    last_seen = Column(DateTime, default=utcnow)


class Block(Base):
    __tablename__ = "blocks"
    __table_args__ = (UniqueConstraint("blocker_id", "blocked_id", name="uq_block_pair"),)

    id = Column(String, primary_key=True, default=gen_uuid)
    blocker_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    blocked_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    created_at = Column(DateTime, default=utcnow)


class Report(Base):
    __tablename__ = "reports"

    id = Column(String, primary_key=True, default=gen_uuid)
    reporter_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    reported_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    reason = Column(String(500), nullable=False)
    created_at = Column(DateTime, default=utcnow)
    # Vom Admin abgeschlossen - bleibt als Nachweis erhalten, verschwindet aber
    # aus der offenen Meldungsliste.
    dismissed_at = Column(DateTime, nullable=True)

    # Art. 16 Abs. 5 DSA: Der Melder muss die Entscheidung über seine Meldung
    # erfahren. outcome sagt, ob eingeschritten wurde, decision_note ist der
    # Text, den der Melder zu sehen bekommt.
    outcome = Column(String(20), nullable=True)  # None = offen, sonst ReportOutcome
    decision_note = Column(String(500), nullable=True)

    # Beweissicherung: Auszug aus dem Chat zwischen Melder und Gemeldetem zum
    # Zeitpunkt der Meldung (JSON-Liste, siehe routers/safety.py). Ohne ihn
    # konnte der Gemeldete - oder der Melder selbst - per "Match aufloesen" den
    # ganzen Verlauf loeschen, bevor die Moderation ihn je gesehen hat.
    # Wird REPORT_EVIDENCE_RETENTION_DAYS nach der Entscheidung geleert
    # (cleanup.purge_old_report_evidence).
    evidence = Column(Text, nullable=True)

    @property
    def reference(self) -> str:
        """Kurzes Aktenzeichen für die Empfangsbestätigung (Art. 16 Abs. 4)."""
        return self.id.replace("-", "")[:8].upper()


class VerificationRequest(Base):
    """Alters- und Identitätsprüfung in einem Vorgang.

    Schritt 1: Der Server gibt die Anweisung vor ("Schau direkt in die Kamera"),
    der Nutzer nimmt das Selfie live über die Kamera auf. Schritt 2: ein amtlicher
    Lichtbildausweis wird temporär hochgeladen. Ein Mensch vergleicht danach
    Profilfotos, Selfie und Ausweisfoto und prüft das Geburtsdatum - es findet
    keine automatisierte biometrische Auswertung statt.

    prompts/selfies/documents sind JSON-serialisiert. selfies und documents
    werden nach der Entscheidung geleert; die Objekte im Storage werden dabei
    gelöscht (siehe cleanup_pending).
    """

    __tablename__ = "verification_requests"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    status = Column(Enum(VerificationStatus), nullable=False, default=VerificationStatus.in_progress)
    prompts = Column(Text, nullable=False)   # JSON: ["Schau direkt in die Kamera"]
    selfies = Column(Text, nullable=True)    # JSON: [{"prompt": ..., "object_key": ...}]
    created_at = Column(DateTime, default=utcnow)
    decided_at = Column(DateTime, nullable=True)

    # ---- Ausweisschritt ----
    document_type = Column(String(20), nullable=True)  # VerificationDocumentType
    # JSON: [{"side": "front"|"back", "object_key": ...}] - Keys liegen im
    # privaten Prefix verification-documents/, nie unter der öffentlichen
    # Foto-Basis-URL.
    documents = Column(Text, nullable=True)
    submitted_at = Column(DateTime, nullable=True)  # vollständig eingereicht

    # ---- Prüfung ----
    reviewed_by = Column(
        String, ForeignKey("admin_users.id", ondelete="SET NULL"), nullable=True
    )
    review_reason = Column(String(40), nullable=True)  # VerificationReviewReason

    # True, wenn nach der Entscheidung noch Objekte im Storage liegen, weil das
    # Löschen fehlgeschlagen ist. Der Vorgang gilt dann NICHT als abgearbeitet;
    # app/cleanup.py wiederholt die Löschung.
    cleanup_pending = Column(Boolean, default=False, nullable=False)


class UnderageSignupAttempt(Base):
    """Registrierungsversuch mit einem Geburtsdatum unter 18.

    Bewusst datensparsam: nur die Geräte-ID (dieselbe zufällige ID wie bei der
    Geräteprüfung) und der Zeitpunkt. Kein Name, keine E-Mail, kein
    Geburtsdatum - für die Schutzwirkung reicht das Zählen der Versuche.

    Zweck: Ein einzelner Tippfehler soll sofort korrigierbar bleiben, das
    Durchprobieren des Altersfilters aber nicht. Ab dem zweiten Versuch
    innerhalb des Zeitfensters wird die Registrierung von diesem Gerät
    befristet gesperrt (siehe routers/auth.py).
    """

    __tablename__ = "underage_signup_attempts"

    id = Column(String, primary_key=True, default=gen_uuid)
    device_id = Column(String, nullable=False, index=True)
    created_at = Column(DateTime, default=utcnow, index=True)


class DailyAccess(Base):
    """Ein Eintrag pro Nutzer, Tag und Ländercode - Basis für die
    Zugriffsstatistik im Admin-Dashboard (tagesaktive Nutzer, Länderverteilung).
    Es wird bewusst KEINE IP-Adresse gespeichert, nur der grobe Ländercode aus
    der Geo-Zuordnung (bzw. der aus der PLZ abgeleitete Länderbezug "AT"/"DE")."""

    __tablename__ = "daily_access"
    __table_args__ = (
        UniqueConstraint("user_id", "day", "country", name="uq_daily_access"),
    )

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    day = Column(Date, nullable=False, index=True)
    country = Column(String(2), nullable=False, default="AT")


class Consent(Base):
    """Versionierter Einwilligungsnachweis (Art. 7 Abs. 1 DSGVO).

    Bisher gab es nur zwei Zeitstempel am Nutzer - ohne Fassung des Textes, zu
    dem eingewilligt wurde, und ohne Möglichkeit, einen Widerruf festzuhalten.
    Art. 7 Abs. 1 verlangt aber den Nachweis, *wozu* eingewilligt wurde, und
    Art. 7 Abs. 3, dass der Widerruf so einfach ist wie die Erteilung.

    Bewusst OHNE IP-Adresse: Für den Nachweis reicht, wer wann zu welcher
    Fassung eingewilligt hat. Eine IP wäre zusätzliche personenbezogene Daten
    ohne eigenen Zweck.
    """

    __tablename__ = "consents"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(
        String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    consent_type = Column(String(30), nullable=False)  # ConsentType
    # Fassung des Textes, zu dem eingewilligt wurde (siehe app/legal.py).
    version = Column(String(20), nullable=False)
    granted_at = Column(DateTime, nullable=False, default=utcnow)
    # Gesetzt, sobald widerrufen wurde. Der Datensatz bleibt als Nachweis
    # bestehen - gelöscht wird er erst mit dem Konto.
    revoked_at = Column(DateTime, nullable=True)

    @property
    def is_active(self) -> bool:
        return self.revoked_at is None


class CheckoutConsent(Base):
    """Die zwei getrennten Erklärungen beim kostenpflichtigen Checkout.

    Bewusst eine eigene Tabelle, nicht ``Consent``: ``Consent`` bildet
    widerrufbare DSGVO-Einwilligungen ab (Art. 9, Verifizierungsmedien). Die
    beiden Erklärungen hier sind etwas anderes - Wissenserklärungen zum
    Vertrag (§ 10, § 18 Abs. 1 Z 1 FAGG), die nicht "widerrufen" werden
    können, sondern rechtlich fortwirken, solange der Vertrag läuft. Deshalb
    getrennt gespeichert und direkt mit der Abo-ID verknüpfbar, sobald diese
    aus dem Stripe-Checkout zurückkommt (siehe routers/billing.py).
    """

    __tablename__ = "checkout_consents"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(
        String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    # Checkbox 1: "Ich stimme ausdrücklich zu, dass FLEXR bereits vor Ablauf
    # der 14-tägigen Rücktrittsfrist mit der Erbringung der kostenpflichtigen
    # Dienstleistung beginnt."
    immediate_start_version = Column(String(20), nullable=False)
    immediate_start_granted_at = Column(DateTime, nullable=False, default=utcnow)

    # Checkbox 2: "Ich bestätige, dass ich zur Kenntnis genommen habe, dass
    # mein Rücktrittsrecht nach vollständiger Vertragserfüllung durch FLEXR
    # erlischt, wenn die gesetzlichen Voraussetzungen dafür erfüllt sind."
    withdrawal_ack_version = Column(String(20), nullable=False)
    withdrawal_ack_granted_at = Column(DateTime, nullable=False, default=utcnow)

    # Erst nach dem Bezahlvorgang bekannt - vom Stripe-Webhook nachgetragen,
    # sobald checkout.session.completed die Abo-ID liefert (nullable bis dahin).
    stripe_subscription_id = Column(String, nullable=True, index=True)
    stripe_customer_id = Column(String, nullable=True)

    created_at = Column(DateTime, nullable=False, default=utcnow, index=True)


class EmailNotification(Base):
    """Idempotenz- und Versandnachweis fuer transaktionale E-Mails.

    Stripe stellt Webhooks mindestens einmal zu und wiederholt sie bei
    Zeitueberschreitungen. Ohne einen stabilen Schluessel bekaeme ein Nutzer
    dadurch dieselbe Zahlungs- oder Kuendigungsnachricht mehrfach. Der
    Schluessel ist ein SHA-256-Hash der fachlichen Ereignis-ID; Mailadresse,
    Nutzer-ID und Nachrichteninhalt werden nicht gespeichert.
    """

    __tablename__ = "email_notifications"

    id = Column(String, primary_key=True, default=gen_uuid)
    notification_key = Column(String(64), unique=True, nullable=False, index=True)
    kind = Column(String(50), nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    sent_at = Column(DateTime, nullable=True)


class NotificationTopic(str, enum.Enum):
    """Fachliche Anlässe, über die FLEXR von sich aus benachrichtigt."""

    new_match = "new_match"
    queue_waiting = "queue_waiting"
    inactivity = "inactivity"
    pending_likes = "pending_likes"


class PushNotification(Base):
    """Zustellfach für App-Benachrichtigungen.

    FLEXR hat bewusst kein FCM/APNs: die nativen Apps holen ihre
    Benachrichtigungen per WorkManager bzw. BGTaskScheduler ab und zeigen sie
    lokal an (dasselbe Muster wie NewMessageWorker für neue Nachrichten). Ob
    ein Anlass überhaupt zugestellt wird, entscheidet der Server anhand der
    notify_*_push-Schalter - so gilt dieselbe Einstellung für Android und iOS,
    ohne dass beide Clients die Regeln nachbauen müssen.

    dedupe_key verhindert, dass derselbe Anlass mehrfach im Fach landet
    (Match-Benachrichtigung bei doppeltem Swipe, täglich wiederkehrende Jobs).
    """

    __tablename__ = "push_notifications"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    topic = Column(Enum(NotificationTopic), nullable=False)
    title = Column(String(120), nullable=False)
    body = Column(String(300), nullable=False)
    # Ziel-Screen in der App ("matches", "swipe") - der Client entscheidet,
    # wohin der Tap führt, ohne den Text interpretieren zu müssen.
    target = Column(String(20), nullable=True)
    dedupe_key = Column(String(64), unique=True, nullable=False, index=True)
    created_at = Column(DateTime, nullable=False, default=utcnow, index=True)
    # Vom Client bestätigt, sobald die Systembenachrichtigung angezeigt wurde.
    delivered_at = Column(DateTime, nullable=True)


class WithdrawalDeclaration(Base):
    """Rücktrittserklärung über die Online-Rücktrittsfunktion (§ 13a FAGG).

    Ausdrücklich etwas anderes als "Abo kündigen": Die Kündigung beendet einen
    laufenden Vertrag zum Periodenende, der Rücktritt löst ihn binnen 14 Tagen
    rückwirkend auf. Beides muss getrennt erreichbar sein.

    Die Erklärung kann auch von jemandem kommen, der gerade nicht angemeldet
    ist - deshalb ist user_id optional und Name/E-Mail werden mitgeschrieben.
    Der Bestätigungstext wird vollständig gespeichert, weil § 13a Abs. 4 FAGG
    eine Bestätigung auf dauerhaftem Datenträger verlangt, die Inhalt, Datum
    und Uhrzeit der Erklärung wiedergibt.
    """

    __tablename__ = "withdrawal_declarations"

    id = Column(String, primary_key=True, default=gen_uuid)
    # Optional: Wer angemeldet erklärt, bekommt die Zuordnung geschenkt.
    # ondelete SET NULL, damit die Erklärung eine Kontolöschung überdauert -
    # sie ist der Nachweis, dass zurückgetreten wurde.
    user_id = Column(String, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)

    # Clientseitig erzeugte UUID, eindeutig - Grundlage der Idempotenz bei
    # Doppelklick/Doppel-Submit (siehe routers/withdrawal.py).
    request_id = Column(String(64), unique=True, nullable=True, index=True)

    name = Column(String(120), nullable=False)
    email = Column(String, nullable=False, index=True)
    # Freie Bezeichnung des Vertrags/Kontos, wie der Erklärende sie angibt
    # (E-Mail des Kontos, Rechnungsnummer, Stripe-Referenz).
    contract_reference = Column(String(200), nullable=True)
    # Optionale eigene Worte des Erklärenden.
    message = Column(String(1000), nullable=True)

    # Wortlaut der Erklärung, wie er dem Erklärenden angezeigt und bestätigt
    # wurde - nicht nachträglich rekonstruiert, sondern festgehalten.
    declaration_text = Column(Text, nullable=False)

    received_at = Column(DateTime, nullable=False, default=utcnow, index=True)
    # Dieselbe Sekunde noch einmal, nur in Europe/Vienna und als fertig
    # formatierte Zeichenkette - so, wie sie dem Erklärenden angezeigt und
    # per Mail bestätigt wird. Der maßgebliche Zeitpunkt bleibt received_at
    # (UTC); diese Spalte ist nur die menschenlesbare Lokalzeit dazu.
    received_at_vienna = Column(String(40), nullable=False)
    confirmation_sent_at = Column(DateTime, nullable=True)
    # "email" - weitere dauerhafte Datenträger sind derzeit nicht angebunden.
    confirmation_channel = Column(String(20), nullable=True)

    # Bearbeitungsstand: "eingegangen" -> "bestaetigt" (Mail raus) ->
    # "abgeschlossen" (Betreiber hat Rueckabwicklung/Storno dokumentiert).
    status = Column(String(30), nullable=False, default="eingegangen")

    # Bearbeitungsstand auf Betreiberseite (Rückabwicklung, Stripe-Storno).
    processed_at = Column(DateTime, nullable=True)
    processing_note = Column(String(500), nullable=True)
    # Gesetzt, sobald ein zugeordnetes Stripe-Abo automatisch an der
    # Verlaengerung gehindert wurde (siehe withdrawal.py).
    subscription_stopped_at = Column(DateTime, nullable=True)

    @property
    def reference(self) -> str:
        """Aktenzeichen für die Bestätigung, Form: W-XXXXXXXX."""
        return "W-" + self.id.replace("-", "")[:8].upper()


class CancellationDeclaration(Base):
    """Kündigung über den Kündigungsbutton (§ 312k BGB).

    Seit dem Start in Deutschland Pflicht: Wer Abos über eine Website
    abschließt, muss dort eine ständig verfügbare Schaltfläche "Verträge hier
    kündigen" anbieten, die ohne Anmeldung zu einer Bestätigungsseite führt.
    Die Kündigung gilt mit dem Zugang und muss unverzüglich mit Inhalt, Datum,
    Uhrzeit und dem Beendigungszeitpunkt bestätigt werden.

    Nicht dasselbe wie der Rücktritt (``WithdrawalDeclaration``): Die
    Kündigung beendet das Abo zum Ende der Abrechnungsperiode, der Rücktritt
    löst es binnen 14 Tagen rückwirkend auf.
    """

    __tablename__ = "cancellation_declarations"

    id = Column(String, primary_key=True, default=gen_uuid)
    # ondelete SET NULL: Die Erklärung ist Nachweis und überdauert das Konto.
    user_id = Column(String, ForeignKey("users.id", ondelete="SET NULL"), nullable=True)
    request_id = Column(String(64), unique=True, nullable=True, index=True)

    name = Column(String(120), nullable=False)
    email = Column(String, nullable=False, index=True)
    contract_reference = Column(String(200), nullable=True)
    # "ordentlich" oder "ausserordentlich" (§ 312k Abs. 3 Nr. 1 BGB); bei der
    # außerordentlichen Kündigung ist der Grund anzugeben.
    kind = Column(String(20), nullable=False, default="ordentlich")
    reason = Column(String(1000), nullable=True)
    # Gewünschter Beendigungszeitpunkt; leer = zum nächstmöglichen Zeitpunkt.
    requested_end = Column(Date, nullable=True)

    declaration_text = Column(Text, nullable=False)
    received_at = Column(DateTime, nullable=False, default=utcnow, index=True)
    received_at_local = Column(String(40), nullable=False)

    # Ende des bezahlten Zeitraums, wie Stripe es beim automatischen Kündigen
    # zurückmeldet. Leer, wenn kein Abo automatisch zugeordnet werden konnte.
    effective_at = Column(DateTime, nullable=True)
    subscription_cancelled_at = Column(DateTime, nullable=True)
    confirmation_sent_at = Column(DateTime, nullable=True)
    # "eingegangen" -> "bestaetigt" (Mail raus) -> "abgeschlossen" (Betreiber)
    status = Column(String(30), nullable=False, default="eingegangen")
    processed_at = Column(DateTime, nullable=True)
    processing_note = Column(String(500), nullable=True)

    @property
    def reference(self) -> str:
        """Aktenzeichen für die Bestätigung, Form: K-XXXXXXXX."""
        return "K-" + self.id.replace("-", "")[:8].upper()


class Notice(Base):
    """Meldung nach Art. 16 DSA über das öffentliche Formular.

    Getrennt von ``Report``: Eine Meldung nach Art. 16 muss *jeder* abgeben
    können - auch wer kein Konto hat und deshalb kein Profil "melden" kann.
    Report bleibt die Ein-Klick-Meldung aus der App heraus, Notice das
    förmliche Verfahren mit Begründung, Fundstelle und
    Gutgläubigkeitserklärung.

    Zur Anonymität: Art. 16 Abs. 3 DSA nimmt Meldungen zu Straftaten nach den
    Artikeln 3 bis 7 der Richtlinie 2011/93/EU (Darstellungen sexuellen
    Kindesmissbrauchs u. a.) von der Pflicht aus, Name und E-Mail anzugeben.
    Für diese Kategorien sind die Kontaktfelder deshalb optional.
    """

    __tablename__ = "notices"

    id = Column(String, primary_key=True, default=gen_uuid)
    category = Column(String(30), nullable=False)  # NoticeCategory

    # Art. 16 Abs. 2 lit. a: Begründung, warum der Inhalt rechtswidrig sein soll.
    explanation = Column(Text, nullable=False)
    # Art. 16 Abs. 2 lit. b: genaue elektronische Fundstelle - Profilname,
    # Konto-ID, Chatverlauf, Zeitpunkt.
    content_reference = Column(String(500), nullable=False)

    # Art. 16 Abs. 2 lit. c - bei den Ausnahmekategorien leer.
    reporter_name = Column(String(120), nullable=True)
    reporter_email = Column(String, nullable=True)
    # Art. 16 Abs. 2 lit. d: Erklärung in gutem Glauben.
    good_faith = Column(Boolean, nullable=False, default=False)

    # Sprache der Formularseite, ueber die gemeldet wurde. Melden kann jeder,
    # auch ohne Konto - es gibt also kein Profil, aus dem sich die Sprache
    # spaeter ablesen liesse. Die Entscheidung nach Art. 16 Abs. 5 kommt aber
    # erst Tage spaeter aus dem Admin-Bereich und soll denselben Melder in
    # derselben Sprache erreichen wie die Empfangsbestaetigung.
    language = Column(String(2), nullable=False, server_default="de", default="de")

    created_at = Column(DateTime, nullable=False, default=utcnow, index=True)
    # Art. 16 Abs. 4: unverzügliche Empfangsbestätigung.
    acknowledged_at = Column(DateTime, nullable=True)

    # Art. 16 Abs. 5 und 6: Entscheidung, ob automatisierte Mittel beteiligt
    # waren, und Begründung.
    decided_at = Column(DateTime, nullable=True)
    outcome = Column(String(20), nullable=True)  # NoticeOutcome
    decision_reason = Column(Text, nullable=True)
    decision_automated = Column(Boolean, default=False, nullable=False)

    @property
    def reference(self) -> str:
        """Aktenzeichen für die Empfangsbestätigung, Form: M-XXXXXXXX."""
        return "M-" + self.id.replace("-", "")[:8].upper()

    @property
    def allows_anonymous(self) -> bool:
        return self.category == NoticeCategory.csam.value


class AdminUser(Base):
    """Getrenntes Login-System für das Admin-Tool - unabhängig vom Dating-User-Modell,
    damit Admin-Zugänge kein vollständiges Dating-Profil (Alter/Gym/Consent etc.)
    durchlaufen müssen."""

    __tablename__ = "admin_users"

    id = Column(String, primary_key=True, default=gen_uuid)
    email = Column(String, unique=True, nullable=False, index=True)
    password_hash = Column(String, nullable=False)
    name = Column(String, nullable=False)
    totp_secret = Column(String, nullable=True)
    totp_enabled = Column(Boolean, nullable=False, default=False)
    # Konto-Sperre nach wiederholten Fehlversuchen (Passwort oder TOTP-Code) -
    # zusaetzlich zur IP-basierten Rate-Limitierung/Fail2ban, die einen
    # verteilten Angreifer (viele IPs) nicht bremst.
    failed_login_attempts = Column(Integer, nullable=False, default=0)
    locked_until = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=utcnow)


class StoreProvider(str, enum.Enum):
    """Wo ein Abo gekauft wurde. Stripe steht bewusst nicht dabei - dafuer gibt
    es die Spalten am Konto (``stripe_subscription_id``) und eine eigene,
    aeltere Vertragslogik."""

    apple = "apple"
    google = "google"


class StoreSubscription(Base):
    """Ein in einer App gekauftes FLEXR-Premium-Abo.

    Warum ueberhaupt getrennt von Stripe: Ein Store-Abo hat keinen Kunden bei
    uns, keine Rechnung von uns und keine Kuendigung durch uns. Apple und
    Google sind Haendler; wir erfahren vom Vertrag nur ueber einen signierten
    Beleg und danach ueber Benachrichtigungen. Das in die Stripe-Felder zu
    pressen haette dort Werte erzeugt, die kein Stripe-Aufruf je wiederfindet.

    Diese Tabelle ist der **Nachweis** (wer hat wann was gekauft, in welcher
    Umgebung, bis wann), ``users.store_premium_until`` die schnelle Antwort auf
    "darf dieses Konto gerade". Beide schreibt ausschliesslich
    ``store_billing.apply_subscription()``.

    Die Eindeutigkeit ueber (provider, external_id) ist keine Formalie: Sie
    verhindert, dass derselbe Kauf auf zwei Konten Premium erzeugt. Wer sich
    mit einer zweiten Adresse anmeldet und denselben Apple-Kauf noch einmal
    einreicht, laeuft hier auf - der Kauf wandert dann zum neuen Konto, statt
    sich zu vervielfaeltigen (siehe apply_subscription()).
    """

    __tablename__ = "store_subscriptions"
    __table_args__ = (
        UniqueConstraint("provider", "external_id", name="uq_store_subscription"),
    )

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(
        String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )

    provider = Column(Enum(StoreProvider), nullable=False)

    # Die Kennung, unter der der Store dieses Abo ueber seine ganze Laufzeit
    # fuehrt - bei Apple ``originalTransactionId`` (bleibt ueber alle
    # Verlaengerungen gleich), bei Google der ``purchaseToken`` der letzten
    # Kaufhandlung. Google gibt bei einem Wiederkauf einen neuen Token aus und
    # nennt im Beleg den vorherigen; ``apply_subscription()` schreibt die Zeile
    # dann fort, statt eine zweite anzulegen.
    external_id = Column(String, nullable=False)

    product_id = Column(String, nullable=False)

    # Wortlaut der Stores, absichtlich nicht auf ein eigenes Vokabular
    # abgebildet: Beim Nachsehen in der Datenbank soll dastehen, was der Store
    # gemeldet hat, nicht unsere Uebersetzung davon.
    status = Column(String(40), nullable=False)

    # Bis wann das Abo bezahlt ist. Massgeblich fuer die Berechtigung.
    expires_at = Column(DateTime, nullable=True)
    # Wann der Store die zuletzt angewandte Transaktion signiert hat (Apple:
    # ``signedDate``). Eine Meldung mit aelterer Signatur kommt verspaetet an
    # (Apple wiederholt fehlgeschlagene Zustellungen tagelang) und darf den
    # Stand nicht zuruecksetzen - siehe apply_subscription(). Google liefert
    # keinen solchen Zeitpunkt; dort fragt der Server ohnehin den aktuellen
    # Stand bei Google nach.
    store_signed_at = Column(DateTime, nullable=True)
    # Verlaengert es sich automatisch? Nur zur Anzeige und fuer die Frage, ob
    # eine Kuendigung schon vorgemerkt ist - die Berechtigung haengt allein an
    # expires_at.
    auto_renewing = Column(Boolean, nullable=False, default=True)

    # "Sandbox" oder "Production". Ein Sandbox-Kauf aus einem Testgeraet darf
    # in der Produktion kein Premium erzeugen - geprueft in apply_subscription().
    environment = Column(String(20), nullable=False, default="Production")

    created_at = Column(DateTime, nullable=False, default=utcnow)
    updated_at = Column(
        DateTime, nullable=False, default=utcnow, onupdate=utcnow
    )

    user = relationship("User")

    @property
    def is_active(self) -> bool:
        return self.expires_at is not None and self.expires_at > utcnow()


class PushToken(Base):
    """Geraetekennung fuer echte Push-Zustellung (FCM).

    Bis zum 17.09.2026 hatte FLEXR bewusst keinen Push-Kanal: Die Apps holten
    ihre Benachrichtigungen per Hintergrundabgleich ab (siehe
    ``PushNotification``). Das hat eine harte Grenze, die kein Wert und keine
    Einstellung verschiebt - WorkManager laesst fruehestens 15 Minuten zu, und
    Android schiebt den Lauf im Doze-Modus in die naechste Wartungsphase. Eine
    Chatnachricht kam dadurch erst ein bis zwei Stunden spaeter an, im
    schlimmsten Fall erst beim naechsten Oeffnen der App.

    Mit einem Token hier schickt der Server selbst - das Geraet wacht dafuer
    auch aus dem Doze auf.

    **Der Token ist zugleich der Schalter.** Wer Benachrichtigungen in der App
    abschaltet, loescht seinen Token; der Server hat dann niemanden, dem er
    zustellen koennte. Das ist bewusst so gebaut und nicht als zusaetzliches
    Flag am Konto: Zwei Quellen fuer dieselbe Frage laufen frueher oder spaeter
    auseinander, und die hier ist die einzige, die auch stimmt, wenn jemand die
    App loescht.

    ``token`` ist eindeutig ueber alle Konten: Dasselbe Geraet kann nach einem
    Kontowechsel denselben Token melden. Er **wandert** dann zum neuen Konto,
    statt doppelt zu existieren - sonst bekaeme der Vorbesitzer die
    Benachrichtigungen des neuen Nutzers auf sein Geraet.
    """

    __tablename__ = "push_tokens"
    __table_args__ = (UniqueConstraint("token", name="uq_push_token"),)

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(
        String, ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True
    )
    # "android", "ios" oder "web". Waehlt den Zustellweg (FCM, APNs, Web Push).
    platform = Column(String(10), nullable=False)
    # Bei "web" der Endpunkt des Push-Dienstes (eine URL). Die koennen laenger
    # werden als Geraetetokens, deshalb 1024.
    token = Column(String(1024), nullable=False)
    # Nur bei "web": die beiden Schluessel aus dem Browser-Abo (RFC 8291),
    # ohne die sich keine Nachricht fuer genau diesen Browser verschluesseln
    # laesst.
    web_p256dh = Column(String(128), nullable=True)
    web_auth = Column(String(64), nullable=True)
    created_at = Column(DateTime, nullable=False, default=utcnow)
    last_seen = Column(DateTime, nullable=False, default=utcnow)


class PromoGrant(Base):
    """Nachweis einer Premium-Schenkung aus einer Aktion (app/promo.py).

    Eigene Tabelle statt nur der Spalte am Konto: Die Zahl der vergebenen
    Plätze ("erste 100") muss stehen bleiben, auch wenn ein beschenktes Konto
    später gelöscht wird. Dann wird ``user_id`` leer (SET NULL) - übrig bleibt
    nur, dass ein Platz vergeben war, ohne Bezug zu einer Person.
    """
    __tablename__ = "promo_grants"

    id = Column(String, primary_key=True, default=gen_uuid)
    user_id = Column(String, ForeignKey("users.id", ondelete="SET NULL"), nullable=True, index=True)
    campaign = Column(String(40), nullable=False, index=True)
    granted_at = Column(DateTime, nullable=False, default=utcnow)
    premium_until = Column(DateTime, nullable=False)

