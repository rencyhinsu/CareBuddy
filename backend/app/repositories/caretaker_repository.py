"""Repository for caretaker/nurse profiles and family connection requests."""

import uuid

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.caretaker import CareConnectionRequest, CaretakerProfile


class CaretakerRepository:
    """Data access methods for CaretakerProfile and CareConnectionRequest."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_by_user_id(self, user_id: uuid.UUID) -> CaretakerProfile | None:
        stmt = select(CaretakerProfile).where(CaretakerProfile.user_id == user_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def get_by_id(self, profile_id: uuid.UUID) -> CaretakerProfile | None:
        stmt = select(CaretakerProfile).where(CaretakerProfile.id == profile_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def list_verified_profiles(self) -> list[CaretakerProfile]:
        stmt = (
            select(CaretakerProfile)
            .where(CaretakerProfile.verification_status == "verified")
            .order_by(desc(CaretakerProfile.created_at))
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def list_sent_requests(self, user_id: uuid.UUID) -> list[CareConnectionRequest]:
        stmt = (
            select(CareConnectionRequest)
            .where(CareConnectionRequest.requester_user_id == user_id)
            .order_by(desc(CareConnectionRequest.created_at))
            .limit(40)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def list_incoming_requests(
        self,
        caretaker_user_id: uuid.UUID,
    ) -> list[CareConnectionRequest]:
        stmt = (
            select(CareConnectionRequest)
            .where(CareConnectionRequest.target_caretaker_user_id == caretaker_user_id)
            .order_by(desc(CareConnectionRequest.created_at))
            .limit(40)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_request_by_id(self, request_id: uuid.UUID) -> CareConnectionRequest | None:
        stmt = select(CareConnectionRequest).where(CareConnectionRequest.id == request_id)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()
