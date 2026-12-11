"""Erinnerung an eine angefangene Alters- und Identitaetspruefung.

Anlass (31.10.2026): Zwei neue Konten hatten Profilfotos und Selfie, aber nie
einen Ausweis hochgeladen - und keine Mail holte sie zurueck.
"""

import json
from datetime import datetime, timedelta

from app.email_jobs import run_activity_notifications, run_due_email_jobs, run_verification_reminders
from app.models import (
    EmailNotification,
    Photo,
    PhotoStatus,
    User,
    VerificationRequest,
    VerificationStatus,
)
from app.timeutil import utcnow
from tests.conftest import (
    TestingSessionLocal,
    add_required_photos,
    register_raw,
    register_user,
)

NOW = datetime(2026, 8, 20, 7, 0, 0)  # 09:00 Uhr in Wien (MESZ), Laufzeit des Tagesjobs

SELFIES = json.dumps([{"prompt": "Schau direkt in die Kamera", "object_key": "users/x/verify/a.jpg"}])


def _user_id(client, headers):
    return client.get("/api/profiles/me", headers=headers).json()["id"]


def _set_user(user_id, **fields):
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.id == user_id).one()
        for key, value in fields.items():
            setattr(user, key, value)
        db.commit()
    finally:
        db.close()


def _add_request(user_id, status, selfies=None, **fields):
    db = TestingSessionLocal()
    try:
        req = VerificationRequest(
            user_id=user_id,
            status=status,
            prompts=json.dumps(["Schau direkt in die Kamera"]),
            selfies=selfies,
            **fields,
        )
        db.add(req)
        db.commit()
        return req.id
    finally:
        db.close()


def _set_request(req_id, **fields):
    db = TestingSessionLocal()
    try:
        req = db.query(VerificationRequest).filter(VerificationRequest.id == req_id).one()
        for key, value in fields.items():
            setattr(req, key, value)
        db.commit()
    finally:
        db.close()


def _stuck(client, email, *, photos=True, inactive=timedelta(days=1)):
    """Konto mit bestaetigter Adresse, noch nicht freigeschaltet, seit
    ``inactive`` nicht mehr aktiv."""
    headers = register_raw(client, email, name=email.split("@")[0])
    if photos:
        add_required_photos(client, headers)
    user_id = _user_id(client, headers)
    _set_user(user_id, last_active_at=NOW - inactive)
    return user_id


def _run(at=NOW):
    db = TestingSessionLocal()
    try:
        return run_verification_reminders(db, at)
    finally:
        db.close()


def _capture(monkeypatch):
    mails = []
    monkeypatch.setattr(
        "app.email_jobs.mailer.send_verification_reminder",
        lambda email, name, step, missing=0, lang="de": mails.append((email, step, missing)) or True,
    )
    monkeypatch.setattr(
        "app.email_jobs.mailer.send_id_second_reminder",
        lambda email, name, missing=0, lang="de": mails.append((email, "zweite", missing)) or True,
    )
    monkeypatch.setattr(
        "app.email_jobs.mailer.send_verification_nudge",
        lambda email, name, number, missing=0, lang="de", gym=None, deletion_date=None, promo=False: (
            mails.append((email, f"nudge{number}", missing)) or True
        ),
    )
    return mails


def _erste_mail_ging_raus_am(moment):
    """send_once stempelt die echte Uhrzeit, die Tests rechnen mit NOW."""
    db = TestingSessionLocal()
    try:
        for record in db.query(EmailNotification):
            record.sent_at = moment
        db.commit()
    finally:
        db.close()


def test_selfie_da_ausweis_fehlt_erst_einmal_eine_erinnerung(client, monkeypatch):
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "ausweis@example.com")
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)

    assert _run() == {"verification_reminded": 1}
    assert mails == [("ausweis@example.com", "document", 0)]

    # Die folgenden Tageslaeufe schicken nichts - die zweite Mail kommt erst
    # nach fuenf Tagen (siehe unten).
    _erste_mail_ging_raus_am(NOW)
    for tag in range(1, 5):
        assert _run(NOW + timedelta(days=tag)) == {"verification_reminded": 0}
    assert len(mails) == 1


def test_ausweis_fehlt_weiter_zweite_mail_nach_fuenf_tagen_dann_schluss(client, monkeypatch):
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "zoegert@example.com")
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)
    _run()
    _erste_mail_ging_raus_am(NOW + timedelta(seconds=20))

    # Der Job laeuft nicht sekundengenau: Auch ein paar Sekunden frueher als
    # fuenf Tage nach der ersten Mail reicht.
    assert _run(NOW + timedelta(days=5)) == {"verification_reminded": 1}
    assert mails[-1] == ("zoegert@example.com", "zweite", 0)

    for tag in range(6, 13):
        assert _run(NOW + timedelta(days=tag)) == {"verification_reminded": 0}
    assert len(mails) == 2


def test_zweite_mail_nennt_fehlende_fotos(client, monkeypatch):
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "wenigfotos@example.com", photos=False)
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)
    _run()
    _erste_mail_ging_raus_am(NOW)

    _run(NOW + timedelta(days=5))
    assert mails[-1][1] == "zweite" and mails[-1][2] > 0


def test_keine_zweite_mail_beim_selfie_ohne_fotos(client, monkeypatch):
    """Ohne Fotos bleibt es bei der einen Erinnerung - die Folge gilt erst
    nach dem Foto-Upload."""
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "selfie@example.com", photos=False)
    _add_request(user_id, VerificationStatus.in_progress)
    _run()
    _erste_mail_ging_raus_am(NOW)

    assert _run(NOW + timedelta(days=6)) == {"verification_reminded": 0}
    assert mails == [("selfie@example.com", "selfie", 3)]


def test_keine_zweite_mail_nach_der_frist(client, monkeypatch):
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "spaet@example.com")
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)
    _run()
    _erste_mail_ging_raus_am(NOW)

    assert _run(NOW + timedelta(days=13)) == {"verification_reminded": 0}
    assert len(mails) == 1


def test_keine_zweite_mail_wenn_der_ausweis_inzwischen_da_ist(client, monkeypatch):
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "fertig@example.com")
    req_id = _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)
    _run()
    _erste_mail_ging_raus_am(NOW)

    _set_request(req_id, status=VerificationStatus.submitted)
    assert _run(NOW + timedelta(days=5)) == {"verification_reminded": 0}
    assert len(mails) == 1


def test_lange_haengend_ohne_erste_mail_bekommt_nur_die_erste(client, monkeypatch):
    """Fiel der Job tagelang aus, kommen nicht beide Mails auf einmal."""
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "ausfall@example.com", inactive=timedelta(days=8))
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)

    assert _run() == {"verification_reminded": 1}
    assert mails == [("ausfall@example.com", "document", 0)]


def test_gescheiterte_zweite_mail_wird_wiederholt(client, monkeypatch):
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "wackel2@example.com")
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)
    _run()
    _erste_mail_ging_raus_am(NOW)

    monkeypatch.setattr(
        "app.email_jobs.mailer.send_id_second_reminder", lambda *args, **kwargs: False
    )
    assert _run(NOW + timedelta(days=5)) == {"verification_reminded": 0}

    _capture(monkeypatch)
    assert _run(NOW + timedelta(days=6)) == {"verification_reminded": 1}


def test_neuer_schritt_neue_erinnerung(client, monkeypatch):
    """Erinnert beim Selfie; wer es danach macht und wieder haengen bleibt,
    wird beim Ausweis noch einmal erinnert."""
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "schritt@example.com")
    req_id = _add_request(user_id, VerificationStatus.in_progress)

    _run()
    assert mails == [("schritt@example.com", "nudge1", 0)]

    _set_request(req_id, status=VerificationStatus.id_required, selfies=SELFIES)
    _set_user(user_id, last_active_at=NOW + timedelta(days=1))
    _run(NOW + timedelta(days=2))
    assert mails[-1] == ("schritt@example.com", "document", 0)

    # Der Pruefer fordert einen neuen Ausweis an - wieder ein offener Schritt.
    _set_request(req_id, status=VerificationStatus.reupload_required)
    _set_user(user_id, last_active_at=NOW + timedelta(days=3))
    _run(NOW + timedelta(days=4))
    assert mails[-1] == ("schritt@example.com", "document", 0)
    assert len(mails) == 3


def test_pruefung_nie_gestartet_erinnert_an_selfie(client, monkeypatch):
    mails = _capture(monkeypatch)
    _stuck(client, "nie@example.com")

    _run()
    assert mails == [("nie@example.com", "nudge1", 0)]


def test_fehlende_fotos_werden_genannt(client, monkeypatch):
    """Wie bei Juergen am 30.10.2026: Selfie da, aber nur noch ein gueltiges
    Foto. Der Pruefbildschirm verlangt erst die Fotos - die Mail auch."""
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "foto@example.com", photos=False)
    db = TestingSessionLocal()
    try:
        # Ein freigegebenes und ein abgelehntes Foto - abgelehnte zaehlen nicht.
        db.add(Photo(user_id=user_id, url="https://cdn.example.test/a.jpg", position=0,
                     status=PhotoStatus.approved))
        db.add(Photo(user_id=user_id, url="https://cdn.example.test/b.jpg", position=1,
                     status=PhotoStatus.rejected))
        db.commit()
    finally:
        db.close()
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)

    _run()
    assert mails == [("foto@example.com", "document", 2)]


def test_nicht_zu_frueh_und_nicht_ewig(client, monkeypatch):
    mails = _capture(monkeypatch)
    frisch = _stuck(client, "frisch@example.com", inactive=timedelta(hours=12))
    alt = _stuck(client, "alt@example.com", inactive=timedelta(days=15))
    _add_request(frisch, VerificationStatus.id_required, selfies=SELFIES)
    _add_request(alt, VerificationStatus.id_required, selfies=SELFIES)

    _run()
    assert mails == []

    # Am naechsten Morgen ist das frische Konto faellig.
    _run(NOW + timedelta(days=1))
    assert mails == [("frisch@example.com", "document", 0)]


def test_keine_erinnerung_wenn_nichts_zu_tun_ist(client, monkeypatch):
    mails = _capture(monkeypatch)

    eingereicht = _stuck(client, "eingereicht@example.com")
    _add_request(eingereicht, VerificationStatus.submitted, selfies=SELFIES,
                 submitted_at=NOW - timedelta(days=1))

    # Entschieden nach der Registrierung (die laeuft im Test zur echten Uhrzeit,
    # nicht zu NOW) - damit ist die Ablehnung bindend.
    abgelehnt = _stuck(client, "abgelehnt@example.com")
    _add_request(abgelehnt, VerificationStatus.rejected, selfies=None,
                 decided_at=utcnow())

    unbestaetigt = _stuck(client, "unbestaetigt@example.com")
    _set_user(unbestaetigt, email_verified_at=None)

    geloescht = _stuck(client, "geloescht@example.com")
    _set_user(geloescht, deleted_at=NOW - timedelta(hours=1))

    gesperrt = _stuck(client, "gesperrt@example.com")
    _set_user(gesperrt, is_banned=True)

    freigeschaltet_headers = register_user(client, "frei@example.com")
    _set_user(_user_id(client, freigeschaltet_headers), last_active_at=NOW - timedelta(days=2))

    _run()
    assert mails == []


def test_neu_angeforderte_pruefung_beginnt_beim_selfie(client, monkeypatch):
    """Bestandskonto, das ein Admin nach einer frueheren Freigabe erneut in die
    Pruefung holt: Die alte Entscheidung blockiert nicht."""
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "nachgefordert@example.com")
    _add_request(user_id, VerificationStatus.approved, decided_at=NOW - timedelta(days=30))
    _set_user(user_id, verification_required_at=NOW - timedelta(days=2))

    _run()
    assert mails == [("nachgefordert@example.com", "selfie", 0)]


def test_gescheiterter_versand_wird_am_naechsten_tag_wiederholt(client, monkeypatch):
    versuche = []
    monkeypatch.setattr(
        "app.email_jobs.mailer.send_verification_reminder",
        lambda email, name, step, missing=0, lang="de": versuche.append(email) or len(versuche) > 1,
    )
    user_id = _stuck(client, "wackelig@example.com")
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)

    assert _run() == {"verification_reminded": 0}
    assert _run(NOW + timedelta(days=1)) == {"verification_reminded": 1}
    assert _run(NOW + timedelta(days=2)) == {"verification_reminded": 0}
    assert versuche == ["wackelig@example.com", "wackelig@example.com"]


def test_nicht_freigeschaltete_bekommen_keine_inaktivitaetsmail(client, monkeypatch):
    """Vorher ging nach sieben Tagen "Lange nicht gesehen, neue Profile
    warten" an Konten, die gar kein Deck haben."""
    inaktiv = []
    monkeypatch.setattr(
        "app.notifications.mailer.send_inactivity_reminder",
        lambda email, name, days, lang="de": inaktiv.append(email) or True,
    )
    _stuck(client, "wartend@example.com", inactive=timedelta(days=8))

    db = TestingSessionLocal()
    try:
        run_activity_notifications(db, NOW)
    finally:
        db.close()
    assert inaktiv == []


def test_tagesjob_meldet_den_zaehler(client, monkeypatch):
    _capture(monkeypatch)
    user_id = _stuck(client, "zaehler@example.com")
    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)

    db = TestingSessionLocal()
    try:
        result = run_due_email_jobs(db, now=NOW)
    finally:
        db.close()
    assert result["verification_reminded"] == 1
    assert result["failed"] == 0


# --- Inhalt der Mail ---------------------------------------------------------

def _sent_mail(monkeypatch):
    sent = []
    monkeypatch.setattr(
        "app.mailer.send_email",
        lambda to, subject, text, html=None: sent.append((to, subject, text, html)) or True,
    )
    return sent


def test_mail_nennt_den_fehlenden_ausweis(monkeypatch):
    from app import mailer

    sent = _sent_mail(monkeypatch)
    assert mailer.send_verification_reminder("a@example.com", "Goran", "document")
    to, subject, text, html = sent[0]
    assert subject == "Dein FLEXR-Konto ist fast startklar"
    assert "Hallo Goran," in text
    assert "es fehlt nur noch ein Foto deines Ausweises" in text
    assert "/app/open/" in text and "/app/open/" in html
    assert "schwärzen" in text
    assert "Konto in der" in text  # Ausstieg ueber die Kontoloeschung


def test_mail_nennt_fehlende_fotos_zuerst(monkeypatch):
    from app import mailer

    sent = _sent_mail(monkeypatch)
    mailer.send_verification_reminder("j@example.com", "Jürgen", "document", missing_photos=2)
    text = sent[0][2].replace("\n", " ")
    assert "bitte lade noch 2 weitere hoch" in text
    assert "Danach fehlt nur noch ein Foto deines Ausweises." in text


def test_mail_auf_englisch(monkeypatch):
    from app import mailer

    sent = _sent_mail(monkeypatch)
    mailer.send_verification_reminder("e@example.com", "Sam", "selfie", lang="en")
    to, subject, text, html = sent[0]
    assert subject == "Your FLEXR account is almost ready"
    assert "Hi Sam," in text
    assert "a selfie and a photo of your ID" in text.replace("\n", " ")
    assert 'lang="en"' in html


def test_zweite_mail_erklaert_den_ausweis(monkeypatch):
    from app import mailer

    sent = _sent_mail(monkeypatch)
    assert mailer.send_id_second_reminder("a@example.com", "Goran")
    to, subject, text, html = sent[0]
    flat = " ".join(text.split())
    assert subject == "Warum wir deinen Ausweis brauchen"
    assert "Hallo Goran," in text
    assert "nur noch ein Foto deines Ausweises" in flat
    assert "ausschließlich für diese Prüfung" in flat
    assert "keine automatische Gesichtserkennung" in flat
    assert "schwärzen" in flat
    assert "löschen wir die Aufnahme" in flat
    assert "/app/open/" in text and "/app/open/" in html
    assert "<li>" in html


def test_zweite_mail_mit_fehlenden_fotos_und_auf_englisch(monkeypatch):
    from app import mailer

    sent = _sent_mail(monkeypatch)
    mailer.send_id_second_reminder("e@example.com", "Sam", missing_photos=1, lang="en")
    to, subject, text, html = sent[0]
    assert subject == "Why we need your ID"
    assert "please upload 1 more" in " ".join(text.split())
    assert 'lang="en"' in html


# ---- Folge "Fotos da, Prüfung nie begonnen" (seit 11.12.2026) ----


def _alle_mails_gingen_raus_am(moment):
    _erste_mail_ging_raus_am(moment)


def test_folge_drei_mails_an_tag_1_3_10_dann_schluss(client, monkeypatch):
    mails = _capture(monkeypatch)
    _stuck(client, "folge@example.com")

    assert _run() == {"verification_reminded": 1}            # Tag 1
    _alle_mails_gingen_raus_am(NOW)
    assert _run(NOW + timedelta(days=1)) == {"verification_reminded": 0}
    assert _run(NOW + timedelta(days=2)) == {"verification_reminded": 1}   # Tag 3
    db = TestingSessionLocal()
    try:
        # Mail 2 "ging" an Tag 3 raus, Mail 1 bleibt bei NOW
        for record in db.query(EmailNotification).filter(EmailNotification.kind == "verification_nudge_2"):
            record.sent_at = NOW + timedelta(days=2)
        db.commit()
    finally:
        db.close()
    for tag in range(3, 9):
        assert _run(NOW + timedelta(days=tag)) == {"verification_reminded": 0}, tag
    assert _run(NOW + timedelta(days=9)) == {"verification_reminded": 1}   # Tag 10
    assert _run(NOW + timedelta(days=12)) == {"verification_reminded": 0}
    assert [m[1] for m in mails] == ["nudge1", "nudge2", "nudge3"]


def test_folge_faellt_nicht_auf_die_tage_der_loeschwarnung():
    """Mail 1 an Tag 1, Mail 2 frühestens an Tag 3, Mail 3 frühestens an
    Tag 10 - die Löschwarnungen kommen an Tag 7, 14, 21, 28."""
    from app.email_jobs import NUDGE_GAP_BEFORE, VERIFICATION_REMINDER_AFTER

    tag1 = VERIFICATION_REMINDER_AFTER
    tag2 = tag1 + NUDGE_GAP_BEFORE[2]
    tag3 = tag2 + NUDGE_GAP_BEFORE[3]
    tage = [round(t / timedelta(days=1)) for t in (tag1, tag2, tag3)]
    assert tage == [1, 3, 10]
    assert not set(tage) & {7, 14, 21, 28}


def test_folge_zaehlt_die_alte_einzelne_erinnerung_als_mail_1(client, monkeypatch):
    """Wer vor dem 11.12.2026 die alte Selfie-Erinnerung bekam, bekommt nicht
    noch einmal Mail 1, sondern als nächstes Mail 2."""
    from app.email_notifications import send_once

    mails = _capture(monkeypatch)
    user_id = _stuck(client, "bestand@example.com")
    alter = ":".join(["verify_reminder", user_id, "-", "none", "selfie", "ok"])
    db = TestingSessionLocal()
    try:
        send_once(db, alter, "verification_reminder", lambda: True)
    finally:
        db.close()
    _alle_mails_gingen_raus_am(NOW - timedelta(days=3))

    assert _run() == {"verification_reminded": 1}
    assert mails == [("bestand@example.com", "nudge2", 0)]


def test_folge_beginnt_nicht_neu_wenn_die_pruefung_geoeffnet_wird(client, monkeypatch):
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "geoeffnet@example.com")
    _run()
    _alle_mails_gingen_raus_am(NOW)

    _add_request(user_id, VerificationStatus.in_progress)
    assert _run(NOW + timedelta(days=1)) == {"verification_reminded": 0}
    assert _run(NOW + timedelta(days=2)) == {"verification_reminded": 1}
    assert [m[1] for m in mails] == ["nudge1", "nudge2"]


def test_folge_endet_sobald_das_selfie_da_ist(client, monkeypatch):
    """Danach übernimmt die Ausweis-Erinnerung (zwei Mails)."""
    mails = _capture(monkeypatch)
    user_id = _stuck(client, "weiter@example.com")
    _run()
    _alle_mails_gingen_raus_am(NOW)

    _add_request(user_id, VerificationStatus.id_required, selfies=SELFIES)
    _run(NOW + timedelta(days=2))
    assert [m[1] for m in mails] == ["nudge1", "document"]


def test_folge_nicht_am_tag_einer_loeschwarnung(client, monkeypatch):
    mails = _capture(monkeypatch)
    _stuck(client, "warnung@example.com")
    db = TestingSessionLocal()
    try:
        user = db.query(User).filter(User.email == "warnung@example.com").one()
        skip = {user.id}
        assert run_verification_reminders(db, NOW, skip=skip) == {"verification_reminded": 0}
    finally:
        db.close()
    assert mails == []


def test_folge_nicht_fuer_lange_inaktive(client, monkeypatch):
    mails = _capture(monkeypatch)
    _stuck(client, "weg@example.com", inactive=timedelta(days=15))
    assert _run() == {"verification_reminded": 0}
    assert mails == []


def _echte_mail(monkeypatch):
    gesendet = {}

    def fake_send(to, subject, text, html_body=None, *a, **k):
        gesendet.update(to=to, subject=subject, text=text, html=html_body)
        return True

    monkeypatch.setattr("app.mailer.send_email", fake_send)
    return gesendet


def test_nudge_texte_de_und_en(monkeypatch):
    from datetime import date

    from app import mailer

    m = _echte_mail(monkeypatch)
    assert mailer.send_verification_nudge("a@b.c", "Anna", 1, 0, "de")
    assert "fehlt nur noch die Prüfung" in m["subject"]
    assert "ein paar Minuten" in m["text"]
    assert "/app/open/" in m["text"]

    assert mailer.send_verification_nudge("a@b.c", "Anna", 2, 0, "en")
    assert "fake profiles" in m["subject"]
    assert "solely for this check" in m["text"]

    assert mailer.send_verification_nudge(
        "a@b.c", "Anna", 3, 0, "de",
        gym="Eisenschmiede — Hauptstraße 1, 1010 Wien", deletion_date=date(2027, 1, 10),
    )
    assert "unsichtbar" in m["subject"]
    assert "(Eisenschmiede)" in m["text"] and "Hauptstraße" not in m["text"]
    assert "10.01.2027" in m["text"]


def test_nudge_nennt_fehlende_fotos(monkeypatch):
    from app import mailer

    m = _echte_mail(monkeypatch)
    mailer.send_verification_nudge("a@b.c", "Anna", 1, 2, "de")
    assert "bitte lade noch 2 weitere hoch" in m["text"]


def test_nudge_gym_wird_im_html_maskiert(monkeypatch):
    from app import mailer

    m = _echte_mail(monkeypatch)
    mailer.send_verification_nudge("a@b.c", "Anna", 3, 0, "de", gym="<b>Gym</b> — x")
    assert "<b>Gym</b>" not in m["html"]
