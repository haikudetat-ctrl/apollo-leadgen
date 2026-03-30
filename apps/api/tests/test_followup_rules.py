from __future__ import annotations

import unittest
import uuid
from unittest.mock import patch

from app.models.enums import PipelineStatus
from app.services.followups import apply_followup_rules_for_status


class FollowupRuleTests(unittest.TestCase):
    def test_contacted_creates_default_followup(self) -> None:
        db = object()
        lead_id = uuid.uuid4()
        actor = uuid.uuid4()

        with patch("app.services.followups.maybe_create_default_contacted_followup") as create_mock:
            apply_followup_rules_for_status(db, lead_id=lead_id, new_status=PipelineStatus.CONTACTED, actor_user_id=actor)

        create_mock.assert_called_once_with(db, lead_id=lead_id, created_by=actor)

    def test_responded_does_not_create_or_cancel(self) -> None:
        db = object()

        with patch("app.services.followups.maybe_create_default_contacted_followup") as create_mock:
            with patch("app.services.followups.cancel_pending_followups_for_lead") as cancel_mock:
                apply_followup_rules_for_status(
                    db,
                    lead_id=uuid.uuid4(),
                    new_status=PipelineStatus.RESPONDED,
                    actor_user_id=uuid.uuid4(),
                )

        create_mock.assert_not_called()
        cancel_mock.assert_not_called()

    def test_closed_or_disqualified_cancels_pending(self) -> None:
        db = object()
        lead_id = uuid.uuid4()

        for status in (PipelineStatus.DISQUALIFIED, PipelineStatus.CLOSED_LOST, PipelineStatus.CLOSED_WON):
            with self.subTest(status=status.value):
                with patch("app.services.followups.cancel_pending_followups_for_lead") as cancel_mock:
                    apply_followup_rules_for_status(
                        db,
                        lead_id=lead_id,
                        new_status=status,
                        actor_user_id=uuid.uuid4(),
                    )
                cancel_mock.assert_called_once_with(db, lead_id=lead_id)


if __name__ == "__main__":
    unittest.main()
