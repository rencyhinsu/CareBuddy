"""Caretaker/Nurse registration, identity check, and family connection request models."""

import uuid
from datetime import date, datetime

from sqlalchemy import (
    JSON,
    Boolean,
    Date,
    DateTime,
    Float,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    Uuid,
)
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class CaretakerProfile(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Registered Caretaker or Nurse profile with workplace and mandatory identity check."""

    __tablename__ = "caretaker_profiles"
    __table_args__ = (
        Index("ix_caretaker_city_available", "city", "is_available"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        unique=True,
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(24), nullable=False)  # nurse | caretaker
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    phone: Mapped[str] = mapped_column(String(32), nullable=False)
    workplace_name: Mapped[str] = mapped_column(String(160), nullable=False)
    city: Mapped[str] = mapped_column(String(80), nullable=False)
    area: Mapped[str | None] = mapped_column(String(120), nullable=True)
    experience_years: Mapped[int] = mapped_column(Integer, default=0, nullable=False)
    specialties: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    languages: Mapped[list[str]] = mapped_column(JSON, nullable=False)
    shift_availability: Mapped[str] = mapped_column(String(40), nullable=False)
    daily_rate_inr: Mapped[int | None] = mapped_column(Integer, nullable=True)
    bio: Mapped[str | None] = mapped_column(Text, nullable=True)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)

    # Mandatory Identity Verification (id_document_url is strictly private to profile owner)
    id_type: Mapped[str] = mapped_column(String(40), nullable=False)
    id_number_masked: Mapped[str] = mapped_column(String(40), nullable=False)
    id_document_url: Mapped[str] = mapped_column(Text, nullable=False)
    license_number: Mapped[str | None] = mapped_column(String(64), nullable=True)
    verification_status: Mapped[str] = mapped_column(
        String(32),
        default="verified",
        nullable=False,
    )

    is_available: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)
    rating: Mapped[float] = mapped_column(Float, default=4.9, nullable=False)


class CareConnectionRequest(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Care connection request sent by a family to a registered or directory Caretaker/Nurse."""

    __tablename__ = "care_connection_requests"
    __table_args__ = (
        Index("ix_care_req_target_user", "target_caretaker_user_id", "created_at"),
    )

    requester_user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("families.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    care_profile_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("care_profiles.id", ondelete="SET NULL"),
        nullable=True,
    )
    patient_name: Mapped[str] = mapped_column(String(120), nullable=False)
    target_caretaker_id: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    target_caretaker_user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
    )
    caretaker_name: Mapped[str] = mapped_column(String(120), nullable=False)
    caretaker_role: Mapped[str] = mapped_column(String(24), nullable=False)
    caretaker_workplace: Mapped[str] = mapped_column(String(160), nullable=False)
    preferred_shift: Mapped[str] = mapped_column(String(40), nullable=False)
    start_date: Mapped[date | None] = mapped_column(Date, nullable=True)
    notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    status: Mapped[str] = mapped_column(
        String(24),
        default="pending",
        nullable=False,
    )  # pending | accepted | declined
    responded_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)
