from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import LeadActionType


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class LeadAction(Base):
    __tablename__ = "lead_actions"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), index=True)
    action_type: Mapped[LeadActionType] = mapped_column(
        SAEnum(LeadActionType, name="lead_action_type_enum", values_callable=lambda x: [item.value for item in x]),
        nullable=False,
        index=True,
    )
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    lead = relationship("Lead", back_populates="actions")
