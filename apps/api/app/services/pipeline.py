from __future__ import annotations

from datetime import datetime, timedelta, timezone

from app.models.enums import PipelineStatus


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


def compute_stale_at(status: PipelineStatus, base_time: datetime | None = None) -> datetime | None:
    reference_time = base_time or utcnow()
    if status == PipelineStatus.NEW:
        return reference_time + timedelta(hours=48)
    if status == PipelineStatus.CONTACTED:
        return reference_time + timedelta(days=3)
    return None
