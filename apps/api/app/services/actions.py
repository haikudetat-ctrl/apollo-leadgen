from __future__ import annotations

from datetime import datetime
import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.models.enums import ActivityType, CommunicationDirection, CommunicationType, LeadActionType, PipelineStatus
from app.models.lead import Lead
from app.models.lead_action import LeadAction
from app.models.lead_communication import LeadCommunication
from app.models.lead_activity import LeadActivity
from app.models.lead_pipeline import LeadPipeline
from app.services.followups import apply_followup_rules_for_status
from app.services.pipeline import compute_stale_at

ACTION_STATUS_MAP: dict[LeadActionType, PipelineStatus] = {
    LeadActionType.APPROVE_FOR_OUTREACH: PipelineStatus.READY_TO_CONTACT,
    LeadActionType.MARK_CONTACTED: PipelineStatus.CONTACTED,
    LeadActionType.MARK_RESPONDED: PipelineStatus.RESPONDED,
    LeadActionType.REJECT: PipelineStatus.DISQUALIFIED,
}


def action_to_status(action_type: LeadActionType) -> PipelineStatus | None:
    return ACTION_STATUS_MAP.get(action_type)


def _parse_channel(channel: str, *, field_name: str) -> CommunicationType:
    try:
        return CommunicationType(channel.strip().lower())
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"{field_name} must be one of: email, sms, linkedin, call, note",
        ) from exc


def normalize_action_payload(action_type: LeadActionType, payload: dict | None) -> dict:
    base_payload = payload or {}
    if action_type == LeadActionType.ADD_NOTE:
        note = str(base_payload.get("note", "")).strip()
        if not note:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="ADD_NOTE requires payload.note")
        return {"note": note}
    if action_type == LeadActionType.MARK_CONTACTED:
        channel_raw = str(base_payload.get("channel", "")).strip()
        content = str(base_payload.get("content", "")).strip()
        if not channel_raw:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="MARK_CONTACTED requires payload.channel")
        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="MARK_CONTACTED requires payload.content")
        channel = _parse_channel(channel_raw, field_name="payload.channel")
        return {"channel": channel.value, "content": content}
    if action_type == LeadActionType.MARK_RESPONDED:
        content = str(base_payload.get("content", "")).strip()
        if not content:
            raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="MARK_RESPONDED requires payload.content")
        channel_raw = str(base_payload.get("channel", "note")).strip() or "note"
        channel = _parse_channel(channel_raw, field_name="payload.channel")
        return {"channel": channel.value, "content": content}
    return base_payload


def _set_pipeline_status(
    *,
    lead: Lead,
    actor_user_id: uuid.UUID,
    new_status: PipelineStatus,
    reason: str,
) -> tuple[PipelineStatus, datetime | None]:
    stale_at = compute_stale_at(new_status)

    if lead.pipeline:
        lead.pipeline.status = new_status
        lead.pipeline.status_reason = reason
        lead.pipeline.stale_at = stale_at
        lead.pipeline.updated_by_user_id = actor_user_id
    else:
        lead.pipeline = LeadPipeline(
            lead_id=lead.id,
            status=new_status,
            status_reason=reason,
            stale_at=stale_at,
            updated_by_user_id=actor_user_id,
        )

    return new_status, stale_at


def create_lead_action(
    db: Session,
    *,
    lead_id: uuid.UUID,
    action_type: LeadActionType,
    payload: dict | None,
    actor_user_id: uuid.UUID,
) -> tuple[LeadAction, PipelineStatus, datetime | None]:
    lead = db.scalar(select(Lead).where(Lead.id == lead_id).options(selectinload(Lead.pipeline)))
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    normalized_payload = normalize_action_payload(action_type, payload)

    action = LeadAction(
        lead_id=lead.id,
        action_type=action_type,
        payload=normalized_payload,
        created_by=actor_user_id,
    )
    db.add(action)

    current_status = lead.pipeline.status if lead.pipeline else PipelineStatus.NEW
    next_status = action_to_status(action_type)
    stale_at = lead.pipeline.stale_at if lead.pipeline else compute_stale_at(PipelineStatus.NEW)

    if next_status:
        _, stale_at = _set_pipeline_status(
            lead=lead,
            actor_user_id=actor_user_id,
            new_status=next_status,
            reason=f"Action {action_type.value}",
        )
        db.add(
            LeadActivity(
                lead_id=lead.id,
                user_id=actor_user_id,
                activity_type=ActivityType.STATUS_CHANGE,
                message=f"Status changed from {current_status.value} to {next_status.value} via action",
                meta={"from": current_status.value, "to": next_status.value, "action_type": action_type.value},
            )
        )
        apply_followup_rules_for_status(db, lead_id=lead.id, new_status=next_status, actor_user_id=actor_user_id)

    if action_type == LeadActionType.ADD_NOTE:
        db.add(
            LeadActivity(
                lead_id=lead.id,
                user_id=actor_user_id,
                activity_type=ActivityType.NOTE,
                message=normalized_payload["note"],
                meta={"source": "lead_action"},
            )
        )
    elif action_type == LeadActionType.MARK_CONTACTED:
        db.add(
            LeadCommunication(
                lead_id=lead.id,
                type=CommunicationType(normalized_payload["channel"]),
                direction=CommunicationDirection.OUTBOUND,
                content=normalized_payload["content"],
                created_by=actor_user_id,
            )
        )
    elif action_type == LeadActionType.MARK_RESPONDED:
        db.add(
            LeadCommunication(
                lead_id=lead.id,
                type=CommunicationType(normalized_payload["channel"]),
                direction=CommunicationDirection.INBOUND,
                content=normalized_payload["content"],
                created_by=actor_user_id,
            )
        )

    db.commit()
    db.refresh(action)

    latest_status = lead.pipeline.status if lead.pipeline else PipelineStatus.NEW
    latest_stale_at = lead.pipeline.stale_at if lead.pipeline else stale_at
    return action, latest_status, latest_stale_at


def list_lead_actions(db: Session, *, lead_id: uuid.UUID) -> list[LeadAction]:
    lead = db.scalar(select(Lead.id).where(Lead.id == lead_id))
    if not lead:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    return db.scalars(select(LeadAction).where(LeadAction.lead_id == lead_id).order_by(LeadAction.created_at.desc())).all()
