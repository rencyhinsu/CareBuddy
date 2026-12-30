"""Repository for AI Health Chatbot sessions and messages."""

import uuid

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.chat import ChatMessage, ChatSession
from app.utils.time import utcnow


class ChatRepository:
    """Data access methods for user-scoped AI chat sessions and messages."""

    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def create_session(
        self,
        *,
        user_id: uuid.UUID,
        family_id: uuid.UUID,
        profile_id: uuid.UUID | None,
        title: str,
    ) -> ChatSession:
        session = ChatSession(
            user_id=user_id,
            family_id=family_id,
            profile_id=profile_id,
            title=title,
        )
        self.db.add(session)
        await self.db.flush()
        return session

    async def list_sessions(self, user_id: uuid.UUID, *, limit: int = 40) -> list[ChatSession]:
        stmt = (
            select(ChatSession)
            .where(ChatSession.user_id == user_id)
            .order_by(desc(ChatSession.updated_at))
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def get_session_for_user(
        self,
        session_id: uuid.UUID,
        user_id: uuid.UUID,
    ) -> ChatSession | None:
        stmt = select(ChatSession).where(
            ChatSession.id == session_id,
            ChatSession.user_id == user_id,
        )
        result = await self.db.execute(stmt)
        return result.scalar_one_or_none()

    async def delete_session(self, session: ChatSession) -> None:
        await self.db.delete(session)
        await self.db.flush()

    async def create_message(
        self,
        *,
        session_id: uuid.UUID,
        role: str,
        content: str,
        urgency_level: str = "routine",
        model_name: str | None = None,
    ) -> ChatMessage:
        msg = ChatMessage(
            session_id=session_id,
            role=role,
            content=content,
            urgency_level=urgency_level,
            model_name=model_name,
        )
        self.db.add(msg)
        await self.db.flush()
        return msg

    async def touch_session(self, session: ChatSession, *, title: str | None = None) -> None:
        if title is not None:
            session.title = title
        session.updated_at = utcnow()
        await self.db.flush()

    async def list_messages(
        self,
        session_id: uuid.UUID,
        *,
        limit: int = 100,
    ) -> list[ChatMessage]:
        stmt = (
            select(ChatMessage)
            .where(ChatMessage.session_id == session_id)
            .order_by(ChatMessage.created_at.asc())
            .limit(limit)
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())

    async def list_recent_messages_for_sessions(
        self,
        session_ids: list[uuid.UUID],
    ) -> list[ChatMessage]:
        if not session_ids:
            return []
        stmt = (
            select(ChatMessage)
            .where(ChatMessage.session_id.in_(session_ids))
            .order_by(ChatMessage.created_at.asc())
        )
        result = await self.db.execute(stmt)
        return list(result.scalars().all())
