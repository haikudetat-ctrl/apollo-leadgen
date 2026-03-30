from __future__ import annotations

from datetime import datetime, timedelta, timezone
import uuid

from fastapi import HTTPException, status
from sqlalchemy import Select, and_, or_, select
from sqlalchemy.orm import Session

from app.models.enums import FollowupStatus, FollowupType, PipelineStatus
from app.models.lead import Lead
from app.models.lead_followup import LeadFollowup
from app.models.user import User
from app.schemas.followup import FollowupListItem

DEFAULT_CONTACTED_FOLLOWUP_PROMPT = "Check for reply and send short follow-up if no response."


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def _ensure_lead_exists(db: Session, lead_id: uuid.UUID) -> None:
    lead_exists = db.scalar(select(Lead.id).where(Lead.id == lead_id))
    if not lead_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")


def _pending_followup_exists(db: Session, lead_id: uuid.UUID) -> bool:
    return (
        db.scalar(
            select(LeadFollowup.id)
            .where(LeadFollowup.lead_id == lead_id, LeadFollowup.status == FollowupStatus.PENDING)
            .limit(1)
        )
        is not None
    )


def create_manual_followup(
    db: Session,
    *,
    lead_id: uuid.UUID,
    due_at: datetime,
    followup_type: FollowupType,
    prompt_text: str,
    created_by: uuid.UUID,
) -> LeadFollowup:
    _ensure_lead_exists(db, lead_id)
    normalized_prompt = prompt_text.strip()
    if not normalized_prompt:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="prompt_text is required")
    normalized_due_at = due_at if due_at.tzinfo else due_at.replace(tzinfo=timezone.utc)

    followup = LeadFollowup(
        lead_id=lead_id,
        status=FollowupStatus.PENDING,
        due_at=normalized_due_at,
        followup_type=followup_type,
        prompt_text=normalized_prompt,
        created_by=created_by,
    )
    db.add(followup)
    db.commit()
    db.refresh(followup)
    return followup


def list_lead_followups(db: Session, *, lead_id: uuid.UUID) -> list[LeadFollowup]:
    _ensure_lead_exists(db, lead_id)
    return db.scalars(
        select(LeadFollowup).where(LeadFollowup.lead_id == lead_id).order_by(LeadFollowup.due_at.asc(), LeadFollowup.created_at.asc())
    ).all()


def complete_followup(db: Session, *, followup_id: uuid.UUID) -> LeadFollowup:
    followup = db.scalar(select(LeadFollowup).where(LeadFollowup.id == followup_id))
    if not followup:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Follow-up not found")

    if followup.status == FollowupStatus.CANCELED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot complete a canceled follow-up")

    followup.status = FollowupStatus.COMPLETED
    followup.completed_at = utcnow()
    followup.canceled_at = None
    db.commit()
    db.refresh(followup)
    return followup


def cancel_followup(db: Session, *, followup_id: uuid.UUID) -> LeadFollowup:
    followup = db.scalar(select(LeadFollowup).where(LeadFollowup.id == followup_id))
    if not followup:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Follow-up not found")

    if followup.status == FollowupStatus.COMPLETED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot cancel a completed follow-up")

    followup.status = FollowupStatus.CANCELED
    followup.canceled_at = utcnow()
    db.commit()
    db.refresh(followup)
    return followup


def list_followups(
    db: Session,
    *,
    followup_status: FollowupStatus | None,
    overdue: bool | None,
    owner_user_id: uuid.UUID | None,
    due_before: datetime | None,
    limit: int,
) -> list[FollowupListItem]:
    stmt: Select = (
        select(LeadFollowup, Lead.contact_name, Lead.company_name, Lead.owner_user_id, User.full_name)
        .join(Lead, Lead.id == LeadFollowup.lead_id)
        .outerjoin(User, User.id == Lead.owner_user_id)
    )

    if followup_status:
        stmt = stmt.where(LeadFollowup.status == followup_status)

    if owner_user_id:
        stmt = stmt.where(Lead.owner_user_id == owner_user_id)

    if due_before:
        stmt = stmt.where(LeadFollowup.due_at <= due_before)

    now = utcnow()
    if overdue is True:
        stmt = stmt.where(LeadFollowup.status == FollowupStatus.PENDING, LeadFollowup.due_at < now)
    elif overdue is False:
        stmt = stmt.where(
            or_(
                LeadFollowup.status != FollowupStatus.PENDING,
                and_(LeadFollowup.status == FollowupStatus.PENDING, LeadFollowup.due_at >= now),
            )
        )

    rows = db.execute(stmt.order_by(LeadFollowup.due_at.asc(), LeadFollowup.created_at.asc()).limit(limit)).all()

    items: list[FollowupListItem] = []
    for followup, lead_name, company_name, owner_id, owner_name in rows:
        items.append(
            FollowupListItem(
                id=followup.id,
                lead_id=followup.lead_id,
                lead_name=lead_name,
                company_name=company_name,
                owner_user_id=owner_id,
                owner_name=owner_name,
                followup_type=followup.followup_type,
                due_at=followup.due_at,
                status=followup.status,
                prompt_text=followup.prompt_text,
                created_by=followup.created_by,
                completed_at=followup.completed_at,
                canceled_at=followup.canceled_at,
                created_at=followup.created_at,
            )
        )

    return items


def maybe_create_default_contacted_followup(
    db: Session,
    *,
    lead_id: uuid.UUID,
    created_by: uuid.UUID,
    reference_time: datetime | None = None,
) -> LeadFollowup | None:
    # Safety: never create another auto task if any pending follow-up already exists.
    if _pending_followup_exists(db, lead_id):
        return None

    base_time = reference_time or utcnow()
    followup = LeadFollowup(
        lead_id=lead_id,
        status=FollowupStatus.PENDING,
        due_at=base_time + timedelta(days=3),
        followup_type=FollowupType.EMAIL,
        prompt_text=DEFAULT_CONTACTED_FOLLOWUP_PROMPT,
        created_by=created_by,
    )
    db.add(followup)
    return followup


def cancel_pending_followups_for_lead(
    db: Session,
    *,
    lead_id: uuid.UUID,
    reference_time: datetime | None = None,
) -> int:
    now = reference_time or utcnow()
    pending = db.scalars(
        select(LeadFollowup).where(LeadFollowup.lead_id == lead_id, LeadFollowup.status == FollowupStatus.PENDING)
    ).all()

    for item in pending:
        item.status = FollowupStatus.CANCELED
        item.canceled_at = now

    return len(pending)


def apply_followup_rules_for_status(
    db: Session,
    *,
    lead_id: uuid.UUID,
    new_status: PipelineStatus,
    actor_user_id: uuid.UUID,
) -> None:
    if new_status == PipelineStatus.CONTACTED:
        maybe_create_default_contacted_followup(db, lead_id=lead_id, created_by=actor_user_id)
        return

    if new_status in {PipelineStatus.DISQUALIFIED, PipelineStatus.CLOSED_LOST, PipelineStatus.CLOSED_WON}:
        cancel_pending_followups_for_lead(db, lead_id=lead_id)
