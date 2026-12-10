"""Add avatar_url column to care_profiles table.

Revision ID: 0003_add_care_profile_avatar_url
Revises: 0002_add_user_password_hash
Create Date: 2026-12-10
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0003_add_care_profile_avatar_url"
down_revision: str | Sequence[str] | None = "0002_add_user_password_hash"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "care_profiles",
        sa.Column("avatar_url", sa.Text(), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("care_profiles", "avatar_url")
