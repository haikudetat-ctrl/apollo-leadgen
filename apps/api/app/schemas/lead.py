from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field

from app.models.enums import ActivityType, CommunicationDirection, CommunicationType, LeadActionType, PipelineStatus, Vertical
from app.schemas.common import ApiModel, UserRef


class LeadScoreOut(ApiModel):
    id: UUID
    score_version: str
    score_total: int
    score_grade: str
    score_breakdown: dict[str, int]
    llm_explanation: str | None
    recommended_angle: str | None
    recommended_outreach: str | None
    created_at: datetime


class LeadActivityOut(ApiModel):
    id: UUID
    activity_type: ActivityType
    message: str
    meta: dict | None
    created_at: datetime
    user_id: UUID | None


class LeadListItem(BaseModel):
    id: UUID
    apollo_id: str | None
    vertical: Vertical
    company_name: str
    contact_name: str | None
    email: str | None
    phone: str | None
    city: str | None
    state: str | None
    status: PipelineStatus
    pain_signal_tags: list[str]
    score_total: int | None
    owner_user_id: UUID | None
    updated_at: datetime


class LeadDetailOut(BaseModel):
    id: UUID
    apollo_id: str | None
    vertical: Vertical
    company_name: str
    contact_name: str | None
    email: str | None
    phone: str | None
    website: str | None
    city: str | None
    state: str | None
    country: str | None
    normalized_domain: str | None
    normalized_phone: str | None
    employee_count: int | None
    annual_revenue: float | None
    pain_signal_tags: list[str] = Field(default_factory=list)
    status: PipelineStatus
    status_reason: str | None
    stale_at: datetime | None
    owner_user_id: UUID | None
    owner: UserRef | None
    scores: list[LeadScoreOut] = Field(default_factory=list)
    activity: list[LeadActivityOut] = Field(default_factory=list)
    created_at: datetime
    updated_at: datetime


class UpdateLeadStatusRequest(BaseModel):
    status: PipelineStatus
    reason: str | None = None


class AssignLeadRequest(BaseModel):
    user_id: UUID


class AddLeadNoteRequest(BaseModel):
    note: str = Field(min_length=1, max_length=2000)


class LeadListResponse(BaseModel):
    items: list[LeadListItem]
    total: int
    limit: int
    offset: int


class LeadActionOut(ApiModel):
    id: UUID
    lead_id: UUID
    action_type: LeadActionType
    payload: dict
    created_by: UUID
    created_at: datetime


class CreateLeadActionRequest(BaseModel):
    action_type: LeadActionType
    payload: dict | None = None


class LeadActionResult(BaseModel):
    action: LeadActionOut
    status: PipelineStatus
    stale_at: datetime | None


class LeadCommunicationOut(ApiModel):
    id: UUID
    lead_id: UUID
    type: CommunicationType
    direction: CommunicationDirection
    content: str
    created_by: UUID
    created_at: datetime


class CreateLeadCommunicationRequest(BaseModel):
    type: CommunicationType
    direction: CommunicationDirection
    content: str = Field(min_length=1, max_length=10000)
