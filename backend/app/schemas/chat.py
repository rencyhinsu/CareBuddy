"""Pydantic schemas for CareBuddy AI Health Chatbot."""

import uuid
from datetime import datetime
from typing import Literal

from pydantic import BaseModel, Field

ChatRole = Literal["user", "assistant"]
UrgencyLevel = Literal["routine", "consult_doctor", "emergency"]


class ChatSessionCreatePayload(BaseModel):
    """Create a new persistent health consultation thread."""

    profile_id: uuid.UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=160)


class ChatSessionUpdatePayload(BaseModel):
    """Update a chat session's linked family profile or title."""

    profile_id: uuid.UUID | None = None
    title: str | None = Field(default=None, min_length=1, max_length=160)


class ChatSendMessagePayload(BaseModel):
    """Send a user health query to the AI chatbot."""

    content: str = Field(..., min_length=1, max_length=4000)
    language: str = Field(default="English", min_length=2, max_length=40)


class ChatMemberContextSummary(BaseModel):
    """Safe non-PII summary of the selected family member profile."""

    id: uuid.UUID
    display_name: str
    relationship_label: str
    age_years: int | None = None
    gender: str | None = None
    blood_group: str | None = None
    allergies_summary: str | None = None
    chronic_conditions: str | None = None


class ChatMessageDetail(BaseModel):
    """Single message inside a chat session."""

    id: uuid.UUID
    session_id: uuid.UUID
    role: ChatRole
    content: str
    urgency_level: UrgencyLevel
    model_name: str | None = None
    created_at: datetime

    model_config = {"from_attributes": True}


class ChatSessionSummary(BaseModel):
    """Chat thread metadata displayed in history sidebar."""

    id: uuid.UUID
    profile_id: uuid.UUID | None = None
    member_name: str | None = None
    title: str
    message_count: int = 0
    last_message_preview: str | None = None
    created_at: datetime
    updated_at: datetime


class ChatSessionMessagesResponse(BaseModel):
    """Full conversation thread with active family member context."""

    session: ChatSessionSummary
    member_context: ChatMemberContextSummary | None = None
    messages: list[ChatMessageDetail]


class ChatReplyResponse(BaseModel):
    """Response returned after sending a user prompt and receiving Gemini's reply."""

    session: ChatSessionSummary
    user_message: ChatMessageDetail
    assistant_message: ChatMessageDetail
    suggest_nearby_hospitals: bool = False


class ChatStatusResponse(BaseModel):
    """AI provider readiness check (never leaks the API key)."""

    configured: bool
    provider: str
    model: str
