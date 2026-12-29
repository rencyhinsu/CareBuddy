"""Nearby hospitals, medical stores, and healthcare services endpoints."""

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.core.config import Settings, get_settings
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.places import NearbyPlacesResponse, PlaceSortOption
from app.services.places_service import PlacesService

router = APIRouter(prefix="/nearby-places", tags=["Nearby Hospitals & Services"])


@router.get("", response_model=ApiResponse[NearbyPlacesResponse])
async def list_nearby_places(
    region: str | None = Query(default=None, max_length=80),
    lat: float | None = Query(default=None, ge=-90, le=90),
    lng: float | None = Query(default=None, ge=-180, le=180),
    radius_km: int = Query(default=12, ge=1, le=50),
    search: str | None = Query(default=None, max_length=120),
    category: str | None = Query(default=None, max_length=60),
    disease: str | None = Query(default=None, max_length=80),
    patient_type: str | None = Query(default=None, max_length=60),
    price_tier: str | None = Query(default=None, max_length=40),
    min_rating: float | None = Query(default=None, ge=0, le=5),
    open_mode: str = Query(default="any", pattern=r"^(any|open_now|24h|at_time)$"),
    open_at_time: str | None = Query(default=None, pattern=r"^\d{2}:\d{2}$"),
    sort_by: PlaceSortOption = Query(default="distance_asc"),
    _: User = Depends(get_current_user),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[NearbyPlacesResponse]:
    """Search and filter nearby hospitals, medical stores, and clinics by region and criteria."""
    result = await PlacesService(settings).list_nearby_places(
        region=region,
        lat=lat,
        lng=lng,
        radius_km=radius_km,
        search=search,
        category=category,
        disease=disease,
        patient_type=patient_type,
        price_tier=price_tier,
        min_rating=min_rating,
        open_mode=open_mode,
        open_at_time=open_at_time,
        sort_by=sort_by,
    )
    return ApiResponse(data=result)
