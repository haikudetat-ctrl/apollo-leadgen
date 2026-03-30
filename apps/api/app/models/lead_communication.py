from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sqlalchemy import DateTime, Enum as SAEnum, ForeignKey, Text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.enums import CommunicationDirection, CommunicationType


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class LeadCommunication(Base):
    __tablename__ = "lead_communications"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), index=True)
    type: Mapped[CommunicationType] = mapped_column(
        SAEnum(CommunicationType, name="communication_type_enum", values_callable=lambda x: [item.value for item in x]),
        nullable=False,
        index=True,
    )
    direction: Mapped[CommunicationDirection] = mapped_column(
        SAEnum(
            CommunicationDirection,
            name="communication_direction_enum",
            values_callable=lambda x: [item.value for item in x],
        ),
        nullable=False,
        index=True,
    )
    content: Mapped[str] = mapped_column(Text, nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("users.id"), nullable=False, index=True)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    lead = relationship("Lead", back_populates="communications")
