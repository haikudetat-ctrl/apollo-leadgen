"""initial schema

Revision ID: 20260330_0001
Revises: 
Create Date: 2026-03-30 10:00:00.000000

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

# revision identifiers, used by Alembic.
revision: str = "20260330_0001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    vertical_enum = sa.Enum("roofing", "restaurants", name="vertical_enum")
    pipeline_status_enum = sa.Enum(
        "NEW",
        "QUALIFIED",
        "REVIEWING",
        "READY_TO_CONTACT",
        "CONTACTED",
        "RESPONDED",
        "CLOSED_WON",
        "CLOSED_LOST",
        "DISQUALIFIED",
        name="pipeline_status_enum",
    )
    activity_type_enum = sa.Enum("IMPORT", "STATUS_CHANGE", "ASSIGNMENT", "NOTE", "SCORE", name="activity_type_enum")
    job_type_enum = sa.Enum("apollo-import", "score-leads", "daily-digest", name="job_type_enum")
    job_run_status_enum = sa.Enum("RUNNING", "SUCCESS", "FAILED", name="job_run_status_enum")

    bind = op.get_bind()
    vertical_enum.create(bind, checkfirst=True)
    pipeline_status_enum.create(bind, checkfirst=True)
    activity_type_enum.create(bind, checkfirst=True)
    job_type_enum.create(bind, checkfirst=True)
    job_run_status_enum.create(bind, checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("email", sa.String(length=255), nullable=False),
        sa.Column("full_name", sa.String(length=255), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_index(op.f("ix_users_email"), "users", ["email"], unique=False)

    op.create_table(
        "leads",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("apollo_id", sa.String(length=128), nullable=True),
        sa.Column("vertical", vertical_enum, nullable=False),
        sa.Column("company_name", sa.String(length=255), nullable=False),
        sa.Column("contact_name", sa.String(length=255), nullable=True),
        sa.Column("email", sa.String(length=255), nullable=True),
        sa.Column("phone", sa.String(length=64), nullable=True),
        sa.Column("website", sa.String(length=255), nullable=True),
        sa.Column("city", sa.String(length=120), nullable=True),
        sa.Column("state", sa.String(length=120), nullable=True),
        sa.Column("country", sa.String(length=120), nullable=True),
        sa.Column("normalized_domain", sa.String(length=255), nullable=True),
        sa.Column("normalized_phone", sa.String(length=32), nullable=True),
        sa.Column("employee_count", sa.Integer(), nullable=True),
        sa.Column("annual_revenue", sa.Float(), nullable=True),
        sa.Column("raw_payload", sa.JSON(), nullable=True),
        sa.Column("owner_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["owner_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("apollo_id"),
    )
    op.create_index("ix_leads_normalized_domain", "leads", ["normalized_domain"], unique=False)
    op.create_index("ix_leads_vertical", "leads", ["vertical"], unique=False)

    op.create_table(
        "job_runs",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("job_type", job_type_enum, nullable=False),
        sa.Column("status", job_run_status_enum, nullable=False),
        sa.Column("triggered_by_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("started_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ended_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("details", sa.JSON(), nullable=True),
        sa.Column("error_text", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["triggered_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_job_runs_job_type"), "job_runs", ["job_type"], unique=False)
    op.create_index(op.f("ix_job_runs_status"), "job_runs", ["status"], unique=False)

    op.create_table(
        "lead_scores",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("score_version", sa.String(length=32), nullable=False),
        sa.Column("score_total", sa.Integer(), nullable=False),
        sa.Column("score_grade", sa.String(length=4), nullable=False),
        sa.Column("score_breakdown", sa.JSON(), nullable=False),
        sa.Column("llm_explanation", sa.String(length=2000), nullable=True),
        sa.Column("recommended_angle", sa.String(length=2000), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_lead_scores_lead_id"), "lead_scores", ["lead_id"], unique=False)

    op.create_table(
        "lead_pipeline",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("status", pipeline_status_enum, nullable=False),
        sa.Column("status_reason", sa.String(length=1000), nullable=True),
        sa.Column("updated_by_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["updated_by_user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("lead_id"),
    )
    op.create_index(op.f("ix_lead_pipeline_status"), "lead_pipeline", ["status"], unique=False)

    op.create_table(
        "lead_activity",
        sa.Column("id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("lead_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("activity_type", activity_type_enum, nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("meta", sa.JSON(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.ForeignKeyConstraint(["lead_id"], ["leads.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(op.f("ix_lead_activity_activity_type"), "lead_activity", ["activity_type"], unique=False)
    op.create_index(op.f("ix_lead_activity_lead_id"), "lead_activity", ["lead_id"], unique=False)


def downgrade() -> None:
    op.drop_index(op.f("ix_lead_activity_lead_id"), table_name="lead_activity")
    op.drop_index(op.f("ix_lead_activity_activity_type"), table_name="lead_activity")
    op.drop_table("lead_activity")

    op.drop_index(op.f("ix_lead_pipeline_status"), table_name="lead_pipeline")
    op.drop_table("lead_pipeline")

    op.drop_index(op.f("ix_lead_scores_lead_id"), table_name="lead_scores")
    op.drop_table("lead_scores")

    op.drop_index(op.f("ix_job_runs_status"), table_name="job_runs")
    op.drop_index(op.f("ix_job_runs_job_type"), table_name="job_runs")
    op.drop_table("job_runs")

    op.drop_index("ix_leads_vertical", table_name="leads")
    op.drop_index("ix_leads_normalized_domain", table_name="leads")
    op.drop_table("leads")

    op.drop_index(op.f("ix_users_email"), table_name="users")
    op.drop_table("users")

    sa.Enum("RUNNING", "SUCCESS", "FAILED", name="job_run_status_enum").drop(op.get_bind(), checkfirst=True)
    sa.Enum("apollo-import", "score-leads", "daily-digest", name="job_type_enum").drop(op.get_bind(), checkfirst=True)
    sa.Enum("IMPORT", "STATUS_CHANGE", "ASSIGNMENT", "NOTE", "SCORE", name="activity_type_enum").drop(
        op.get_bind(),
        checkfirst=True,
    )
    sa.Enum(
        "NEW",
        "QUALIFIED",
        "REVIEWING",
        "READY_TO_CONTACT",
        "CONTACTED",
        "RESPONDED",
        "CLOSED_WON",
        "CLOSED_LOST",
        "DISQUALIFIED",
        name="pipeline_status_enum",
    ).drop(op.get_bind(), checkfirst=True)
    sa.Enum("roofing", "restaurants", name="vertical_enum").drop(op.get_bind(), checkfirst=True)
