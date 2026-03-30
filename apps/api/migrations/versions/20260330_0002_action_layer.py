"""action layer and operator usability fields

Revision ID: 20260330_0002
Revises: 20260330_0001
Create Date: 2026-03-30 11:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260330_0002"
down_revision: Union[str, None] = "20260330_0001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    lead_action_type_enum = sa.Enum(
        "APPROVE_FOR_OUTREACH",
        "REJECT",
        "REQUEST_MORE_INFO",
        "MARK_CONTACTED",
        "MARK_RESPONDED",
        "ADD_NOTE",
        name="lead_action_type_enum",
    )
    lead_action_type_enum.create(op.get_bind(), checkfirst=True)

    op.add_column(
        "leads",
        sa.Column(
            "pain_signal_tags",
            postgresql.JSONB(astext_type=sa.Text()),
            nullable=False,
            server_default=sa.text("'[]'::jsonb"),
        ),
    )

    op.add_column("lead_scores", sa.Column("recommended_outreach", sa.String(length=2000), nullable=True))
    op.add_column("lead_pipeline", sa.Column("stale_at", sa.DateTime(timezone=True), nullable=True))

    op.add_column("job_runs", sa.Column("step", sa.String(length=64), nullable=False, server_default="apollo_import"))
    op.create_index(op.f("ix_job_runs_step"), "job_runs", ["step"], unique=False)

    op.create_table(
        "lead_actions",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("action_type", lead_action_type_enum, nullable=False),
        sa.Column("payload", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_lead_actions_lead_id"), "lead_actions", ["lead_id"], unique=False)
    op.create_index(op.f("ix_lead_actions_action_type"), "lead_actions", ["action_type"], unique=False)
    op.create_index(op.f("ix_lead_actions_created_by"), "lead_actions", ["created_by"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_lead_actions_created_by"), table_name="lead_actions")
    op.drop_index(op.f("ix_lead_actions_action_type"), table_name="lead_actions")
    op.drop_index(op.f("ix_lead_actions_lead_id"), table_name="lead_actions")
    op.drop_table("lead_actions")

    op.drop_index(op.f("ix_job_runs_step"), table_name="job_runs")
    op.drop_column("job_runs", "step")

    op.drop_column("lead_pipeline", "stale_at")
    op.drop_column("lead_scores", "recommended_outreach")
    op.drop_column("leads", "pain_signal_tags")

    sa.Enum(
        "APPROVE_FOR_OUTREACH",
        "REJECT",
        "REQUEST_MORE_INFO",
        "MARK_CONTACTED",
        "MARK_RESPONDED",
        "ADD_NOTE",
        name="lead_action_type_enum",
    ).drop(op.get_bind(), checkfirst=True)
