from __future__ import annotations

from datetime import datetime
import uuid
from typing import Annotated

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.db.session import get_db_session
from app.models.enums import FollowupStatus
from app.schemas.followup import FollowupListItem, LeadFollowupOut
from app.services.auth import get_current_user_id
from app.services.followups import cancel_followup, complete_followup, list_followups

router = APIRouter(prefix="/followups", tags=["followups"])


@router.get("", response_model=list[FollowupListItem])
def get_followups(
    db: Annotated[Session, Depends(get_db_session)],
    status: FollowupStatus | None = Query(default=None),
    overdue: bool | None = Query(default=None),
    owner_user_id: uuid.UUID | None = Query(default=None),
    due_before: datetime | None = Query(default=None),
    limit: int = Query(default=200, ge=1, le=1000),
) -> list[FollowupListItem]:
    return list_followups(
        db,
        followup_status=status,
        overdue=overdue,
        owner_user_id=owner_user_id,
        due_before=due_before,
        limit=limit,
    )


@router.post("/{followup_id}/complete", response_model=LeadFollowupOut)
def complete(
    followup_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db_session)],
    _: Annotated[uuid.UUID, Depends(get_current_user_id)],
) -> LeadFollowupOut:
    return complete_followup(db, followup_id=followup_id)


@router.post("/{followup_id}/cancel", response_model=LeadFollowupOut)
def cancel(
    followup_id: uuid.UUID,
    db: Annotated[Session, Depends(get_db_session)],
    _: Annotated[uuid.UUID, Depends(get_current_user_id)],
) -> LeadFollowupOut:
    return cancel_followup(db, followup_id=followup_id)
