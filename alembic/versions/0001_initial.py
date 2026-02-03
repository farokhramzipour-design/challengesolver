"""initial

Revision ID: 0001_initial
Revises: 
Create Date: 2026-02-01

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql


# revision identifiers, used by Alembic.
revision: str = "0001_initial"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


userrole = sa.Enum("admin", "analyst", "company_user", name="userrole")
alertstatus = sa.Enum("new", "seen", "acted", name="alertstatus")
risklevel = sa.Enum("low", "medium", "high", name="risklevel")
costdrivertype = sa.Enum("fx", "energy", "insurance", "tariff", name="costdrivertype")


def upgrade() -> None:
    op.create_table(
        "companies",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False, unique=True),
        sa.Column("industry", sa.String(length=255)),
        sa.Column("country", sa.String(length=64)),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "users",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id")),
        sa.Column("email", sa.String(length=255), nullable=False, unique=True),
        sa.Column("hashed_password", sa.String(length=255), nullable=False),
        sa.Column("role", userrole, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "trade_challenges",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("category", sa.String(length=100), nullable=False),
        sa.Column("severity", sa.Float(), nullable=False),
        sa.Column("confidence", sa.Float(), nullable=False),
        sa.Column("region_tags", postgresql.ARRAY(sa.String(length=50)), nullable=False),
        sa.Column("industry_tags", postgresql.ARRAY(sa.String(length=100)), nullable=False),
        sa.Column("source_url", sa.String(length=500)),
        sa.Column("source_name", sa.String(length=255)),
        sa.Column("detected_at", sa.DateTime(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "challenge_signals",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("challenge_id", sa.Integer(), sa.ForeignKey("trade_challenges.id"), nullable=False),
        sa.Column("signal_type", sa.String(length=100), nullable=False),
        sa.Column("metadata_json", postgresql.JSONB(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "subscriptions",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("region_filters", postgresql.ARRAY(sa.String(length=50)), nullable=False),
        sa.Column("category_filters", postgresql.ARRAY(sa.String(length=100)), nullable=False),
        sa.Column("industry_filters", postgresql.ARRAY(sa.String(length=100)), nullable=False),
        sa.Column("severity_threshold", sa.Float(), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "alerts",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("challenge_id", sa.Integer(), sa.ForeignKey("trade_challenges.id"), nullable=False),
        sa.Column("status", alertstatus, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "regulations",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(length=50), nullable=False, unique=True),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("summary", sa.Text()),
        sa.Column("region", sa.String(length=50), nullable=False),
        sa.Column("effective_from", sa.Date()),
        sa.Column("source_url", sa.String(length=500)),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "compliance_templates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("regulation_id", sa.Integer(), sa.ForeignKey("regulations.id"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("version", sa.String(length=50), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "compliance_task_templates",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("template_id", sa.Integer(), sa.ForeignKey("compliance_templates.id"), nullable=False),
        sa.Column("title", sa.String(length=255), nullable=False),
        sa.Column("description", sa.Text()),
        sa.Column("required_docs", postgresql.ARRAY(sa.String(length=100)), nullable=False),
        sa.Column("default_due_days", sa.Integer(), nullable=False),
        sa.Column("risk_level", risklevel, nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "shipments",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("company_id", sa.Integer(), sa.ForeignKey("companies.id"), nullable=False),
        sa.Column("origin_country", sa.String(length=100), nullable=False),
        sa.Column("destination_country", sa.String(length=100), nullable=False),
        sa.Column("incoterm", sa.String(length=20), nullable=False),
        sa.Column("product_category", sa.String(length=100), nullable=False),
        sa.Column("declared_value", sa.Float(), nullable=False),
        sa.Column("currency", sa.String(length=10), nullable=False),
        sa.Column("created_at", sa.DateTime(), nullable=False),
    )

    op.create_table(
        "cost_driver_snapshots",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("driver_type", costdrivertype, nullable=False),
        sa.Column("base_currency", sa.String(length=10), nullable=False),
        sa.Column("quote_currency", sa.String(length=10)),
        sa.Column("value", sa.Float(), nullable=False),
        sa.Column("captured_at", sa.DateTime(), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("cost_driver_snapshots")
    op.drop_table("shipments")
    op.drop_table("compliance_task_templates")
    op.drop_table("compliance_templates")
    op.drop_table("regulations")
    op.drop_table("alerts")
    op.drop_table("subscriptions")
    op.drop_table("challenge_signals")
    op.drop_table("trade_challenges")
    op.drop_table("users")
    op.drop_table("companies")

    costdrivertype.drop(op.get_bind(), checkfirst=True)
    risklevel.drop(op.get_bind(), checkfirst=True)
    alertstatus.drop(op.get_bind(), checkfirst=True)
    userrole.drop(op.get_bind(), checkfirst=True)
