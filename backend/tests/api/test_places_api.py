"""API tests for nearby hospitals, medical stores, and Google Places integration."""

import pytest
from httpx import AsyncClient

from app.integrations import google_maps_client


async def _register_and_get_token(client: AsyncClient) -> str:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Rohan Patel",
            "email": "rohan@example.com",
            "phone": "+91 98765 67890",
            "password": "Password123",
        },
    )
    assert resp.status_code == 200
    return resp.json()["data"]["access_token"]


async def test_nearby_places_region_search_filters_and_time(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
):
    async def empty_osm(*args, **kwargs):
        return []

    monkeypatch.setattr("app.services.places_service.fetch_osm_places_nearby", empty_osm)

    unauth = await client.get("/api/v1/nearby-places")
    assert unauth.status_code == 401

    token = await _register_and_get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Default region Surat
    surat_resp = await client.get("/api/v1/nearby-places", headers=headers)
    assert surat_resp.status_code == 200
    surat_data = surat_resp.json()["data"]
    assert surat_data["center"]["name"] == "Surat"
    assert surat_data["total"] >= 5
    assert all(item["region"] == "Surat" for item in surat_data["items"])

    # Switch region to Mumbai while user may be in Surat
    mumbai_resp = await client.get(
        "/api/v1/nearby-places",
        params={"region": "Mumbai", "patient_type": "Children"},
        headers=headers,
    )
    assert mumbai_resp.status_code == 200
    mumbai_items = mumbai_resp.json()["data"]["items"]
    assert len(mumbai_items) >= 2
    assert all(item["region"] == "Mumbai" for item in mumbai_items)
    assert any("Wadia" in item["name"] for item in mumbai_items)

    # Filter by open_at_time (e.g., 23:30 excludes 08:30-21:30 daytime clinic)
    late_resp = await client.get(
        "/api/v1/nearby-places",
        params={"region": "Surat", "open_mode": "at_time", "open_at_time": "23:30"},
        headers=headers,
    )
    assert late_resp.status_code == 200
    late_names = [item["name"] for item in late_resp.json()["data"]["items"]]
    assert "Kiran Multi Super Speciality Hospital" in late_names
    assert "Nirmal Children's & Pediatric Hospital" not in late_names

    # Filter by disease, price, and sort by rating descending
    filtered_resp = await client.get(
        "/api/v1/nearby-places",
        params={
            "region": "Mumbai",
            "disease": "Heart / Cardiology",
            "min_rating": 4.4,
            "sort_by": "rating_desc",
        },
        headers=headers,
    )
    assert filtered_resp.status_code == 200
    ratings = [item["rating"] for item in filtered_resp.json()["data"]["items"]]
    assert len(ratings) >= 2
    assert ratings == sorted(ratings, reverse=True)


async def test_google_places_integration_hook(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
):
    token = await _register_and_get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    async def fake_google_places(lat, lng, region_label, google_api_key, radius_meters=10000):
        return [
            {
                "id": "g-test-1",
                "name": "Google Verified Care Hospital",
                "category": "Hospital",
                "region": region_label,
                "address": "Bandra, Mumbai",
                "latitude": lat + 0.01,
                "longitude": lng + 0.01,
                "phone": "+91 22 9999 0000",
                "diseases": ["Fever & General", "Emergency & Trauma"],
                "patient_types": ["All Ages", "Adult", "Children"],
                "price_tier": "Moderate",
                "price_rank": 2,
                "consultation_estimate": "₹500 - ₹1,000",
                "rating": 4.9,
                "review_count": 320,
                "is_24_hours": True,
                "open_time": "00:00",
                "close_time": "24:00",
                "opening_hours_label": "Open 24 Hours",
                "is_open_now_override": True,
                "source": "Google Places API",
            }
        ]

    monkeypatch.setattr(
        "app.services.places_service.fetch_google_places_nearby",
        fake_google_places,
    )
    assert google_maps_client.haversine_km(19.076, 72.877, 19.076, 72.877) == 0.0

    resp = await client.get(
        "/api/v1/nearby-places",
        params={"region": "Mumbai", "search": "Google Verified"},
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["using_google_places"] is True
    assert len(data["items"]) == 1
    assert data["items"][0]["source"] == "Google Places API"


async def test_live_osm_places_merge_dedup_and_null_ratings(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
):
    token = await _register_and_get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    async def fake_osm_places(lat, lng, region_label, radius_meters=12000):
        return [
            {
                # Duplicate name of curated seed should be deduplicated cleanly
                "id": "osm-node-1",
                "name": "Kiran Multi Super Speciality Hospital",
                "category": "Hospital",
                "region": region_label,
                "address": "Katargam, Surat",
                "latitude": lat + 0.02,
                "longitude": lng + 0.01,
                "phone": "See details on Google Maps",
                "diseases": ["Fever & General"],
                "patient_types": ["All Ages", "Adult"],
                "price_tier": "Moderate",
                "price_rank": 2,
                "consultation_estimate": "₹300 - ₹1,000 (Estimated)",
                "rating": None,
                "review_count": 0,
                "is_24_hours": True,
                "open_time": "00:00",
                "close_time": "24:00",
                "opening_hours_label": "Open 24 Hours (Typical)",
                "is_open_now_override": None,
                "source": "OpenStreetMap",
            },
            {
                "id": "osm-way-2",
                "name": "Mahavir General Hospital",
                "category": "Hospital",
                "region": region_label,
                "address": "Nanpura, Surat",
                "latitude": lat + 0.005,
                "longitude": lng - 0.005,
                "phone": "+91 261 246 0000",
                "diseases": ["Fever & General", "Emergency & Trauma"],
                "patient_types": ["All Ages", "Adult"],
                "price_tier": "Moderate",
                "price_rank": 2,
                "consultation_estimate": "₹300 - ₹1,000 (Estimated)",
                "rating": None,
                "review_count": 0,
                "is_24_hours": True,
                "open_time": "00:00",
                "close_time": "24:00",
                "opening_hours_label": "Open 24 Hours (Typical)",
                "is_open_now_override": None,
                "source": "OpenStreetMap",
            },
        ]

    monkeypatch.setattr("app.services.places_service.fetch_osm_places_nearby", fake_osm_places)

    resp = await client.get(
        "/api/v1/nearby-places",
        params={"region": "Surat", "sort_by": "rating_desc"},
        headers=headers,
    )
    assert resp.status_code == 200
    data = resp.json()["data"]
    assert data["using_live_osm"] is True
    names = [item["name"] for item in data["items"]]
    assert names.count("Kiran Multi Super Speciality Hospital") == 1
    assert "Mahavir General Hospital" in names
    mahavir = next(i for i in data["items"] if i["name"] == "Mahavir General Hospital")
    assert mahavir["rating"] is None
    assert mahavir["source"] == "OpenStreetMap"
