import json
from typing import Optional

from fastapi import APIRouter, BackgroundTasks, Depends, HTTPException, Query, Request
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ..age import age_on
from ..database import get_db
from .. import api_i18n, telegram
from ..models import Block, Match, Message, ModerationAction, Photo, PhotoStatus, Report, User
from ..moderation import APPEAL_HINT
from ..rate_limit import limiter
from ..schemas import (
    BlockedUserOut,
    BlockRequest,
    ModerationNotice,
    MyReportOut,
    ReportAck,
    ReportRequest,
)
from ..security import get_current_user

router = APIRouter(prefix="/api", tags=["safety"])

#: So viele der juengsten Nachrichten wandern als Beweis an die Meldung.
REPORT_EVIDENCE_MESSAGES = 100


def _chat_evidence(db: Session, reporter_id: str, reported_id: str) -> Optional[str]:
    """Die juengsten Nachrichten zwischen beiden als JSON - oder None ohne Chat.

    Gespeichert wird der Originaltext (nicht die fuer den Empfaenger zensierte
    Fassung): Genau Links und Kontaktdaten sind oft der Meldegrund.
    """
    a, b = sorted([reporter_id, reported_id])
    match = db.query(Match.id).filter(Match.user_a_id == a, Match.user_b_id == b).first()
    if match is None:
        return None
    rows = (
        db.query(Message)
        .filter(Message.match_id == match.id)
        .order_by(Message.created_at.desc())
        .limit(REPORT_EVIDENCE_MESSAGES)
        .all()
    )
    if not rows:
        return None
    return json.dumps(
        [
            {
                "from": "reported" if m.sender_id == reported_id else "reporter",
                "content": m.content,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in reversed(rows)
        ],
        ensure_ascii=False,
    )


def _report_ack(report: Report, lang: str = "de") -> ReportAck:
    # Art. 16 Abs. 4 DSA: unverzügliche Empfangsbestätigung mit Aktenzeichen.
    return ReportAck(
        reference=report.reference,
        created_at=report.created_at,
        message=api_i18n.translate(
            f"Deine Meldung ist eingegangen (Aktenzeichen {report.reference}). "
            "Wir prüfen sie innerhalb von 72 Stunden — bei Gefahr für eine Person "
            "sofort. Stand und Ergebnis findest du jederzeit unter „Meine "
            "Meldungen“ im Konto.",
            lang,
        ),
    )


@router.post("/reports", status_code=201, response_model=ReportAck)
@limiter.limit("20/minute")
def create_report(
    request: Request,
    payload: ReportRequest,
    background_tasks: BackgroundTasks,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.reported_user_id == current_user.id:
        raise HTTPException(400, "Du kannst dich nicht selbst melden.")

    reported_user = db.query(User).filter(User.id == payload.reported_user_id).first()
    if not reported_user:
        raise HTTPException(404, "Nutzer nicht gefunden.")

    evidence = _chat_evidence(db, current_user.id, payload.reported_user_id)

    # Dieselbe Person erneut melden, solange die erste Meldung offen ist:
    # keine zweite Akte und keine zweite Admin-Nachricht (sonst liesse sich
    # die Moderation per Wiederholung zuspammen). Der neue Grund wird an die
    # offene Meldung angehaengt, der Chat-Auszug aufgefrischt - nichts, was der
    # Melder nachtraegt, geht verloren.
    offen = (
        db.query(Report)
        .filter(
            Report.reporter_id == current_user.id,
            Report.reported_id == payload.reported_user_id,
            Report.dismissed_at.is_(None),
        )
        .order_by(Report.created_at.desc())
        .first()
    )
    if offen is not None:
        if payload.reason not in offen.reason:
            offen.reason = (offen.reason + " | " + payload.reason)[:500]
        if evidence:
            offen.evidence = evidence
        db.commit()
        return _report_ack(offen, api_i18n.request_language(request))

    report = Report(
        reporter_id=current_user.id,
        reported_id=payload.reported_user_id,
        reason=payload.reason,
        evidence=evidence,
    )
    db.add(report)
    db.commit()
    db.refresh(report)

    background_tasks.add_task(
        telegram.notify_admin_task,
        f"🆕 Neue Meldung ({report.reference}) im FLEXR-Admin-Dashboard: {payload.reason}"
    )
    return _report_ack(report, api_i18n.request_language(request))


@router.get("/reports/mine", response_model=list[MyReportOut])
def list_my_reports(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Die eigenen Meldungen mit ihrem Stand (Art. 16 Abs. 5 DSA).

    Bis 15.08.2026 versprach frontend/sicherheit.html: "du siehst das Ergebnis
    unter 'Meine Meldungen' im Konto-Bereich". Diese Ansicht gab es nicht - der
    Melder bekam ein Aktenzeichen und danach nie wieder etwas zu hören, obwohl
    der Admin die Entscheidung längst in ``Report.decision_note`` geschrieben
    hatte. Hier wird sie ihm zugänglich gemacht.
    """
    rows = (
        db.query(Report)
        .filter(Report.reporter_id == current_user.id)
        .order_by(Report.created_at.desc())
        .limit(100)
        .all()
    )
    return [
        MyReportOut(
            reference=row.reference,
            created_at=row.created_at,
            reason=row.reason,
            status="decided" if row.outcome else "open",
            outcome=row.outcome,
            decision_note=row.decision_note,
            decided_at=row.dismissed_at if row.outcome else None,
        )
        for row in rows
    ]


@router.get("/moderation/notice", response_model=Optional[ModerationNotice])
def get_moderation_notice(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Art. 17 DSA: begründete Mitteilung zur laufenden Maßnahme gegen das
    eigene Konto. Liefert null, wenn keine Beschränkung aktiv ist. (Ein Ban
    kommt hier nicht an — den erfährt der Betroffene im Login-Fehler.)"""
    if not current_user.is_messaging_muted or not current_user.moderation_reason:
        return None
    return ModerationNotice(
        action=current_user.moderation_action or ModerationAction.mute.value,
        reason=current_user.moderation_reason,
        action_at=current_user.moderation_action_at or current_user.messaging_muted_until,
        muted_until=current_user.messaging_muted_until,
        appeal_hint=APPEAL_HINT,
    )


@router.post("/blocks", status_code=201)
@limiter.limit("20/minute")
def create_block(
    request: Request,
    payload: BlockRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    if payload.user_id == current_user.id:
        raise HTTPException(400, "Du kannst dich nicht selbst blockieren.")

    blocked_user = db.query(User).filter(User.id == payload.user_id).first()
    if not blocked_user:
        raise HTTPException(404, "Nutzer nicht gefunden.")

    existing = (
        db.query(Block)
        .filter(Block.blocker_id == current_user.id, Block.blocked_id == payload.user_id)
        .first()
    )
    if not existing:
        db.add(Block(blocker_id=current_user.id, blocked_id=payload.user_id))
        try:
            db.commit()
        except IntegrityError:
            # uq_block_pair: doppelt getippt, die Sperre steht schon.
            db.rollback()
    return {"blocked": True}


# Angezeigter Name für blockierte Konten, die nicht mehr sichtbar sind
# (gelöscht, gesperrt, unsichtbar) - siehe list_blocks.
BLOCKED_PROFILE_UNAVAILABLE = "Profil nicht verfügbar"


@router.get("/blocks")
def list_blocks(
    request: Request,
    detail: bool = Query(
        False,
        description="Mit Name, Alter und Vorschaubild statt nur der IDs.",
    ),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Wen habe ich blockiert?

    Ohne ``detail`` liefert der Endpunkt weiterhin die reine Liste der IDs.
    Das ist bewusst der Standard: Android (``FlexrApi.listBlocks``) und iOS
    (``FlexrAPI.listBlocks``) deklarieren ``List<String>`` bzw. ``[String]``,
    und eine geänderte Standardform würde dort beim nächsten Aufruf brechen -
    beide Plattformen haben zwar noch keinen Bildschirm dafür, die
    Deklaration steht aber. Mit ``?detail=true`` kommt die Fassung, aus der
    sich eine Liste bauen lässt, in der man die Person wiedererkennt.
    """
    rows = (
        db.query(Block)
        .filter(Block.blocker_id == current_user.id)
        .order_by(Block.created_at.desc())
        .all()
    )
    if not detail:
        return [row.blocked_id for row in rows]

    users = {
        u.id: u
        for u in db.query(User).filter(User.id.in_([r.blocked_id for r in rows])).all()
    } if rows else {}

    out: list[BlockedUserOut] = []
    for row in rows:
        user = users.get(row.blocked_id)
        if user is None:
            # Konto endgültig gelöscht - die Blockierung hängt dann an einer
            # Person, die es nicht mehr gibt. Nicht anzeigen, aber auch nicht
            # stillschweigend loeschen: das erledigt der Fremdschlüssel.
            continue
        if user.deleted_at is not None or user.is_banned or user.hidden_from_others:
            # Gelöscht (Karenz läuft), gesperrt oder unsichtbar geschaltet:
            # Überall sonst ist so ein Profil verschwunden, hier darf die
            # Blockierliste es nicht weiter zeigen - sonst ließe sich über
            # Blockieren Name, Alter und Foto eines solchen Kontos abrufen.
            # Nur user_id und blocked_at, damit die Blockierung zurückgenommen
            # werden kann. "name" bleibt als neutraler Platzhalter stehen,
            # weil Android (BlockedUserDto) und iOS (BlockedUserOutDTO) das
            # Feld als Pflichtfeld deklarieren.
            out.append(
                BlockedUserOut(
                    user_id=user.id,
                    name=api_i18n.translate(
                        BLOCKED_PROFILE_UNAVAILABLE, api_i18n.request_language(request)
                    ),
                    age=None,
                    photo_url=None,
                    blocked_at=row.created_at,
                )
            )
            continue
        # Nur freigegebene Fotos, gleiche Regel wie in to_public_profile().
        # Ein noch ungeprüftes oder abgelehntes Foto darf hier so wenig
        # auftauchen wie irgendwo sonst.
        photo = (
            db.query(Photo)
            .filter(Photo.user_id == user.id, Photo.status == PhotoStatus.approved)
            .order_by(Photo.position.asc())
            .first()
        )
        out.append(
            BlockedUserOut(
                user_id=user.id,
                name=user.name,
                age=age_on(user.birthdate) if user.birthdate else None,
                photo_url=(photo.thumb_url or photo.url) if photo else None,
                blocked_at=row.created_at,
            )
        )
    return out


@router.delete("/blocks/{user_id}")
def remove_block(
    user_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    block = (
        db.query(Block)
        .filter(Block.blocker_id == current_user.id, Block.blocked_id == user_id)
        .first()
    )
    if not block:
        raise HTTPException(404, "Blockierung nicht gefunden.")
    db.delete(block)
    db.commit()
    return {"blocked": False}
