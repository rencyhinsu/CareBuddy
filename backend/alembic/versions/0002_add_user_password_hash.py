"""Add password_hash column to users table.

Revision ID: 0002_add_user_password_hash
Revises: 0001_initial_auth_family
Create Date: 2026-12-08
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0002_add_user_password_hash"
down_revision: str | Sequence[str] | None = "0001_initial_auth_family"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.add_column(
        "users",
        sa.Column("password_hash", sa.String(length=255), nullable=True),
    )


def downgrade() -> None:
    op.drop_column("users", "password_hash")
