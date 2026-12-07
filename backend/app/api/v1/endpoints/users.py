"""Authenticated user profile endpoints."""

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.repositories.user_repository import UserRepository
from app.schemas.auth import UserSummary
from app.schemas.common import ApiResponse
from app.schemas.user import CareProfileSummary, UpdateMePayload, UserMeResponse

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=ApiResponse[UserMeResponse])
async def get_me(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[UserMeResponse]:
    """Return the authenticated user and all accessible family care profiles."""
    profiles = await UserRepository(db).get_accessible_profiles(current_user.id)
    return ApiResponse(
        data=UserMeResponse(
            user=UserSummary.model_validate(current_user),
            profiles=[CareProfileSummary.model_validate(profile) for profile in profiles],
        )
    )


@router.patch("/me", response_model=ApiResponse[UserSummary])
async def update_me(
    payload: UpdateMePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[UserSummary]:
    """Update the authenticated user's display name."""
    current_user.full_name = payload.full_name.strip()
    await db.commit()
    await db.refresh(current_user)
    return ApiResponse(data=UserSummary.model_validate(current_user))
