"""AI Health Chatbot endpoints."""

import uuid

from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.api.deps import get_current_user, limiter
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.models.user import User
from app.schemas.chat import (
    ChatReplyResponse,
    ChatSendMessagePayload,
    ChatSessionCreatePayload,
    ChatSessionMessagesResponse,
    ChatSessionSummary,
    ChatSessionUpdatePayload,
    ChatStatusResponse,
)
from app.schemas.common import ApiResponse
from app.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["AI Health Chatbot"])


@router.get("/status", response_model=ApiResponse[ChatStatusResponse])
async def get_chat_status(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[ChatStatusResponse]:
    """Return whether Gemini AI is configured without exposing credentials."""
    _ = current_user
    status = ChatService(db, settings).get_status()
    return ApiResponse(data=status)


@router.get("/sessions", response_model=ApiResponse[list[ChatSessionSummary]])
async def list_chat_sessions(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[list[ChatSessionSummary]]:
    """List saved chat conversations for the authenticated user."""
    sessions = await ChatService(db, settings).list_sessions(current_user)
    return ApiResponse(data=sessions)


@router.post("/sessions", response_model=ApiResponse[ChatSessionSummary], status_code=201)
async def create_chat_session(
    payload: ChatSessionCreatePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[ChatSessionSummary]:
    """Create a new AI health consultation thread."""
    session = await ChatService(db, settings).create_session(current_user, payload)
    return ApiResponse(data=session)


@router.patch("/sessions/{session_id}", response_model=ApiResponse[ChatSessionSummary])
async def update_chat_session(
    session_id: uuid.UUID,
    payload: ChatSessionUpdatePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[ChatSessionSummary]:
    """Update a chat session's linked family member or title."""
    session = await ChatService(db, settings).update_session(
        current_user,
        session_id,
        payload,
    )
    return ApiResponse(data=session)


@router.get(
    "/sessions/{session_id}/messages",
    response_model=ApiResponse[ChatSessionMessagesResponse],
)
async def get_chat_messages(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[ChatSessionMessagesResponse]:
    """Fetch all messages in a conversation thread."""
    thread = await ChatService(db, settings).get_session_messages(current_user, session_id)
    return ApiResponse(data=thread)


@router.post("/sessions/{session_id}/messages", response_model=ApiResponse[ChatReplyResponse])
@limiter.limit("20/minute")
async def send_chat_message(
    request: Request,
    session_id: uuid.UUID,
    payload: ChatSendMessagePayload,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[ChatReplyResponse]:
    """Send a health question and receive a personalized Gemini AI response."""
    _ = request
    reply = await ChatService(db, settings).send_message(
        current_user,
        session_id,
        payload.content,
        language=payload.language,
    )
    return ApiResponse(data=reply)


@router.delete("/sessions/{session_id}", response_model=ApiResponse[dict[str, bool]])
async def delete_chat_session(
    session_id: uuid.UUID,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
    settings: Settings = Depends(get_settings),
) -> ApiResponse[dict[str, bool]]:
    """Delete a saved chat conversation."""
    await ChatService(db, settings).delete_session(current_user, session_id)
    return ApiResponse(data={"deleted": True})
