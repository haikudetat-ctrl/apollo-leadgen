from __future__ import annotations

from datetime import datetime, timezone
import unittest
import uuid

from fastapi import HTTPException

from app.models.enums import LeadActionType, PipelineStatus, Vertical
from app.models.lead import Lead
from app.models.lead_communication import LeadCommunication
from app.models.lead_pipeline import LeadPipeline
from app.services.actions import action_to_status, create_lead_action


class FakeSession:
    def __init__(self, lead: Lead) -> None:
        self._lead = lead
        self.added: list[object] = []

    def scalar(self, _stmt: object) -> Lead:
        return self._lead

    def add(self, obj: object) -> None:
        self.added.append(obj)

    def commit(self) -> None:
        return None

    def refresh(self, _obj: object) -> None:
        return None


def _build_lead() -> Lead:
    lead = Lead(
        id=uuid.uuid4(),
        vertical=Vertical.ROOFING,
        company_name="Northside Roof Works",
        pain_signal_tags=[],
    )
    lead.pipeline = LeadPipeline(
        lead_id=lead.id,
        status=PipelineStatus.NEW,
        stale_at=datetime.now(timezone.utc),
    )
    return lead


class LeadActionTests(unittest.TestCase):
    def test_action_to_status_rules(self) -> None:
        self.assertEqual(action_to_status(LeadActionType.APPROVE_FOR_OUTREACH), PipelineStatus.READY_TO_CONTACT)
        self.assertEqual(action_to_status(LeadActionType.MARK_CONTACTED), PipelineStatus.CONTACTED)
        self.assertEqual(action_to_status(LeadActionType.MARK_RESPONDED), PipelineStatus.RESPONDED)
        self.assertEqual(action_to_status(LeadActionType.REJECT), PipelineStatus.DISQUALIFIED)
        self.assertIsNone(action_to_status(LeadActionType.REQUEST_MORE_INFO))

    def test_create_lead_action_updates_status(self) -> None:
        lead = _build_lead()
        db = FakeSession(lead)

        action, status, stale_at = create_lead_action(
            db,
            lead_id=lead.id,
            action_type=LeadActionType.APPROVE_FOR_OUTREACH,
            payload={},
            actor_user_id=uuid.uuid4(),
        )

        self.assertEqual(action.action_type, LeadActionType.APPROVE_FOR_OUTREACH)
        self.assertEqual(status, PipelineStatus.READY_TO_CONTACT)
        self.assertIsNotNone(lead.pipeline)
        self.assertEqual(lead.pipeline.status, PipelineStatus.READY_TO_CONTACT)
        self.assertIsNone(stale_at)

    def test_mark_contacted_requires_content(self) -> None:
        lead = _build_lead()
        db = FakeSession(lead)

        with self.assertRaises(HTTPException):
            create_lead_action(
                db,
                lead_id=lead.id,
                action_type=LeadActionType.MARK_CONTACTED,
                payload={"channel": "email"},
                actor_user_id=uuid.uuid4(),
            )

    def test_mark_contacted_creates_communication(self) -> None:
        lead = _build_lead()
        db = FakeSession(lead)

        create_lead_action(
            db,
            lead_id=lead.id,
            action_type=LeadActionType.MARK_CONTACTED,
            payload={"channel": "email", "content": "Sent intro email."},
            actor_user_id=uuid.uuid4(),
        )

        communications = [obj for obj in db.added if isinstance(obj, LeadCommunication)]
        self.assertEqual(len(communications), 1)
        self.assertEqual(communications[0].content, "Sent intro email.")


if __name__ == "__main__":
    unittest.main()
