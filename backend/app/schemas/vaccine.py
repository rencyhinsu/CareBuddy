"""Pydantic schemas for India vaccination reference catalog."""

from typing import Literal

from pydantic import BaseModel


class VaccineItem(BaseModel):
    """Single vaccine record from the Government of India / MoHFW reference catalog."""

    id: str
    name: str
    short_name: str
    program: str
    diseases: list[str]
    age_groups: list[str]
    min_age_months: float
    recommended_age: str
    doses_schedule: str
    summary: str
    advantages: list[str]
    disadvantages: list[str]
    source_note: str


class VaccineFilterOptions(BaseModel):
    """Available filter values derived from the vaccine catalog."""

    age_groups: list[str]
    diseases: list[str]
    programs: list[str]


class VaccineListResponse(BaseModel):
    """Filtered and sorted list of vaccines with catalog filter metadata."""

    items: list[VaccineItem]
    total: int
    total_catalog: int
    filters: VaccineFilterOptions


VaccineSortOption = Literal["age_asc", "age_desc", "name_asc", "name_desc"]
