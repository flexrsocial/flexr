"""E-Mail-Versand (SMTP).

Mit konfigurierten Zugangsdaten (SMTP_HOST, SMTP_USER, SMTP_PASSWORD in der
.env) wird echt versendet - über die Standardbibliothek, ohne zusätzliche
Abhängigkeit. Ohne Zugangsdaten landet die Nachricht nur im Server-Log
(Entwicklungs-/Testbetrieb), analog zu app/sms.py.

Ein Fehlschlag beim Versand darf nie den auslösenden Vorgang kippen: Wer sich
registriert hat, ist registriert - auch wenn der Mailserver gerade streikt.
Deshalb fängt send_email() alles ab und meldet nur, ob es geklappt hat.

Jede send_*-Funktion nimmt ein lang entgegen ("de" oder "en", Vorgabe
Deutsch). Die Saetze stehen in app/message_texts.py; hier steht nur das Geruest,
das in beiden Sprachen dasselbe ist. Die Aufrufer reichen user.language
durch - bei Mails an Leute ohne Konto (Ruecktritt, DSA-Meldung) die Sprache
der Formularseite, ueber die die Erklaerung kam.
"""

import html
import logging
import smtplib
import ssl
import textwrap
from datetime import date, datetime
from email.message import EmailMessage
from email.utils import formataddr

from . import message_texts
from .config import settings
from .models import MIN_PHOTOS
from .message_texts import (
    STANDARD,
    TEXTE,
    format_date,
    format_datetime,
    format_money,
    normalise,
    t,
)

logger = logging.getLogger("flexr.mail")


def email_configured() -> bool:
    return bool(settings.smtp_host and settings.smtp_from)


def send_email(to_address: str, subject: str, text_body: str, html_body: str | None = None) -> bool:
    """Verschickt eine Nachricht und meldet, ob der Versand geklappt hat.

    Wirft nie - Aufrufer sollen sich nicht um den Mailserver kümmern müssen.
    """
    if not email_configured():
        # Mit dem Textkörper: Sonst wäre der Aktivierungslink im Entwicklungs-
        # betrieb nirgends abgreifbar und der Ablauf gar nicht testbar. Gleiches
        # Muster wie app/sms.py, das dort den Code selbst ins Log schreibt.
        # Der Zweig läuft ausschließlich ohne konfiguriertes SMTP.
        logger.warning(
            "[MAIL-DEV] Kein SMTP konfiguriert - Mail an %s unterdrückt: %s\n%s",
            to_address,
            subject,
            text_body,
        )
        return False

    # Der Betreff traegt teils einen Profilnamen ("Neues Match mit ..."). Ein
    # Zeilenumbruch darin ist in einer Kopfzeile verboten - EmailMessage wirft
    # dann. Bis zum 28.12.2026 geschah das ausserhalb des try und kippte den
    # Vorgang, der die Mail ausloeste.
    subject = " ".join(subject.split())

    try:
        message = EmailMessage()
        message["From"] = formataddr((settings.mail_from_name, settings.smtp_from))
        message["To"] = to_address
        message["Subject"] = subject
        message["Reply-To"] = settings.support_email
        message.set_content(text_body)
        if html_body:
            message.add_alternative(html_body, subtype="html")

        context = ssl.create_default_context()
        if settings.smtp_ssl:
            with smtplib.SMTP_SSL(
                settings.smtp_host, settings.smtp_port, timeout=15, context=context
            ) as server:
                _login_and_send(server, message)
        else:
            with smtplib.SMTP(settings.smtp_host, settings.smtp_port, timeout=15) as server:
                if settings.smtp_starttls:
                    server.starttls(context=context)
                _login_and_send(server, message)
    except Exception:  # noqa: BLE001 - Versand darf den Aufrufer nie kippen
        logger.exception("Mailversand an %s fehlgeschlagen (%s)", to_address, subject)
        return False

    logger.info("Mail an %s verschickt: %s", to_address, subject)
    return True


def _login_and_send(server: smtplib.SMTP, message: EmailMessage) -> None:
    if settings.smtp_user:
        server.login(settings.smtp_user, settings.smtp_password)
    server.send_message(message)


def send_email_with_retry(
    to_address: str,
    subject: str,
    text_body: str,
    html_body: str | None = None,
    attempts: int = 3,
    delay_seconds: float = 5.0,
) -> bool:
    """Wie send_email(), aber mit kurzen Wiederholungen bei Fehlschlag.

    Für Bestätigungen, die gesetzlich "unverzüglich" zugehen müssen (§ 13a
    Abs. 4 FAGG): Ein einzelner Verbindungsfehler soll nicht sofort dazu
    führen, dass niemand benachrichtigt wird. Läuft synchron mit time.sleep()
    zwischen den Versuchen - unproblematisch, weil der Aufrufer diese
    Funktion selbst als BackgroundTask nach der HTTP-Antwort ausführt, siehe
    routers/withdrawal.py.
    """
    import time

    if not email_configured():
        # Kein Konfigurationsfehler ist transient - Wiederholen bringt nichts.
        return send_email(to_address, subject, text_body, html_body)

    for versuch in range(1, attempts + 1):
        if send_email(to_address, subject, text_body, html_body):
            return True
        if versuch < attempts:
            logger.warning(
                "Mailversand an %s fehlgeschlagen, Versuch %d/%d - erneuter "
                "Versuch in %.0f s", to_address, versuch, attempts, delay_seconds,
            )
            time.sleep(delay_seconds)
    logger.error(
        "Mailversand an %s endgültig fehlgeschlagen nach %d Versuchen (%s) - "
        "manuell nachfassen.", to_address, attempts, subject,
    )
    return False


# ---------------------------------------------------------------------------
# Gemeinsame HTML-Kartenoptik fuer alle Mails.
#
# Bis 2026-08-23 hatte nur die Bestaetigungsmail (_verify_html unten) das
# offizielle Branding, der Rest der ueber 15 Mailfunktionen verschickte reinen
# Klartext. Alles hier gebaute soll optisch zu _verify_html passen (dieselbe
# dunkle Karte, derselbe orangene Eyebrow-Akzent), ohne deren bereits
# getestete Umsetzung anzufassen. text_body bleibt ueberall die inhaltlich
# massgebliche Fassung - html_body ist nur die Darstellung.
#
# Seit 2026-09-11 sind alle Mails zweisprachig. Die Saetze stehen in
# app/message_texts.py, das Geruest bleibt hier - es gibt es nur einmal, damit
# die beiden Sprachen beim naechsten Umbau nicht auseinanderlaufen. Jede
# Baufunktion nimmt deshalb ein `lang` entgegen und reicht es durch.
# ---------------------------------------------------------------------------


def _default_footer_html(lang: str = STANDARD) -> str:
    return f"""    <p style="margin:0;font-size:13px;line-height:1.6;color:#a0a0a8;">
      {html.escape(t("footer.questions", lang))}
      <a href="mailto:{settings.support_email}" style="color:#e8e8ea;">{settings.support_email}</a>.
    </p>"""


def _operator_footer_html(full: bool = True) -> str:
    """Rechtlich vorgeschriebene Betreiberangaben - HTML-Fassung derselben
    OPERATOR_*-Felder aus app/legal.py wie in den Klartextmails
    (_subscription_text, _withdrawal_text, _notice_text). ``full=False``
    laesst Anschrift und Telefon weg, wie _notice_text es tut.

    Bewusst nicht uebersetzt: Name, Rechtsform, Anschrift und Kontakt des
    Betreibers sind Eigennamen und Pflichtangaben nach § 5 ECG - sie lauten in
    jeder Sprache gleich."""
    from . import legal

    rows = [legal.OPERATOR_NAME, f"{legal.OPERATOR_LEGAL_FORM}, {legal.OPERATOR_ROLE}"]
    if full:
        rows.append(f"{legal.OPERATOR_STREET}, {legal.OPERATOR_ZIP} {legal.OPERATOR_CITY}")
    rows.append(legal.OPERATOR_EMAIL)
    if full:
        rows.append(legal.OPERATOR_PHONE)
    lines = "<br>".join(html.escape(row) for row in rows)
    return f"""    <p style="margin:0;font-size:13px;line-height:1.6;color:#a0a0a8;">
      {lines}
    </p>"""


def _operator_block_text() -> str:
    """Dieselben Betreiberangaben fuer die Klartextfassung."""
    from . import legal

    return (
        f"{legal.OPERATOR_NAME}\n"
        f"{legal.OPERATOR_LEGAL_FORM}, {legal.OPERATOR_ROLE}\n"
        f"{legal.OPERATOR_STREET}, {legal.OPERATOR_ZIP} {legal.OPERATOR_CITY}\n"
        f"{legal.OPERATOR_EMAIL}\n"
        f"{legal.OPERATOR_PHONE}\n"
    )


def _p(text: str) -> str:
    """Ein maskierter Absatz im Mail-Stil. \\n im Text wird zu <br>."""
    return (
        '    <p style="margin:0 0 18px;font-size:15px;line-height:1.6;">'
        f'{html.escape(text).replace(chr(10), "<br>")}</p>'
    )


def _p_raw(inner_html: str) -> str:
    """Wie _p(), nimmt aber bereits fertiges HTML entgegen (z.B. fuer Links -
    der Aufrufer maskiert dort selbst, was maskiert werden muss)."""
    return f'    <p style="margin:0 0 18px;font-size:15px;line-height:1.6;">{inner_html}</p>'


def _ul(items: list[str]) -> str:
    lis = "".join(f'<li style="margin:0 0 6px;">{html.escape(item)}</li>' for item in items)
    return f'    <ul style="margin:0 0 18px;padding-left:20px;font-size:15px;line-height:1.6;">{lis}</ul>'


def _kv_rows_html(rows: list[tuple[str, str]]) -> str:
    """Tabelle fuer Aktenzeichen/Betrag/Datum-Bloecke - HTML-Fassung der
    eingerueckten "Key:   Wert"-Zeilen in den Klartextmails."""

    def cell(text: str) -> str:
        return html.escape(text).replace(chr(10), "<br>")

    rows_html = "".join(
        f'<tr><td style="padding:2px 12px 2px 0;color:#a0a0a8;white-space:nowrap;'
        f'vertical-align:top;">{cell(k)}</td><td style="padding:2px 0;">{cell(v)}</td></tr>'
        for k, v in rows
    )
    return f'    <table style="border-collapse:collapse;font-size:14px;margin:0 0 18px;">{rows_html}</table>'


def _kv_rows_text(rows: list[tuple[str, str]]) -> str:
    """Dieselben Zeilen fuer die Klartextfassung, Spalten ausgerichtet.

    Frueher standen die Breiten fest im f-String ("  Aktenzeichen:      {ref}").
    Das ging, solange nur deutsche Beschriftungen vorkamen; "Reference number"
    ist laenger als "Aktenzeichen" und haette die Spalte gesprengt. Jetzt
    richtet sich die Breite nach der laengsten Beschriftung."""
    if not rows:
        return ""
    breite = max(len(k) for k, _ in rows) + 1
    return "\n".join(f"  {(k + ':').ljust(breite + 1)} {v}" for k, v in rows)


def _logo_url() -> str:
    """Adresse des Mail-Logos. Liegt unter /icons/ (nur dort liefert nginx
    aus, /brand/ ist gesperrt) und traegt die Version im Namen, weil /icons/
    ein Jahr "immutable" gecacht wird - erzeugt von
    frontend/brand/build_icons.py --mail (MAIL_ICON)."""
    return f"{settings.frontend_url.rstrip('/')}/{MAIL_LOGO_PATH}"


#: Pfad des Mail-Logos unter frontend/ - bei einer neuen Fassung neue Nummer.
#: Seit 15.10.2026 das App-Icon (FX-Kachel) statt der Wortmarke
#: icons/mail-logo-v1.png. v2 ist 80 x 44 statt 44 x 44 (siehe _header_html).
#: Die alten Dateien bleiben liegen, weil bereits verschickte Mails sie laden.
MAIL_LOGO_PATH = "icons/mail-icon-v2.png"
#: Anzeigegroesse des Logos in CSS-px. Die Kachel ist MAIL_LOGO_HOEHE breit
#: und sitzt rechts, der Rest des Bildes ist durchsichtig.
MAIL_LOGO_BREITE = 80
MAIL_LOGO_HOEHE = 44


def _header_html(eyebrow: str) -> str:
    """Kopf jeder HTML-Mail: Stichzeile links, App-Icon rechts oben.

    Als Tabelle, nicht mit float/flex: Outlook und manche Webmailer kennen
    davon nichts und stapelten Logo und Stichzeile untereinander. Die runden
    Ecken und die helle Kante stecken im Bild selbst (Outlook kennt kein
    border-radius). Der alt-Text ist gestaltet - wer Bilder blockiert, sieht
    statt eines leeren Rahmens FLEXR in der Schriftfarbe der Marke.

    Das Bild ist breiter als die Kachel (MAIL_LOGO_BREITE > 64): Die
    Gmail-App unter Android dunkelt Mails mit dem Chromium-Dunkelmodus ab,
    und der invertiert farbarme Bilder bis 64 x 64 px als "Icon" - aus der
    dunklen Kachel wurde eine weisse. Der durchsichtige linke Teil ersetzt
    den Abstand zur Stichzeile."""
    return f"""    <table role="presentation" width="100%" cellpadding="0" cellspacing="0" border="0" style="border-collapse:collapse;margin:0 0 14px;">
      <tr>
        <td style="vertical-align:middle;padding:0;font-size:12px;letter-spacing:.14em;text-transform:uppercase;color:#ff5a1f;">{html.escape(eyebrow)}</td>
        <td style="vertical-align:middle;padding:0;text-align:right;width:{MAIL_LOGO_BREITE}px;">
          <a href="{html.escape(settings.frontend_url)}" style="text-decoration:none;color:#f2efea;"><img src="{html.escape(_logo_url())}" width="{MAIL_LOGO_BREITE}" height="{MAIL_LOGO_HOEHE}" alt="FLEXR" style="display:block;margin:0 0 0 auto;border:0;outline:none;text-decoration:none;width:{MAIL_LOGO_BREITE}px;height:{MAIL_LOGO_HOEHE}px;font-family:Helvetica,Arial,sans-serif;font-size:11px;font-weight:700;letter-spacing:.04em;line-height:{MAIL_LOGO_HOEHE}px;text-align:right;color:#f2efea;"></a>
        </td>
      </tr>
    </table>"""


def _email_shell(
    eyebrow: str,
    heading_html: str,
    body_html: str,
    footer_html: str | None = None,
    lang: str = STANDARD,
) -> str:
    """Kartenoptik von _verify_html, generalisiert: heading_html und
    body_html kommen vom Aufrufer bereits maskiert/gerendert.

    Schrift und Textfarbe stehen in allen drei Geruesten auch an der Karte:
    Manche Mailprogramme (Gmail) verwerfen die Stile am <body>, dann stand
    Text ohne eigene Farbe dunkel auf der dunklen Karte."""
    return f"""<!doctype html>
<html lang="{t("html.lang", lang)}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="margin:0;padding:24px;background:#0f0f11;font-family:Helvetica,Arial,sans-serif;color:#e8e8ea;">
  <div style="max-width:520px;margin:0 auto;background:#17171a;border:1px solid #2a2a30;border-radius:16px;padding:28px;font-family:Helvetica,Arial,sans-serif;color:#e8e8ea;">
{_header_html(eyebrow)}
    <h1 style="margin:0 0 18px;font-size:22px;line-height:1.3;color:#ffffff;">{heading_html}</h1>
{body_html}
{footer_html if footer_html is not None else _default_footer_html(lang)}
  </div>
</body>
</html>
"""


def _greeting(name: str, lang: str) -> str:
    return t("greeting", lang, name=name)


def _greeting_html(name: str, lang: str) -> str:
    return t("greeting", lang, name=html.escape(name))


def _anrede(name: str | None, lang: str) -> str:
    """Anrede mit Namen, wenn einer vorliegt - sonst "Hallo,". Fuer Mails an
    Melder: Im Meldeformular ist der Name je nach Kategorie freiwillig, in
    der App steht er im Profil."""
    name = (name or "").strip()
    return _greeting(name, lang) if name else t("greeting.plain", lang)


def _anrede_html(name: str | None, lang: str) -> str:
    name = (name or "").strip()
    return _greeting_html(name, lang) if name else t("greeting.plain", lang)


# ---------------------------------------------------------------------------
# Bestätigungsmail (erste Mail nach der Registrierung)
# ---------------------------------------------------------------------------

#: Bleibt als Modulkonstante erhalten, weil Tests und aeltere Aufrufer sie
#: lesen. Die tatsaechlich verschickte Zeile kommt aus dem Woerterbuch.
VERIFY_SUBJECT = TEXTE["verify.subject"]["de"]


def _nach_der_pruefung_satz(lang: str = STANDARD) -> str:
    """Was nach der Verifizierung auf den Nutzer wartet.

    Frueher standen hier zwei Fassungen, je nachdem ob die Mitgliedsgebuehr
    scharf war - die eine erwaehnte einen Gratismonat. Seit dem 10.09.2026 gibt
    es weder Gebuehr noch Gratismonat: FLEXR ist dauerhaft kostenlos, und daran
    aendert auch das Ende der Beta nichts. Damit bleibt eine Fassung.
    """
    return t("verify.afterCheck", lang)


def _verify_text(name: str, link: str, hours: int, lang: str = STANDARD) -> str:
    # Der Satz nach der Pruefung ist mal laenger, mal kuerzer - deshalb hier
    # umgebrochen statt fest im Text, damit die Nur-Text-Fassung ihre
    # Zeilenbreite behaelt.
    pruefung = textwrap.fill(
        t("verify.text.ttl", lang, hours=hours, after=_nach_der_pruefung_satz(lang)),
        width=76,
    )
    return f"""{_greeting(name, lang)}

{t("verify.text.intro", lang)}

{link}

{pruefung}

{t("verify.needed", lang)}

  1. {t("verify.step1", lang)}
  2. {t("verify.step2", lang)}

{textwrap.fill(t("verify.manual", lang), width=76)}

{textwrap.fill(t("verify.notYou", lang), width=76)}

{t("footer.questions", lang)} {settings.support_email}.

{t("verify.signoff", lang)}
{t("verify.signoffTeam", lang)}
"""


def _verify_html(name: str, link: str, hours: int, lang: str = STANDARD) -> str:
    # Der Name kommt vom Nutzer und landet in HTML - maskieren, sonst steht in
    # der Mail plötzlich fremdes Markup.
    name = html.escape(name)
    return f"""<!doctype html>
<html lang="{t("html.lang", lang)}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="margin:0;padding:24px;background:#0f0f11;font-family:Helvetica,Arial,sans-serif;color:#e8e8ea;">
  <div style="max-width:520px;margin:0 auto;background:#17171a;border:1px solid #2a2a30;border-radius:16px;padding:28px;font-family:Helvetica,Arial,sans-serif;color:#e8e8ea;">
{_header_html(t("verify.eyebrow", lang))}
    <h1 style="margin:0 0 18px;font-size:24px;line-height:1.25;color:#ffffff;">{t("verify.heading", lang, name=name)}</h1>
    <p style="margin:0 0 14px;font-size:15px;line-height:1.6;">
      {html.escape(t("verify.html.intro", lang, hours=hours))}
    </p>
    <p style="margin:0 0 24px;">
      <a href="{link}" style="display:inline-block;background:#ff5a1f;color:#1a0a04;text-decoration:none;font-weight:700;letter-spacing:.06em;text-transform:uppercase;padding:14px 22px;border-radius:12px;">{html.escape(t("verify.cta", lang))}</a>
    </p>
    <p style="margin:0 0 14px;font-size:13px;line-height:1.6;color:#a0a0a8;">
      {html.escape(t("verify.fallback", lang))}<br>
      <span style="color:#e8e8ea;word-break:break-all;">{html.escape(link)}</span>
    </p>
    <p style="margin:0 0 14px;font-size:15px;line-height:1.6;">
      {t("verify.html.check", lang, after=html.escape(_nach_der_pruefung_satz(lang)))}
    </p>
    <ol style="margin:0 0 22px;padding-left:20px;font-size:15px;line-height:1.7;">
      <li>{html.escape(t("verify.step1", lang))}</li>
      <li>{html.escape(t("verify.step2", lang))}</li>
    </ol>
    <p style="margin:0 0 14px;font-size:13px;line-height:1.6;color:#a0a0a8;">
      {html.escape(t("verify.manual", lang))}
    </p>
    <p style="margin:0 0 14px;font-size:13px;line-height:1.6;color:#a0a0a8;">
      {html.escape(t("verify.notYou", lang))}
    </p>
    <p style="margin:0;font-size:13px;line-height:1.6;color:#a0a0a8;">
      {html.escape(t("footer.questions", lang))}
      <a href="mailto:{settings.support_email}" style="color:#e8e8ea;">{settings.support_email}</a>.
    </p>
  </div>
</body>
</html>
"""


def send_verification_email(
    email: str, name: str, link: str, ttl_hours: int = 24, lang: str = STANDARD
) -> bool:
    """Erste Mail nach der Registrierung: Adresse bestätigen.

    Ersetzt die frühere Willkommensmail - zwei Mails gleichzeitig wären eine zu
    viel, und die Aufforderung zur Verifizierung steht hier mit drin.
    """
    return send_email(
        to_address=email,
        subject=t("verify.subject", lang),
        text_body=_verify_text(name, link, ttl_hours, lang),
        html_body=_verify_html(name, link, ttl_hours, lang),
    )


def send_new_email_confirmation(
    email: str, name: str, link: str, ttl_hours: int = 24, lang: str = STANDARD
) -> bool:
    """Bestätigungslink für eine geänderte Adresse eines Kontos, das die
    Prüfung schon hinter sich hat - ohne Willkommen und ohne die Schritte der
    Alters- und Identitätsprüfung, die in der Registrierungsmail stehen."""
    intro = t("newemail.intro", lang, hours=ttl_hours)
    not_you = t("newemail.notYou", lang, support=settings.support_email)
    text_body = f"""{_greeting(name, lang)}

{textwrap.fill(intro, width=76)}

{link}

{textwrap.fill(not_you, width=76)}

{t("signoff", lang)}
"""
    body = "\n".join([
        _p(intro),
        _button_html(link, t("verify.cta", lang)),
        _p_raw(
            f'{html.escape(t("verify.fallback", lang))}<br>'
            f'<span style="word-break:break-all;">{html.escape(link)}</span>'
        ),
        _p(not_you),
    ])
    return send_email(
        to_address=email,
        subject=t("newemail.subject", lang),
        text_body=text_body,
        html_body=_email_shell(
            t("newemail.eyebrow", lang), _greeting_html(name, lang), body, lang=lang
        ),
    )


# ---------------------------------------------------------------------------
# Passwort zuruecksetzen / Sicherheitshinweise
#
# Der Hinweis nach einer Aenderung geht immer an die Adresse, die das Konto
# VOR der Aenderung hatte: Wer ein fremdes Konto uebernimmt, soll den
# rechtmaessigen Inhaber nicht gleich mit aussperren koennen, ohne dass der
# davon erfaehrt.
# ---------------------------------------------------------------------------


def _button_html(link: str, label: str) -> str:
    return (
        f'<p style="margin:0 0 24px;"><a href="{html.escape(link)}" '
        'style="display:inline-block;background:#ff5a1f;color:#1a0a04;'
        'text-decoration:none;font-weight:700;letter-spacing:.06em;'
        'text-transform:uppercase;padding:14px 22px;border-radius:12px;">'
        f"{html.escape(label)}</a></p>"
    )


def send_password_reset(
    email: str, name: str, link: str, ttl_minutes: int, lang: str = STANDARD
) -> bool:
    intro = t("reset.intro", lang, minutes=ttl_minutes)
    text_body = f"""{_greeting(name, lang)}

{textwrap.fill(intro, width=76)}

{link}

{textwrap.fill(t("reset.notYou", lang), width=76)}

{t("signoff", lang)}
"""
    body = "\n".join([
        _p(intro),
        _button_html(link, t("reset.cta", lang)),
        _p_raw(
            f'{html.escape(t("verify.fallback", lang))}<br>'
            f'<span style="word-break:break-all;">{html.escape(link)}</span>'
        ),
        _p(t("reset.notYou", lang)),
    ])
    return send_email_with_retry(
        email, t("reset.subject", lang), text_body,
        _email_shell(t("reset.eyebrow", lang), _greeting_html(name, lang), body, lang=lang),
        attempts=2, delay_seconds=1,
    )


def send_password_changed(email: str, name: str, lang: str = STANDARD) -> bool:
    not_you = t("pwchanged.notYou", lang, support=settings.support_email)
    text_body = f"""{_greeting(name, lang)}

{textwrap.fill(t("pwchanged.intro", lang), width=76)}

{textwrap.fill(not_you, width=76)}

{t("signoff", lang)}
"""
    body = "\n".join([_p(t("pwchanged.intro", lang)), _p(not_you)])
    return send_email_with_retry(
        email, t("pwchanged.subject", lang), text_body,
        _email_shell(t("pwchanged.eyebrow", lang), _greeting_html(name, lang), body, lang=lang),
        attempts=2, delay_seconds=1,
    )


def send_email_changed(
    old_email: str, name: str, new_email: str, lang: str = STANDARD
) -> bool:
    intro = t("emailchanged.intro", lang, new=new_email)
    not_you = t("pwchanged.notYou", lang, support=settings.support_email)
    text_body = f"""{_greeting(name, lang)}

{textwrap.fill(intro, width=76)}

{textwrap.fill(not_you, width=76)}

{t("signoff", lang)}
"""
    body = "\n".join([_p(intro), _p(not_you)])
    return send_email_with_retry(
        old_email, t("emailchanged.subject", lang), text_body,
        _email_shell(t("pwchanged.eyebrow", lang), _greeting_html(name, lang), body, lang=lang),
        attempts=2, delay_seconds=1,
    )


# ---------------------------------------------------------------------------
# Vertragsbestätigung nach Abschluss des kostenpflichtigen Abos
#
# Wird nach "checkout.session.completed" verschickt (siehe routers/billing.py).
# FLEXR beginnt sofort mit der Leistung, deshalb steht hier auch der Hinweis
# auf die zuvor eingeholte ausdrückliche Erklärung dazu (§ 10 FAGG) sowie die
# Kontaktangaben inkl. Telefonnummer - keine hervorgehobene CTA, nur normale
# Kontaktdarstellung.
# ---------------------------------------------------------------------------

SUBSCRIPTION_SUBJECT = TEXTE["subscription.subject"]["de"]


def _subscription_rows(lang: str) -> list[tuple[str, str]]:
    from . import legal

    return [
        (t("subscription.kv.service", lang), t("subscription.kv.serviceValue", lang)),
        (
            t("subscription.kv.price", lang),
            t("subscription.kv.priceValue", lang, price=legal.PRICE_EUR_PER_MONTH),
        ),
        (t("subscription.kv.billing", lang), t("subscription.kv.billingValue", lang)),
        (t("subscription.kv.term", lang), t("subscription.kv.termValue", lang)),
        (t("subscription.kv.cancel", lang), t("subscription.kv.cancelValue", lang)),
    ]


def _withdrawal_url(lang: str) -> str:
    """Der Rechtstext existiert zweisprachig unter zwei Adressen."""
    from . import legal

    pfad = "/en/widerruf.html" if normalise(lang) == "en" else "/widerruf.html"
    return f"{legal.SITE_URL}{pfad}"


def _subscription_text(name: str, lang: str = STANDARD) -> str:
    return f"""{_greeting(name, lang)}

{t("subscription.intro", lang)}

{_kv_rows_text(_subscription_rows(lang))}

{textwrap.fill(t("subscription.immediateStart", lang, url=_withdrawal_url(lang)), width=76)}

{t("questions.reply", lang)}

{_operator_block_text()}"""


def _subscription_html(name: str, lang: str = STANDARD) -> str:
    body = "\n".join([
        _p(t("subscription.intro", lang)),
        _kv_rows_html(_subscription_rows(lang)),
        _p(t("subscription.immediateStart", lang, url=_withdrawal_url(lang))),
    ])
    return _email_shell(
        t("subscription.eyebrow", lang), _greeting_html(name, lang), body,
        _operator_footer_html(), lang,
    )


def send_subscription_confirmation(email: str, name: str, lang: str = STANDARD) -> bool:
    """Vertragsbestätigung auf dauerhaftem Datenträger nach Zahlungsabschluss."""
    return send_email(
        to_address=email,
        subject=t("subscription.subject", lang),
        text_body=_subscription_text(name, lang),
        html_body=_subscription_html(name, lang),
    )


# ---------------------------------------------------------------------------
# Abo-Lebenszyklus (von Stripe-Webhooks ausgeloest)
# ---------------------------------------------------------------------------

#: Bleibt exportiert - email_jobs.py rechnet damit den Stichtag aus.
VIENNA = message_texts.VIENNA


def _date_from_unix(timestamp: int | None, lang: str = STANDARD) -> str:
    return format_datetime(timestamp, lang)


def _date_from_naive_utc(value: datetime, lang: str = STANDARD) -> str:
    """Wie _date_from_unix, aber für naive UTC-Zeitstempel aus der DB (z.B.
    User.deleted_at) statt Unix-Timestamps aus Stripe-Payloads."""
    return format_date(value, lang)


def _money(amount_cents: int | None, currency: str | None, lang: str = STANDARD) -> str:
    return format_money(amount_cents, currency, lang)


def _trial_ending_html(name: str, trial_end: int | None, lang: str = STANDARD) -> str:
    from . import legal

    body = "\n".join([
        _p(t(
            "trial.intro", lang,
            date=_date_from_unix(trial_end, lang), price=legal.PRICE_EUR_PER_MONTH,
        )),
        _p(t("trial.optOut", lang)),
    ])
    return _email_shell(t("trial.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_trial_ending(
    email: str, name: str, trial_end: int | None, lang: str = STANDARD
) -> bool:
    from . import legal

    body = f"""{_greeting(name, lang)}

{textwrap.fill(t("trial.intro", lang, date=_date_from_unix(trial_end, lang), price=legal.PRICE_EUR_PER_MONTH), width=76)}

{textwrap.fill(t("trial.optOut", lang), width=76)}

{t("questions.reply", lang)}

{t("signoff", lang)}
"""
    return send_email(
        email, t("trial.subject", lang), body, _trial_ending_html(name, trial_end, lang)
    )


def _renewal_reminder_html(
    name: str, amount_due: int | None, currency: str | None, charge_at: int | None,
    lang: str = STANDARD,
) -> str:
    body = "\n".join([
        _p(t(
            "renewal.intro", lang,
            date=_date_from_unix(charge_at, lang),
            amount=_money(amount_due, currency, lang),
        )),
        _p(t("renewal.manage", lang)),
    ])
    return _email_shell(t("renewal.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_renewal_reminder(
    email: str,
    name: str,
    amount_due: int | None,
    currency: str | None,
    charge_at: int | None,
    lang: str = STANDARD,
) -> bool:
    intro = t(
        "renewal.intro", lang,
        date=_date_from_unix(charge_at, lang), amount=_money(amount_due, currency, lang),
    )
    body = f"""{_greeting(name, lang)}

{textwrap.fill(intro, width=76)}

{textwrap.fill(t("renewal.manage", lang), width=76)}

{t("signoff", lang)}
"""
    return send_email(
        email, t("renewal.subject", lang), body,
        _renewal_reminder_html(name, amount_due, currency, charge_at, lang),
    )


def _payment_succeeded_html(
    name: str, amount_paid: int | None, currency: str | None, invoice_url: str | None,
    lang: str = STANDARD,
) -> str:
    paragraphs = [
        _p(t("paid.intro", lang, amount=_money(amount_paid, currency, lang))),
    ]
    if invoice_url:
        link = html.escape(invoice_url)
        label = html.escape(t("paid.invoice", lang))
        paragraphs.append(_p_raw(f'{label}: <a href="{link}" style="color:#e8e8ea;">{link}</a>'))
    paragraphs.append(_p(t("paid.manage", lang)))
    return _email_shell(
        t("paid.eyebrow", lang), _greeting_html(name, lang), "\n".join(paragraphs), lang=lang
    )


def send_payment_succeeded(
    email: str,
    name: str,
    amount_paid: int | None,
    currency: str | None,
    invoice_url: str | None,
    lang: str = STANDARD,
) -> bool:
    rechnung = f'\n{t("paid.invoice", lang)}: {invoice_url}\n' if invoice_url else ""
    body = f"""{_greeting(name, lang)}

{textwrap.fill(t("paid.intro", lang, amount=_money(amount_paid, currency, lang)), width=76)}
{rechnung}
{textwrap.fill(t("paid.manage", lang), width=76)}

{t("signoff", lang)}
"""
    return send_email(
        email, t("paid.subject", lang), body,
        _payment_succeeded_html(name, amount_paid, currency, invoice_url, lang),
    )


def _next_attempt_text(next_attempt: int | None, lang: str) -> str:
    if next_attempt:
        return t("failed.nextAttempt", lang, date=_date_from_unix(next_attempt, lang))
    return t("failed.noNextAttempt", lang)


def _payment_failed_html(
    name: str,
    amount_due: int | None,
    currency: str | None,
    next_attempt: int | None,
    invoice_url: str | None,
    lang: str = STANDARD,
) -> str:
    paragraphs = [
        _p(t(
            "failed.intro", lang,
            amount=_money(amount_due, currency, lang),
            next=_next_attempt_text(next_attempt, lang),
        )),
        _p(t("failed.check", lang)),
    ]
    if invoice_url:
        link = html.escape(invoice_url)
        label = html.escape(t("failed.openInvoice", lang))
        paragraphs.append(_p_raw(f'{label}: <a href="{link}" style="color:#e8e8ea;">{link}</a>'))
    return _email_shell(
        t("failed.eyebrow", lang), _greeting_html(name, lang), "\n".join(paragraphs), lang=lang
    )


def send_payment_failed(
    email: str,
    name: str,
    amount_due: int | None,
    currency: str | None,
    next_attempt: int | None,
    invoice_url: str | None,
    lang: str = STANDARD,
) -> bool:
    intro = t(
        "failed.intro", lang,
        amount=_money(amount_due, currency, lang),
        next=_next_attempt_text(next_attempt, lang),
    )
    rechnung = f'\n{t("failed.openInvoice", lang)}: {invoice_url}\n' if invoice_url else ""
    body = f"""{_greeting(name, lang)}

{textwrap.fill(intro, width=76)}

{textwrap.fill(t("failed.check", lang), width=76)}
{rechnung}
{t("signoff", lang)}
"""
    return send_email(
        email, t("failed.subject", lang), body,
        _payment_failed_html(name, amount_due, currency, next_attempt, invoice_url, lang),
    )


def _cancellation_scheduled_html(
    name: str, access_ends_at: int | None, lang: str = STANDARD, gesperrt: bool = False
) -> str:
    art = ".ban" if gesperrt else ""
    teile = [_p(t(f"cancelled.intro{art}", lang, date=_date_from_unix(access_ends_at, lang)))]
    if not gesperrt:
        teile.append(_p(t("cancelled.undo", lang)))
    return _email_shell(
        t(f"cancelled.eyebrow{art}", lang), _greeting_html(name, lang), "\n".join(teile), lang=lang
    )


def send_cancellation_scheduled(
    email: str,
    name: str,
    access_ends_at: int | None,
    lang: str = STANDARD,
    gesperrt: bool = False,
) -> bool:
    """``gesperrt``: Das Abo endet wegen einer Kontosperre, nicht auf Wunsch."""
    art = ".ban" if gesperrt else ""
    absaetze = [t(f"cancelled.intro{art}", lang, date=_date_from_unix(access_ends_at, lang))]
    if not gesperrt:
        absaetze.append(t("cancelled.undo", lang))
    text = "\n\n".join(textwrap.fill(absatz, width=76) for absatz in absaetze)
    body = f"""{_greeting(name, lang)}

{text}

{t("signoff", lang)}
"""
    return send_email(
        email, t(f"cancelled.subject{art}", lang), body,
        _cancellation_scheduled_html(name, access_ends_at, lang, gesperrt),
    )


def _subscription_ended_html(name: str, lang: str = STANDARD, gesperrt: bool = False) -> str:
    body = _p(t("ended.intro.ban" if gesperrt else "ended.intro", lang))
    return _email_shell(t("ended.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_subscription_ended(
    email: str, name: str, lang: str = STANDARD, gesperrt: bool = False
) -> bool:
    body = f"""{_greeting(name, lang)}

{textwrap.fill(t("ended.intro.ban" if gesperrt else "ended.intro", lang), width=76)}

{t("signoff", lang)}
"""
    return send_email(
        email, t("ended.subject", lang), body, _subscription_ended_html(name, lang, gesperrt)
    )


# Die Mails "Dein Gratismonat läuft ab" und "... ist beendet" standen hier bis
# zum 10.09.2026. Es gibt keinen Probemonat mehr, weil die Plattform dauerhaft
# kostenlos ist - siehe email_jobs.run_daily_emails(). Wer je eine
# Premium-bezogene Mail braucht: Stripe erzeugt dafuer Ereignisse, der passende
# Ort ist routers/billing.handle_stripe_event().


# ---------------------------------------------------------------------------
# Aktivitäts-Benachrichtigungen (neues Match, wartende Profile, Inaktivität,
# offene Likes ohne Match)
#
# Anders als die Abrechnungs- und Moderationsmails sind das die einzigen
# abbestellbaren Nachrichten: jede hat im Profil unter "Benachrichtigungen"
# einen eigenen Schalter (siehe notifications.py). Der Hinweis darauf steht
# deshalb in jedem dieser Texte.
# ---------------------------------------------------------------------------


def _notify_opt_out(lang: str = STANDARD) -> str:
    return t("notify.optOut", lang)


#: Bleibt als Modulkonstante erhalten - Tests lesen sie.
_NOTIFY_OPT_OUT = TEXTE["notify.optOut"]["de"]


def _app_link(ziel: str = "") -> str:
    """Link in die App auf den passenden Reiter (Wunsch des Betreibers,
    17.10.2026): Bis dahin sagten diese Mails nur "in FLEXR", ohne Link.

    Dieselben Ziele wie die Push-Mitteilungen (``target`` in notifications.py).
    Seit 21.10.2026 ``/app/open/<ziel>`` statt ``/app/?open=<ziel>``: Der Pfad
    ist in der Android-App (ab 2.7.38) als App Link eingetragen, mit
    installierter App oeffnet der Knopf also die App. Ohne App liefert nginx
    darunter die Web-App aus, die den Reiter genauso oeffnet - auch wenn man
    sich erst noch einloggen muss (``zielAusAdresse``/``oeffneZiel`` in
    frontend/app/index.html). Leeres Ziel: nur die App oeffnen."""
    return f"{settings.frontend_url.rstrip('/')}/app/open/{ziel}"


def _new_match_html(name: str, match_name: str, lang: str = STANDARD) -> str:
    body = "\n".join([
        _p(t("match.intro", lang, other=match_name)),
        _button_html(_app_link("matches"), t("match.cta", lang)),
        _p(_notify_opt_out(lang)),
    ])
    return _email_shell(t("match.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_new_match(email: str, name: str, match_name: str, lang: str = STANDARD) -> bool:
    body = f"""{_greeting(name, lang)}

{textwrap.fill(t("match.intro", lang, other=match_name), width=76)}

{t("match.cta", lang)}: {_app_link("matches")}

{textwrap.fill(_notify_opt_out(lang), width=76)}

{t("signoff", lang)}
"""
    return send_email(
        email, t("match.subject", lang, other=match_name), body,
        _new_match_html(name, match_name, lang),
    )


def _queue_waiting_html(name: str, count: int, lang: str = STANDARD) -> str:
    body = "\n".join([
        _p(t("queue.intro", lang, count=count)),
        _button_html(_app_link("swipe"), t("queue.cta", lang)),
        _p(_notify_opt_out(lang)),
    ])
    return _email_shell(t("queue.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_queue_waiting(email: str, name: str, count: int, lang: str = STANDARD) -> bool:
    body = f"""{_greeting(name, lang)}

{textwrap.fill(t("queue.intro", lang, count=count), width=76)}

{t("queue.cta", lang)}: {_app_link("swipe")}

{textwrap.fill(_notify_opt_out(lang), width=76)}

{t("signoff", lang)}
"""
    return send_email(
        email, t("queue.subject", lang, count=count), body,
        _queue_waiting_html(name, count, lang),
    )


def _pending_likes_intro(count: int, lang: str) -> str:
    # Ein/mehrere Mitglieder: Deutsch und Englisch beugen an verschiedenen
    # Stellen ("hat"/"haben" gegen "liked"/"liked"), deshalb zwei ganze Saetze
    # statt zusammengesetzter Wortbausteine.
    schluessel = "likes.intro.one" if count == 1 else "likes.intro.many"
    return t(schluessel, lang, count=count)


def _pending_likes_html(name: str, count: int, lang: str = STANDARD) -> str:
    body = "\n".join([
        _p(_pending_likes_intro(count, lang)),
        _button_html(_app_link("swipe"), t("likes.cta", lang)),
        _p(_notify_opt_out(lang)),
    ])
    return _email_shell(t("likes.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_pending_likes(email: str, name: str, count: int, lang: str = STANDARD) -> bool:
    subject = (
        t("likes.subject.one", lang) if count == 1
        else t("likes.subject.many", lang, count=count)
    )
    body = f"""{_greeting(name, lang)}

{textwrap.fill(_pending_likes_intro(count, lang), width=76)}

{t("likes.cta", lang)}: {_app_link("swipe")}

{textwrap.fill(_notify_opt_out(lang), width=76)}

{t("signoff", lang)}
"""
    return send_email(email, subject, body, _pending_likes_html(name, count, lang))


def _inactivity_html(name: str, days: int, lang: str = STANDARD) -> str:
    body = "\n".join([
        _p(t("inactive.intro", lang, days=days)),
        _button_html(_app_link("swipe"), t("inactive.cta", lang)),
        _p(_notify_opt_out(lang)),
    ])
    return _email_shell(t("inactive.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_inactivity_reminder(
    email: str, name: str, days: int, lang: str = STANDARD
) -> bool:
    body = f"""{_greeting(name, lang)}

{textwrap.fill(t("inactive.intro", lang, days=days), width=76)}

{t("inactive.cta", lang)}: {_app_link("swipe")}

{textwrap.fill(_notify_opt_out(lang), width=76)}

{t("signoff", lang)}
"""
    return send_email(
        email, t("inactive.subject", lang), body, _inactivity_html(name, days, lang),
    )


# ---------------------------------------------------------------------------
# Bestätigung der Selbstlöschung (30-Tage-Karenzzeit)
#
# Wird unmittelbar bei DELETE /api/profiles/me verschickt (siehe
# routers/profiles.py). Erklärt, was mit der Karenzzeit passiert und dass eine
# Reaktivierung per erneutem Login möglich ist (siehe routers/auth.reactivate).
# ---------------------------------------------------------------------------

DELETION_SUBJECT = TEXTE["deletion.subject"]["de"]


def _deletion_points(purge_date: str, grace_days: int, lang: str) -> list[str]:
    return [
        t("deletion.point1", lang),
        t("deletion.point2", lang, date=purge_date, days=grace_days),
        t("deletion.point3", lang),
    ]


def _deletion_text(
    name: str, purge_date: str, grace_days: int, lang: str = STANDARD
) -> str:
    punkte = "\n".join(
        textwrap.fill(p, width=72, initial_indent="  - ", subsequent_indent="    ")
        for p in _deletion_points(purge_date, grace_days, lang)
    )
    return f"""{_greeting(name, lang)}

{textwrap.fill(t("deletion.intro", lang), width=76)}

{t("deletion.whatItMeans", lang)}

{punkte}

{textwrap.fill(t("deletion.reactivate", lang, date=purge_date), width=76)}

{textwrap.fill(t("deletion.notYou", lang, support=settings.support_email), width=76)}

{t("deletion.privacy", lang)}

{t("signoff", lang)}
"""


def _deletion_html(
    name: str, purge_date: str, grace_days: int, lang: str = STANDARD
) -> str:
    body = "\n".join([
        _p(t("deletion.intro", lang)),
        _ul(_deletion_points(purge_date, grace_days, lang)),
        _p(t("deletion.reactivate", lang, date=purge_date)),
        _p(t("deletion.notYou", lang, support=settings.support_email)),
        _p(t("deletion.privacy", lang)),
    ])
    return _email_shell(t("deletion.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_account_deletion_confirmation(
    email: str, name: str, purge_at: datetime, grace_days: int, lang: str = STANDARD
) -> bool:
    """Bestätigung der Selbstlöschung, mit kurzen Wiederholungen bei Fehlschlag.

    Analog zur Rücktrittsbestätigung: Die Löschung selbst ist zu diesem
    Zeitpunkt schon in der DB vollzogen (deleted_at gesetzt) - ein einzelner
    SMTP-Aussetzer soll die Bestätigung trotzdem nicht kippen lassen.
    """
    purge_date = _date_from_naive_utc(purge_at, lang)
    return send_email_with_retry(
        to_address=email,
        subject=t("deletion.subject", lang),
        text_body=_deletion_text(name, purge_date, grace_days, lang),
        html_body=_deletion_html(name, purge_date, grace_days, lang),
        attempts=2,
        delay_seconds=1,
    )


# ---------------------------------------------------------------------------
# Verifizierung und Moderation
# ---------------------------------------------------------------------------


def _decision_html(
    name: str,
    eyebrow: str,
    detail: str,
    lang: str = STANDARD,
    button: tuple[str, str] | None = None,
) -> str:
    """Gebrandete Fassung im selben Look wie _verify_html - fuer kurze
    Status-Mails, wahlweise mit einem Knopf (Link, Beschriftung)."""
    name_safe = html.escape(name)
    detail_html = html.escape(detail).replace("\n", "<br>")
    knopf = _button_html(*button) if button else ""
    return f"""<!doctype html>
<html lang="{t("html.lang", lang)}">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"></head>
<body style="margin:0;padding:24px;background:#0f0f11;font-family:Helvetica,Arial,sans-serif;color:#e8e8ea;">
  <div style="max-width:520px;margin:0 auto;background:#17171a;border:1px solid #2a2a30;border-radius:16px;padding:28px;font-family:Helvetica,Arial,sans-serif;color:#e8e8ea;">
{_header_html(eyebrow)}
    <h1 style="margin:0 0 18px;font-size:22px;line-height:1.3;color:#ffffff;">{t("greeting", lang, name=name_safe)}</h1>
    <p style="margin:0 0 22px;font-size:15px;line-height:1.6;">
      {detail_html}
    </p>
    {knopf}
    <p style="margin:0;font-size:13px;line-height:1.6;color:#a0a0a8;">
      {html.escape(t("decision.openApp", lang))}
      <a href="mailto:{settings.support_email}" style="color:#e8e8ea;">{settings.support_email}</a>.
    </p>
  </div>
</body>
</html>
"""


def send_verification_decision(
    email: str,
    name: str,
    outcome: str,
    reason: str | None = None,
    redo_selfie: bool = False,
    lang: str = STANDARD,
    photos_pending: bool = False,
    promo_until: date | None = None,
) -> bool:
    """``photos_pending``: freigeschaltet, aber noch keine MIN_PHOTOS Fotos
    freigegeben - dann sagt die Mail, dass man in der Suche erst danach
    erscheint (Fotos werden getrennt moderiert). ``promo_until``: Premium aus
    der Prüfungs-Aktion geschenkt (app/promo.py) - bis zu diesem Tag."""
    # Wo es weitergeht, ein Knopf direkt in die Web-App (Wunsch des
    # Betreibers, 14.10.2026): Bis dahin stand in der Freischalt-Mail nur
    # "Oeffne FLEXR" - ohne Link, wer am Rechner las, musste die Seite suchen.
    # Seit 21.10.2026 ueber _app_link, damit der Knopf mit installierter
    # Android-App die App oeffnet.
    button = None
    if outcome == "approved":
        subject = t("verified.subject", lang)
        eyebrow = t("verified.eyebrow", lang)
        detail = t("verified.detail", lang)
        if photos_pending:
            detail = f'{detail}\n\n{t("verified.photosPending", lang, min=MIN_PHOTOS)}'
        if promo_until is not None:
            detail = f'{detail}\n\n{t("verified.promo", lang, date=_plain_date(promo_until, lang))}'
        button = (_app_link("swipe"), t("verified.cta", lang))
    elif outcome == "reupload_required":
        subject = t("reupload.subject", lang)
        eyebrow = t("reupload.eyebrow", lang)
        umfang = t("reupload.both" if redo_selfie else "reupload.idOnly", lang)
        detail = t(
            "reupload.detail", lang,
            what=umfang, reason=reason or t("reupload.fallbackReason", lang),
        )
        button = (_app_link(), t("reupload.cta", lang))
    else:
        subject = t("rejected.subject", lang)
        eyebrow = t("rejected.eyebrow", lang)
        detail = t(
            "rejected.detail", lang, reason=reason or t("rejected.fallbackReason", lang)
        )
    link_zeile = f"{button[1]}: {button[0]}\n\n" if button else ""
    body = f"""{_greeting(name, lang)}

{detail}

{link_zeile}{t("decision.openApp.text", lang)}

{t("signoff", lang)}
"""
    return send_email_with_retry(
        email, subject, body, _decision_html(name, eyebrow, detail, lang, button),
        attempts=2, delay_seconds=1,
    )


def _verification_required_html(name: str, lang: str = STANDARD) -> str:
    body = "\n".join([
        _p(t("required.intro", lang)),
        _p(t("required.steps", lang)),
    ])
    return _email_shell(t("required.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_verification_required(email: str, name: str, lang: str = STANDARD) -> bool:
    body = f"""{_greeting(name, lang)}

{textwrap.fill(t("required.intro", lang), width=76)}

{textwrap.fill(t("required.steps", lang), width=76)}

{t("required.questions", lang)}

{t("signoff", lang)}
"""
    return send_email_with_retry(
        email,
        t("required.subject", lang),
        body,
        _verification_required_html(name, lang),
        attempts=2,
        delay_seconds=1,
    )


def _verification_reminder_intro(next_step: str, missing_photos: int, lang: str) -> str:
    """Der eine Satz, der sagt, was fehlt. Fehlende Profilfotos zuerst: Ohne
    sie laesst der Pruefbildschirm nicht weiter, auch wenn das Selfie schon
    da ist."""
    if missing_photos > 0:
        danach = t(
            "remind.photos.thenDocument" if next_step == "document"
            else "remind.photos.thenSelfie",
            lang,
        )
        return f'{t("remind.photos", lang, min=MIN_PHOTOS, missing=missing_photos)} {danach}'
    return t("remind.document" if next_step == "document" else "remind.selfie", lang)


def _verification_reminder_html(
    name: str, next_step: str, missing_photos: int, lang: str = STANDARD
) -> str:
    body = "\n".join([
        _p(_verification_reminder_intro(next_step, missing_photos, lang)),
        _p(t("remind.idHint", lang)),
        _button_html(_app_link(), t("remind.cta", lang)),
        _p(t("remind.optOut", lang)),
    ])
    return _email_shell(t("remind.eyebrow", lang), _greeting_html(name, lang), body, lang=lang)


def send_verification_reminder(
    email: str, name: str, next_step: str, missing_photos: int = 0, lang: str = STANDARD
) -> bool:
    """Erinnerung an eine angefangene Alters- und Identitaetspruefung.

    ``next_step`` ist der Schritt laut verification_service.next_step_for
    ("selfie" oder "document"), ``missing_photos`` wie viele Profilfotos bis
    MIN_PHOTOS fehlen. Wann sie verschickt wird, entscheidet email_jobs.py.
    """
    body = f"""{_greeting(name, lang)}

{textwrap.fill(_verification_reminder_intro(next_step, missing_photos, lang), width=76)}

{textwrap.fill(t("remind.idHint", lang), width=76)}

{t("remind.cta", lang)}: {_app_link()}

{textwrap.fill(t("remind.optOut", lang), width=76)}

{t("signoff", lang)}
"""
    return send_email(
        email,
        t("remind.subject", lang),
        body,
        _verification_reminder_html(name, next_step, missing_photos, lang),
    )


def _plain_date(value: date, lang: str) -> str:
    """Kalendertag ohne Uhrzeit, wie message_texts.format_date."""
    if message_texts.normalise(lang) == "en":
        return f"{value.day} {value.strftime('%B %Y')}"
    return value.strftime("%d.%m.%Y")


def send_deletion_warning(
    email: str, name: str, deletion_date: date, lang: str = STANDARD
) -> bool:
    """Wochenmail: Konto ohne eingereichten Ausweis wird am ``deletion_date``
    gelöscht. Wann sie verschickt wird, entscheidet email_jobs.py."""
    datum = _plain_date(deletion_date, lang)
    absaetze = [
        t("deadline.intro", lang),
        t("deadline.rule", lang, date=datum),
        t("deadline.keep", lang),
        t("remind.idHint", lang),
    ]
    text_body = "\n\n".join([
        _greeting(name, lang),
        *(textwrap.fill(a, width=76) for a in absaetze),
        f'{t("remind.cta", lang)}: {_app_link()}',
        textwrap.fill(t("deadline.optOut", lang, date=datum), width=76),
        t("signoff", lang),
    ]) + "\n"
    body = "\n".join([
        *(_p(a) for a in absaetze),
        _button_html(_app_link(), t("remind.cta", lang)),
        _p(t("deadline.optOut", lang, date=datum)),
    ])
    return send_email(
        email,
        t("deadline.subject", lang, date=datum),
        text_body,
        _email_shell(t("deadline.eyebrow", lang), _greeting_html(name, lang), body, lang=lang),
    )


def _gym_short(gym: str | None) -> str:
    """Nur der Studioname: gespeichert ist "Name — Adresse"."""
    return (gym or "").split(" — ")[0].strip()


def send_verification_nudge(
    email: str,
    name: str,
    number: int,
    missing_photos: int = 0,
    lang: str = STANDARD,
    gym: str | None = None,
    deletion_date: date | None = None,
    promo: bool = False,
) -> bool:
    """Folge an Konten mit Fotos, aber ohne begonnene Prüfung (Mail 1-3).

    ``promo``: Die Prüfungs-Aktion (app/promo.py) hat noch Plätze - dann nennt
    jede Mail das Geschenk, ohne Restzahl.

    1: was fehlt, 2: warum wir prüfen, 3: was entgeht (mit Löschdatum, falls
    die Frist läuft). Wann welche geht, entscheidet email_jobs.py.
    """
    if number not in (1, 2, 3):
        raise ValueError(f"Mail {number} gibt es in der Folge nicht")
    liste: list[str] = []
    if number == 1:
        absaetze = [
            _verification_reminder_intro("selfie", missing_photos, lang)
            if missing_photos > 0 else t("nudge1.intro", lang),
            t("remind.idHint", lang),
        ]
    elif number == 2:
        absaetze = [t("nudge2.intro", lang), t("nudge2.why", lang), t("remind2.heading", lang)]
        liste = [t(f"remind2.{punkt}", lang) for punkt in ("use", "human", "redact", "delete")]
    else:
        studio = _gym_short(gym)
        absaetze = [
            t("nudge3.introGym", lang, gym=studio) if studio else t("nudge3.intro", lang),
        ]
        if missing_photos > 0:
            absaetze.append(_verification_reminder_intro("selfie", missing_photos, lang))
        absaetze.append(t("nudge3.steps", lang))
        if deletion_date is not None:
            absaetze.append(t("nudge3.deadline", lang, date=_plain_date(deletion_date, lang)))
    if promo:
        absaetze.insert(1, t("nudge.promo", lang, months=settings.promo_premium_months))

    link = _app_link()
    cta = t("nudge.cta", lang)
    liste_text = "\n".join(
        textwrap.fill(punkt, width=76, initial_indent="- ", subsequent_indent="  ")
        for punkt in liste
    )
    text_body = "\n\n".join([
        _greeting(name, lang),
        *(textwrap.fill(a, width=76) for a in absaetze),
        *([liste_text] if liste else []),
        f"{cta}: {link}",
        textwrap.fill(t("remind.optOut", lang), width=76),
        t("signoff", lang),
    ]) + "\n"
    liste_html = "".join(f"<li>{html.escape(punkt)}</li>" for punkt in liste)
    body = "\n".join([
        *(_p(a) for a in absaetze),
        *(
            [f'<ul style="margin:0 0 18px;padding-left:20px;font-size:15px;line-height:1.7;">{liste_html}</ul>']
            if liste else []
        ),
        _button_html(link, cta),
        _p(t("remind.optOut", lang)),
    ])
    return send_email(
        email,
        t(f"nudge{number}.subject", lang),
        text_body,
        _email_shell(t(f"nudge{number}.eyebrow", lang), _greeting_html(name, lang), body, lang=lang),
    )


def send_promo_ending(email: str, name: str, end_date: date, lang: str = STANDARD) -> bool:
    """Geschenktes Premium (app/promo.py) endet in einer Woche."""
    datum = _plain_date(end_date, lang)
    absaetze = [
        t("promoEnd.intro", lang, date=datum),
        t("promoEnd.after", lang, likes=settings.free_daily_likes, chats=settings.free_open_chats),
    ]
    link = _app_link()
    text_body = "\n\n".join([
        _greeting(name, lang),
        *(textwrap.fill(a, width=76) for a in absaetze),
        f'{t("promoEnd.cta", lang)}: {link}',
        t("signoff", lang),
    ]) + "\n"
    body = "\n".join([*(_p(a) for a in absaetze), _button_html(link, t("promoEnd.cta", lang))])
    return send_email(
        email,
        t("promoEnd.subject", lang, date=datum),
        text_body,
        _email_shell(t("promoEnd.eyebrow", lang), _greeting_html(name, lang), body, lang=lang),
    )


def _id_second_reminder_intro(missing_photos: int, lang: str) -> str:
    if missing_photos > 0:
        return _verification_reminder_intro("document", missing_photos, lang)
    return t("remind2.intro", lang)


def send_id_second_reminder(
    email: str, name: str, missing_photos: int = 0, lang: str = STANDARD
) -> bool:
    """Zweite Erinnerung beim Ausweis: erklaert, wozu wir ihn brauchen.

    Wann sie verschickt wird, entscheidet email_jobs.py.
    """
    intro = _id_second_reminder_intro(missing_photos, lang)
    punkte = [
        t(f"remind2.{punkt}", lang) for punkt in ("use", "human", "redact", "delete")
    ]
    liste_text = "\n".join(
        textwrap.fill(punkt, width=76, initial_indent="- ", subsequent_indent="  ")
        for punkt in punkte
    )
    text_body = f"""{_greeting(name, lang)}

{textwrap.fill(intro, width=76)}

{textwrap.fill(t("remind2.why", lang), width=76)}

{t("remind2.heading", lang)}

{liste_text}

{t("remind.cta", lang)}: {_app_link()}

{textwrap.fill(t("remind.optOut", lang), width=76)}

{t("signoff", lang)}
"""
    liste_html = "".join(f"<li>{html.escape(punkt)}</li>" for punkt in punkte)
    body = "\n".join([
        _p(intro),
        _p(t("remind2.why", lang)),
        _p(t("remind2.heading", lang)),
        f'<ul style="margin:0 0 18px;padding-left:20px;font-size:15px;line-height:1.7;">{liste_html}</ul>',
        _button_html(_app_link(), t("remind.cta", lang)),
        _p(t("remind.optOut", lang)),
    ])
    return send_email(
        email,
        t("remind2.subject", lang),
        text_body,
        _email_shell(t("remind2.eyebrow", lang), _greeting_html(name, lang), body, lang=lang),
    )


def send_gym_decision(
    email: str, name: str, gym_name: str, approved: bool, lang: str = STANDARD
) -> bool:
    """Entscheidung ueber einen Gym-Vorschlag (admin.approve_gym/reject_gym).

    Bei Ablehnung bittet die Mail, ein Gym aus der Liste zu waehlen: Bis dahin
    ist das Deck leer, das Konto in keinem fremden Deck und das Profil laesst
    sich nicht speichern (das abgelehnte Gym gilt nirgends mehr).
    """
    art = "gymok" if approved else "gymno"
    absaetze = [t(f"{art}.detail", lang, gym=gym_name)]
    if not approved:
        absaetze.append(t("gymno.action", lang))
    link = _app_link("" if approved else "account")
    cta = t(f"{art}.cta", lang)
    text_body = "\n\n".join([
        _greeting(name, lang),
        *(textwrap.fill(a, width=76, break_on_hyphens=False) for a in absaetze),
        f"{cta}: {link}",
        t("signoff", lang),
    ]) + "\n"
    body = "\n".join([*(_p(a) for a in absaetze), _button_html(link, cta)])
    return send_email(
        email,
        t(f"{art}.subject", lang),
        text_body,
        _email_shell(t(f"{art}.eyebrow", lang), _greeting_html(name, lang), body, lang=lang),
    )


def _moderation_decision_html(
    name: str, measure: str, summary: str, details: list[str] | None, appeal: bool,
    lang: str = STANDARD,
) -> str:
    parts = [_p(measure), _p(f'{t("moderation.reasonLabel", lang)}: {summary}')]
    detail_items = [line for line in (details or []) if line]
    if detail_items:
        parts.append(_p(t("moderation.detailsLabel", lang)))
        parts.append(_ul(detail_items))
    if appeal:
        parts.append(_p(t("moderation.appeal", lang)))
    return _email_shell(
        t("moderation.eyebrow", lang), _greeting_html(name, lang), "\n".join(parts), lang=lang
    )


def send_moderation_decision(
    email: str,
    name: str,
    measure: str,
    summary: str,
    details: list[str] | None = None,
    appeal: bool = True,
    lang: str = STANDARD,
) -> bool:
    detail_text = "\n".join(f"- {line}" for line in (details or []) if line)
    if detail_text:
        detail_text = f'\n\n{t("moderation.detailsLabel", lang)}\n' + detail_text
    appeal_text = ""
    if appeal:
        appeal_text = "\n\n" + textwrap.fill(t("moderation.appeal", lang), width=76)
    body = f"""{_greeting(name, lang)}

{measure}

{t("moderation.reasonLabel", lang)}: {summary}{detail_text}{appeal_text}

{t("signoff", lang)}
"""
    return send_email_with_retry(
        email, t("moderation.subject", lang), body,
        _moderation_decision_html(name, measure, summary, details, appeal, lang),
        attempts=2, delay_seconds=1,
    )


def _photo_rejected_html(
    name: str, reason: str, lang: str = STANDARD, hidden: bool = False
) -> str:
    teile = [
        _p(t("photo.intro", lang)),
        _p(f'{t("photo.reasonLabel", lang)}: {reason}'),
    ]
    if hidden:
        teile.append(_p(t("photo.hidden", lang, min=MIN_PHOTOS)))
    teile.append(_p(t("photo.retry", lang)))
    return _email_shell(
        t("photo.eyebrow", lang), _greeting_html(name, lang), "\n".join(teile), lang=lang
    )


def send_photo_rejected(
    email: str, name: str, reason: str, lang: str = STANDARD, hidden: bool = False
) -> bool:
    """``hidden``: Nach dieser Ablehnung bleiben weniger als MIN_PHOTOS
    freigegebene Fotos - das Profil erscheint in keiner Suche mehr, und die
    Mail sagt das."""
    unsichtbar = (
        f'{textwrap.fill(t("photo.hidden", lang, min=MIN_PHOTOS), width=76)}\n\n' if hidden else ""
    )
    body = f"""{_greeting(name, lang)}

{textwrap.fill(t("photo.intro", lang), width=76)}

{t("photo.reasonLabel", lang)}: {reason}

{unsichtbar}{textwrap.fill(t("photo.retry", lang), width=76)}

{t("signoff", lang)}
"""
    return send_email_with_retry(
        email, t("photo.subject", lang), body, _photo_rejected_html(name, reason, lang, hidden),
        attempts=2, delay_seconds=1,
    )


def _report_decision_html(
    reference: str, outcome: str, reason: str, lang: str = STANDARD,
    name: str | None = None,
) -> str:
    body = "\n".join([
        _p(t("report.intro", lang, reference=reference)),
        _kv_rows_html([
            (t("report.outcomeLabel", lang), outcome),
            (t("report.reasonLabel", lang), reason),
        ]),
        _p(t("report.appeal", lang)),
    ])
    return _email_shell(
        t("report.eyebrow", lang), _anrede_html(name, lang), body, lang=lang
    )


def send_report_decision(
    email: str, reference: str, outcome: str, reason: str, lang: str = STANDARD,
    name: str | None = None,
) -> bool:
    body = f"""{_anrede(name, lang)}

{t("report.intro", lang, reference=reference)}

{t("report.outcomeLabel", lang)}: {outcome}
{t("report.reasonLabel", lang)}: {reason}

{textwrap.fill(t("report.appeal", lang), width=76)}

{t("signoff", lang)}
"""
    return send_email_with_retry(
        email, t("report.subject", lang, reference=reference), body,
        _report_decision_html(reference, outcome, reason, lang, name),
        attempts=2, delay_seconds=1,
    )


# ---------------------------------------------------------------------------
# Rücktrittsbestätigung (§ 13a Abs. 4 FAGG)
#
# Die Bestätigung muss auf einem dauerhaften Datenträger erfolgen und den
# Inhalt der Erklärung samt Datum und Uhrzeit wiedergeben. Deshalb steht der
# Wortlaut hier vollständig in der Mail und nicht nur ein "Wir haben Ihren
# Widerruf erhalten".
#
# Der Wortlaut selbst (declaration_text) wird NICHT uebersetzt: Er ist der
# Nachweis, nicht die Darstellung - gespeichert wurde, was gespeichert wurde
# (siehe routers/withdrawal.build_declaration_text). Uebersetzt wird nur, was
# ihn umgibt.
# ---------------------------------------------------------------------------

WITHDRAWAL_SUBJECT = TEXTE["withdrawal.subject"]["de"]


def _withdrawal_rows(
    reference: str, received_at: str, contract_reference: str | None, lang: str
) -> list[tuple[str, str]]:
    return [
        (t("withdrawal.kv.reference", lang), reference),
        (
            t("withdrawal.kv.receivedAt", lang),
            t("withdrawal.kv.timezone", lang, received=received_at),
        ),
        (
            t("withdrawal.kv.contract", lang),
            contract_reference or t("value.none", lang),
        ),
    ]


def _withdrawal_folge(subscription_stopped: bool, lang: str) -> str:
    return t("withdrawal.stopped" if subscription_stopped else "withdrawal.pending", lang)


def _withdrawal_text(
    name: str,
    reference: str,
    received_at: str,
    declaration_text: str,
    contract_reference: str | None,
    subscription_stopped: bool = False,
    lang: str = STANDARD,
) -> str:
    return f"""{_greeting(name, lang)}

{textwrap.fill(t("withdrawal.intro", lang), width=76)}

{_kv_rows_text(_withdrawal_rows(reference, received_at, contract_reference, lang))}

{t("withdrawal.wording", lang)}

{declaration_text}

{textwrap.fill(_withdrawal_folge(subscription_stopped, lang), width=76)}

{t("questions.reply", lang)}

{_operator_block_text()}"""


def _withdrawal_html(
    name: str,
    reference: str,
    received_at: str,
    declaration_text: str,
    contract_reference: str | None,
    subscription_stopped: bool = False,
    lang: str = STANDARD,
) -> str:
    declaration_html = html.escape(declaration_text).replace(chr(10), "<br>")
    body = "\n".join([
        _p(t("withdrawal.intro", lang)),
        _kv_rows_html(_withdrawal_rows(reference, received_at, contract_reference, lang)),
        _p(t("withdrawal.wording", lang)),
        f'    <blockquote style="margin:0 0 18px;padding:2px 16px;'
        f'border-left:2px solid #2a2a30;font-size:14px;line-height:1.6;'
        f'color:#c8c8ce;">{declaration_html}</blockquote>',
        _p(_withdrawal_folge(subscription_stopped, lang)),
    ])
    return _email_shell(
        t("withdrawal.eyebrow", lang), _greeting_html(name, lang), body,
        _operator_footer_html(), lang,
    )


def send_withdrawal_confirmation(
    email: str,
    name: str,
    reference: str,
    received_at: str,
    declaration_text: str,
    contract_reference: str | None = None,
    subscription_stopped: bool = False,
    lang: str = STANDARD,
) -> bool:
    """Unverzügliche Bestätigung einer Rücktrittserklärung.

    § 13a Abs. 4 FAGG verlangt diese Bestätigung "unverzüglich" - ein
    einzelner SMTP-Fehlschlag (Netzwerk-Hänger, Server kurz nicht erreichbar)
    darf sie deshalb nicht endgültig verhindern. send_email_with_retry()
    versucht es mit kurzen Pausen erneut, bevor endgültig aufgegeben wird;
    die Erklärung selbst ist zu diesem Zeitpunkt schon gespeichert (siehe
    routers/withdrawal.py) und geht so oder so nicht verloren.

    Rechtsverbindlich ist text_body (Wortlaut der Erklärung, unveraendert);
    html_body ist nur eine gebrandete Darstellung desselben Inhalts.
    """
    return send_email_with_retry(
        to_address=email,
        subject=t("withdrawal.subject", lang, reference=reference),
        text_body=_withdrawal_text(
            name, reference, received_at, declaration_text, contract_reference,
            subscription_stopped, lang,
        ),
        html_body=_withdrawal_html(
            name, reference, received_at, declaration_text, contract_reference,
            subscription_stopped, lang,
        ),
    )


# ---------------------------------------------------------------------------
# Kündigungsbestätigung (Kündigungsbutton, § 312k Abs. 4 BGB)
# ---------------------------------------------------------------------------

def _cancellation_rows(
    reference: str, received_at: str, contract_reference: str | None,
    kind: str, end_text: str, lang: str,
) -> list[tuple[str, str]]:
    return [
        (t("cancellation.kv.reference", lang), reference),
        (
            t("cancellation.kv.receivedAt", lang),
            t("withdrawal.kv.timezone", lang, received=received_at),
        ),
        (
            t("cancellation.kv.contract", lang),
            contract_reference or t("value.none", lang),
        ),
        (t("cancellation.kv.kind", lang), t(f"cancellation.kind.{kind}", lang)),
        (t("cancellation.kv.end", lang), end_text),
    ]


def _cancellation_text(
    name: str, reference: str, received_at: str, declaration_text: str,
    contract_reference: str | None, kind: str, end_text: str, done: bool,
    lang: str = STANDARD,
) -> str:
    rows = _cancellation_rows(reference, received_at, contract_reference, kind, end_text, lang)
    folge = t("cancellation.done" if done else "cancellation.pending", lang)
    return f"""{_greeting(name, lang)}

{textwrap.fill(t("cancellation.intro", lang), width=76)}

{_kv_rows_text(rows)}

{t("cancellation.wording", lang)}

{declaration_text}

{textwrap.fill(folge, width=76)}

{t("questions.reply", lang)}

{_operator_block_text()}"""


def _cancellation_html(
    name: str, reference: str, received_at: str, declaration_text: str,
    contract_reference: str | None, kind: str, end_text: str, done: bool,
    lang: str = STANDARD,
) -> str:
    rows = _cancellation_rows(reference, received_at, contract_reference, kind, end_text, lang)
    declaration_html = html.escape(declaration_text).replace(chr(10), "<br>")
    body = "\n".join([
        _p(t("cancellation.intro", lang)),
        _kv_rows_html(rows),
        _p(t("cancellation.wording", lang)),
        f'    <blockquote style="margin:0 0 18px;padding:2px 16px;'
        f'border-left:2px solid #2a2a30;font-size:14px;line-height:1.6;'
        f'color:#c8c8ce;">{declaration_html}</blockquote>',
        _p(t("cancellation.done" if done else "cancellation.pending", lang)),
    ])
    return _email_shell(
        t("cancellation.eyebrow", lang), _greeting_html(name, lang), body,
        _operator_footer_html(), lang,
    )


def send_cancellation_confirmation(
    email: str,
    name: str,
    reference: str,
    received_at: str,
    declaration_text: str,
    contract_reference: str | None,
    kind: str,
    end_text: str,
    done: bool,
    lang: str = STANDARD,
) -> bool:
    """Unverzügliche Eingangsbestätigung einer Kündigung (§ 312k Abs. 4 BGB):
    Inhalt, Datum und Uhrzeit des Zugangs und der Beendigungszeitpunkt.

    Wie beim Rücktritt mit Wiederholungen - die Erklärung ist zu diesem
    Zeitpunkt schon gespeichert (routers/cancellation.py)."""
    return send_email_with_retry(
        to_address=email,
        subject=t("cancellation.subject", lang, reference=reference),
        text_body=_cancellation_text(
            name, reference, received_at, declaration_text, contract_reference,
            kind, end_text, done, lang,
        ),
        html_body=_cancellation_html(
            name, reference, received_at, declaration_text, contract_reference,
            kind, end_text, done, lang,
        ),
    )


# ---------------------------------------------------------------------------
# Empfangsbestätigung einer DSA-Meldung (Art. 16 Abs. 4)
# ---------------------------------------------------------------------------

NOTICE_SUBJECT = TEXTE["notice.subject"]["de"]


def _notice_rows(
    reference: str, received_at: str, category_label: str, lang: str
) -> list[tuple[str, str]]:
    return [
        (t("notice.kv.reference", lang), reference),
        (t("notice.kv.receivedAt", lang), received_at),
        (t("notice.kv.category", lang), category_label),
    ]


def _notice_text(
    reference: str, received_at: str, category_label: str, lang: str = STANDARD,
    name: str | None = None,
) -> str:
    from . import legal

    return f"""{_anrede(name, lang)}

{t("notice.intro", lang)}

{_kv_rows_text(_notice_rows(reference, received_at, category_label, lang))}

{textwrap.fill(t("notice.review", lang), width=76)}

{textwrap.fill(t("notice.legalBasis", lang), width=76)}

{legal.OPERATOR_NAME}
{legal.OPERATOR_LEGAL_FORM}, {legal.OPERATOR_ROLE}
{legal.OPERATOR_EMAIL}
"""


def _notice_html(
    reference: str, received_at: str, category_label: str, lang: str = STANDARD,
    name: str | None = None,
) -> str:
    body = "\n".join([
        _p(t("notice.intro", lang)),
        _kv_rows_html(_notice_rows(reference, received_at, category_label, lang)),
        _p(t("notice.review", lang)),
        _p(t("notice.legalBasis", lang)),
    ])
    return _email_shell(
        t("notice.eyebrow", lang), _anrede_html(name, lang), body,
        _operator_footer_html(full=False), lang,
    )


def send_notice_acknowledgement(
    email: str, reference: str, received_at: str, category_label: str,
    lang: str = STANDARD, name: str | None = None,
) -> bool:
    """Empfangsbestätigung an den Melder, sofern er eine Adresse angegeben hat."""
    return send_email(
        to_address=email,
        subject=t("notice.subject", lang, reference=reference),
        text_body=_notice_text(reference, received_at, category_label, lang, name),
        html_body=_notice_html(reference, received_at, category_label, lang, name),
    )
