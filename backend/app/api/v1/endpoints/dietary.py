"""API endpoints for Personal & Family Dietary Plans, Liked Recipes, and Diet AI."""

import uuid

from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.dietary import (
    DietaryAskPayload,
    DietaryAskResponse,
    DietaryOverviewResponse,
    DietaryPlanDetail,
    DietaryPlanGeneratePayload,
    LikeTogglePayload,
    LikeToggleResponse,
)
from app.services.dietary_service import DietaryService

router = APIRouter(prefix="/dietary-plans", tags=["Personal Dietary Plan"])


@router.get("/overview", response_model=ApiResponse[DietaryOverviewResponse])
async def get_dietary_overview(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[DietaryOverviewResponse]:
    """Return saved dietary plans, liked recipes, and intake questionnaire options."""
    data = await DietaryService(db, settings).get_overview(current_user)
    return ApiResponse(data=data)


@router.post("/generate", response_model=ApiResponse[DietaryPlanDetail])
async def generate_dietary_plan(
    payload: DietaryPlanGeneratePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[DietaryPlanDetail]:
    """Generate and persist an AI-personalized or curated dietary plan with recipes."""
    data = await DietaryService(db, settings).generate_and_save_plan(current_user, payload)
    return ApiResponse(data=data)


@router.delete("/{plan_id}", response_model=ApiResponse[dict[str, str]])
async def delete_dietary_plan(
    plan_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[dict[str, str]]:
    """Delete a saved dietary plan owned by the authenticated user."""
    await DietaryService(db, settings).delete_plan(current_user, plan_id)
    return ApiResponse(data={"status": "deleted"})


@router.post("/likes/toggle", response_model=ApiResponse[LikeToggleResponse])
async def toggle_liked_recipe(
    payload: LikeTogglePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[LikeToggleResponse]:
    """Save or unsave a liked recipe so the user can revisit it anytime."""
    data = await DietaryService(db, settings).toggle_like(current_user, payload.recipe)
    return ApiResponse(data=data)


@router.post("/ask", response_model=ApiResponse[DietaryAskResponse])
async def ask_diet_assistant(
    payload: DietaryAskPayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[DietaryAskResponse]:
    """Answer voice/text dietary planning or cooking questions in podcast style."""
    data = await DietaryService(db, settings).ask_diet_assistant(current_user, payload)
    return ApiResponse(data=data)
