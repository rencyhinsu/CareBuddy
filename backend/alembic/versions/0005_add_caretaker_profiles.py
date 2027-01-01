"""Add caretaker_profiles and care_connection_requests tables.

Revision ID: 0005_add_caretaker_profiles
Revises: 0004_add_ai_chat_history
Create Date: 2026-12-30
"""

from collections.abc import Sequence

import sqlalchemy as sa

from alembic import op

revision: str = "0005_add_caretaker_profiles"
down_revision: str | Sequence[str] | None = "0004_add_ai_chat_history"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "caretaker_profiles",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("role", sa.String(length=24), nullable=False),
        sa.Column("full_name", sa.String(length=120), nullable=False),
        sa.Column("phone", sa.String(length=32), nullable=False),
        sa.Column("workplace_name", sa.String(length=160), nullable=False),
        sa.Column("city", sa.String(length=80), nullable=False),
        sa.Column("area", sa.String(length=120), nullable=True),
        sa.Column("experience_years", sa.Integer(), nullable=False),
        sa.Column("specialties", sa.JSON(), nullable=False),
        sa.Column("languages", sa.JSON(), nullable=False),
        sa.Column("shift_availability", sa.String(length=40), nullable=False),
        sa.Column("daily_rate_inr", sa.Integer(), nullable=True),
        sa.Column("bio", sa.Text(), nullable=True),
        sa.Column("avatar_url", sa.Text(), nullable=True),
        sa.Column("id_type", sa.String(length=40), nullable=False),
        sa.Column("id_number_masked", sa.String(length=40), nullable=False),
        sa.Column("id_document_url", sa.Text(), nullable=False),
        sa.Column("license_number", sa.String(length=64), nullable=True),
        sa.Column("verification_status", sa.String(length=32), nullable=False),
        sa.Column("is_available", sa.Boolean(), nullable=False),
        sa.Column("rating", sa.Float(), nullable=False),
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
        sa.UniqueConstraint("user_id"),
    )
    op.create_index(
        "ix_caretaker_profiles_user_id",
        "caretaker_profiles",
        ["user_id"],
        unique=True,
    )
    op.create_index(
        "ix_caretaker_city_available",
        "caretaker_profiles",
        ["city", "is_available"],
        unique=False,
    )

    op.create_table(
        "care_connection_requests",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("requester_user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("family_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("care_profile_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("patient_name", sa.String(length=120), nullable=False),
        sa.Column("target_caretaker_id", sa.String(length=64), nullable=False),
        sa.Column("target_caretaker_user_id", sa.Uuid(as_uuid=True), nullable=True),
        sa.Column("caretaker_name", sa.String(length=120), nullable=False),
        sa.Column("caretaker_role", sa.String(length=24), nullable=False),
        sa.Column("caretaker_workplace", sa.String(length=160), nullable=False),
        sa.Column("preferred_shift", sa.String(length=40), nullable=False),
        sa.Column("start_date", sa.Date(), nullable=True),
        sa.Column("notes", sa.Text(), nullable=True),
        sa.Column("status", sa.String(length=24), nullable=False),
        sa.Column("responded_at", sa.DateTime(timezone=True), nullable=True),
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
        sa.ForeignKeyConstraint(["care_profile_id"], ["care_profiles.id"], ondelete="SET NULL"),
        sa.ForeignKeyConstraint(["family_id"], ["families.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["requester_user_id"], ["users.id"], ondelete="CASCADE"),
        sa.ForeignKeyConstraint(
            ["target_caretaker_user_id"],
            ["users.id"],
            ondelete="SET NULL",
        ),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index(
        "ix_care_connection_requests_family_id",
        "care_connection_requests",
        ["family_id"],
        unique=False,
    )
    op.create_index(
        "ix_care_connection_requests_requester_user_id",
        "care_connection_requests",
        ["requester_user_id"],
        unique=False,
    )
    op.create_index(
        "ix_care_connection_requests_target_caretaker_id",
        "care_connection_requests",
        ["target_caretaker_id"],
        unique=False,
    )
    op.create_index(
        "ix_care_req_target_user",
        "care_connection_requests",
        ["target_caretaker_user_id", "created_at"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_care_req_target_user", table_name="care_connection_requests")
    op.drop_index(
        "ix_care_connection_requests_target_caretaker_id",
        table_name="care_connection_requests",
    )
    op.drop_index(
        "ix_care_connection_requests_requester_user_id",
        table_name="care_connection_requests",
    )
    op.drop_index(
        "ix_care_connection_requests_family_id",
        table_name="care_connection_requests",
    )
    op.drop_table("care_connection_requests")

    op.drop_index("ix_caretaker_city_available", table_name="caretaker_profiles")
    op.drop_index("ix_caretaker_profiles_user_id", table_name="caretaker_profiles")
    op.drop_table("caretaker_profiles")
