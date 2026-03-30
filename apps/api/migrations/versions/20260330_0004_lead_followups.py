"""lead follow-up planning layer

Revision ID: 20260330_0004
Revises: 20260330_0003
Create Date: 2026-03-30 12:45:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260330_0004"
down_revision: Union[str, None] = "20260330_0003"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    followup_status_enum = sa.Enum("PENDING", "COMPLETED", "CANCELED", name="lead_followup_status_enum")
    followup_type_enum = sa.Enum("email", "sms", "linkedin", "call", "note", name="lead_followup_type_enum")

    followup_status_enum.create(op.get_bind(), checkfirst=True)
    followup_type_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "lead_followups",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", followup_status_enum, nullable=False),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("followup_type", followup_type_enum, nullable=False),
        sa.Column("prompt_text", sa.Text(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("canceled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )

    op.create_index(op.f("ix_lead_followups_lead_id"), "lead_followups", ["lead_id"], unique=False)
    op.create_index(op.f("ix_lead_followups_status"), "lead_followups", ["status"], unique=False)
    op.create_index(op.f("ix_lead_followups_due_at"), "lead_followups", ["due_at"], unique=False)
    op.create_index(op.f("ix_lead_followups_followup_type"), "lead_followups", ["followup_type"], unique=False)
    op.create_index(op.f("ix_lead_followups_created_by"), "lead_followups", ["created_by"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_lead_followups_created_by"), table_name="lead_followups")
    op.drop_index(op.f("ix_lead_followups_followup_type"), table_name="lead_followups")
    op.drop_index(op.f("ix_lead_followups_due_at"), table_name="lead_followups")
    op.drop_index(op.f("ix_lead_followups_status"), table_name="lead_followups")
    op.drop_index(op.f("ix_lead_followups_lead_id"), table_name="lead_followups")
    op.drop_table("lead_followups")

    sa.Enum("email", "sms", "linkedin", "call", "note", name="lead_followup_type_enum").drop(
        op.get_bind(),
        checkfirst=True,
    )
    sa.Enum("PENDING", "COMPLETED", "CANCELED", name="lead_followup_status_enum").drop(
        op.get_bind(),
        checkfirst=True,
    )
