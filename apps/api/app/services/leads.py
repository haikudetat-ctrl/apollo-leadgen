from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import Select, func, or_, select
from sqlalchemy.orm import Session, selectinload

from app.models.enums import ActivityType, PipelineStatus, Vertical
from app.models.lead import Lead
from app.models.lead_activity import LeadActivity
from app.models.lead_pipeline import LeadPipeline
from app.models.user import User
from app.schemas.lead import LeadDetailOut, LeadListItem, LeadListResponse
from app.services.followups import apply_followup_rules_for_status
from app.services.normalization import normalize_pain_signal_tag
from app.services.pipeline import compute_stale_at


def _base_lead_query(
    *,
    vertical: Vertical | None,
    pipeline_status: PipelineStatus | None,
    search: str | None,
    owner_user_id: uuid.UUID | None,
    pain_signal_tag: str | None,
) -> Select[tuple[Lead]]:
    stmt: Select[tuple[Lead]] = select(Lead)

    if pipeline_status:
        stmt = stmt.join(LeadPipeline, LeadPipeline.lead_id == Lead.id)
        stmt = stmt.where(LeadPipeline.status == pipeline_status)

    if vertical:
        stmt = stmt.where(Lead.vertical == vertical)

    if owner_user_id:
        stmt = stmt.where(Lead.owner_user_id == owner_user_id)

    if pain_signal_tag:
        normalized_tag = normalize_pain_signal_tag(pain_signal_tag)
        stmt = stmt.where(Lead.pain_signal_tags.contains([normalized_tag]))

    if search:
        like = f"%{search.strip()}%"
        stmt = stmt.where(
            or_(
                Lead.company_name.ilike(like),
                Lead.contact_name.ilike(like),
                Lead.email.ilike(like),
                Lead.city.ilike(like),
            )
        )

    return stmt


def list_leads(
    db: Session,
    *,
    vertical: Vertical | None,
    pipeline_status: PipelineStatus | None,
    owner_user_id: uuid.UUID | None,
    pain_signal_tag: str | None,
    search: str | None,
    limit: int,
    offset: int,
) -> LeadListResponse:
    base_stmt = _base_lead_query(
        vertical=vertical,
        pipeline_status=pipeline_status,
        search=search,
        owner_user_id=owner_user_id,
        pain_signal_tag=pain_signal_tag,
    )

    total = db.scalar(select(func.count()).select_from(base_stmt.subquery())) or 0

    stmt = (
        base_stmt.options(selectinload(Lead.pipeline), selectinload(Lead.scores))
        .order_by(Lead.updated_at.desc())
        .limit(limit)
        .offset(offset)
    )
    leads = db.scalars(stmt).all()

    items: list[LeadListItem] = []
    for lead in leads:
        latest_score = max(lead.scores, key=lambda score: score.created_at, default=None)
        pipeline_status_value = lead.pipeline.status if lead.pipeline else PipelineStatus.NEW

        items.append(
            LeadListItem(
                id=lead.id,
                apollo_id=lead.apollo_id,
                vertical=lead.vertical,
                company_name=lead.company_name,
                contact_name=lead.contact_name,
                email=lead.email,
                phone=lead.phone,
                city=lead.city,
                state=lead.state,
                status=pipeline_status_value,
                pain_signal_tags=lead.pain_signal_tags or [],
                score_total=latest_score.score_total if latest_score else None,
                owner_user_id=lead.owner_user_id,
                updated_at=lead.updated_at,
            )
        )

    return LeadListResponse(items=items, total=total, limit=limit, offset=offset)


def get_lead_detail(db: Session, lead_id: uuid.UUID) -> LeadDetailOut:
    lead = db.scalar(
        select(Lead)
        .where(Lead.id == lead_id)
        .options(
            selectinload(Lead.owner),
            selectinload(Lead.pipeline),
            selectinload(Lead.scores),
            selectinload(Lead.activities),
        )
    )
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    scores = sorted(lead.scores, key=lambda score: score.created_at, reverse=True)
    activity = sorted(lead.activities, key=lambda item: item.created_at, reverse=True)

    return LeadDetailOut(
        id=lead.id,
        apollo_id=lead.apollo_id,
        vertical=lead.vertical,
        company_name=lead.company_name,
        contact_name=lead.contact_name,
        email=lead.email,
        phone=lead.phone,
        website=lead.website,
        city=lead.city,
        state=lead.state,
        country=lead.country,
        normalized_domain=lead.normalized_domain,
        normalized_phone=lead.normalized_phone,
        employee_count=lead.employee_count,
        annual_revenue=lead.annual_revenue,
        pain_signal_tags=lead.pain_signal_tags or [],
        status=lead.pipeline.status if lead.pipeline else PipelineStatus.NEW,
        status_reason=lead.pipeline.status_reason if lead.pipeline else None,
        stale_at=lead.pipeline.stale_at if lead.pipeline else compute_stale_at(PipelineStatus.NEW),
        owner_user_id=lead.owner_user_id,
        owner=lead.owner,
        scores=scores,
        activity=activity,
        created_at=lead.created_at,
        updated_at=lead.updated_at,
    )


def update_lead_status(
    db: Session,
    *,
    lead_id: uuid.UUID,
    new_status: PipelineStatus,
    reason: str | None,
    actor_user_id: uuid.UUID,
) -> LeadDetailOut:
    lead = db.scalar(select(Lead).where(Lead.id == lead_id).options(selectinload(Lead.pipeline)))
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    current_status = lead.pipeline.status if lead.pipeline else PipelineStatus.NEW
    if lead.pipeline:
        lead.pipeline.status = new_status
        lead.pipeline.status_reason = reason
        lead.pipeline.stale_at = compute_stale_at(new_status)
        lead.pipeline.updated_by_user_id = actor_user_id
    else:
        lead.pipeline = LeadPipeline(
            lead_id=lead.id,
            status=new_status,
            status_reason=reason,
            stale_at=compute_stale_at(new_status),
            updated_by_user_id=actor_user_id,
        )

    db.add(
        LeadActivity(
            lead_id=lead.id,
            user_id=actor_user_id,
            activity_type=ActivityType.STATUS_CHANGE,
            message=f"Status changed from {current_status.value} to {new_status.value}",
            meta={"from": current_status.value, "to": new_status.value, "reason": reason},
        )
    )
    apply_followup_rules_for_status(db, lead_id=lead.id, new_status=new_status, actor_user_id=actor_user_id)
    db.commit()
    return get_lead_detail(db, lead.id)


def assign_lead(db: Session, *, lead_id: uuid.UUID, user_id: uuid.UUID, actor_user_id: uuid.UUID) -> LeadDetailOut:
    lead = db.scalar(select(Lead).where(Lead.id == lead_id))
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    assignee = db.scalar(select(User).where(User.id == user_id, User.is_active.is_(True)))
    if not assignee:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Assignee not found")

    lead.owner_user_id = assignee.id
    db.add(
        LeadActivity(
            lead_id=lead.id,
            user_id=actor_user_id,
            activity_type=ActivityType.ASSIGNMENT,
            message=f"Assigned to {assignee.full_name}",
            meta={"assignee_user_id": str(assignee.id)},
        )
    )
    db.commit()
    return get_lead_detail(db, lead.id)


def add_note(db: Session, *, lead_id: uuid.UUID, note: str, actor_user_id: uuid.UUID) -> LeadDetailOut:
    lead = db.scalar(select(Lead).where(Lead.id == lead_id))
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    db.add(
        LeadActivity(
            lead_id=lead.id,
            user_id=actor_user_id,
            activity_type=ActivityType.NOTE,
            message=note,
            meta=None,
        )
    )
    db.commit()
    return get_lead_detail(db, lead.id)
