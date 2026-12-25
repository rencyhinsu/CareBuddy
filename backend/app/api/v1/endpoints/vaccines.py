"""India vaccination reference endpoints."""

from fastapi import APIRouter, Depends, Query

from app.api.deps import get_current_user
from app.models.user import User
from app.schemas.common import ApiResponse
from app.schemas.vaccine import VaccineListResponse, VaccineSortOption
from app.services.vaccine_service import VaccineService

router = APIRouter(prefix="/vaccines", tags=["Vaccination"])


@router.get("", response_model=ApiResponse[VaccineListResponse])
async def list_india_vaccines(
    search: str | None = Query(default=None, max_length=120),
    age_group: str | None = Query(default=None, max_length=80),
    disease: str | None = Query(default=None, max_length=120),
    program: str | None = Query(default=None, max_length=80),
    sort_by: VaccineSortOption = Query(default="age_asc"),
    _: User = Depends(get_current_user),
) -> ApiResponse[VaccineListResponse]:
    """List Government of India (MoHFW / UIP) and approved vaccines with filters and sorting."""
    result = VaccineService().list_vaccines(
        search=search,
        age_group=age_group,
        disease=disease,
        program=program,
        sort_by=sort_by,
    )
    return ApiResponse(data=result)
