from __future__ import annotations

from datetime import datetime, timezone
import uuid

from sqlalchemy import DateTime, ForeignKey, Integer, JSON, String
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base


def utcnow() -> datetime:
    return datetime.now(timezone.utc)


class LeadScore(Base):
    __tablename__ = "lead_scores"

    id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    lead_id: Mapped[uuid.UUID] = mapped_column(UUID(as_uuid=True), ForeignKey("leads.id", ondelete="CASCADE"), index=True)
    score_version: Mapped[str] = mapped_column(String(32), nullable=False, default="v1")
    score_total: Mapped[int] = mapped_column(Integer, nullable=False)
    score_grade: Mapped[str] = mapped_column(String(4), nullable=False)
    score_breakdown: Mapped[dict] = mapped_column(JSON, nullable=False)
    llm_explanation: Mapped[str | None] = mapped_column(String(2000))
    recommended_angle: Mapped[str | None] = mapped_column(String(2000))
    recommended_outreach: Mapped[str | None] = mapped_column(String(2000))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, default=utcnow)

    lead = relationship("Lead", back_populates="scores")
