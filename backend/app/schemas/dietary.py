"""Pydantic schemas for Personal Dietary Plan generation, recipes, likes, and Diet AI."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

PlanScope = Literal["member", "general"]
FoodPreference = Literal["vegetarian", "vegan", "eggetarian", "non_vegetarian", "jain"]


class MealRecipeItem(BaseModel):
    id: str
    meal_slot: str
    title: str
    short_description: str
    prep_time_mins: int
    cook_time_mins: int
    servings: int
    calories_kcal: int
    protein_g: int
    carbs_g: int
    fiber_g: int
    tags: list[str]
    good_for_conditions: list[str]
    why_recommended: str
    ingredients: list[str]
    steps: list[str]
    nutrition_tip: str


class DietaryPlanGeneratePayload(BaseModel):
    plan_scope: PlanScope = "member"
    care_profile_id: uuid.UUID | None = None
    custom_target_name: str | None = Field(default=None, max_length=100)
    food_preference: FoodPreference = "vegetarian"
    cuisine_style: str = Field(default="Indian Home-Style", max_length=48)
    health_goal: str = Field(default="Balanced Family Wellness", max_length=80)
    allergies: list[str] = Field(default_factory=list)
    conditions: list[str] = Field(default_factory=list)
    additional_notes: str | None = Field(default=None, max_length=600)


class DietaryPlanDetail(BaseModel):
    id: uuid.UUID
    plan_scope: PlanScope
    care_profile_id: uuid.UUID | None
    target_label: str
    food_preference: str
    cuisine_style: str
    health_goal: str
    allergies: list[str]
    conditions: list[str]
    additional_notes: str | None
    plan_summary: str
    hydration_tip: str
    daily_calories_target: str
    meal_items: list[MealRecipeItem]
    ai_personalized: bool
    created_at: datetime


class DietaryQuestionOptions(BaseModel):
    food_preferences: list[dict[str, str]]
    cuisine_styles: list[str]
    health_goals: list[str]
    common_allergies: list[str]
    common_conditions: list[str]


class LikedRecipeDetail(BaseModel):
    id: uuid.UUID
    recipe_id: str
    title: str
    meal_slot: str
    recipe: MealRecipeItem
    created_at: datetime


class LikeTogglePayload(BaseModel):
    recipe: MealRecipeItem


class LikeToggleResponse(BaseModel):
    liked: bool
    liked_recipes: list[LikedRecipeDetail]


class DietaryAskPayload(BaseModel):
    question: str = Field(min_length=2, max_length=800)
    plan_id: uuid.UUID | None = None
    recipe: MealRecipeItem | None = None
    language: str = Field(default="English", max_length=40)


class DietaryAskResponse(BaseModel):
    answer: str
    ai_powered: bool


class DietaryOverviewResponse(BaseModel):
    plans: list[DietaryPlanDetail]
    liked_recipes: list[LikedRecipeDetail] = Field(default_factory=list)
    options: DietaryQuestionOptions
