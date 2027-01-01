"""Live AI-powered dietary plan & multi-option recipe service (no predefined recipes)."""

import json
import logging
import re
import uuid

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import AppException
from app.integrations.gemini_client import GeminiChatClient
from app.models.dietary import DietaryPlan, LikedRecipe
from app.models.user import User
from app.repositories.dietary_repository import DietaryRepository
from app.repositories.family_repository import FamilyRepository
from app.schemas.dietary import (
    DietaryAskPayload,
    DietaryAskResponse,
    DietaryOverviewResponse,
    DietaryPlanDetail,
    DietaryPlanGeneratePayload,
    DietaryQuestionOptions,
    LikedRecipeDetail,
    LikeToggleResponse,
    MealRecipeItem,
)
from app.schemas.family import compute_age_years

logger = logging.getLogger(__name__)

_ALLERGEN_SYNONYMS: dict[str, tuple[str, ...]] = {
    "dairy": ("dairy", "milk", "lactose", "paneer", "curd", "yogurt", "ghee", "cheese", "butter"),
    "nuts": ("nut", "nuts", "peanut", "peanuts", "almond", "cashew", "walnut", "pista"),
    "gluten": ("gluten", "wheat", "roti", "phulka", "daliya", "maida", "bread", "barley"),
    "soy": ("soy", "soya", "tofu"),
    "egg": ("egg", "eggs", "bhurji", "omelette"),
    "seafood": ("seafood", "fish", "shellfish", "prawn", "shrimp", "salmon", "rohu"),
}

_NON_VEG_TERMS = (
    "chicken", "mutton", "lamb", "pork", "beef", "meat", "fish", "salmon", "rohu",
    "prawn", "shrimp", "seafood", "tuna",
)
_EGG_TERMS = ("egg", "eggs", "omelette")
_JAIN_AVOID_TERMS = ("onion", "garlic", "potato", "carrot", "beet", "beetroot", "ginger")

REQUIRED_MEAL_SLOTS = ["Breakfast", "Lunch", "Evening Snack", "Dinner"]
OPTIONAL_MEAL_SLOTS = ["Wellness Drink"]

QUESTION_OPTIONS = DietaryQuestionOptions(
    food_preferences=[
        {"value": "vegetarian", "label": "Vegetarian"},
        {"value": "jain", "label": "Jain / Sattvic (No Root Veg)"},
        {"value": "eggetarian", "label": "Eggetarian (Veg + Eggs)"},
        {"value": "non_vegetarian", "label": "Non-Vegetarian"},
        {"value": "vegan", "label": "Vegan (Plant-Only, No Dairy)"},
    ],
    cuisine_styles=[
        "Indian Home-Style",
        "North Indian",
        "South Indian",
        "Gujarati",
        "Balanced Mixed",
    ],
    health_goals=[
        "Balanced Family Wellness",
        "Diabetes / Blood Sugar Care",
        "Heart & BP Control",
        "Weight Management",
        "Recovery & Immunity",
        "Senior Easy Digestion",
        "Kids Growth & Energy",
    ],
    common_allergies=[
        "Peanuts / Tree Nuts",
        "Dairy / Lactose",
        "Gluten / Wheat",
        "Soy / Tofu",
        "Eggs",
        "Seafood / Fish",
    ],
    common_conditions=[
        "Diabetes",
        "High BP",
        "High Cholesterol",
        "Thyroid",
        "Acid Reflux",
        "PCOS",
        "Anemia",
        "Kidney Care",
    ],
)


def _split_csv_and_dedup(values: list[str]) -> list[str]:
    seen: dict[str, str] = {}
    for raw in values:
        for part in re.split(r"[,;/\n]+", raw or ""):
            cleaned = " ".join(part.strip().split())
            if cleaned and cleaned.lower() not in {"none", "na", "n/a", "nil", "no"}:
                seen.setdefault(cleaned.lower(), cleaned)
    return list(seen.values())


def _text_matches_allergies(text: str, allergies: list[str]) -> bool:
    """Return True if any forbidden allergy term appears in the generated recipe text."""
    if not allergies:
        return False

    low_text = text.lower()
    for allergy in allergies:
        low = allergy.lower().strip()
        tokens = [t for t in re.split(r"[\s/(),-]+", low) if len(t) >= 3]

        matched_canonical = False
        for canonical, keywords in _ALLERGEN_SYNONYMS.items():
            if any(k in low for k in keywords) or canonical in tokens:
                matched_canonical = True
                if any(re.search(rf"\b{re.escape(k)}s?\b", low_text) for k in keywords):
                    return True

        if not matched_canonical:
            for token in tokens:
                if token in {"free", "food", "allergy", "intolerance"}:
                    continue
                if re.search(rf"\b{re.escape(token)}s?\b", low_text):
                    return True
    return False


def _normalize_meal_slot(raw_slot: str) -> str:
    low = (raw_slot or "").strip().lower()
    if "breakfast" in low:
        return "Breakfast"
    if "lunch" in low:
        return "Lunch"
    if "snack" in low or "tea" in low or "evening" in low:
        return "Evening Snack"
    if "dinner" in low or "supper" in low:
        return "Dinner"
    if "drink" in low or "beverage" in low or "hydration" in low or "tea" in low:
        return "Wellness Drink"
    return "Lunch"


def _is_ai_meal_safe(
    meal: MealRecipeItem,
    food_preference: str,
    allergies: list[str],
) -> bool:
    """Validate AI-generated recipes against diet preference and allergies."""
    combined = " ".join([meal.title, meal.short_description, *meal.ingredients]).lower()

    if _text_matches_allergies(combined, allergies):
        return False

    if food_preference in {"vegetarian", "vegan", "jain", "eggetarian"}:
        if any(re.search(rf"\b{term}s?\b", combined) for term in _NON_VEG_TERMS):
            return False

    if food_preference in {"vegetarian", "vegan", "jain"}:
        if any(re.search(rf"\b{term}\b", combined) for term in _EGG_TERMS):
            return False

    if food_preference == "vegan":
        if any(re.search(rf"\b{term}\b", combined) for term in _ALLERGEN_SYNONYMS["dairy"]):
            return False

    if food_preference == "jain":
        if any(re.search(rf"\b{term}s?\b", combined) for term in _JAIN_AVOID_TERMS):
            return False

    return bool(meal.title and meal.ingredients and meal.steps)


def _coerce_meal_item(raw: dict, idx: int) -> MealRecipeItem | None:
    try:
        item = dict(raw)
        item["id"] = str(item.get("id") or f"ai-{uuid.uuid4().hex[:8]}-{idx}")
        item["meal_slot"] = _normalize_meal_slot(str(item.get("meal_slot") or ""))
        item.setdefault("prep_time_mins", 10)
        item.setdefault("cook_time_mins", 15)
        item.setdefault("servings", 2)
        item.setdefault("calories_kcal", 280)
        item.setdefault("protein_g", 10)
        item.setdefault("carbs_g", 35)
        item.setdefault("fiber_g", 5)
        item.setdefault("tags", [])
        item.setdefault("good_for_conditions", [])
        item.setdefault("why_recommended", "Tailored to your dietary profile.")
        item.setdefault("nutrition_tip", "Prepare fresh with measured oil and salt.")
        return MealRecipeItem(**item)
    except Exception:
        return None


def _strip_json_fences(raw_text: str) -> str:
    cleaned = raw_text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    return cleaned.strip()


async def _generate_ai_plan_via_gemini(
    settings: Settings,
    *,
    target_label: str,
    member_context: str,
    plan_scope: str,
    food_preference: str,
    cuisine_style: str,
    health_goal: str,
    allergies: list[str],
    conditions: list[str],
    additional_notes: str,
) -> tuple[str, str, str, list[MealRecipeItem]]:
    """Generate a full 100% live AI dietary plan with >=3 distinct options per meal slot."""
    client = GeminiChatClient(settings)

    schema_prompt = (
        "You are CareBuddy's clinical nutritionist and home chef. Generate a completely fresh, "
        "clinically accurate 1-day meal plan with MULTIPLE options per meal slot.\n"
        f"Plan Scope: {'General family plan' if plan_scope == 'general' else 'Specific person'}\n"
        f"Target Profile: {member_context}\n"
        f"Diet Preference (STRICTLY FOLLOW): {food_preference}\n"
        f"Cuisine Style: {cuisine_style}\n"
        f"Primary Health Goal: {health_goal}\n"
        f"STRICT Allergies to NEVER include: {', '.join(allergies) or 'None'}\n"
        f"Medical Conditions / Diseases to design for: {', '.join(conditions) or 'None'}\n"
        f"Additional User Notes: {additional_notes or 'None'}\n\n"
        "REQUIREMENTS:\n"
        "- Provide AT LEAST 3 distinct, creative, realistic recipe options for EACH of:\n"
        "  1) Breakfast (3 options)\n"
        "  2) Lunch (3 options)\n"
        "  3) Evening Snack (3 options)\n"
        "  4) Dinner (3 options)\n"
        "  5) Wellness Drink (2 options)\n"
        "Total = 14 unique meal items so the user can choose their favorites.\n"
        "- Every recipe MUST include exact household ingredient quantities (4-6 items) and "
        "clear numbered cooking steps (3-5 concise steps).\n"
        "- Do NOT include any meat/fish for vegetarian/eggetarian/vegan/jain; NO eggs for "
        "veg/vegan/jain; NO dairy/ghee/paneer/curd for vegan; "
        "NO onion/garlic/root veg for jain.\n\n"
        "Return ONLY raw JSON (no markdown) matching:\n"
        "{\n"
        '  "plan_summary": "2 clear clinical sentences summarizing this personalized plan",\n'
        '  "hydration_tip": "1 tailored hydration recommendation",\n'
        '  "daily_calories_target": "e.g. 1,650 - 1,850 kcal / day",\n'
        '  "meals": [\n'
        "    {\n"
        '      "id": "unique-slug",\n'
        '      "meal_slot": "Breakfast | Lunch | Evening Snack | Dinner | Wellness Drink",\n'
        '      "title": "Dish title",\n'
        '      "short_description": "1 concise sentence",\n'
        '      "prep_time_mins": 10,\n'
        '      "cook_time_mins": 15,\n'
        '      "servings": 2,\n'
        '      "calories_kcal": 280,\n'
        '      "protein_g": 12,\n'
        '      "carbs_g": 36,\n'
        '      "fiber_g": 6,\n'
        '      "tags": ["Tag1", "Tag2"],\n'
        '      "good_for_conditions": ["Condition"],\n'
        '      "why_recommended": "1 short medical/nutritional rationale for this target",\n'
        '      "ingredients": ["item 1 with quantity", "item 2 with quantity"],\n'
        '      "steps": ["Step 1...", "Step 2...", "Step 3..."],\n'
        '      "nutrition_tip": "1 practical chef/nutrition tip"\n'
        "    }\n"
        "  ]\n"
        "}"
    )

    reply, _ = await client.generate_reply(
        system_prompt=(
            "You are a clinical nutritionist and culinary chef. "
            "Output strictly valid JSON matching the requested schema."
        ),
        turns=[{"role": "user", "content": schema_prompt}],
        max_output_tokens=8192,
        response_mime_type="application/json",
        timeout_seconds=60.0,
    )

    try:
        parsed = json.loads(_strip_json_fences(reply))
    except json.JSONDecodeError as exc:
        logger.warning("Gemini dietary JSON parse failed: %s", exc)
        raise AppException(
            code="AI_INVALID_RESPONSE",
            message="AI generated an incomplete dietary plan format. Please click Generate again.",
            status_code=502,
        ) from exc

    raw_meals = parsed.get("meals") or []
    safe_meals: list[MealRecipeItem] = []
    seen_titles: set[str] = set()

    for idx, raw in enumerate(raw_meals):
        if not isinstance(raw, dict):
            continue
        meal = _coerce_meal_item(raw, idx)
        if meal is None:
            continue
        if not _is_ai_meal_safe(meal, food_preference, allergies):
            continue
        norm_title = meal.title.strip().lower()
        if norm_title in seen_titles:
            continue
        seen_titles.add(norm_title)
        safe_meals.append(meal)

    # Top up any required slot that has fewer than 3 safe options using one targeted AI call
    missing_counts: dict[str, int] = {}
    for slot in REQUIRED_MEAL_SLOTS:
        count = sum(1 for m in safe_meals if m.meal_slot == slot)
        if count < 3:
            missing_counts[slot] = 3 - count

    if missing_counts:
        needed_desc = ", ".join(f"{cnt} more {slot}" for slot, cnt in missing_counts.items())
        existing_titles = ", ".join(m.title for m in safe_meals) or "None"
        topup_prompt = (
            f"Generate ONLY the missing safe options ({needed_desc}) for:\n"
            f"Target: {target_label} | Diet: {food_preference} | Cuisine: {cuisine_style} | "
            f"Goal: {health_goal}\n"
            f"Strictly avoid allergies: {', '.join(allergies) or 'None'}\n"
            f"Conditions: {', '.join(conditions) or 'None'}\n"
            f"Do NOT repeat these titles: {existing_titles}\n"
            'Return ONLY raw JSON: {"meals": [ ...same recipe object schema... ]}'
        )
        try:
            topup_reply, _ = await client.generate_reply(
                system_prompt="Output strictly valid JSON with safe recipe objects only.",
                turns=[{"role": "user", "content": topup_prompt}],
                max_output_tokens=4096,
                response_mime_type="application/json",
                timeout_seconds=45.0,
            )
            topup_parsed = json.loads(_strip_json_fences(topup_reply))
            for idx, raw in enumerate(topup_parsed.get("meals") or []):
                if not isinstance(raw, dict):
                    continue
                meal = _coerce_meal_item(raw, 100 + idx)
                if meal is None:
                    continue
                if not _is_ai_meal_safe(meal, food_preference, allergies):
                    continue
                norm_title = meal.title.strip().lower()
                if norm_title in seen_titles:
                    continue
                seen_titles.add(norm_title)
                safe_meals.append(meal)
        except Exception as exc:
            logger.warning("Top-up AI recipe call skipped: %s", exc)

    if not safe_meals:
        raise AppException(
            code="NO_SAFE_AI_MEALS",
            message=(
                "The AI could not produce safe meals matching all restrictions. "
                "Please adjust your allergies/notes and try again."
            ),
            status_code=422,
        )

    # Order meals cleanly by slot sequence
    slot_rank = {slot: i for i, slot in enumerate([*REQUIRED_MEAL_SLOTS, *OPTIONAL_MEAL_SLOTS])}
    safe_meals.sort(key=lambda m: slot_rank.get(m.meal_slot, 99))

    summary = str(parsed.get("plan_summary") or "").strip() or (
        f"AI-personalized {food_preference.replace('_', ' ')} dietary plan for {target_label} "
        f"focused on {health_goal}."
    )
    hydration = str(parsed.get("hydration_tip") or "").strip() or (
        "Drink 2.2-2.5L of plain water or unsweetened herbal infusions spread across the day."
    )
    cal_target = (
        str(parsed.get("daily_calories_target") or "").strip() or "1,700 - 2,000 kcal / day"
    )

    return summary, hydration, cal_target, safe_meals


def _to_plan_detail(plan: DietaryPlan) -> DietaryPlanDetail:
    return DietaryPlanDetail(
        id=plan.id,
        plan_scope=plan.plan_scope,  # type: ignore[arg-type]
        care_profile_id=plan.care_profile_id,
        target_label=plan.target_label,
        food_preference=plan.food_preference,
        cuisine_style=plan.cuisine_style,
        health_goal=plan.health_goal,
        allergies=list(plan.allergies or []),
        conditions=list(plan.conditions or []),
        additional_notes=plan.additional_notes,
        plan_summary=plan.plan_summary,
        hydration_tip=plan.hydration_tip,
        daily_calories_target=plan.daily_calories_target,
        meal_items=[MealRecipeItem(**item) for item in (plan.meal_items or [])],
        ai_personalized=plan.ai_personalized,
        created_at=plan.created_at,
    )


def _to_liked_detail(entry: LikedRecipe) -> LikedRecipeDetail:
    return LikedRecipeDetail(
        id=entry.id,
        recipe_id=entry.recipe_id,
        title=entry.title,
        meal_slot=entry.meal_slot,
        recipe=MealRecipeItem(**entry.recipe_data),
        created_at=entry.created_at,
    )


class DietaryService:
    """Orchestrates questionnaire options, live AI multi-option plans, likes, and Diet AI Q&A."""

    def __init__(self, db: AsyncSession, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.repo = DietaryRepository(db)
        self.family_repo = FamilyRepository(db)

    async def get_overview(self, current_user: User) -> DietaryOverviewResponse:
        plans = await self.repo.list_user_plans(current_user.id)
        likes = await self.repo.list_liked_recipes(current_user.id)
        return DietaryOverviewResponse(
            plans=[_to_plan_detail(p) for p in plans],
            liked_recipes=[_to_liked_detail(item) for item in likes],
            options=QUESTION_OPTIONS,
        )

    async def generate_and_save_plan(
        self,
        current_user: User,
        payload: DietaryPlanGeneratePayload,
    ) -> DietaryPlanDetail:
        membership = await self.family_repo.ensure_primary_family(current_user)

        allergies = _split_csv_and_dedup(payload.allergies)
        conditions = _split_csv_and_dedup(payload.conditions)
        care_profile_id = None

        if payload.plan_scope == "general":
            target_label = (
                payload.custom_target_name.strip()
                if payload.custom_target_name and payload.custom_target_name.strip()
                else "Whole Family (General Plan)"
            )
            member_context = target_label
        else:
            if payload.care_profile_id is not None:
                found = await self.family_repo.get_profile_with_membership(
                    payload.care_profile_id,
                    current_user.id,
                )
                if found is None:
                    raise AppException(
                        code="PROFILE_NOT_FOUND",
                        message="Selected family member profile was not found.",
                        status_code=404,
                    )
                profile, _ = found
                care_profile_id = profile.id
                age = compute_age_years(profile.date_of_birth)
                member_name = profile.full_name or profile.relationship_label
                target_label = f"{member_name} ({age} yrs)" if age is not None else member_name
                member_context = (
                    f"{profile.relationship_label}, age {age if age is not None else 'unspecified'}"
                    f", gender {profile.gender or 'unspecified'}"
                )
                allergies = _split_csv_and_dedup([*allergies, profile.allergies_summary or ""])
                conditions = _split_csv_and_dedup([*conditions, profile.chronic_conditions or ""])
            else:
                target_label = (
                    payload.custom_target_name.strip()
                    if payload.custom_target_name and payload.custom_target_name.strip()
                    else (current_user.full_name or "Personal Plan")
                )
                member_context = target_label

        additional_notes = (payload.additional_notes or "").strip()

        summary, hydration, calories_target, meal_items = await _generate_ai_plan_via_gemini(
            self.settings,
            target_label=target_label,
            member_context=member_context,
            plan_scope=payload.plan_scope,
            food_preference=payload.food_preference,
            cuisine_style=payload.cuisine_style,
            health_goal=payload.health_goal,
            allergies=allergies,
            conditions=conditions,
            additional_notes=additional_notes,
        )

        plan = DietaryPlan(
            user_id=current_user.id,
            family_id=membership.family_id,
            care_profile_id=care_profile_id,
            plan_scope=payload.plan_scope,
            target_label=target_label,
            food_preference=payload.food_preference,
            cuisine_style=payload.cuisine_style,
            health_goal=payload.health_goal,
            allergies=allergies,
            conditions=conditions,
            additional_notes=additional_notes or None,
            plan_summary=summary,
            hydration_tip=hydration,
            daily_calories_target=calories_target,
            meal_items=[m.model_dump() for m in meal_items],
            ai_personalized=True,
        )
        saved = await self.repo.create_plan(plan)
        result = _to_plan_detail(saved)
        await self.db.commit()
        return result

    async def delete_plan(self, current_user: User, plan_id: uuid.UUID) -> None:
        plan = await self.repo.get_user_plan(plan_id, current_user.id)
        if plan is None:
            raise AppException(
                code="PLAN_NOT_FOUND",
                message="Dietary plan not found.",
                status_code=404,
            )
        await self.repo.delete_plan(plan)
        await self.db.commit()

    async def toggle_like(
        self,
        current_user: User,
        recipe: MealRecipeItem,
    ) -> LikeToggleResponse:
        existing = await self.repo.get_liked_recipe(current_user.id, recipe.id)
        if existing is not None:
            await self.repo.remove_liked_recipe(existing)
            liked = False
        else:
            entry = LikedRecipe(
                user_id=current_user.id,
                recipe_id=recipe.id,
                title=recipe.title,
                meal_slot=recipe.meal_slot,
                recipe_data=recipe.model_dump(),
            )
            await self.repo.add_liked_recipe(entry)
            liked = True

        await self.db.commit()
        all_likes = await self.repo.list_liked_recipes(current_user.id)
        return LikeToggleResponse(
            liked=liked,
            liked_recipes=[_to_liked_detail(item) for item in all_likes],
        )

    async def ask_diet_assistant(
        self,
        current_user: User,
        payload: DietaryAskPayload,
    ) -> DietaryAskResponse:
        plan_context_lines: list[str] = []
        if payload.plan_id is not None:
            plan = await self.repo.get_user_plan(payload.plan_id, current_user.id)
            if plan is not None:
                plan_context_lines = [
                    f"Target: {plan.target_label} ({plan.plan_scope})",
                    f"Diet: {plan.food_preference} | Cuisine: {plan.cuisine_style}",
                    f"Goal: {plan.health_goal}",
                    f"Allergies to avoid: {', '.join(plan.allergies or []) or 'None'}",
                    f"Medical conditions: {', '.join(plan.conditions or []) or 'None'}",
                    f"Notes: {plan.additional_notes or 'None'}",
                ]

        recipe_context_lines: list[str] = []
        if payload.recipe is not None:
            r = payload.recipe
            recipe_context_lines = [
                f"Active Recipe ({r.meal_slot}): {r.title}",
                f"Ingredients: {', '.join(r.ingredients)}",
                f"Steps: {' -> '.join(r.steps)}",
                f"Nutrition: {r.calories_kcal} kcal, {r.protein_g}g protein, {r.fiber_g}g fiber",
            ]

        context_block = "\n".join([*plan_context_lines, *recipe_context_lines]) or (
            "General Indian family healthy nutrition context."
        )

        system_prompt = (
            "You are CareBuddy's interactive Voice Cooking & Personal Diet AI Podcast Host. "
            f"Answer clearly and warmly in {payload.language}. "
            "Keep your response conversational and spoken-friendly (no markdown asterisks, "
            "bullets, or hashtags so text-to-speech reads it naturally like a podcast), "
            "practical, and strictly safe regarding the user's allergies and diseases. "
            "Keep answers concise (3-5 clear sentences)."
        )
        user_turn = f"Dietary Context:\n{context_block}\n\nUser Question: {payload.question}"

        reply, _ = await GeminiChatClient(self.settings).generate_reply(
            system_prompt=system_prompt,
            turns=[{"role": "user", "content": user_turn}],
            max_output_tokens=700,
        )
        cleaned = reply.replace("**", "").replace("*", "").replace("#", "").strip()
        return DietaryAskResponse(answer=cleaned, ai_powered=True)
