from __future__ import annotations

import uuid

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.enums import CommunicationDirection, CommunicationType
from app.models.lead import Lead
from app.models.lead_communication import LeadCommunication


def create_lead_communication(
    db: Session,
    *,
    lead_id: uuid.UUID,
    communication_type: CommunicationType,
    direction: CommunicationDirection,
    content: str,
    created_by: uuid.UUID,
) -> LeadCommunication:
    lead_exists = db.scalar(select(Lead.id).where(Lead.id == lead_id))
    if not lead_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    normalized_content = content.strip()
    if not normalized_content:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Content is required")

    communication = LeadCommunication(
        lead_id=lead_id,
        type=communication_type,
        direction=direction,
        content=normalized_content,
        created_by=created_by,
    )
    db.add(communication)
    db.commit()
    db.refresh(communication)
    return communication


def list_lead_communications(db: Session, *, lead_id: uuid.UUID) -> list[LeadCommunication]:
    lead_exists = db.scalar(select(Lead.id).where(Lead.id == lead_id))
    if not lead_exists:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Lead not found")

    return db.scalars(
        select(LeadCommunication).where(LeadCommunication.lead_id == lead_id).order_by(LeadCommunication.created_at.asc())
    ).all()
