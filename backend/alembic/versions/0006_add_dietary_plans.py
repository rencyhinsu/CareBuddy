"""Add dietary_plans table.

Revision ID: 0006_add_dietary_plans
Revises: 0005_add_caretaker_profiles
Create Date: 2026-12-30
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0006_add_dietary_plans"
down_revision: str | Sequence[str] | None = "0005_add_caretaker_profiles"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "dietary_plans",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("family_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("care_profile_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("plan_scope", sa.String(length=24), nullable=False),
        sa.Column("target_label", sa.String(length=120), nullable=False),
        sa.Column("food_preference", sa.String(length=32), nullable=False),
        sa.Column("cuisine_style", sa.String(length=48), nullable=False),
        sa.Column("health_goal", sa.String(length=80), nullable=False),
        sa.Column("allergies", sa.JSON(), nullable=False),
        sa.Column("conditions", sa.JSON(), nullable=False),
        sa.Column("additional_notes", sa.Text(), nullable=True),
        sa.Column("plan_summary", sa.Text(), nullable=False),
        sa.Column("hydration_tip", sa.Text(), nullable=False),
        sa.Column("daily_calories_target", sa.String(length=40), nullable=False),
        sa.Column("meal_items", sa.JSON(), nullable=False),
        sa.Column("ai_personalized", sa.Boolean(), nullable=False),
        sa.Column(
            "created_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.Column(
            "updated_at",
            sa.DateTime(timezone=True),
            server_default=sa.text("now()"),
            nullable=False,
        ),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["family_id"], ["families.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["care_profile_id"], ["care_profiles.id"], ondelete="SET NULL"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_dietary_plans_user_id", "dietary_plans", ["user_id"], unique=False)
    op.create_index("ix_dietary_plans_family_id", "dietary_plans", ["family_id"], unique=False)
    op.create_index(
        "ix_dietary_plans_care_profile_id",
        "dietary_plans",
        ["care_profile_id"],
        unique=False,
    )
    op.create_index(
        "ix_dietary_plans_user_created",
        "dietary_plans",
        ["user_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_dietary_plans_user_created", table_name="dietary_plans")
    op.drop_index("ix_dietary_plans_care_profile_id", table_name="dietary_plans")
    op.drop_index("ix_dietary_plans_family_id", table_name="dietary_plans")
    op.drop_index("ix_dietary_plans_user_id", table_name="dietary_plans")
    op.drop_table("dietary_plans")
