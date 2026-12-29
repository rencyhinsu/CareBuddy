"""Pydantic schemas for nearby hospitals, medical stores, and healthcare services."""

from typing import Literal

from pydantic import BaseModel

PlaceSortOption = Literal["distance_asc", "rating_desc", "price_asc", "price_desc"]


class RegionCenter(BaseModel):
    """Map center coordinates for the selected region or user GPS location."""

    name: str
    latitude: float
    longitude: float


class NearbyPlaceItem(BaseModel):
    """Single hospital, medical store, lab, or emergency service."""

    id: str
    name: str
    category: str
    region: str
    address: str
    latitude: float
    longitude: float
    distance_km: float
    phone: str
    diseases: list[str]
    patient_types: list[str]
    price_tier: str
    price_rank: int
    consultation_estimate: str
    rating: float | None = None
    review_count: int = 0
    is_24_hours: bool
    opening_hours_label: str
    is_open_at_selected_time: bool
    source: str
    google_maps_url: str


class NearbyFilterOptions(BaseModel):
    """Filter dropdown metadata for the Nearby Hospitals & Services page."""

    regions: list[str]
    categories: list[str]
    diseases: list[str]
    patient_types: list[str]
    price_tiers: list[str]


class NearbyPlacesResponse(BaseModel):
    """Filtered, sorted list of nearby healthcare places plus map center."""

    center: RegionCenter
    using_google_places: bool
    using_live_osm: bool = False
    selected_time: str | None = None
    items: list[NearbyPlaceItem]
    total: int
    filters: NearbyFilterOptions
