"""Repository for saved dietary plans and liked recipes."""

import uuid

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.dietary import DietaryPlan, LikedRecipe


class DietaryRepository:
    """Data access methods for DietaryPlan and LikedRecipe."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def list_user_plans(self, user_id: uuid.UUID) -> list[DietaryPlan]:
        stmt = (
            select(DietaryPlan)
            .where(DietaryPlan.user_id == user_id)
            .order_by(DietaryPlan.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_user_plan(
        self,
        plan_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> DietaryPlan | None:
        stmt = (
            select(DietaryPlan)
            .where(DietaryPlan.id == plan_id, DietaryPlan.user_id == user_id)
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def create_plan(self, plan: DietaryPlan) -> DietaryPlan:
        self.db.add(plan)
        await self.db.flush()
        await self.db.refresh(plan)
        return plan

    async def delete_plan(self, plan: DietaryPlan) -> None:
        await self.db.delete(plan)
        await self.db.flush()

    async def list_liked_recipes(self, user_id: uuid.UUID) -> list[LikedRecipe]:
        stmt = (
            select(LikedRecipe)
            .where(LikedRecipe.user_id == user_id)
            .order_by(LikedRecipe.created_at.desc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_liked_recipe(
        self,
        user_id: uuid.UUID,
        recipe_id: str,
    ) -> LikedRecipe | None:
        stmt = (
            select(LikedRecipe)
            .where(LikedRecipe.user_id == user_id, LikedRecipe.recipe_id == recipe_id)
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def add_liked_recipe(self, entry: LikedRecipe) -> LikedRecipe:
        self.db.add(entry)
        await self.db.flush()
        await self.db.refresh(entry)
        return entry

    async def remove_liked_recipe(self, entry: LikedRecipe) -> None:
        await self.db.delete(entry)
        await self.db.flush()
