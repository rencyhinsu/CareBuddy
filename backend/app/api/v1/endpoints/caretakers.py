"""Caretaker & Nurse directory, onboarding/ID check, and connection request endpoints."""

import uuid

from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user
from app.core.database import get_db
from app.models.user import User
from app.schemas.caretaker import (
    CareConnectionRequestCreatePayload,
    CareConnectionRequestDetail,
    CareConnectionRequestRespondPayload,
    CaretakerDashboardDetail,
    CaretakerOverviewResponse,
    CaretakerRegisterPayload,
    CaretakerUpdatePayload,
)
from app.schemas.common import ApiResponse
from app.services.caretaker_service import CaretakerService

router = APIRouter(prefix="/caretakers", tags=["Caretaker & Nurse Connection"])


@router.get("/overview", response_model=ApiResponse[CaretakerOverviewResponse])
async def get_caretaker_overview(
    search: str = Query(default="", max_length=120),
    role: str = Query(default="all", max_length=24),
    city: str = Query(default="all", max_length=80),
    specialty: str = Query(default="all", max_length=80),
    shift: str = Query(default="all", max_length=40),
    only_available: bool = Query(default=True),
    sort_by: str = Query(default="rating", max_length=24),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[CaretakerOverviewResponse]:
    """Return filtered Nurse/Caretaker directory, user's own registration, and sent requests."""
    overview = await CaretakerService(db).get_overview(
        current_user,
        search=search,
        role=role,
        city=city,
        specialty=specialty,
        shift=shift,
        only_available=only_available,
        sort_by=sort_by,
    )
    return ApiResponse(data=overview)


@router.get("/me", response_model=ApiResponse[CaretakerDashboardDetail | None])
async def get_my_caretaker_dashboard(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[CaretakerDashboardDetail | None]:
    """Return the logged-in user's Caretaker/Nurse dashboard & workplace details."""
    dashboard = await CaretakerService(db).get_my_dashboard(current_user)
    return ApiResponse(data=dashboard)


@router.post("/register", response_model=ApiResponse[CaretakerDashboardDetail], status_code=201)
async def register_caretaker_profile(
    payload: CaretakerRegisterPayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[CaretakerDashboardDetail]:
    """Register as a verified Caretaker or Nurse (mandatory identity check required)."""
    dashboard = await CaretakerService(db).register_or_replace_profile(current_user, payload)
    return ApiResponse(data=dashboard)


@router.patch("/me", response_model=ApiResponse[CaretakerDashboardDetail])
async def update_my_caretaker_profile(
    payload: CaretakerUpdatePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[CaretakerDashboardDetail]:
    """Update the logged-in user's Caretaker/Nurse workplace, availability, or ID proof."""
    dashboard = await CaretakerService(db).update_my_profile(current_user, payload)
    return ApiResponse(data=dashboard)


@router.post("/requests", response_model=ApiResponse[CareConnectionRequestDetail], status_code=201)
async def create_care_connection_request(
    payload: CareConnectionRequestCreatePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[CareConnectionRequestDetail]:
    """Send a care connection request to a Nurse or Caretaker."""
    req = await CaretakerService(db).create_connection_request(current_user, payload)
    return ApiResponse(data=req)


@router.post(
    "/requests/{request_id}/respond",
    response_model=ApiResponse[CareConnectionRequestDetail],
)
async def respond_to_care_request(
    request_id: uuid.UUID,
    payload: CareConnectionRequestRespondPayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
) -> ApiResponse[CareConnectionRequestDetail]:
    """Accept or decline an incoming family care connection request."""
    req = await CaretakerService(db).respond_to_request(
        current_user,
        request_id,
        payload.status,
    )
    return ApiResponse(data=req)
