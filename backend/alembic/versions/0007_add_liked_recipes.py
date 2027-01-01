"""Add liked_recipes table.

Revision ID: 0007_add_liked_recipes
Revises: 0006_add_dietary_plans
Create Date: 2027-01-01
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0007_add_liked_recipes"
down_revision: str | Sequence[str] | None = "0006_add_dietary_plans"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "liked_recipes",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("recipe_id", sa.String(length=120), nullable=False),
        sa.Column("title", sa.String(length=180), nullable=False),
        sa.Column("meal_slot", sa.String(length=40), nullable=False),
        sa.Column("recipe_data", sa.JSON(), nullable=False),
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
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "recipe_id", name="uq_liked_recipes_user_recipe"),
    )
    op.create_index("ix_liked_recipes_user_id", "liked_recipes", ["user_id"], unique=False)
    op.create_index(
        "ix_liked_recipes_user_created",
        "liked_recipes",
        ["user_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_liked_recipes_user_created", table_name="liked_recipes")
    op.drop_index("ix_liked_recipes_user_id", table_name="liked_recipes")
    op.drop_table("liked_recipes")
