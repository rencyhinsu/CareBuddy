"""Google Maps & OpenStreetMap Overpass/Nominatim clients with caching."""

import logging
import math
import re
import time
from datetime import datetime

import httpx

from app.data.india_places import INDIAN_REGIONS, RegionCoordinates

logger = logging.getLogger(__name__)

_OSM_CACHE_TTL_SECONDS = 600
_osm_cache: dict[tuple[float, float, int], tuple[float, list[dict]]] = {}

_OVERPASS_ENDPOINTS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]

_TIME_RANGE_RE = re.compile(r"(\d{1,2}:\d{2})\s*-\s*(\d{1,2}:\d{2})")


def clear_osm_cache() -> None:
    """Clear the in-memory Overpass cache (primarily for tests)."""
    _osm_cache.clear()


def haversine_km(lat1: float, lng1: float, lat2: float, lng2: float) -> float:
    """Calculate distance in kilometers between two WGS84 coordinates."""
    r = 6371.0
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lng2 - lng1)
    a = (
        math.sin(dphi / 2) ** 2
        + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    )
    return round(2 * r * math.atan2(math.sqrt(a), math.sqrt(1 - a)), 2)


def is_open_at_hhmm(is_24_hours: bool, open_time: str, close_time: str, hhmm: str | None) -> bool:
    """Return True if a facility is open at the requested HH:MM time (or now if hhmm is None)."""
    if is_24_hours:
        return True
    target_str = hhmm or datetime.now().strftime("%H:%M")
    try:
        t_h, t_m = (int(x) for x in target_str.split(":", 1))
        o_h, o_m = (int(x) for x in open_time.split(":", 1))
        c_h, c_m = (int(x) for x in close_time.split(":", 1))
    except ValueError:
        return True

    target = t_h * 60 + t_m
    start = o_h * 60 + o_m
    end = c_h * 60 + c_m
    if end == 24 * 60 and start == 0:
        return True
    if start <= end:
        return start <= target <= end
    return target >= start or target <= end


def find_preset_region(region_name: str) -> RegionCoordinates | None:
    needle = region_name.strip().lower()
    for item in INDIAN_REGIONS:
        if item["name"].lower() == needle or needle in item["name"].lower():
            return item
    return None


async def geocode_region(region: str, google_api_key: str = "") -> RegionCoordinates | None:
    """Resolve a city/region name to lat/lng via preset map, Google Geocoding, or Nominatim."""
    preset = find_preset_region(region)
    if preset is not None:
        return preset

    cleaned = region.strip()
    if not cleaned:
        return None

    if google_api_key:
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                resp = await client.get(
                    "https://maps.googleapis.com/maps/api/geocode/json",
                    params={"address": f"{cleaned}, India", "key": google_api_key},
                )
            if resp.status_code == 200:
                results = resp.json().get("results", [])
                if results:
                    loc = results[0]["geometry"]["location"]
                    return {
                        "name": cleaned.title(),
                        "state": "India",
                        "latitude": float(loc["lat"]),
                        "longitude": float(loc["lng"]),
                    }
        except httpx.HTTPError as exc:
            logger.warning("Google Geocoding failed for %s: %s", cleaned, exc)

    try:
        async with httpx.AsyncClient(
            timeout=6.0,
            headers={"User-Agent": "CareBuddy-Healthcare-App/1.0"},
        ) as client:
            resp = await client.get(
                "https://nominatim.openstreetmap.org/search",
                params={"q": f"{cleaned}, India", "format": "json", "limit": 1},
            )
        if resp.status_code == 200:
            items = resp.json()
            if items:
                return {
                    "name": cleaned.title(),
                    "state": "India",
                    "latitude": float(items[0]["lat"]),
                    "longitude": float(items[0]["lon"]),
                }
    except httpx.HTTPError as exc:
        logger.warning("Nominatim geocoding failed for %s: %s", cleaned, exc)

    return None


def _map_google_price_level(level: str | None) -> tuple[str, int, str]:
    mapping = {
        "PRICE_LEVEL_FREE": ("Free / Govt", 0, "Free / Govt"),
        "PRICE_LEVEL_INEXPENSIVE": ("Affordable", 1, "₹200 - ₹500"),
        "PRICE_LEVEL_MODERATE": ("Moderate", 2, "₹500 - ₹1,000"),
        "PRICE_LEVEL_EXPENSIVE": ("Premium", 3, "₹1,000+"),
        "PRICE_LEVEL_VERY_EXPENSIVE": ("Premium", 3, "₹1,500+"),
    }
    return mapping.get(level or "", ("Moderate", 2, "Varies by visit"))


def _map_google_category(types: list[str]) -> str:
    type_set = set(types)
    if "pharmacy" in type_set or "drugstore" in type_set:
        return "Medical Store"
    if "hospital" in type_set:
        return "Hospital"
    if "medical_lab" in type_set:
        return "Diagnostic & Lab"
    return "Emergency & Clinic"


async def fetch_google_places_nearby(
    lat: float,
    lng: float,
    region_label: str,
    google_api_key: str,
    radius_meters: int = 12000,
) -> list[dict]:
    """Query Google Places API (New) for hospitals, pharmacies, and clinics."""
    if not google_api_key:
        return []

    field_mask = (
        "places.id,places.displayName,places.formattedAddress,places.location,"
        "places.rating,places.userRatingCount,places.types,places.priceLevel,"
        "places.currentOpeningHours,places.nationalPhoneNumber"
    )
    payload = {
        "includedTypes": ["hospital", "pharmacy", "doctor", "medical_lab"],
        "maxResultCount": 20,
        "locationRestriction": {
            "circle": {
                "center": {"latitude": lat, "longitude": lng},
                "radius": float(radius_meters),
            }
        },
    }

    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            resp = await client.post(
                "https://places.googleapis.com/v1/places:searchNearby",
                json=payload,
                headers={
                    "X-Goog-Api-Key": google_api_key,
                    "X-Goog-FieldMask": field_mask,
                },
            )
        if resp.status_code >= 400:
            logger.warning("Google Places API returned HTTP %s", resp.status_code)
            return []

        raw_places = resp.json().get("places", [])
    except httpx.HTTPError as exc:
        logger.warning("Google Places API request failed: %s", exc)
        return []

    results: list[dict] = []
    for place in raw_places:
        loc = place.get("location") or {}
        p_lat = loc.get("latitude")
        p_lng = loc.get("longitude")
        if p_lat is None or p_lng is None:
            continue

        category = _map_google_category(place.get("types", []))
        price_tier, price_rank, consult_est = _map_google_price_level(place.get("priceLevel"))
        hours = place.get("currentOpeningHours") or {}
        open_now = hours.get("openNow")
        weekday_desc = hours.get("weekdayDescriptions") or []
        is_24 = any("24 hours" in d.lower() for d in weekday_desc)

        results.append(
            {
                "id": f"g-{place.get('id', '')}",
                "name": (place.get("displayName") or {}).get("text", "Healthcare Center"),
                "category": category,
                "region": region_label,
                "address": place.get("formattedAddress", region_label),
                "latitude": float(p_lat),
                "longitude": float(p_lng),
                "phone": place.get("nationalPhoneNumber") or "Contact via Google Maps",
                "diseases": (
                    ["Fever & General", "Emergency & Trauma"]
                    if category == "Hospital"
                    else ["Fever & General", "Diabetes & Endocrine"]
                ),
                "patient_types": ["All Ages", "Adult", "Children"],
                "price_tier": price_tier,
                "price_rank": price_rank,
                "consultation_estimate": consult_est,
                "rating": float(place["rating"]) if place.get("rating") is not None else None,
                "review_count": int(place.get("userRatingCount") or 0),
                "is_24_hours": is_24,
                "open_time": "00:00" if is_24 else "08:00",
                "close_time": "24:00" if is_24 else "22:00",
                "opening_hours_label": (
                    "Open 24 Hours"
                    if is_24
                    else ("Open Now (Google Places)" if open_now else "Check Hours (Google Places)")
                ),
                "is_open_now_override": open_now,
                "source": "Google Places API",
            }
        )
    return results


def _parse_osm_opening_hours(raw_hours: str | None, category: str) -> tuple[bool, str, str, str]:
    if raw_hours:
        cleaned = raw_hours.strip()
        if "24/7" in cleaned or "24 hours" in cleaned.lower():
            return True, "00:00", "24:00", "Open 24 Hours"
        match = _TIME_RANGE_RE.search(cleaned)
        if match:
            start, end = match.group(1), match.group(2)
            return False, start.zfill(5), end.zfill(5), cleaned
        return False, "09:00", "21:00", cleaned

    if category == "Hospital":
        return True, "00:00", "24:00", "Open 24 Hours (Typical)"
    if category == "Medical Store":
        return False, "08:30", "22:30", "08:30 AM - 10:30 PM (Typical)"
    return False, "09:00", "20:00", "09:00 AM - 08:00 PM (Typical)"


def _infer_osm_metadata(
    name: str,
    tags: dict[str, str],
    category: str,
) -> tuple[list[str], list[str], str, int, str]:
    text = f"{name} {tags.get('healthcare:speciality', '')} {tags.get('operator', '')}".lower()

    diseases: list[str] = []
    patient_types: list[str] = ["All Ages", "Adult"]

    if any(k in text for k in ("child", "pediatric", "paediatric", "kids", "bal")):
        diseases.append("Pediatrics")
        patient_types = ["Children"]
    if any(k in text for k in ("women", "maternity", "gynec", "obstetric", "mother", "ivf")):
        diseases.append("Maternity & Women")
        if "Women & Maternity" not in patient_types:
            patient_types.append("Women & Maternity")
    if any(k in text for k in ("heart", "cardi", "coronary")):
        diseases.append("Heart / Cardiology")
    if any(k in text for k in ("neuro", "brain", "spine")):
        diseases.append("Neurology")
    if any(k in text for k in ("ortho", "bone", "joint", "fracture")):
        diseases.append("Orthopedics")
    if any(k in text for k in ("cancer", "oncol")):
        diseases.append("Cancer / Oncology")
    if any(k in text for k in ("eye", "ophthal", "dental", "tooth", "netra")):
        diseases.append("Eye / Dental")
    if any(k in text for k in ("diabet", "endocrin", "thyroid")):
        diseases.append("Diabetes & Endocrine")
    if any(k in text for k in ("chest", "pulmo", "lung", "asthma", "tb")):
        diseases.append("Respiratory / Asthma")

    if not diseases:
        if category == "Hospital":
            diseases = ["Fever & General", "Emergency & Trauma"]
        elif category == "Medical Store":
            diseases = ["Fever & General", "Diabetes & Endocrine"]
        elif category == "Diagnostic & Lab":
            diseases = ["Diabetes & Endocrine", "Fever & General"]
        else:
            diseases = ["Fever & General"]

    govt_keywords = (
        "civil",
        "government",
        "govt",
        "municipal",
        "smimer",
        "aiims",
        "jan aushadhi",
        "phc",
        "chc",
    )
    is_govt = any(k in text for k in govt_keywords)
    if is_govt:
        return diseases, patient_types, "Free / Govt", 0, "Free / Nominal Govt Fee"
    if category == "Medical Store":
        return diseases, patient_types, "Affordable", 1, "MRP / Standard Pharmacy"
    if category == "Hospital":
        return diseases, patient_types, "Moderate", 2, "₹300 - ₹1,000 (Estimated)"
    return diseases, patient_types, "Affordable", 1, "₹200 - ₹600 (Estimated)"


def _map_osm_category(tags: dict[str, str]) -> str:
    amenity = tags.get("amenity", "").lower()
    healthcare = tags.get("healthcare", "").lower()
    if amenity == "pharmacy" or healthcare == "pharmacy":
        return "Medical Store"
    if amenity == "hospital" or healthcare == "hospital":
        return "Hospital"
    if healthcare == "laboratory":
        return "Diagnostic & Lab"
    return "Emergency & Clinic"


def _build_osm_address(tags: dict[str, str], region_label: str) -> str:
    if tags.get("addr:full"):
        return tags["addr:full"].strip()
    parts = [
        tags.get("addr:housenumber"),
        tags.get("addr:street"),
        tags.get("addr:suburb") or tags.get("addr:neighbourhood"),
        tags.get("addr:city") or region_label,
        tags.get("addr:postcode"),
    ]
    cleaned = [p.strip() for p in parts if p and p.strip()]
    return ", ".join(cleaned) if cleaned else region_label


async def fetch_osm_places_nearby(
    lat: float,
    lng: float,
    region_label: str,
    radius_meters: int = 12000,
) -> list[dict]:
    """Fetch real hospitals, pharmacies, clinics, and labs from OpenStreetMap Overpass API."""
    cache_key = (round(lat, 2), round(lng, 2), radius_meters)
    cached = _osm_cache.get(cache_key)
    now_ts = time.monotonic()
    if cached and (now_ts - cached[0]) < _OSM_CACHE_TTL_SECONDS:
        return cached[1]

    query = (
        f"[out:json][timeout:12];"
        f"("
        f'nwr["amenity"~"^(hospital|pharmacy|clinic|doctors)$"](around:{radius_meters},{lat},{lng});'
        f'nwr["healthcare"~"^(hospital|pharmacy|clinic|laboratory|doctor)$"](around:{radius_meters},{lat},{lng});'
        f");"
        f"out center 150;"
    )

    elements: list[dict] = []
    for endpoint in _OVERPASS_ENDPOINTS:
        try:
            async with httpx.AsyncClient(
                timeout=14.0,
                headers={"User-Agent": "CareBuddy-Healthcare-App/1.0"},
            ) as client:
                resp = await client.post(endpoint, data={"data": query})
            if resp.status_code == 200:
                elements = resp.json().get("elements", [])
                break
            logger.warning("Overpass %s returned HTTP %s", endpoint, resp.status_code)
        except (httpx.HTTPError, ValueError) as exc:
            logger.warning("Overpass %s failed: %s", endpoint, exc)

    results: list[dict] = []
    for el in elements:
        tags = el.get("tags") or {}
        name = (tags.get("name") or "").strip()
        if not name:
            continue

        center = el.get("center") or {}
        el_lat = el.get("lat") if el.get("lat") is not None else center.get("lat")
        el_lng = el.get("lon") if el.get("lon") is not None else center.get("lon")
        if el_lat is None or el_lng is None:
            continue

        category = _map_osm_category(tags)
        is_24, open_t, close_t, hours_label = _parse_osm_opening_hours(
            tags.get("opening_hours"),
            category,
        )
        diseases, patient_types, price_tier, price_rank, consult_est = _infer_osm_metadata(
            name,
            tags,
            category,
        )
        phone = (
            tags.get("phone")
            or tags.get("contact:phone")
            or tags.get("contact:mobile")
            or "See details on Google Maps"
        )

        results.append(
            {
                "id": f"osm-{el.get('type', 'n')}-{el.get('id', '')}",
                "name": name,
                "category": category,
                "region": region_label,
                "address": _build_osm_address(tags, region_label),
                "latitude": float(el_lat),
                "longitude": float(el_lng),
                "phone": phone,
                "diseases": diseases,
                "patient_types": patient_types,
                "price_tier": price_tier,
                "price_rank": price_rank,
                "consultation_estimate": consult_est,
                "rating": None,
                "review_count": 0,
                "is_24_hours": is_24,
                "open_time": open_t,
                "close_time": close_t,
                "opening_hours_label": hours_label,
                "is_open_now_override": None,
                "source": "OpenStreetMap",
            }
        )

    if results:
        _osm_cache[cache_key] = (now_ts, results)
    return results
