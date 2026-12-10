"""Business logic for managing family care profiles."""

import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import AppException
from app.models.family import CareProfile
from app.models.user import User
from app.repositories.family_repository import FamilyRepository
from app.schemas.family import (
    CareProfileCreatePayload,
    CareProfileDetail,
    CareProfileUpdatePayload,
    compute_age_years,
)

_WRITE_ROLES = {"admin", "caregiver", "member"}


def _clean_optional_text(value: str | None) -> str | None:
    if value is None:
        return None
    stripped = value.strip()
    return stripped or None


def _to_detail(profile: CareProfile) -> CareProfileDetail:
    detail = CareProfileDetail.model_validate(profile)
    detail.age_years = compute_age_years(profile.date_of_birth)
    return detail


class FamilyService:
    """Coordinates family membership checks and care profile CRUD."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db
        self.repo = FamilyRepository(db)

    async def list_profiles(self, user: User) -> list[CareProfileDetail]:
        profiles = await self.repo.list_accessible_profiles(user.id)
        return [_to_detail(profile) for profile in profiles]

    async def create_profile(
        self,
        user: User,
        payload: CareProfileCreatePayload,
    ) -> CareProfileDetail:
        membership = await self.repo.ensure_primary_family(user)
        if membership.role not in _WRITE_ROLES:
            raise AppException(
                code="FORBIDDEN",
                message="You do not have permission to add family profiles.",
                status_code=403,
            )

        profile = await self.repo.create_profile(
            family_id=membership.family_id,
            full_name=payload.full_name.strip(),
            date_of_birth=payload.date_of_birth,
            gender=payload.gender,
            blood_group=payload.blood_group,
            relationship_label=payload.relationship_label.strip(),
            allergies_summary=_clean_optional_text(payload.allergies_summary),
            chronic_conditions=_clean_optional_text(payload.chronic_conditions),
            avatar_url=_clean_optional_text(payload.avatar_url),
        )
        await self.db.commit()
        await self.db.refresh(profile)
        return _to_detail(profile)

    async def update_profile(
        self,
        user: User,
        profile_id: uuid.UUID,
        payload: CareProfileUpdatePayload,
    ) -> CareProfileDetail:
        found = await self.repo.get_profile_with_membership(profile_id, user.id)
        if found is None:
            raise AppException(
                code="PROFILE_NOT_FOUND",
                message="Family member profile not found.",
                status_code=404,
            )

        profile, membership = found
        if membership.role not in _WRITE_ROLES:
            raise AppException(
                code="FORBIDDEN",
                message="You do not have permission to edit this profile.",
                status_code=403,
            )

        updates = payload.model_dump(exclude_unset=True)
        if "full_name" in updates and updates["full_name"] is not None:
            profile.full_name = updates["full_name"].strip()
        if "date_of_birth" in updates:
            profile.date_of_birth = updates["date_of_birth"]
        if "gender" in updates and updates["gender"] is not None:
            profile.gender = updates["gender"]
        if "blood_group" in updates:
            profile.blood_group = updates["blood_group"]
        if "relationship_label" in updates and updates["relationship_label"] is not None:
            profile.relationship_label = updates["relationship_label"].strip()
        if "allergies_summary" in updates:
            profile.allergies_summary = _clean_optional_text(updates["allergies_summary"])
        if "chronic_conditions" in updates:
            profile.chronic_conditions = _clean_optional_text(updates["chronic_conditions"])
        if "avatar_url" in updates:
            profile.avatar_url = _clean_optional_text(updates["avatar_url"])

        await self.db.commit()
        await self.db.refresh(profile)
        return _to_detail(profile)

    async def delete_profile(self, user: User, profile_id: uuid.UUID) -> None:
        found = await self.repo.get_profile_with_membership(profile_id, user.id)
        if found is None:
            raise AppException(
                code="PROFILE_NOT_FOUND",
                message="Family member profile not found.",
                status_code=404,
            )

        profile, membership = found
        if membership.role not in _WRITE_ROLES:
            raise AppException(
                code="FORBIDDEN",
                message="You do not have permission to delete this profile.",
                status_code=403,
            )

        await self.repo.soft_delete_profile(profile)
        await self.db.commit()
