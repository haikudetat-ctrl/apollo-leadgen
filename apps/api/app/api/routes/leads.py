from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.models.enums import PipelineStatus, Vertical
from app.schemas.followup import CreateLeadFollowupRequest, LeadFollowupOut
from app.schemas.lead import (
    AddLeadNoteRequest,
    AssignLeadRequest,
    CreateLeadActionRequest,
    CreateLeadCommunicationRequest,
    LeadActionOut,
    LeadActionResult,
    LeadCommunicationOut,
    LeadDetailOut,
    LeadListResponse,
    UpdateLeadStatusRequest,
)
from app.services.auth import get_current_user_id
from app.services.actions import create_lead_action, list_lead_actions
from app.services.communications import create_lead_communication, list_lead_communications
from app.services.followups import create_manual_followup, list_lead_followups
from app.services.leads import add_note, assign_lead, get_lead_detail, list_leads, update_lead_status

router = APIRouter(prefix="/leads", tags=["leads"])


@router.get("", response_model=LeadListResponse)
def get_leads(
    db: Annotated[Session, Depends(get_db_session)],
    vertical: Vertical | None = Query(default=None),
    status: PipelineStatus | None = Query(default=None),
    owner_user_id: uuid.UUID | None = Query(default=None),
    pain_signal_tag: str | None = Query(default=None),
    search: str | None = Query(default=None, max_length=200),
    limit: int = Query(default=50, ge=1, le=200),
    offset: int = Query(default=0, ge=0),
) -> LeadListResponse:
    return list_leads(
        db,
        vertical=vertical,
        pipeline_status=status,
        owner_user_id=owner_user_id,
        pain_signal_tag=pain_signal_tag,
        search=search,
        limit=limit,
        offset=offset,
    )


@router.get("/{lead_id}", response_model=LeadDetailOut)
def get_lead(lead_id: uuid.UUID, db: Annotated[Session, Depends(get_db_session)]) -> LeadDetailOut:
    return get_lead_detail(db, lead_id)


@router.post("/{lead_id}/status", response_model=LeadDetailOut)
def set_status(
    lead_id: uuid.UUID,
    payload: UpdateLeadStatusRequest,
    db: Annotated[Session, Depends(get_db_session)],
    current_user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
) -> LeadDetailOut:
    return update_lead_status(
        db,
        lead_id=lead_id,
        new_status=payload.status,
        reason=payload.reason,
        actor_user_id=current_user_id,
    )


@router.post("/{lead_id}/assign", response_model=LeadDetailOut)
def assign(
    lead_id: uuid.UUID,
    payload: AssignLeadRequest,
    db: Annotated[Session, Depends(get_db_session)],
    current_user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
) -> LeadDetailOut:
    return assign_lead(db, lead_id=lead_id, user_id=payload.user_id, actor_user_id=current_user_id)


@router.post("/{lead_id}/note", response_model=LeadDetailOut)
def note(
    lead_id: uuid.UUID,
    payload: AddLeadNoteRequest,
    db: Annotated[Session, Depends(get_db_session)],
    current_user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
) -> LeadDetailOut:
    return add_note(db, lead_id=lead_id, note=payload.note, actor_user_id=current_user_id)


@router.post("/{lead_id}/action", response_model=LeadActionResult)
def action(
    lead_id: uuid.UUID,
    payload: CreateLeadActionRequest,
    db: Annotated[Session, Depends(get_db_session)],
    current_user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
) -> LeadActionResult:
    action_row, status_value, stale_at = create_lead_action(
        db,
        lead_id=lead_id,
        action_type=payload.action_type,
        payload=payload.payload,
        actor_user_id=current_user_id,
    )
    return LeadActionResult(action=action_row, status=status_value, stale_at=stale_at)


@router.get("/{lead_id}/actions", response_model=list[LeadActionOut])
def actions(
    lead_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db_session)],
) -> list[LeadActionOut]:
    return list_lead_actions(db, lead_id=lead_id)


@router.post("/{lead_id}/communication", response_model=LeadCommunicationOut)
def create_communication(
    lead_id: uuid.UUID,
    payload: CreateLeadCommunicationRequest,
    db: Annotated[Session, Depends(get_db_session)],
    current_user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
) -> LeadCommunicationOut:
    return create_lead_communication(
        db,
        lead_id=lead_id,
        communication_type=payload.type,
        direction=payload.direction,
        content=payload.content,
        created_by=current_user_id,
    )


@router.get("/{lead_id}/communications", response_model=list[LeadCommunicationOut])
def communications(
    lead_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db_session)],
) -> list[LeadCommunicationOut]:
    return list_lead_communications(db, lead_id=lead_id)


@router.get("/{lead_id}/followups", response_model=list[LeadFollowupOut])
def followups(
    lead_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db_session)],
) -> list[LeadFollowupOut]:
    return list_lead_followups(db, lead_id=lead_id)


@router.post("/{lead_id}/followups", response_model=LeadFollowupOut)
def create_followup(
    lead_id: uuid.UUID,
    payload: CreateLeadFollowupRequest,
    db: Annotated[Session, Depends(get_db_session)],
    current_user_id: Annotated[uuid.UUID, Depends(get_current_user_id)],
) -> LeadFollowupOut:
    return create_manual_followup(
        db,
        lead_id=lead_id,
        due_at=payload.due_at,
        followup_type=payload.followup_type,
        prompt_text=payload.prompt_text,
        created_by=current_user_id,
    )
