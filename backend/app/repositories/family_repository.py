"""Repository for family circles and care profiles."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.family import CareProfile, Family, FamilyMember
from app.models.user import User
from app.utils.time import utcnow


class FamilyRepository:
    """Data access methods for Family, FamilyMember, and CareProfile."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_primary_membership(self, user_id: uuid.UUID) -> FamilyMember | None:
        stmt = (
            select(FamilyMember)
            .where(FamilyMember.user_id == user_id, FamilyMember.status == "active")
            .order_by(FamilyMember.created_at.asc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def ensure_primary_family(self, user: User) -> FamilyMember:
        """Return the user's primary active family membership, creating one if missing."""
        membership = await self.get_primary_membership(user.id)
        if membership is not None:
            return membership

        family = Family(
            name=f"{user.full_name}'s Care Circle" if user.full_name else "My Care Circle",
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
        self.db.add(membership)
        await self.db.flush()
        return membership

    async def list_accessible_profiles(self, user_id: uuid.UUID) -> list[CareProfile]:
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

    async def get_profile_with_membership(
        self,
        profile_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> tuple[CareProfile, FamilyMember] | None:
        stmt = (
            select(CareProfile, FamilyMember)
            .join(FamilyMember, FamilyMember.family_id == CareProfile.family_id)
            .where(
                CareProfile.id == profile_id,
                CareProfile.deleted_at.is_(None),
                FamilyMember.user_id == user_id,
                FamilyMember.status == "active",
            )
            .limit(1)
        )
        result = await self.db.execute(stmt)
        row = result.first()
        if row is None:
            return None
        return row[0], row[1]

    async def create_profile(
        self,
        family_id: uuid.UUID,
        full_name: str,
        date_of_birth,
        gender: str,
        blood_group: str | None,
        relationship_label: str,
        allergies_summary: str | None,
        chronic_conditions: str | None,
        avatar_url: str | None,
    ) -> CareProfile:
        profile = CareProfile(
            family_id=family_id,
            full_name=full_name,
            date_of_birth=date_of_birth,
            gender=gender,
            blood_group=blood_group,
            relationship_label=relationship_label,
            allergies_summary=allergies_summary,
            chronic_conditions=chronic_conditions,
            avatar_url=avatar_url,
        )
        self.db.add(profile)
        await self.db.flush()
        return profile

    async def soft_delete_profile(self, profile: CareProfile) -> None:
        profile.deleted_at = utcnow()
        await self.db.flush()
