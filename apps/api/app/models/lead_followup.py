from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import FollowupStatus, FollowupType


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class LeadFollowup(Base):
    __tablename__ = "lead_followups"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), index=True)
    status: Mapped[FollowupStatus] = mapped_column(
        SAEnum(FollowupStatus, name="lead_followup_status_enum", values_callable=lambda x: [item.value for item in x]),
        nullable=False,
        index=True,
        default=FollowupStatus.PENDING,
    )
    due_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)
    followup_type: Mapped[FollowupType] = mapped_column(
        SAEnum(FollowupType, name="lead_followup_type_enum", values_callable=lambda x: [item.value for item in x]),
        nullable=False,
        index=True,
    )
    prompt_text: Mapped[str] = mapped_column(Text, nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    completed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    canceled_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    lead = relationship("Lead", back_populates="followups")
