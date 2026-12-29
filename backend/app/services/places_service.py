"""Service layer for searching, filtering, and sorting nearby hospitals & medical services."""

import re
from datetime import datetime

from app.core.config import Settings
from app.data.india_places import (
    INDIA_HEALTHCARE_PLACES,
    INDIAN_REGIONS,
    PATIENT_TYPE_OPTIONS,
    PLACE_CATEGORIES,
    PRICE_TIER_OPTIONS,
)
from app.integrations.google_maps_client import (
    fetch_google_places_nearby,
    fetch_osm_places_nearby,
    geocode_region,
    haversine_km,
    is_open_at_hhmm,
)
from app.schemas.places import (
    NearbyFilterOptions,
    NearbyPlaceItem,
    NearbyPlacesResponse,
    PlaceSortOption,
    RegionCenter,
)

_NON_ALNUM_RE = re.compile(r"[^a-z0-9]+")


def _normalize_name(name: str) -> str:
    return _NON_ALNUM_RE.sub("", name.lower())


def _matches_search(place: dict, query: str) -> bool:
    haystack = " ".join(
        [
            place["name"],
            place["category"],
            place["region"],
            place["address"],
            " ".join(place["diseases"]),
            " ".join(place["patient_types"]),
        ]
    ).lower()
    return query in haystack


class PlacesService:
    """Coordinates geocoding, Google Places / OSM lookup, filtering, and sorting."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def list_nearby_places(
        self,
        region: str | None = None,
        lat: float | None = None,
        lng: float | None = None,
        radius_km: int = 12,
        search: str | None = None,
        category: str | None = None,
        disease: str | None = None,
        patient_type: str | None = None,
        price_tier: str | None = None,
        min_rating: float | None = None,
        open_mode: str = "any",  # any | open_now | 24h | at_time
        open_at_time: str | None = None,
        sort_by: PlaceSortOption = "distance_asc",
    ) -> NearbyPlacesResponse:
        # 1. Resolve map center (GPS lat/lng or selected region like Surat / Mumbai)
        if lat is not None and lng is not None:
            center = RegionCenter(
                name=region.strip() if region and region.strip() else "Current Location",
                latitude=lat,
                longitude=lng,
            )
            region_filter = region.strip().lower() if region and region.strip() else None
        else:
            target_region = (region or "Surat").strip()
            geocoded = await geocode_region(target_region, self.settings.GOOGLE_MAPS_API_KEY)
            if geocoded is None:
                geocoded = INDIAN_REGIONS[0]  # fallback to Surat
            center = RegionCenter(
                name=geocoded["name"],
                latitude=geocoded["latitude"],
                longitude=geocoded["longitude"],
            )
            region_filter = geocoded["name"].lower()

        radius_meters = radius_km * 1000

        # 2. Fetch live Google Places if key is set; otherwise fetch live OpenStreetMap Overpass
        google_places = await fetch_google_places_nearby(
            lat=center.latitude,
            lng=center.longitude,
            region_label=center.name,
            google_api_key=self.settings.GOOGLE_MAPS_API_KEY,
            radius_meters=radius_meters,
        )
        using_google = len(google_places) > 0

        osm_places: list[dict] = []
        if not using_google:
            osm_places = await fetch_osm_places_nearby(
                lat=center.latitude,
                lng=center.longitude,
                region_label=center.name,
                radius_meters=radius_meters,
            )
        using_live_osm = len(osm_places) > 0

        seed_places = [
            {**item, "source": "CareBuddy Directory", "is_open_now_override": None}
            for item in INDIA_HEALTHCARE_PLACES
        ]
        matching_seeds = (
            [p for p in seed_places if p["region"].lower() == region_filter]
            if region_filter
            else [
                p
                for p in seed_places
                if haversine_km(center.latitude, center.longitude, p["latitude"], p["longitude"])
                <= radius_km
            ]
        )

        # Merge & deduplicate by normalized place name (curated/Google entries first)
        combined: list[dict] = []
        seen_names: set[str] = set()
        for entry in google_places + matching_seeds + osm_places:
            norm = _normalize_name(entry["name"])
            if not norm or norm in seen_names:
                continue
            seen_names.add(norm)
            combined.append(entry)

        # 3. Determine target time for open/closed evaluation
        effective_time: str | None = None
        if open_mode == "at_time" and open_at_time:
            effective_time = open_at_time.strip()
        elif open_mode == "open_now":
            effective_time = datetime.now().strftime("%H:%M")

        # 4. Build items with distance and open status, then apply filters
        enriched: list[NearbyPlaceItem] = []
        for raw in combined:
            dist_km = haversine_km(
                center.latitude,
                center.longitude,
                raw["latitude"],
                raw["longitude"],
            )

            if open_mode == "open_now" and raw.get("is_open_now_override") is not None:
                is_open = bool(raw["is_open_now_override"])
            else:
                is_open = is_open_at_hhmm(
                    raw["is_24_hours"],
                    raw["open_time"],
                    raw["close_time"],
                    effective_time,
                )

            if search and search.strip():
                if not _matches_search(raw, search.strip().lower()):
                    continue

            if category and category.strip():
                if raw["category"].lower() != category.strip().lower():
                    continue

            if disease and disease.strip():
                d = disease.strip().lower()
                if not any(item.lower() == d for item in raw["diseases"]):
                    continue

            if patient_type and patient_type.strip():
                pt = patient_type.strip().lower()
                if not any(item.lower() == pt for item in raw["patient_types"]):
                    continue

            if price_tier and price_tier.strip():
                if raw["price_tier"].lower() != price_tier.strip().lower():
                    continue

            if min_rating is not None and (raw.get("rating") or 0.0) < min_rating:
                continue

            if open_mode == "24h" and not raw["is_24_hours"]:
                continue
            if open_mode in {"open_now", "at_time"} and not is_open:
                continue

            maps_url = (
                f"https://www.google.com/maps/search/?api=1"
                f"&query={raw['latitude']},{raw['longitude']}"
            )
            enriched.append(
                NearbyPlaceItem(
                    id=raw["id"],
                    name=raw["name"],
                    category=raw["category"],
                    region=raw["region"],
                    address=raw["address"],
                    latitude=raw["latitude"],
                    longitude=raw["longitude"],
                    distance_km=dist_km,
                    phone=raw["phone"],
                    diseases=raw["diseases"],
                    patient_types=raw["patient_types"],
                    price_tier=raw["price_tier"],
                    price_rank=raw["price_rank"],
                    consultation_estimate=raw["consultation_estimate"],
                    rating=raw.get("rating"),
                    review_count=raw.get("review_count", 0),
                    is_24_hours=raw["is_24_hours"],
                    opening_hours_label=raw["opening_hours_label"],
                    is_open_at_selected_time=is_open,
                    source=raw["source"],
                    google_maps_url=maps_url,
                )
            )

        # 5. Sort
        if sort_by == "distance_asc":
            enriched.sort(key=lambda item: (item.distance_km, -(item.rating or 0.0)))
        elif sort_by == "rating_desc":
            enriched.sort(key=lambda item: (-(item.rating or 0.0), item.distance_km))
        elif sort_by == "price_asc":
            enriched.sort(key=lambda item: (item.price_rank, item.distance_km))
        elif sort_by == "price_desc":
            enriched.sort(key=lambda item: (-item.price_rank, item.distance_km))

        all_diseases = sorted(
            {
                d
                for item in (INDIA_HEALTHCARE_PLACES + combined)
                for d in item["diseases"]
            },
            key=str.lower,
        )

        return NearbyPlacesResponse(
            center=center,
            using_google_places=using_google,
            using_live_osm=using_live_osm,
            selected_time=effective_time,
            items=enriched,
            total=len(enriched),
            filters=NearbyFilterOptions(
                regions=[r["name"] for r in INDIAN_REGIONS],
                categories=PLACE_CATEGORIES,
                diseases=all_diseases,
                patient_types=PATIENT_TYPE_OPTIONS,
                price_tiers=PRICE_TIER_OPTIONS,
            ),
        )
