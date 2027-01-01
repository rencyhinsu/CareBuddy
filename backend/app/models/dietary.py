"""Personalized & family dietary plan and liked recipe persistence models."""

import uuid

from sqlalchemy import JSON, Boolean, ForeignKey, Index, String, Text, UniqueConstraint, Uuid
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import Base, TimestampMixin, UUIDPrimaryKeyMixin


class DietaryPlan(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Generated and saved dietary plan for a family member or the whole family."""

    __tablename__ = "dietary_plans"
    __table_args__ = (
        Index("ix_dietary_plans_user_created", "user_id", "created_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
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
        index=True,
    )
    plan_scope: Mapped[str] = mapped_column(String(24), nullable=False)  # member | general
    target_label: Mapped[str] = mapped_column(String(120), nullable=False)
    food_preference: Mapped[str] = mapped_column(String(32), nullable=False)
    cuisine_style: Mapped[str] = mapped_column(String(48), nullable=False)
    health_goal: Mapped[str] = mapped_column(String(80), nullable=False)
    allergies: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    conditions: Mapped[list[str]] = mapped_column(JSON, default=list, nullable=False)
    additional_notes: Mapped[str | None] = mapped_column(Text, nullable=True)
    plan_summary: Mapped[str] = mapped_column(Text, nullable=False)
    hydration_tip: Mapped[str] = mapped_column(Text, nullable=False)
    daily_calories_target: Mapped[str] = mapped_column(String(40), nullable=False)
    meal_items: Mapped[list[dict]] = mapped_column(JSON, default=list, nullable=False)
    ai_personalized: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)


class LikedRecipe(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Saved/liked recipe bookmarked by a user to revisit anytime."""

    __tablename__ = "liked_recipes"
    __table_args__ = (
        UniqueConstraint("user_id", "recipe_id", name="uq_liked_recipes_user_recipe"),
        Index("ix_liked_recipes_user_created", "user_id", "created_at"),
    )

    user_id: Mapped[uuid.UUID] = mapped_column(
        Uuid(as_uuid=True),
        ForeignKey("users.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    recipe_id: Mapped[str] = mapped_column(String(120), nullable=False)
    title: Mapped[str] = mapped_column(String(180), nullable=False)
    meal_slot: Mapped[str] = mapped_column(String(40), nullable=False)
    recipe_data: Mapped[dict] = mapped_column(JSON, default=dict, nullable=False)
