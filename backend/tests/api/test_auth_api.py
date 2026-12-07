"""API integration tests for health check and Email/SMS OTP authentication."""

from httpx import AsyncClient


async def test_health_endpoint(client: AsyncClient):
    response = await client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["success"] is True
    assert body["data"]["status"] == "ok"
    assert body["data"]["database"] == "connected"


async def test_email_otp_default_login_refresh_and_logout(
    client: AsyncClient,
    captured_otps: list[dict[str, str]],
):
    # Channel defaults to email when omitted.
    req_resp = await client.post(
        "/api/v1/auth/otp/request",
        json={"identifier": "Patient@Example.com"},
    )
    assert req_resp.status_code == 200
    req_data = req_resp.json()["data"]
    assert req_data["channel"] == "email"
    assert req_data["masked_identifier"] == "pa***@example.com"
    assert len(captured_otps) == 1

    otp_code = captured_otps[0]["otp_code"]

    verify_resp = await client.post(
        "/api/v1/auth/otp/verify",
        json={
            "identifier": "patient@example.com",
            "otp": otp_code,
            "full_name": "Alex Morgan",
        },
    )
    assert verify_resp.status_code == 200
    verify_data = verify_resp.json()["data"]
    assert verify_data["is_new_user"] is True
    assert verify_data["user"]["email"] == "patient@example.com"
    assert verify_data["user"]["full_name"] == "Alex Morgan"
    access_token = verify_data["access_token"]

    # Fetch authenticated user & auto-created Self care profile.
    me_resp = await client.get(
        "/api/v1/users/me",
        headers={"Authorization": f"Bearer {access_token}"},
    )
    assert me_resp.status_code == 200
    me_data = me_resp.json()["data"]
    assert len(me_data["profiles"]) == 1
    assert me_data["profiles"][0]["relationship_label"] == "Self"

    # Refresh token rotation via HttpOnly cookie.
    refresh_resp = await client.post("/api/v1/auth/refresh")
    assert refresh_resp.status_code == 200
    assert refresh_resp.json()["data"]["access_token"]

    # Logout clears session.
    logout_resp = await client.post("/api/v1/auth/logout")
    assert logout_resp.status_code == 200
    assert logout_resp.json()["data"]["logged_out"] is True

    post_logout_refresh = await client.post("/api/v1/auth/refresh")
    assert post_logout_refresh.status_code == 401


async def test_sms_otp_flow_and_attempt_lockout(
    client: AsyncClient,
    captured_otps: list[dict[str, str]],
):
    req_resp = await client.post(
        "/api/v1/auth/otp/request",
        json={"channel": "sms", "identifier": "+1 415-555-2671"},
    )
    assert req_resp.status_code == 200
    assert req_resp.json()["data"]["channel"] == "sms"
    assert captured_otps[0]["identifier"] == "+14155552671"

    # Immediate resend should trigger cooldown.
    cooldown_resp = await client.post(
        "/api/v1/auth/otp/request",
        json={"channel": "sms", "identifier": "+14155552671"},
    )
    assert cooldown_resp.status_code == 429
    assert cooldown_resp.json()["error"]["code"] == "OTP_COOLDOWN"

    # Three wrong attempts lock out the OTP (OTP_MAX_ATTEMPTS=3 in test settings).
    for _ in range(3):
        bad_resp = await client.post(
            "/api/v1/auth/otp/verify",
            json={"channel": "sms", "identifier": "+14155552671", "otp": "000000"},
        )
        assert bad_resp.status_code == 400
        assert bad_resp.json()["error"]["code"] == "OTP_INCORRECT"

    # Even the real OTP should now be rejected because the code was consumed on lockout.
    locked_resp = await client.post(
        "/api/v1/auth/otp/verify",
        json={
            "channel": "sms",
            "identifier": "+14155552671",
            "otp": captured_otps[0]["otp_code"],
        },
    )
    assert locked_resp.status_code == 400
    assert locked_resp.json()["error"]["code"] == "OTP_INVALID"
