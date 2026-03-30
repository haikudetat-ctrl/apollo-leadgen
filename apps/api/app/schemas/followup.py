from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.enums import FollowupStatus, FollowupType
from app.schemas.common import ApiModel


class LeadFollowupOut(ApiModel):
    id: UUID
    lead_id: UUID
    status: FollowupStatus
    due_at: datetime
    followup_type: FollowupType
    prompt_text: str
    created_by: UUID
    completed_at: datetime | None
    canceled_at: datetime | None
    created_at: datetime


class CreateLeadFollowupRequest(BaseModel):
    due_at: datetime
    followup_type: FollowupType
    prompt_text: str = Field(min_length=1, max_length=10000)


class FollowupListItem(BaseModel):
    id: UUID
    lead_id: UUID
    lead_name: str | None
    company_name: str
    owner_user_id: UUID | None
    owner_name: str | None
    followup_type: FollowupType
    due_at: datetime
    status: FollowupStatus
    prompt_text: str
    created_by: UUID
    completed_at: datetime | None
    canceled_at: datetime | None
    created_at: datetime
