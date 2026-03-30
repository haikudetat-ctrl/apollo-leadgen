"""lead communications timeline

Revision ID: 20260330_0003
Revises: 20260330_0002
Create Date: 2026-03-30 12:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260330_0003"
down_revision: Union[str, None] = "20260330_0002"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    communication_type_enum = sa.Enum("email", "sms", "linkedin", "call", "note", name="communication_type_enum")
    communication_direction_enum = sa.Enum("outbound", "inbound", name="communication_direction_enum")

    communication_type_enum.create(op.get_bind(), checkfirst=True)
    communication_direction_enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "lead_communications",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("type", communication_type_enum, nullable=False),
        sa.Column("direction", communication_direction_enum, nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("created_by", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["created_by"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_lead_communications_lead_id"), "lead_communications", ["lead_id"], unique=False)
    op.create_index(op.f("ix_lead_communications_type"), "lead_communications", ["type"], unique=False)
    op.create_index(op.f("ix_lead_communications_direction"), "lead_communications", ["direction"], unique=False)
    op.create_index(op.f("ix_lead_communications_created_by"), "lead_communications", ["created_by"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_lead_communications_created_by"), table_name="lead_communications")
    op.drop_index(op.f("ix_lead_communications_direction"), table_name="lead_communications")
    op.drop_index(op.f("ix_lead_communications_type"), table_name="lead_communications")
    op.drop_index(op.f("ix_lead_communications_lead_id"), table_name="lead_communications")
    op.drop_table("lead_communications")

    sa.Enum("outbound", "inbound", name="communication_direction_enum").drop(op.get_bind(), checkfirst=True)
    sa.Enum("email", "sms", "linkedin", "call", "note", name="communication_type_enum").drop(
        op.get_bind(),
        checkfirst=True,
    )
