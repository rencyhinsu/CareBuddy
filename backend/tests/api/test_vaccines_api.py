"""API tests for the India vaccination reference endpoints."""

from httpx import AsyncClient


async def _register_and_get_token(client: AsyncClient) -> str:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": "Priya Nair",
            "email": "priya@example.com",
            "phone": "+91 98765 54321",
            "password": "Password123",
        },
    )
    assert resp.status_code == 200
    return resp.json()["data"]["access_token"]


async def test_list_vaccines_search_filter_and_sort(client: AsyncClient):
    # Unauthenticated access is rejected.
    unauth = await client.get("/api/v1/vaccines")
    assert unauth.status_code == 401

    token = await _register_and_get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Full catalog includes UIP & MoHFW / IAP vaccines and filter metadata.
    full_resp = await client.get("/api/v1/vaccines", headers=headers)
    assert full_resp.status_code == 200
    full_data = full_resp.json()["data"]
    assert full_data["total"] >= 30
    assert "Newborn (At Birth)" in full_data["filters"]["age_groups"]
    assert "Tuberculosis (TB)" in full_data["filters"]["diseases"]

    # Search by vaccine or disease.
    search_resp = await client.get("/api/v1/vaccines", params={"search": "Polio"}, headers=headers)
    assert search_resp.status_code == 200
    names = [item["short_name"] for item in search_resp.json()["data"]["items"]]
    assert "OPV" in names
    assert "fIPV" in names

    # Filter by age_group and disease.
    filter_resp = await client.get(
        "/api/v1/vaccines",
        params={"age_group": "Pregnant Women", "disease": "Tetanus"},
        headers=headers,
    )
    assert filter_resp.status_code == 200
    filtered_items = filter_resp.json()["data"]["items"]
    short_names = [item["short_name"] for item in filtered_items]
    assert "Td" in short_names
    assert "Tdap" in short_names

    # Sort by name descending.
    sort_resp = await client.get(
        "/api/v1/vaccines",
        params={"sort_by": "name_desc"},
        headers=headers,
    )
    assert sort_resp.status_code == 200
    sorted_names = [item["name"].lower() for item in sort_resp.json()["data"]["items"]]
    assert sorted_names == sorted(sorted_names, reverse=True)
