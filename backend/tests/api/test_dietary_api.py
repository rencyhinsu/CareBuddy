"""API tests for 100% live AI multi-option Dietary Plans, Likes, and Diet AI Q&A."""

import json

import pytest
from httpx import AsyncClient

from app.core.config import Settings, get_settings


async def _register_user(
    client: AsyncClient,
    email: str,
    phone: str = "+91 98765 11223",
    name: str = "Aarav Shah",
) -> str:
    resp = await client.post(
        "/api/v1/auth/register",
        json={
            "full_name": name,
            "email": email,
            "phone": phone,
            "password": "Password123",
        },
    )
    assert resp.status_code == 200
    return resp.json()["data"]["access_token"]


def _build_mock_ai_meals() -> list[dict]:
    slots = ["Breakfast", "Lunch", "Evening Snack", "Dinner"]
    meals: list[dict] = []
    for slot in slots:
        for opt in range(1, 4):
            meals.append(
                {
                    "id": f"ai-{slot.lower().replace(' ', '-')}-{opt}",
                    "meal_slot": slot,
                    "title": f"AI {slot} Option {opt} Bowl",
                    "short_description": f"Fresh custom {slot.lower()} option {opt}.",
                    "prep_time_mins": 10,
                    "cook_time_mins": 15,
                    "servings": 2,
                    "calories_kcal": 290,
                    "protein_g": 14,
                    "carbs_g": 36,
                    "fiber_g": 7,
                    "tags": ["Low GI", "Fresh AI"],
                    "good_for_conditions": ["Diabetes"],
                    "why_recommended": "Low glycemic balance tailored to Dad.",
                    "ingredients": [
                        "1 cup green moong dal",
                        "1 cup fresh spinach",
                        "1/2 tsp cumin seeds",
                        "1 tsp olive oil",
                    ],
                    "steps": [
                        "Soak and rinse ingredients thoroughly.",
                        "Simmer gently with cumin and spinach.",
                        "Serve warm with measured portion.",
                    ],
                    "nutrition_tip": "Use minimal oil and pair with lemon.",
                }
            )
    # Include one unsafe Dairy dish from AI to prove strict Python allergen filter drops it
    meals.append(
        {
            "id": "ai-unsafe-paneer",
            "meal_slot": "Dinner",
            "title": "Paneer Butter Masala",
            "short_description": "Rich dairy paneer curry.",
            "prep_time_mins": 10,
            "cook_time_mins": 20,
            "servings": 2,
            "calories_kcal": 450,
            "protein_g": 15,
            "carbs_g": 20,
            "fiber_g": 3,
            "tags": ["Rich"],
            "good_for_conditions": [],
            "why_recommended": "Tasty dinner.",
            "ingredients": ["200g paneer", "2 tbsp butter", "tomato puree"],
            "steps": ["Melt butter.", "Add paneer cubes.", "Simmer gently."],
            "nutrition_tip": "Enjoy warm.",
        }
    )
    return meals


async def test_dietary_requires_gemini_key_without_predefined_fallback(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
):
    token = await _register_user(client, "diet-nokey@example.com", "+91 98765 00001")
    headers = {"Authorization": f"Bearer {token}"}

    no_key_settings = Settings(
        SECRET_KEY="test-secret-key-at-least-32-bytes-long",
        GEMINI_API_KEY="",
        EMAIL_CHECK_DELIVERABILITY=False,
    )
    monkeypatch.setitem(
        client._transport.app.dependency_overrides,  # type: ignore[union-attr]
        get_settings,
        lambda: no_key_settings,
    )

    resp = await client.post(
        "/api/v1/dietary-plans/generate",
        headers=headers,
        json={
            "plan_scope": "general",
            "food_preference": "vegetarian",
            "cuisine_style": "Indian Home-Style",
            "health_goal": "Balanced Family Wellness",
        },
    )
    assert resp.status_code == 503
    assert resp.json()["error"]["code"] == "AI_NOT_CONFIGURED"


async def test_ai_multi_option_dietary_plan_likes_podcast_qa_and_idor(
    client: AsyncClient,
    monkeypatch: pytest.MonkeyPatch,
):
    import httpx

    unauth = await client.get("/api/v1/dietary-plans/overview")
    assert unauth.status_code == 401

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
            prompt = json["contents"][-1]["parts"][0]["text"]
            if "User Question:" in prompt:
                return DummyResponse(
                    200,
                    {
                        "candidates": [
                            {
                                "content": {
                                    "parts": [
                                        {
                                            "text": (
                                                "Yes, you can roast with just half a teaspoon "
                                                "of cold-pressed oil for heart safety."
                                            )
                                        }
                                    ]
                                }
                            }
                        ]
                    },
                )

            plan_payload = {
                "plan_summary": "Fresh AI-generated diabetic-friendly vegetarian plan for Dad.",
                "hydration_tip": "Drink 2.5L of water or unsweetened jeera water daily.",
                "daily_calories_target": "1,650 - 1,800 kcal / day",
                "meals": _build_mock_ai_meals(),
            }
            return DummyResponse(
                200,
                {
                    "candidates": [
                        {
                            "content": {
                                "parts": [{"text": __import__("json").dumps(plan_payload)}]
                            }
                        }
                    ]
                },
            )

    monkeypatch.setattr(httpx, "AsyncClient", DummyClient)
    ai_settings = Settings(
        SECRET_KEY="test-secret-key-at-least-32-bytes-long",
        GEMINI_API_KEY="AIzaSyTestKey123",
        GEMINI_MODEL="gemini-3.5-flash-lite",
        EMAIL_CHECK_DELIVERABILITY=False,
    )
    monkeypatch.setitem(
        client._transport.app.dependency_overrides,  # type: ignore[union-attr]
        get_settings,
        lambda: ai_settings,
    )

    token_a = await _register_user(client, "diet-a@example.com", "+91 98765 11223", "Aarav Shah")
    headers_a = {"Authorization": f"Bearer {token_a}"}

    prof_resp = await client.post(
        "/api/v1/profiles",
        headers=headers_a,
        json={
            "full_name": "Ramesh Shah",
            "relationship_label": "Dad",
            "gender": "Male",
            "date_of_birth": "1964-06-15",
            "blood_group": "B+",
            "allergies_summary": "Dairy",
            "chronic_conditions": "Diabetes",
        },
    )
    assert prof_resp.status_code == 201
    dad_id = prof_resp.json()["data"]["id"]

    # 1. Generate AI plan -> must contain >=3 safe options per slot and drop Dairy paneer dish
    gen_resp = await client.post(
        "/api/v1/dietary-plans/generate",
        headers=headers_a,
        json={
            "plan_scope": "member",
            "care_profile_id": dad_id,
            "food_preference": "vegetarian",
            "cuisine_style": "Indian Home-Style",
            "health_goal": "Diabetes / Blood Sugar Care",
            "allergies": [],
            "conditions": [],
            "additional_notes": "Low oil and at least 3 choices per meal",
        },
    )
    assert gen_resp.status_code == 200
    plan = gen_resp.json()["data"]
    assert plan["ai_personalized"] is True
    assert "Dairy" in plan["allergies"]
    assert "Diabetes" in plan["conditions"]

    counts: dict[str, int] = {}
    for meal in plan["meal_items"]:
        counts[meal["meal_slot"]] = counts.get(meal["meal_slot"], 0) + 1
        assert "paneer" not in meal["title"].lower()

    for slot in ("Breakfast", "Lunch", "Evening Snack", "Dinner"):
        assert counts.get(slot, 0) >= 3

    # 2. Like & unlike recipe
    first_meal = plan["meal_items"][0]
    like_on = await client.post(
        "/api/v1/dietary-plans/likes/toggle",
        headers=headers_a,
        json={"recipe": first_meal},
    )
    assert like_on.status_code == 200
    assert like_on.json()["data"]["liked"] is True
    assert len(like_on.json()["data"]["liked_recipes"]) == 1

    # 3. Ask Diet AI podcast question
    ask_resp = await client.post(
        "/api/v1/dietary-plans/ask",
        headers=headers_a,
        json={
            "question": "Can I use less oil?",
            "plan_id": plan["id"],
            "recipe": first_meal,
            "language": "English",
        },
    )
    assert ask_resp.status_code == 200
    assert ask_resp.json()["data"]["ai_powered"] is True
    assert "cold-pressed oil" in ask_resp.json()["data"]["answer"].lower()

    # 4. IDOR isolation
    token_b = await _register_user(client, "diet-b@example.com", "+91 98765 44556", "Neha Verma")
    headers_b = {"Authorization": f"Bearer {token_b}"}
    idor_del = await client.delete(
        f"/api/v1/dietary-plans/{plan['id']}",
        headers=headers_b,
    )
    assert idor_del.status_code == 404
    assert json.loads(json.dumps({"ok": True}))["ok"] is True
