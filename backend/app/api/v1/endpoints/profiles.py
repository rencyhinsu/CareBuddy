"""Family care profile CRUD endpoints."""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.family import (
    CareProfileCreatePayload,
    CareProfileDetail,
    CareProfileUpdatePayload,
)
from app.services.family_service import FamilyService

router = APIRouter(prefix="/profiles", tags=["Family Profiles"])


@router.get("", response_model=ApiResponse[list[CareProfileDetail]])
async def list_profiles(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[list[CareProfileDetail]]:
    """List all active family care profiles accessible to the authenticated user."""
    profiles = await FamilyService(db).list_profiles(current_user)
    return ApiResponse(data=profiles)


@router.post("", response_model=ApiResponse[CareProfileDetail], status_code=201)
async def create_profile(
    payload: CareProfileCreatePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[CareProfileDetail]:
    """Add a new family member care profile."""
    profile = await FamilyService(db).create_profile(current_user, payload)
    return ApiResponse(data=profile)


@router.patch("/{profile_id}", response_model=ApiResponse[CareProfileDetail])
async def update_profile(
    profile_id: uuid.UUID,
    payload: CareProfileUpdatePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[CareProfileDetail]:
    """Update an existing family member care profile."""
    profile = await FamilyService(db).update_profile(current_user, profile_id, payload)
    return ApiResponse(data=profile)


@router.delete("/{profile_id}", response_model=ApiResponse[dict[str, bool]])
async def delete_profile(
    profile_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[dict[str, bool]]:
    """Soft-delete a family member care profile."""
    await FamilyService(db).delete_profile(current_user, profile_id)
    return ApiResponse(data={"deleted": True})
