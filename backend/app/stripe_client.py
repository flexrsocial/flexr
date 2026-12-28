from datetime import datetime, timezone
from typing import Optional

import stripe

from .config import settings

stripe.api_key = settings.stripe_secret_key


def create_checkout_session(user_email: str, user_id: str, language: str = "de") -> str:
    """Erstellt eine Stripe-Checkout-Session für FLEXR Premium.

    **Ohne Probezeit.** Bis zum 10.09.2026 wurde hier der Rest eines
    Probemonats als ``trial_end`` mitgegeben - die Grundnutzung war damals
    kostenpflichtig und der Probemonat lief ab der Registrierung. Heute ist die
    Plattform dauerhaft gratis; ein Gratiszeitraum auf ein Zusatzpaket waere
    nur eine zweite, verwirrende Gratisstufe. Premium kostet ab dem ersten Tag,
    und wer nicht mehr will, kuendigt.
    """
    session = stripe.checkout.Session.create(
        mode="subscription",
        customer_email=user_email,
        line_items=[{"price": settings.stripe_price_id, "quantity": 1}],
        # Sprache des Kontos statt "auto": Wer FLEXR auf Englisch liest, soll
        # auch die Zahlungsseite verstehen; alle anderen bekommen zuverlässig
        # Deutsch, egal wie der Browser eingestellt ist.
        locale="en" if language == "en" else "de",
        # Seit dem 15.08.2026 liegt die Web-App unter /app/; an der Wurzel
        # steht die oeffentliche Landingpage. Wer aus dem Checkout
        # zurueckkommt, soll in der App landen, nicht im Marketing.
        success_url=f"{settings.frontend_url}/app/?checkout=success",
        cancel_url=f"{settings.frontend_url}/app/?checkout=cancelled",
        client_reference_id=user_id,
    )
    return session.url


def create_portal_session(stripe_customer_id: str, language: str = "de") -> str:
    """Erstellt eine Stripe-Billing-Portal-Session, in der Nutzer:innen ihr Abo
    selbst verwalten/kündigen können, und gibt die URL zurück."""
    session = stripe.billing_portal.Session.create(
        customer=stripe_customer_id,
        locale="en" if language == "en" else "de",
        return_url=f"{settings.frontend_url}/app/",
    )
    return session.url


def construct_webhook_event(payload: bytes, sig_header: str):
    return stripe.Webhook.construct_event(payload, sig_header, settings.stripe_webhook_secret)


def cancel_subscription_at_period_end(subscription_id: str) -> Optional[datetime]:
    """Keine Verlaengerung mehr, der bezahlte Zeitraum laeuft aus.

    Fuer die Selbstloeschung des Kontos (routers/profiles.py): Bis zum
    14.10.2026 lief ein Abo danach einfach weiter und wurde monatlich
    abgebucht - und nach der Karenzzeit gab es kein Konto mehr, ueber das
    sich noch haette kuendigen lassen. Seit dem 03.11.2026 auch fuer den
    Kuendigungsbutton (routers/cancellation.py).

    Zurueck kommt das Ende des bezahlten Zeitraums (naiv, UTC), soweit Stripe
    es meldet - die Kuendigungsbestaetigung nach § 312k Abs. 4 BGB muss den
    Beendigungszeitpunkt nennen. Seit der API-Fassung 2025-03 steht er an den
    Abo-Positionen statt am Abo selbst; beide Orte werden gelesen.
    """
    sub = stripe.Subscription.modify(subscription_id, cancel_at_period_end=True)
    try:
        ende = sub.get("current_period_end") or sub.get("cancel_at")
        if not ende:
            ende = sub["items"]["data"][0].get("current_period_end")
    except (KeyError, IndexError, TypeError, AttributeError):
        ende = None
    return datetime.fromtimestamp(ende, tz=timezone.utc).replace(tzinfo=None) if ende else None


def cancel_subscription_immediately(subscription_id: str) -> None:
    """Beendet ein Abo sofort statt zum Periodenende.

    Fuer einen wirksamen Ruecktritt (§ 13a FAGG): Der Vertrag ist rueckwirkend
    aufgeloest, eine weitere Abbuchung darf nicht mehr stattfinden. Das ist
    die andere Kuendigung (routers/billing.py, Stripe Billing Portal), die
    laesst den Zugang bis zum Periodenende bewusst bestehen.
    """
    stripe.Subscription.delete(subscription_id)
