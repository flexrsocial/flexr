"""Aktion: 3 Monate Premium nach bestandener Prüfung, erste 100 Konten.

Entscheidung des Betreibers (11.12.2026): Wer die Alters- und
Identitätsprüfung abschließt, bekommt - solange Plätze frei sind - Premium für
drei Monate geschenkt. Das belohnt genau den Schritt, an dem die meisten
Registrierungen abbrechen, und gilt für alle Geschlechter gleich.

* Vergeben wird bei der ersten Freischaltung (admin.approve_verification),
  höchstens einmal je Konto, nicht an Konten mit laufendem Kauf-Abo.
* Es läuft von selbst ab (``User.promo_premium_until``), ohne Kündigung und
  ohne Folgekosten. Eine Woche vorher kommt eine Mail
  (email_jobs.run_promo_ending_mails).
* Gezählt wird über ``promo_grants`` - gelöschte Konten geben ihren Platz
  nicht zurück.
* Restplätze öffentlich: Seit 12.12.2026 zeigen Landingpage und Web-App ein
  Siegel mit Livezähler (``GET /api/billing/promo``, ``frontend/promo-seal.js``).
  Der Betreiber hat das bewusst so entschieden, obwohl die Zahl verrät, wie
  viele Konten seit Aktionsstart geprüft wurden. Die Mails nennen weiter
  keine Zahl ("solange Plätze frei sind").
"""

import calendar
from datetime import datetime

from sqlalchemy import func
from sqlalchemy.orm import Session

from .config import settings
from .models import PromoGrant, User
from .timeutil import utcnow

CAMPAIGN = "pruefung-2026-12"


def add_months(value: datetime, months: int) -> datetime:
    """Kalendermonate addieren; am Monatsende auf den letzten Tag kappen."""
    month_index = value.month - 1 + months
    year = value.year + month_index // 12
    month = month_index % 12 + 1
    day = min(value.day, calendar.monthrange(year, month)[1])
    return value.replace(year=year, month=month, day=day)


def slots_used(db: Session) -> int:
    return db.query(func.count(PromoGrant.id)).filter(PromoGrant.campaign == CAMPAIGN).scalar()


def slots_left(db: Session) -> int:
    return max(0, settings.promo_premium_slots - slots_used(db))


def active(db: Session) -> bool:
    """Läuft die Aktion noch (Premium scharf und Plätze frei)?"""
    return bool(settings.premium_enabled) and slots_left(db) > 0


def grant_after_verification(db: Session, user: User) -> datetime | None:
    """Schenkt Premium, wenn es dem Konto zusteht; gibt das Ende zurück.

    Ruft der Aufrufer vor seinem eigenen commit() auf - Vergabe und
    Freischaltung landen so in derselben Transaktion.
    """
    if not active(db):
        return None
    if user.is_subscribed or user.has_store_premium:
        return None  # zahlt schon - der Platz bleibt für jemand anderen
    already = db.query(PromoGrant.id).filter(PromoGrant.user_id == user.id).first()
    if already is not None or user.promo_premium_until is not None:
        return None  # höchstens einmal je Konto, auch nach erneuter Prüfung
    now = utcnow()
    until = add_months(now, settings.promo_premium_months)
    user.promo_premium_until = until
    db.add(PromoGrant(user_id=user.id, campaign=CAMPAIGN, granted_at=now, premium_until=until))
    return until
