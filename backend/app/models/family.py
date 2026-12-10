"""Family care circle and individual care profile models."""

import uuid
from datetime import date, datetime

from sqlalchemy import Date, DateTime, ForeignKey, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class Family(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """A household or care circle grouping members and care profiles."""

    __tablename__ = "families"

    name: Mapped[str] = mapped_column(String(120), nullable=False)
    created_by: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="RESTRICT"),
        nullable=False,
    )

    members = relationship("FamilyMember", back_populates="family", cascade="all, delete-orphan")
    profiles = relationship("CareProfile", back_populates="family", cascade="all, delete-orphan")


class FamilyMember(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Membership linking a user account to a family with a role."""

    __tablename__ = "family_members"
    __table_args__ = (UniqueConstraint("family_id", "user_id", name="uq_family_member_user"),)

    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("families.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    role: Mapped[str] = mapped_column(String(24), default="member", nullable=False)
    status: Mapped[str] = mapped_column(String(24), default="active", nullable=False)

    family = relationship("Family", back_populates="members")
    user = relationship("User", back_populates="family_memberships")


class CareProfile(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Healthcare subject profile (self or dependent like a child or parent)."""

    __tablename__ = "care_profiles"

    family_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("families.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    linked_user_id: Mapped[uuid.UUID | None] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="SET NULL"),
        nullable=True,
        index=True,
    )
    full_name: Mapped[str] = mapped_column(String(120), nullable=False)
    date_of_birth: Mapped[date | None] = mapped_column(Date, nullable=True)
    gender: Mapped[str | None] = mapped_column(String(24), nullable=True)
    blood_group: Mapped[str | None] = mapped_column(String(12), nullable=True)
    relationship_label: Mapped[str] = mapped_column(String(40), default="Self", nullable=False)
    avatar_url: Mapped[str | None] = mapped_column(Text, nullable=True)
    allergies_summary: Mapped[str | None] = mapped_column(Text, nullable=True)
    chronic_conditions: Mapped[str | None] = mapped_column(Text, nullable=True)
    deleted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    family = relationship("Family", back_populates="profiles")
