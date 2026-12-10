"""API integration tests for family care profile CRUD endpoints."""

from httpx import AsyncClient


async def _register_and_get_token(
    client: AsyncClient,
    full_name: str = "Aarav Sharma",
    email: str = "aarav@example.com",
    phone: str = "+91 98765 43210",
) -> str:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": full_name,
            "email": email,
            "phone": phone,
            "password": "Password123",
        },
    )
    assert resp.status_code == 200
    return resp.json()["data"]["access_token"]


async def test_family_profile_crud(client: AsyncClient):
    token = await _register_and_get_token(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Initial list contains auto-created Self profile.
    list_resp = await client.get("/api/v1/profiles", headers=headers)
    assert list_resp.status_code == 200
    assert len(list_resp.json()["data"]) == 1

    # Add a family member profile.
    create_resp = await client.post(
        "/api/v1/profiles",
        headers=headers,
        json={
            "full_name": "Meera Sharma",
            "date_of_birth": "1996-05-15",
            "gender": "Female",
            "blood_group": "O+",
            "relationship_label": "Spouse",
            "allergies_summary": "Penicillin",
            "chronic_conditions": "Mild Asthma",
            "avatar_url": None,
        },
    )
    assert create_resp.status_code == 201
    created = create_resp.json()["data"]
    assert created["full_name"] == "Meera Sharma"
    assert created["gender"] == "Female"
    assert created["blood_group"] == "O+"
    assert created["age_years"] is not None
    assert created["allergies_summary"] == "Penicillin"
    assert created["chronic_conditions"] == "Mild Asthma"
    profile_id = created["id"]

    # Edit the family member profile.
    patch_resp = await client.patch(
        f"/api/v1/profiles/{profile_id}",
        headers=headers,
        json={
            "blood_group": "B+",
            "allergies_summary": "None",
            "avatar_url": "data:image/jpeg;base64,abc123",
        },
    )
    assert patch_resp.status_code == 200
    updated = patch_resp.json()["data"]
    assert updated["blood_group"] == "B+"
    assert updated["allergies_summary"] == "None"
    assert updated["avatar_url"] == "data:image/jpeg;base64,abc123"

    # Delete the family member profile.
    del_resp = await client.delete(f"/api/v1/profiles/{profile_id}", headers=headers)
    assert del_resp.status_code == 200
    assert del_resp.json()["data"]["deleted"] is True

    after_resp = await client.get("/api/v1/profiles", headers=headers)
    assert after_resp.status_code == 200
    assert len(after_resp.json()["data"]) == 1


async def test_family_profile_idor_isolation_and_avatar_validation(client: AsyncClient):
    token_a = await _register_and_get_token(
        client,
        full_name="User A",
        email="usera@example.com",
        phone="+91 98765 11111",
    )
    token_b = await _register_and_get_token(
        client,
        full_name="User B",
        email="userb@example.com",
        phone="+91 98765 22222",
    )

    headers_a = {"Authorization": f"Bearer {token_a}"}
    headers_b = {"Authorization": f"Bearer {token_b}"}

    # Unsafe SVG/javascript avatar URLs are rejected.
    bad_avatar = await client.post(
        "/api/v1/profiles",
        headers=headers_a,
        json={
            "full_name": "Test Member",
            "gender": "Male",
            "avatar_url": "data:image/svg+xml;base64,PHN2Zz4=",
        },
    )
    assert bad_avatar.status_code == 422

    # User A creates a profile.
    created_a = await client.post(
        "/api/v1/profiles",
        headers=headers_a,
        json={"full_name": "Private Member", "gender": "Female"},
    )
    assert created_a.status_code == 201
    profile_a_id = created_a.json()["data"]["id"]

    # User B cannot see, update, or delete User A's profile.
    list_b = await client.get("/api/v1/profiles", headers=headers_b)
    assert list_b.status_code == 200
    assert all(p["id"] != profile_a_id for p in list_b.json()["data"])

    patch_b = await client.patch(
        f"/api/v1/profiles/{profile_a_id}",
        headers=headers_b,
        json={"full_name": "Hacked"},
    )
    assert patch_b.status_code == 404

    del_b = await client.delete(f"/api/v1/profiles/{profile_a_id}", headers=headers_b)
    assert del_b.status_code == 404
