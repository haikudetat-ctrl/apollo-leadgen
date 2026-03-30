from __future__ import annotations

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict

from app.models.enums import JobRunStatus, JobType


class JobRunOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    job_type: JobType
    step: str
    status: JobRunStatus
    triggered_by_user_id: UUID | None
    started_at: datetime
    ended_at: datetime | None
    details: dict | None
    error_text: str | None
    created_at: datetime
