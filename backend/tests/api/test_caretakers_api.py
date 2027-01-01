"""API integration tests for Caretaker & Nurse registration, ID check, search, and requests."""

from httpx import AsyncClient


async def _register_user(
    client: AsyncClient,
    *,
    full_name: str,
    email: str,
    phone: str,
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


async def test_caretaker_identity_check_validation_and_dashboard_workplace(client: AsyncClient):
    token_nurse = await _register_user(
        client,
        full_name="Anjali Mehta",
        email="anjali@example.com",
        phone="+91 98765 10101",
    )
    headers_nurse = {"Authorization": f"Bearer {token_nurse}"}

    # Mandatory identity check: nurse without license_number must be rejected.
    no_license = await client.post(
        "/api/v1/caretakers/register",
        headers=headers_nurse,
        json={
            "role": "nurse",
            "full_name": "Anjali Mehta",
            "phone": "+91 98765 10101",
            "workplace_name": "Kiran Hospital, Surat",
            "city": "Surat",
            "experience_years": 5,
            "specialties": ["Post-Surgery Care"],
            "languages": ["Gujarati", "Hindi"],
            "shift_availability": "Day Shift",
            "daily_rate_inr": 1500,
            "id_type": "Aadhaar Card",
            "id_number": "1234 5678 9012",
            "id_document_url": "data:image/jpeg;base64,abc123",
        },
    )
    assert no_license.status_code == 422

    # Mandatory identity check: invalid/missing id_document_url must be rejected.
    bad_doc = await client.post(
        "/api/v1/caretakers/register",
        headers=headers_nurse,
        json={
            "role": "nurse",
            "full_name": "Anjali Mehta",
            "phone": "+91 98765 10101",
            "workplace_name": "Kiran Hospital, Surat",
            "city": "Surat",
            "experience_years": 5,
            "specialties": ["Post-Surgery Care"],
            "id_type": "Aadhaar Card",
            "id_number": "1234 5678 9012",
            "id_document_url": "javascript:alert(1)",
            "license_number": "GNC-2021-8891",
        },
    )
    assert bad_doc.status_code == 422

    # Valid Nurse registration with workplace + ID check succeeds.
    reg_resp = await client.post(
        "/api/v1/caretakers/register",
        headers=headers_nurse,
        json={
            "role": "nurse",
            "full_name": "Anjali Mehta",
            "phone": "+91 98765 10101",
            "workplace_name": "Kiran Hospital, Surat",
            "city": "Surat",
            "area": "Katargam",
            "experience_years": 5,
            "specialties": ["Post-Surgery Care", "Injection & IV Drip"],
            "languages": ["Gujarati", "Hindi", "English"],
            "shift_availability": "Day Shift",
            "daily_rate_inr": 1500,
            "id_type": "Aadhaar Card",
            "id_number": "1234 5678 9012",
            "id_document_url": "data:image/jpeg;base64,abc123",
            "license_number": "GNC-2021-8891",
        },
    )
    assert reg_resp.status_code == 201
    dash = reg_resp.json()["data"]
    assert dash["workplace_name"] == "Kiran Hospital, Surat"
    assert dash["id_number_masked"] == "XXXX-XXXX-9012"
    assert dash["verification_status"] == "verified"
    nurse_profile_id = dash["id"]

    # /users/me dashboard summary also displays where she works.
    me_resp = await client.get("/api/v1/users/me", headers=headers_nurse)
    assert me_resp.status_code == 200
    badge = me_resp.json()["data"]["caretaker_profile"]
    assert badge["role"] == "nurse"
    assert badge["workplace_name"] == "Kiran Hospital, Surat"

    # Family user searches by workplace/city -> sees Anjali's public card WITHOUT private ID doc.
    token_family = await _register_user(
        client,
        full_name="Rohan Patel",
        email="rohan@example.com",
        phone="+91 98765 20202",
    )
    headers_family = {"Authorization": f"Bearer {token_family}"}

    search_resp = await client.get(
        "/api/v1/caretakers/overview",
        headers=headers_family,
        params={"search": "Kiran Hospital", "city": "Surat", "role": "nurse"},
    )
    assert search_resp.status_code == 200
    cards = search_resp.json()["data"]["directory"]
    assert any(c["id"] == nurse_profile_id for c in cards)
    anjali_card = next(c for c in cards if c["id"] == nurse_profile_id)
    assert "id_document_url" not in anjali_card
    assert "id_number_masked" not in anjali_card
    assert anjali_card["is_verified"] is True

    # Family sends care connection request -> Nurse accepts -> Contact phone unlocked for family.
    req_resp = await client.post(
        "/api/v1/caretakers/requests",
        headers=headers_family,
        json={
            "target_caretaker_id": nurse_profile_id,
            "patient_name": "Dadaji Patel",
            "preferred_shift": "Day Shift",
            "notes": "Post-surgery dressing daily",
        },
    )
    assert req_resp.status_code == 201
    req_id = req_resp.json()["data"]["id"]
    assert req_resp.json()["data"]["status"] == "pending"
    assert req_resp.json()["data"]["contact_phone"] is None

    # Random User C cannot respond to Nurse Anjali's incoming request (IDOR check).
    token_c = await _register_user(
        client,
        full_name="User C",
        email="userc@example.com",
        phone="+91 98765 30303",
    )
    idor_resp = await client.post(
        f"/api/v1/caretakers/requests/{req_id}/respond",
        headers={"Authorization": f"Bearer {token_c}"},
        json={"status": "accepted"},
    )
    assert idor_resp.status_code == 404

    # Nurse Anjali sees request on her dashboard and accepts it.
    nurse_dash = await client.get("/api/v1/caretakers/me", headers=headers_nurse)
    assert len(nurse_dash.json()["data"]["incoming_requests"]) == 1

    accept_resp = await client.post(
        f"/api/v1/caretakers/requests/{req_id}/respond",
        headers=headers_nurse,
        json={"status": "accepted"},
    )
    assert accept_resp.status_code == 200
    assert accept_resp.json()["data"]["status"] == "accepted"

    # Family now sees contact_phone on accepted request.
    family_ov = await client.get("/api/v1/caretakers/overview", headers=headers_family)
    sent = family_ov.json()["data"]["sent_requests"]
    assert sent[0]["status"] == "accepted"
    assert sent[0]["contact_phone"] == "+919876510101"
