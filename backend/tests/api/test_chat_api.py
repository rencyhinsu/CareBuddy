"""API integration tests for CareBuddy AI Health Chatbot with Google Gemini."""

from datetime import timedelta

import pytest
from httpx import AsyncClient
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.models.chat import ChatSession
from app.utils.time import utcnow


async def _register_user(
    client: AsyncClient,
    *,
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


async def test_ai_chat_member_context_cross_day_memory_urgency_and_idor(
    client: AsyncClient,
    db_session: AsyncSession,
    monkeypatch: pytest.MonkeyPatch,
):
    import httpx

    captured_gemini_requests: list[dict] = []

    class DummyResponse:
        def __init__(self, status_code: int, payload: dict):
            self.status_code = status_code
            self._payload = payload

        def json(self) -> dict:
            return self._payload

    class DummyClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def post(self, url: str, json: dict, headers: dict):
            captured_gemini_requests.append({"url": url, "json": json, "headers": headers})
            user_prompt = json["contents"][-1]["parts"][0]["text"].lower()
            if "chest pain" in user_prompt:
                reply = (
                    "Chest pain with sweating can indicate a serious heart emergency. "
                    "Please call 108/112 or go to the nearest emergency department immediately."
                    "\n[URGENCY: emergency]"
                )
            elif "3 days" in user_prompt:
                reply = (
                    "Since your cough and fever from 3 days ago are still ongoing, you should "
                    "consult a doctor for an in-person exam.\n[URGENCY: consult_doctor]"
                )
            else:
                reply = (
                    "Common causes include viral upper respiratory infection. Stay hydrated and "
                    "rest. See a doctor if fever persists beyond 3 days.\n[URGENCY: consult_doctor]"
                )
            return DummyResponse(
                200,
                {"candidates": [{"content": {"parts": [{"text": reply}]}}]},
            )

    monkeypatch.setattr(httpx, "AsyncClient", DummyClient)

    gemini_settings = Settings(
        SECRET_KEY="test-secret-key-at-least-32-bytes-long",
        GEMINI_API_KEY="AIzaSyTestKey123",
        GEMINI_MODEL="gemini-2.5-flash",
        EMAIL_CHECK_DELIVERABILITY=False,
    )
    client._transport.app.dependency_overrides[get_settings] = lambda: gemini_settings

    token = await _register_user(client)
    headers = {"Authorization": f"Bearer {token}"}

    # Verify status endpoint does not leak API key.
    status_resp = await client.get("/api/v1/chat/status", headers=headers)
    assert status_resp.status_code == 200
    assert status_resp.json()["data"] == {
        "configured": True,
        "provider": "google_gemini",
        "model": "gemini-2.5-flash",
    }

    # Add a family profile (Mother with Penicillin allergy & Diabetes).
    mom_resp = await client.post(
        "/api/v1/profiles",
        headers=headers,
        json={
            "full_name": "Sunita Sharma",
            "date_of_birth": "1964-08-12",
            "gender": "Female",
            "blood_group": "O+",
            "relationship_label": "Mother",
            "allergies_summary": "Penicillin",
            "chronic_conditions": "Type 2 Diabetes",
        },
    )
    assert mom_resp.status_code == 201
    mom_id = mom_resp.json()["data"]["id"]

    # Create first chat session linked to Mother.
    sess1_resp = await client.post(
        "/api/v1/chat/sessions",
        headers=headers,
        json={"profile_id": mom_id},
    )
    assert sess1_resp.status_code == 201
    sess1_id = sess1_resp.json()["data"]["id"]

    # Ask first symptom question.
    msg1_resp = await client.post(
        f"/api/v1/chat/sessions/{sess1_id}/messages",
        headers=headers,
        json={"content": "She has mild fever and dry cough today. What could it be?"},
    )
    assert msg1_resp.status_code == 200
    reply1 = msg1_resp.json()["data"]
    assert reply1["assistant_message"]["urgency_level"] == "consult_doctor"
    assert reply1["suggest_nearby_hospitals"] is True
    assert "[URGENCY:" not in reply1["assistant_message"]["content"]
    assert reply1["session"]["title"].startswith("She has mild fever")

    # Verify Gemini received non-PII clinical facts (and NOT Sunita's name/email/phone).
    sys_prompt_1 = captured_gemini_requests[0]["json"]["system_instruction"]["parts"][0]["text"]
    assert "Penicillin" in sys_prompt_1
    assert "Type 2 Diabetes" in sys_prompt_1
    assert "Sunita Sharma" not in sys_prompt_1
    assert "aarav@example.com" not in sys_prompt_1
    assert captured_gemini_requests[0]["headers"]["x-goog-api-key"] == "AIzaSyTestKey123"

    # Simulate 3 days passing on session 1, then open a NEW session 2 for Mother.
    sess1_row = (
        await db_session.execute(select(ChatSession).where(ChatSession.title.like("She has mild%")))
    ).scalar_one()
    sess1_row.updated_at = utcnow() - timedelta(days=3)
    await db_session.commit()

    sess2_resp = await client.post(
        "/api/v1/chat/sessions",
        headers=headers,
        json={"profile_id": mom_id},
    )
    assert sess2_resp.status_code == 201
    sess2_id = sess2_resp.json()["data"]["id"]

    msg2_resp = await client.post(
        f"/api/v1/chat/sessions/{sess2_id}/messages",
        headers=headers,
        json={
            "content": (
                "It has been 3 days and the cough hasn't improved. Should we see a doctor?"
            )
        },
    )
    assert msg2_resp.status_code == 200
    sys_prompt_2 = captured_gemini_requests[-1]["json"]["system_instruction"]["parts"][0]["text"]
    assert "Recent Past Health Consultations" in sys_prompt_2
    assert "3 days ago" in sys_prompt_2
    assert "She has mild fever and dry cough today" in sys_prompt_2

    # Emergency keyword test overrides urgency to emergency.
    emg_resp = await client.post(
        f"/api/v1/chat/sessions/{sess2_id}/messages",
        headers=headers,
        json={"content": "Now there is sudden chest pain and shortness of breath."},
    )
    assert emg_resp.status_code == 200
    assert emg_resp.json()["data"]["assistant_message"]["urgency_level"] == "emergency"
    assert emg_resp.json()["data"]["suggest_nearby_hospitals"] is True

    # User B must not access User A's chat session.
    token_b = await _register_user(
        client,
        full_name="User B",
        email="chatb@example.com",
        phone="+91 98765 55555",
    )
    headers_b = {"Authorization": f"Bearer {token_b}"}
    forbid_resp = await client.get(f"/api/v1/chat/sessions/{sess2_id}/messages", headers=headers_b)
    assert forbid_resp.status_code == 404


async def test_ai_chat_returns_503_when_gemini_key_missing(
    client: AsyncClient,
):
    token = await _register_user(
        client,
        full_name="No Key",
        email="nokey@example.com",
        phone="+91 98765 66666",
    )
    headers = {"Authorization": f"Bearer {token}"}

    status_resp = await client.get("/api/v1/chat/status", headers=headers)
    assert status_resp.status_code == 200
    assert status_resp.json()["data"]["configured"] is False

    sess_resp = await client.post("/api/v1/chat/sessions", headers=headers, json={})
    assert sess_resp.status_code == 201
    sess_id = sess_resp.json()["data"]["id"]

    msg_resp = await client.post(
        f"/api/v1/chat/sessions/{sess_id}/messages",
        headers=headers,
        json={"content": "What is Dolo 650 used for?"},
    )
    assert msg_resp.status_code == 503
    assert msg_resp.json()["error"]["code"] == "AI_NOT_CONFIGURED"


async def test_ai_chat_falls_back_when_primary_model_returns_404(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
):
    import httpx

    attempted_urls: list[str] = []
    captured_prompts: list[str] = []

    class DummyResponse:
        def __init__(self, status_code: int, payload: dict):
            self.status_code = status_code
            self._payload = payload

        def json(self) -> dict:
            return self._payload

    class DummyClient:
        def __init__(self, *args, **kwargs):
            pass

        async def __aenter__(self):
            return self

        async def __aexit__(self, *args):
            return None

        async def post(self, url: str, json: dict, headers: dict):
            _ = headers
            attempted_urls.append(url)
            captured_prompts.append(json["system_instruction"]["parts"][0]["text"])
            if "gemini-deprecated-test" in url:
                return DummyResponse(404, {"error": {"message": "Model no longer available"}})
            return DummyResponse(
                200,
                {
                    "candidates": [
                        {"content": {"parts": [{"text": "Rest well.\n[URGENCY: routine]"}]}}
                    ]
                },
            )

    monkeypatch.setattr(httpx, "AsyncClient", DummyClient)

    fallback_settings = Settings(
        SECRET_KEY="test-secret-key-at-least-32-bytes-long",
        GEMINI_API_KEY="AIzaSyTestKey123",
        GEMINI_MODEL="gemini-deprecated-test",
        EMAIL_CHECK_DELIVERABILITY=False,
    )
    client._transport.app.dependency_overrides[get_settings] = lambda: fallback_settings

    token = await _register_user(
        client,
        full_name="Fallback User",
        email="fallback@example.com",
        phone="+91 98765 77777",
    )
    headers = {"Authorization": f"Bearer {token}"}
    sess_resp = await client.post("/api/v1/chat/sessions", headers=headers, json={})
    sess_id = sess_resp.json()["data"]["id"]

    reply_resp = await client.post(
        f"/api/v1/chat/sessions/{sess_id}/messages",
        headers=headers,
        json={"content": "Mild headache today", "language": "Hindi"},
    )
    assert reply_resp.status_code == 200
    assert reply_resp.json()["data"]["assistant_message"]["content"] == "Rest well."
    assert len(attempted_urls) == 2
    assert "gemini-deprecated-test" in attempted_urls[0]
    assert "gemini-3.5-flash-lite" in attempted_urls[1]
    assert "Respond clearly in Hindi" in captured_prompts[0]
