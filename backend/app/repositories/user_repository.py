"""Repository for user, family, and care profile persistence."""

import uuid

from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family import CareProfile, Family, FamilyMember
from app.models.user import User
from app.utils.time import utcnow


class UserRepository:
    """Data access methods for User and initial CareProfile setup."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_id(self, user_id: uuid.UUID) -> User | None:
        result = await self.db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()

    async def get_by_identifier(self, channel: str, identifier: str) -> User | None:
        column = User.email if channel == "email" else User.phone
        result = await self.db.execute(select(User).where(column == identifier))
        return result.scalar_one_or_none()

    async def get_by_email_or_phone(
        self,
        email: str | None = None,
        phone: str | None = None,
    ) -> User | None:
        filters = []
        if email:
            filters.append(User.email == email)
        if phone:
            filters.append(User.phone == phone)
        if not filters:
            return None
        result = await self.db.execute(select(User).where(or_(*filters)).limit(1))
        return result.scalar_one_or_none()

    async def create_user_with_default_profile(
        self,
        channel: str = "email",
        identifier: str | None = None,
        full_name: str | None = None,
        email: str | None = None,
        phone: str | None = None,
        password_hash: str | None = None,
    ) -> User:
        """Create a new user along with their default family circle and Self care profile."""
        now = utcnow()
        resolved_email = email or (identifier if channel == "email" else None)
        resolved_phone = phone or (identifier if channel == "sms" else None)
        user = User(
            email=resolved_email,
            phone=resolved_phone,
            full_name=full_name,
            password_hash=password_hash,
            last_login_at=now,
        )
        self.db.add(user)
        await self.db.flush()

        display_name = full_name or ("My Care Profile")
        family = Family(
            name=f"{full_name}'s Care Circle" if full_name else "My Care Circle",
            created_by=user.id,
        )
        self.db.add(family)
        await self.db.flush()

        membership = FamilyMember(
            family_id=family.id,
            user_id=user.id,
            role="admin",
            status="active",
        )
        profile = CareProfile(
            family_id=family.id,
            linked_user_id=user.id,
            full_name=display_name,
            relationship_label="Self",
        )
        self.db.add_all([membership, profile])
        await self.db.flush()
        return user

    async def get_accessible_profiles(self, user_id: uuid.UUID) -> list[CareProfile]:
        """Return active care profiles belonging to families where the user is an active member."""
        stmt = (
            select(CareProfile)
            .join(FamilyMember, FamilyMember.family_id == CareProfile.family_id)
            .where(
                FamilyMember.user_id == user_id,
                FamilyMember.status == "active",
                CareProfile.deleted_at.is_(None),
            )
            .order_by(CareProfile.created_at.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
