import logging
from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, Request, Response, status
from sqlalchemy.orm import Session
from starlette.concurrency import run_in_threadpool

from .. import clients, legal, mailer, premium, promo
from ..config import settings
from ..database import get_db
from ..email_notifications import send_once
from ..models import CheckoutConsent, User
from ..schemas import CheckoutRequest, MembershipStatus, PromoStatus
from ..security import get_current_user
from ..stripe_client import construct_webhook_event, create_checkout_session, create_portal_session

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/billing", tags=["billing"])

# Abostatus, die weiterhin Zugang bedeuten.
#
# "past_due" steht hier bewusst mit drin: Stripe wiederholt eine
# fehlgeschlagene Abbuchung ueber mehrere Tage. Wer waehrend dieser Zeit
# ausgesperrt wird, steht ohne eigenes Zutun vor einer verschlossenen App,
# obwohl die Zahlung noch zustande kommen kann. Bleibt sie endgueltig aus,
# beendet Stripe das Abo und schickt customer.subscription.deleted - erst das
# entzieht den Zugang.
ENTITLING_SUBSCRIPTION_STATUS = {"active", "trialing", "past_due"}


@router.get("/promo", response_model=PromoStatus)
def promo_status(response: Response, db: Session = Depends(get_db)):
    """Restplätze der Premium-Aktion, ohne Anmeldung (Siegel mit Livezähler).

    Kurz cachebar: Der Zähler fragt jede Minute neu, und ohne Konto gibt es
    hier nichts Persönliches. Läuft die Aktion nicht (Premium aus, alle Plätze
    weg oder ``PROMO_PREMIUM_SLOTS=0``), ist ``active`` falsch und die Seiten
    blenden das Siegel aus.
    """
    response.headers["Cache-Control"] = "public, max-age=30"
    total = max(0, settings.promo_premium_slots)
    left = promo.slots_left(db)
    return PromoStatus(
        active=bool(settings.premium_enabled) and left > 0,
        slots_total=total,
        slots_left=left,
        months=settings.promo_premium_months,
    )


@router.get("/status", response_model=MembershipStatus)
def membership_status(
    request: Request,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Was dieses Konto darf, samt Restkontingenten.

    Die Clients fragen das beim Start und nach jedem Like/Chat neu ab, statt
    selbst mitzuzaehlen - der Server ist ohnehin die Instanz, die die Grenze
    durchsetzt, und zwei Zaehler laufen frueher oder spaeter auseinander.

    Die Antwort haengt seit dem Scharfschalten von Premium **auch vom Client
    ab**: In den Apps aus App Store und Play Store gibt es nichts zu kaufen
    (siehe ``clients.py``). Was das Konto darf, bleibt davon unberuehrt - nur
    was der Client davon anbieten darf, unterscheidet sich.
    """
    # Genau ein Kaufweg je Client: Stripe im Browser, der jeweilige Store in
    # der App. Beide falsch, solange Premium aus ist - oder, fuer die Apps,
    # solange keine Produktkennung eingetragen ist.
    im_browser = not clients.is_store_app(request)
    verkauf_erlaubt = settings.premium_enabled and im_browser
    store_produkt = clients.store_product_id(request) if settings.premium_enabled else None
    return MembershipStatus(
        is_premium=current_user.is_premium,
        promo_premium_until=current_user.promo_premium_until if current_user.has_promo_premium else None,
        premium_enabled=verkauf_erlaubt,
        limits_active=settings.premium_enabled,
        checkout_available=verkauf_erlaubt,
        store_purchase_available=store_produkt is not None,
        store_product_id=store_produkt,
        beta_active=settings.beta_active,
        has_stripe_subscription=bool(current_user.is_subscribed),
        price_cents=settings.premium_price_cents,
        currency=settings.premium_currency,
        free_daily_likes=settings.free_daily_likes,
        free_open_chats=settings.free_open_chats,
        free_max_radius_km=settings.free_max_radius_km,
        max_radius_km=premium.max_radius_km(current_user),
        radius_boost_last_day=premium.radius_boost_last_day(current_user),
        radius_free_for_all=premium.radius_free_for_all(current_user),
        likes_remaining=premium.likes_remaining(db, current_user),
        open_chats_remaining=premium.open_chats_remaining(db, current_user),
        next_like_at=premium.next_like_at(db, current_user),
        # Altfelder fuer Clients vor 2.6.0 - siehe MembershipStatus.
        is_subscribed=bool(current_user.is_subscribed),
        trial_ends_at=current_user.trial_ends_at,
        is_active=True,
        billing_enabled=verkauf_erlaubt,
    )


@router.post("/checkout")
def create_checkout(
    request: Request,
    payload: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    # Solange Premium nicht scharf geschaltet ist, gibt es nichts zu kaufen:
    # Dann ist fuer alle alles unbegrenzt, ein Abo brächte also keine einzige
    # zusaetzliche Funktion. Die Clients bieten den Abschluss dann gar nicht
    # erst an; wer den Endpunkt trotzdem erreicht (alter Client, offener Tab,
    # direkter Aufruf), soll keinen Vertrag ueber eine Leistung schliessen, die
    # er ohnehin hat. Der Ablehnung geht bewusst jede Consent-Buchung voraus:
    # ohne Vertrag ist auch nichts zu erklaeren.
    # 409 statt 404 - den Endpunkt gibt es, nur der Zustand passt nicht.
    if not settings.premium_enabled:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "FLEXR ist derzeit für alle unbegrenzt nutzbar - "
            "FLEXR Premium ist noch nicht bestellbar.",
        )

    # Aus einer App heraus wird hier nichts verkauft. Die Apps zeigen den
    # Abschluss ohnehin nicht an (``membership_status()`` meldet ihnen
    # ``checkout_available=false``); diese Pruefung faengt den Fall ab, dass
    # jemand den Endpunkt aus einer App heraus direkt aufruft. Auch der
    # Fehlertext nennt bewusst **nicht**, wo sonst abgeschlossen werden kann:
    # Eine solche Weiterleitung ist nach App Review Guideline 3.1.1 genau das,
    # was der Knopf auch waere (siehe ``clients.py``).
    if clients.is_store_app(request):
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "FLEXR Premium kann in dieser App nicht abgeschlossen werden.",
        )

    # Doppelabschluss verhindern. Stripe wuerde anstandslos ein zweites Abo
    # anlegen und zweimal abbuchen; der Nutzer haette davon nichts.
    # Seit 28.12.2026 zaehlt auch ein laufendes Abo aus App Store oder Play
    # Store: Wer in der App gekauft hat, konnte im Browser ein zweites Mal
    # abschliessen und zahlte dann doppelt.
    if current_user.is_subscribed or current_user.has_store_premium:
        raise HTTPException(
            status.HTTP_409_CONFLICT,
            "Für dieses Konto läuft bereits FLEXR Premium.",
        )

    # Beide Erklaerungen sind per Validator schon auf True geprueft - ohne sie
    # kommt die Anfrage gar nicht bis hierher (422). Der massgebliche
    # Nachweis ist dieser CheckoutConsent-Datensatz - er bekommt die Abo-ID
    # nachgetragen, sobald Stripe sie liefert (siehe handle_stripe_event()).
    # Bewusst KEIN zusaetzlicher Eintrag in der widerrufbaren Consent-Tabelle:
    # ein "Widerruf" haette dort ohnehin keine Wirkung gehabt (§ 10/§ 18 Abs.
    # 1 Z 1 FAGG-Erklaerungen wirken fort, solange der Vertrag laeuft), zeigte
    # Nutzern aber einen Widerrufen-Knopf, der nichts auslöste.
    checkout_consent = CheckoutConsent(
        user_id=current_user.id,
        immediate_start_version=legal.WITHDRAWAL_VERSION,
        withdrawal_ack_version=legal.WITHDRAWAL_ACK_VERSION,
    )
    db.add(checkout_consent)
    db.commit()

    # Faellt Stripe aus oder stimmen die Zugangsdaten nicht, darf das nicht als
    # nackter 500 herauskommen: Die CORS-Header der Anwendung haengen an der
    # Middleware und fehlen bei einer unbehandelten Ausnahme - im Browser kam
    # deshalb nur "Failed to fetch" an, ohne jeden Hinweis, was zu tun ist.
    # Der Nutzer hat gerade zwei rechtlich erhebliche Erklaerungen abgegeben
    # und soll erfahren, dass es an uns liegt und er es erneut versuchen kann.
    try:
        url = create_checkout_session(
            current_user.email, current_user.id, current_user.language)
    except Exception:  # noqa: BLE001 - jede Stoerung soll dieselbe Antwort geben
        logger.exception("Stripe-Checkout fehlgeschlagen (user=%s)", current_user.id)
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY,
            "Die Zahlung kann gerade nicht gestartet werden. Bitte versuch es "
            "in ein paar Minuten noch einmal - es wurde nichts abgebucht.",
        )
    return {"checkout_url": url}


@router.post("/portal")
def create_portal(current_user: User = Depends(get_current_user)):
    """Self-Service-Verwaltung/Kündigung des Abos über Stripes Billing Portal.

    Bleibt auch bei ausgeschaltetem Premium erreichbar - gerade dann: Wer noch
    ein Abo aus der Zeit der alten Mitgliedsgebuehr hat, muss es kuendigen
    koennen, ohne auf irgendetwas zu warten.

    Bewusst **nicht** fuer Apps gesperrt, anders als der Checkout darueber: Das
    Portal verkauft nichts. Seine Stripe-Konfiguration erlaubt Kuendigung und
    Zahlungsmittelwechsel, aber keinen Tarifwechsel (``subscription_update``
    ist aus) - es ist damit reine Vertragsverwaltung, und die einem
    App-Nutzer zu verweigern, hiesse ihm die Kuendigung zu erschweren, die
    Punkt 11 der AGB und § 13a FAGG ihm gerade leicht machen sollen. Zu sehen
    bekommt den Zugang ohnehin nur, wer bereits ein Abo hat.
    """
    if not current_user.stripe_customer_id:
        raise HTTPException(400, "Noch kein Abo abgeschlossen.")
    try:
        url = create_portal_session(
            current_user.stripe_customer_id, current_user.language)
    except Exception:  # noqa: BLE001 - siehe create_checkout()
        logger.exception("Stripe-Portal fehlgeschlagen (user=%s)", current_user.id)
        raise HTTPException(
            status.HTTP_502_BAD_GATEWAY,
            "Die Abo-Verwaltung ist gerade nicht erreichbar. Bitte versuch es "
            "in ein paar Minuten noch einmal.",
        )
    return {"portal_url": url}


def _user_for_subscription_event(db: Session, obj: dict):
    """Ordnet ein Abo-Ereignis einem Nutzer zu.

    Abo-Ereignisse tragen kein ``client_reference_id`` - das gibt es nur an der
    Checkout-Session. Zugeordnet wird deshalb ueber die Abo-ID und, solange die
    noch nicht gespeichert ist, ersatzweise ueber die Kunden-ID.
    """
    subscription_id = obj.get("id")
    customer_id = obj.get("customer")

    user = None
    if subscription_id:
        user = db.query(User).filter(User.stripe_subscription_id == subscription_id).first()
    if user is None and customer_id:
        user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
    return user


def _event_time(event: dict) -> datetime | None:
    created = event.get("created")
    if not isinstance(created, (int, float)):
        return None
    return datetime.fromtimestamp(created, tz=timezone.utc).replace(tzinfo=None)


def _subscription_event_applies(user: User, event: dict, obj: dict) -> bool:
    """Darf dieses Abo-Ereignis den Abostatus des Nutzers noch aendern?

    Zwei Faelle werden verworfen:

    * **Veraltet:** Stripe stellt nicht in Reihenfolge zu. Ein "updated"
      (active), das nach dem "deleted" desselben Abos eintrifft, oeffnete
      Premium sonst wieder - dauerhaft und kostenlos.
    * **Fremdes, altes Abo:** Die Zuordnung faellt auf die Kunden-ID zurueck.
      Das Ende eines frueheren Abos (Kuendigung, dann neu abgeschlossen) traf
      damit das laufende neue und entzog den bezahlten Zugang. Ein anderes
      Abo darf den Status nur noch *uebernehmen*, wenn es berechtigt (etwa
      ein neu abgeschlossenes), nie beenden.
    """
    sub_id = obj.get("id")
    berechtigt = obj.get("status") in ENTITLING_SUBSCRIPTION_STATUS
    if (
        user.stripe_subscription_id
        and sub_id
        and sub_id != user.stripe_subscription_id
        and not berechtigt
    ):
        logger.info("Stripe: Ereignis eines frueheren Abos ignoriert (%s)", sub_id)
        return False
    when = _event_time(event)
    if when is not None and user.stripe_event_at is not None and when < user.stripe_event_at:
        logger.info("Stripe: veraltetes Ereignis %s ignoriert", event.get("id"))
        return False
    if when is not None:
        user.stripe_event_at = when
    return True


def _user_for_invoice_event(db: Session, obj: dict):
    """Ordnet eine Rechnung ueber Abo- oder Kunden-ID einem Nutzer zu."""
    subscription_id = obj.get("subscription")
    customer_id = obj.get("customer")

    user = None
    if subscription_id:
        user = db.query(User).filter(User.stripe_subscription_id == subscription_id).first()
    if user is None and customer_id:
        user = db.query(User).filter(User.stripe_customer_id == customer_id).first()
    return user


def _deliver_or_retry(
    db: Session,
    notification_key: str,
    kind: str,
    sender,
) -> None:
    sent = send_once(db, notification_key, kind, sender)
    if mailer.email_configured() and not sent:
        # FastAPI antwortet dadurch mit 500; Stripe wiederholt den Webhook.
        raise RuntimeError(f"Transaktionale E-Mail fehlgeschlagen: {kind}")


def _event_object_key(event: dict, obj: dict, kind: str) -> str:
    stable_id = obj.get("id") or event.get("id")
    if not stable_id:
        # Nur Test-/Entwicklungsereignisse haben gelegentlich keine IDs.
        stable_id = f"{obj.get('customer', 'unknown')}:{obj.get('subscription', 'unknown')}"
    return f"stripe:{kind}:{stable_id}"


def handle_stripe_event(event: dict, db: Session) -> None:
    """Traegt ein Stripe-Ereignis in den Abostatus des Nutzers ein.

    Ausgelagert aus dem Endpunkt, damit der Ablauf ohne Signaturpruefung
    testbar ist - dieselbe Trennung wie bei ``trial_end_timestamp``.

    Stripe stellt Ereignisse nicht garantiert in der Reihenfolge ihres
    Entstehens zu - Abo-Ereignisse laufen deshalb durch
    ``_subscription_event_applies`` (Zeitstempel und Abo-ID).
    """
    event_type = event["type"]
    obj = event["data"]["object"]

    if event_type == "checkout.session.completed":
        user = db.query(User).filter(User.id == obj.get("client_reference_id")).first()
        if user:
            subscription_id = obj.get("subscription")
            # Stripe wiederholt den Webhook tagelang, wenn wir mit einem Fehler
            # antworten - etwa weil die Bestaetigungsmail nicht hinausging. Ist
            # inzwischen ein juengeres Abo-Ereignis angewandt (Ruecktritt,
            # Kuendigung, neues Abo), darf diese alte Meldung den Status nicht
            # mehr anfassen: Bis zum 28.12.2026 schaltete sie Premium nach dem
            # Ende des Abos wieder frei, dauerhaft und unbezahlt.
            when = _event_time(event)
            veraltet = (
                when is not None
                and user.stripe_event_at is not None
                and when < user.stripe_event_at
            )
            if veraltet:
                logger.info("Stripe: veralteter Checkout-Abschluss %s", event.get("id"))
            else:
                user.is_subscribed = True
                user.stripe_customer_id = obj.get("customer")
                user.stripe_subscription_id = subscription_id
                if when is not None:
                    user.stripe_event_at = when

            # Die juengste noch unverknuepfte Checkout-Erklaerung dieses
            # Nutzers bekommt jetzt die Abo-ID nachgetragen - vorher konnte
            # sie nicht bekannt sein, es gab ja noch kein Abo. Nur einmal je
            # Abo: Eine Wiederholung traefe sonst eine Erklaerung aus einem
            # frueher abgebrochenen Checkout und verfaelschte den Nachweis.
            schon_verknuepft = subscription_id is not None and (
                db.query(CheckoutConsent.id)
                .filter(
                    CheckoutConsent.user_id == user.id,
                    CheckoutConsent.stripe_subscription_id == subscription_id,
                )
                .first()
                is not None
            )
            offene_erklaerung = None if schon_verknuepft else (
                db.query(CheckoutConsent)
                .filter(
                    CheckoutConsent.user_id == user.id,
                    CheckoutConsent.stripe_subscription_id.is_(None),
                )
                .order_by(CheckoutConsent.created_at.desc())
                .first()
            )
            if offene_erklaerung:
                offene_erklaerung.stripe_subscription_id = obj.get("subscription")
                offene_erklaerung.stripe_customer_id = obj.get("customer")

            db.commit()
            # Vertragsbestätigung auf dauerhaftem Datenträger (Art. 246a § 4
            # Abs. 3 EGBGB-Wertung / vergleichbare österreichische Pflicht).
            # Fehlschlagen darf das nicht den Abo-Status verhindern - deshalb
            # erst nach dem commit() und ohne den Rückgabewert zu prüfen.
            _deliver_or_retry(
                db,
                f"stripe:subscription-confirmation:{subscription_id or obj.get('id')}",
                "subscription_confirmation",
                lambda: mailer.send_subscription_confirmation(user.email, user.name, user.language),
            )
        return

    if event_type in ("customer.subscription.created", "customer.subscription.updated"):
        user = _user_for_subscription_event(db, obj)
        if user and _subscription_event_applies(user, event, obj):
            # Die Abo-ID nachtragen, falls die Checkout-Session sie nicht
            # geliefert hat - sonst greift die Zuordnung beim naechsten
            # Ereignis nur noch ueber die Kunden-ID.
            user.stripe_subscription_id = obj.get("id") or user.stripe_subscription_id
            user.is_subscribed = obj.get("status") in ENTITLING_SUBSCRIPTION_STATUS
            db.commit()

            previous = event.get("data", {}).get("previous_attributes", {})
            cancellation_newly_scheduled = (
                event_type == "customer.subscription.updated"
                and bool(obj.get("cancel_at_period_end"))
                and not bool(previous.get("cancel_at_period_end"))
            )
            if cancellation_newly_scheduled:
                end_at = obj.get("current_period_end") or obj.get("cancel_at")
                _deliver_or_retry(
                    db,
                    f"stripe:cancellation-scheduled:{obj.get('id')}:{end_at}",
                    "cancellation_scheduled",
                    lambda: mailer.send_cancellation_scheduled(
                        user.email, user.name, end_at, user.language, gesperrt=user.is_banned
                    ),
                )
        return

    if event_type == "customer.subscription.trial_will_end":
        user = _user_for_subscription_event(db, obj)
        if user:
            _deliver_or_retry(
                db,
                _event_object_key(event, obj, "trial-ending"),
                "trial_ending",
                lambda: mailer.send_trial_ending(
                    user.email, user.name, obj.get("trial_end"), user.language
                ),
            )
        return

    if event_type == "customer.subscription.deleted":
        user = _user_for_subscription_event(db, obj)
        if user and _subscription_event_applies(user, event, obj):
            user.is_subscribed = False
            db.commit()
            _deliver_or_retry(
                db,
                _event_object_key(event, obj, "subscription-ended"),
                "subscription_ended",
                lambda: mailer.send_subscription_ended(
                    user.email, user.name, user.language, gesperrt=user.is_banned
                ),
            )
        return

    if event_type == "invoice.upcoming":
        user = _user_for_invoice_event(db, obj)
        if user and obj.get("billing_reason") != "subscription_create":
            charge_at = obj.get("next_payment_attempt") or obj.get("period_end")
            _deliver_or_retry(
                db,
                _event_object_key(event, obj, "renewal-reminder"),
                "renewal_reminder",
                lambda: mailer.send_renewal_reminder(
                    user.email,
                    user.name,
                    obj.get("amount_due"),
                    obj.get("currency"),
                    charge_at,
                    user.language,
                ),
            )
        return

    if event_type in ("invoice.paid", "invoice.payment_succeeded"):
        user = _user_for_invoice_event(db, obj)
        if user and (obj.get("amount_paid") or 0) > 0:
            _deliver_or_retry(
                db,
                _event_object_key(event, obj, "payment-succeeded"),
                "payment_succeeded",
                lambda: mailer.send_payment_succeeded(
                    user.email,
                    user.name,
                    obj.get("amount_paid"),
                    obj.get("currency"),
                    obj.get("hosted_invoice_url"),
                    user.language,
                ),
            )
        return

    if event_type == "invoice.payment_failed":
        # Bewusst kein Entzug, siehe ENTITLING_SUBSCRIPTION_STATUS. Stattdessen
        # erhaelt der Nutzer sofort einen Link zu seinen Zahlungsdaten.
        logger.warning(
            "Stripe: Zahlung fehlgeschlagen (customer=%s, subscription=%s)",
            obj.get("customer"),
            obj.get("subscription"),
        )
        user = _user_for_invoice_event(db, obj)
        if user:
            _deliver_or_retry(
                db,
                _event_object_key(event, obj, "payment-failed"),
                "payment_failed",
                lambda: mailer.send_payment_failed(
                    user.email,
                    user.name,
                    obj.get("amount_due"),
                    obj.get("currency"),
                    obj.get("next_payment_attempt"),
                    obj.get("hosted_invoice_url"),
                    user.language,
                ),
            )
        return


@router.post("/webhook")
async def stripe_webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig_header = request.headers.get("stripe-signature", "")

    try:
        event = construct_webhook_event(payload, sig_header)
    except Exception:
        raise HTTPException(400, "Ungültige Webhook-Signatur.")

    # handle_stripe_event ist synchron (DB-Zugriffe, ggf. ein blockierender
    # SMTP-Versand) - im Threadpool ausgefuehrt, damit ein einzelner Webhook
    # nicht die Event-Loop und damit alle anderen gleichzeitigen Requests
    # blockiert (der Prozess laeuft ohne mehrere Worker).
    await run_in_threadpool(handle_stripe_event, event, db)

    return {"received": True}
