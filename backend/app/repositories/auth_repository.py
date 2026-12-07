"""Repository for OTP codes and refresh token sessions."""

import uuid
from datetime import datetime

from sqlalchemy import select, update
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth import OtpCode, RefreshSession
from app.utils.time import utcnow


class AuthRepository:
    """Data access methods for OTP verification and refresh session rotation."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_latest_otp(self, identifier: str, purpose: str = "login") -> OtpCode | None:
        stmt = (
            select(OtpCode)
            .where(OtpCode.identifier == identifier, OtpCode.purpose == purpose)
            .order_by(OtpCode.created_at.desc())
            .limit(1)
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def invalidate_active_otps(self, identifier: str, purpose: str = "login") -> None:
        now = utcnow()
        stmt = (
            update(OtpCode)
            .where(
                OtpCode.identifier == identifier,
                OtpCode.purpose == purpose,
                OtpCode.consumed_at.is_(None),
            )
            .values(consumed_at=now)
        )
        await self.db.execute(stmt)

    async def create_otp(
        self,
        identifier: str,
        channel: str,
        otp_hash: str,
        expires_at: datetime,
        purpose: str = "login",
    ) -> OtpCode:
        record = OtpCode(
            identifier=identifier,
            channel=channel,
            purpose=purpose,
            otp_hash=otp_hash,
            expires_at=expires_at,
        )
        self.db.add(record)
        await self.db.flush()
        return record

    async def create_refresh_session(
        self,
        user_id: uuid.UUID,
        token_hash: str,
        expires_at: datetime,
        user_agent: str | None = None,
    ) -> RefreshSession:
        session = RefreshSession(
            user_id=user_id,
            token_hash=token_hash,
            expires_at=expires_at,
            user_agent=user_agent[:255] if user_agent else None,
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def get_refresh_session_by_hash(self, token_hash: str) -> RefreshSession | None:
        stmt = select(RefreshSession).where(RefreshSession.token_hash == token_hash)
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def revoke_all_user_sessions(self, user_id: uuid.UUID) -> None:
        now = utcnow()
        stmt = (
            update(RefreshSession)
            .where(RefreshSession.user_id == user_id, RefreshSession.revoked_at.is_(None))
            .values(revoked_at=now)
        )
        await self.db.execute(stmt)
