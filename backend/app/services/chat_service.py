"""Business logic, clinical prompt building, and history context for AI Chatbot."""

import re
import uuid
from datetime import timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings
from app.core.exceptions import AppException
from app.integrations.gemini_client import GeminiChatClient
from app.models.chat import ChatMessage, ChatSession
from app.models.family import CareProfile
from app.models.user import User
from app.repositories.chat_repository import ChatRepository
from app.repositories.family_repository import FamilyRepository
from app.schemas.chat import (
    ChatMemberContextSummary,
    ChatMessageDetail,
    ChatReplyResponse,
    ChatSessionCreatePayload,
    ChatSessionMessagesResponse,
    ChatSessionSummary,
    ChatSessionUpdatePayload,
    ChatStatusResponse,
    UrgencyLevel,
)
from app.schemas.family import compute_age_years
from app.utils.time import ensure_utc, utcnow

_URGENCY_TAG_RE = re.compile(
    r"\[URGENCY:\s*(routine|consult_doctor|emergency)\s*\]",
    re.IGNORECASE,
)

_EMERGENCY_KEYWORDS_RE = re.compile(
    r"\b("
    r"chest pain|crushing chest|shortness of breath|difficulty breathing|can't breathe|"
    r"cannot breathe|not breathing|unconscious|fainted|fainting|seizure|convulsion|"
    r"severe bleeding|vomiting blood|coughing up blood|stroke|face drooping|slurred speech|"
    r"suicid(e|al)|self[- ]harm|overdose|anaphylaxis|throat swelling|blue lips"
    r")\b",
    re.IGNORECASE,
)

_CONSULT_KEYWORDS_RE = re.compile(
    r"\b("
    r"consult a doctor|see a doctor|visit a doctor|seek medical|"
    r"medical attention|healthcare provider|pediatrician|urgent care"
    r")\b",
    re.IGNORECASE,
)


def _derive_title(text: str) -> str:
    cleaned = " ".join(text.strip().split())
    if len(cleaned) <= 56:
        return cleaned
    return cleaned[:53].rstrip() + "..."


def _extract_urgency(user_text: str, ai_text: str) -> tuple[str, UrgencyLevel]:
    """Strip any [URGENCY: ...] tag from AI text and classify clinical urgency safely."""
    tagged_level: UrgencyLevel | None = None
    match = _URGENCY_TAG_RE.search(ai_text)
    if match:
        tagged_level = match.group(1).lower()  # type: ignore[assignment]
        cleaned_reply = _URGENCY_TAG_RE.sub("", ai_text).strip()
    else:
        cleaned_reply = ai_text.strip()

    if _EMERGENCY_KEYWORDS_RE.search(user_text):
        return cleaned_reply, "emergency"

    if tagged_level in {"routine", "consult_doctor", "emergency"}:
        return cleaned_reply, tagged_level

    if _CONSULT_KEYWORDS_RE.search(cleaned_reply):
        return cleaned_reply, "consult_doctor"
    return cleaned_reply, "routine"


def _build_member_prompt_block(profile: CareProfile) -> str:
    """Format strictly non-PII clinical facts for the AI prompt (never name/email/phone)."""
    age = compute_age_years(profile.date_of_birth)
    lines = [
        f"- Subject: Family member ({profile.relationship_label})",
        f"- Age: {f'{age} years' if age is not None else 'Not specified'}",
        f"- Gender: {profile.gender or 'Not specified'}",
        f"- Blood group: {profile.blood_group or 'Not specified'}",
        f"- Known allergies: {profile.allergies_summary or 'None listed'}",
        f"- Chronic conditions / serious diseases: {profile.chronic_conditions or 'None listed'}",
    ]
    return "\n".join(lines)


def _build_cross_session_history_block(
    past_sessions: list[ChatSession],
    past_messages_map: dict[uuid.UUID, list[ChatMessage]],
) -> str:
    """Summarize recent prior conversations so follow-ups days later have continuity."""
    if not past_sessions:
        return ""

    now = utcnow()
    lines: list[str] = []
    for sess in past_sessions[:5]:
        msgs = past_messages_map.get(sess.id) or []
        if not msgs:
            continue
        days_ago = max((now.date() - ensure_utc(sess.updated_at).date()).days, 0)
        when_label = (
            "today"
            if days_ago == 0
            else ("1 day ago" if days_ago == 1 else f"{days_ago} days ago")
        )
        date_str = ensure_utc(sess.updated_at).strftime("%Y-%m-%d")
        first_user = next((m.content for m in msgs if m.role == "user"), "")
        last_assistant = next((m.content for m in reversed(msgs) if m.role == "assistant"), "")
        user_snippet = " ".join(first_user.split())[:160]
        ai_snippet = " ".join(last_assistant.split())[:200]
        lines.append(
            f"- [{date_str} ({when_label}) — \"{sess.title}\"] "
            f"User asked: {user_snippet} | Key guidance: {ai_snippet}"
        )

    return "\n".join(lines)


def _build_system_prompt(
    *,
    profile: CareProfile | None,
    past_summary_block: str,
    language: str = "English",
) -> str:
    clean_lang = (language or "English").strip() or "English"
    parts = [
        (
            "You are CareBuddy AI, a compassionate, knowledgeable everyday health assistant.\n"
            "Your role:\n"
            "1. Answer any daily health questions clearly: symptom explanations, possible common "
            "causes (never claim a definitive diagnosis), whether and when to consult a doctor, "
            "medicine uses/side-effects/precautions, preventive care, child/elderly wellness, "
            "and general health guidance.\n"
            "2. Structure symptom answers clearly with bullet points: Possible Causes, Self-Care "
            "Tips, When to See a Doctor, and Warning Signs (Red Flags).\n"
            "3. For medicine questions, explain what the medicine is commonly used for, general "
            "safety precautions, common side effects, and remind the user to confirm exact dosing "
            "with a doctor or pharmacist—especially check the member's allergies or conditions.\n"
            "4. If symptoms sound life-threatening (chest pain, breathing difficulty, sudden "
            "weakness/slurred speech, severe bleeding, unconsciousness, severe allergic reaction, "
            "or self-harm), urge immediate emergency medical care (108 / 112 in India or nearest "
            "emergency hospital).\n"
            "5. Ask 1-2 short helpful clarifying follow-up questions when needed.\n"
            "6. Always keep a supportive, plain-language tone suitable for families.\n"
            f"7. Preferred Response Language: Respond clearly in {clean_lang} using simple, "
            "natural everyday wording (if the user explicitly writes in a different language or "
            "script, match their preference clearly).\n"
            "8. At the very end of every reply, append exactly one English tag on a new line:\n"
            "[URGENCY: routine] or [URGENCY: consult_doctor] or [URGENCY: emergency]"
        )
    ]

    if profile is not None:
        parts.append(
            "\nSelected Family Member Clinical Context (non-identifying; use this to tailor "
            "safety warnings, allergies, and age-appropriate advice):\n"
            + _build_member_prompt_block(profile)
        )
    else:
        parts.append(
            "\nSelected Context: General health query (no specific family member selected)."
        )

    if past_summary_block:
        parts.append(
            "\nRecent Past Health Consultations (use this if the user asks a follow-up about "
            "symptoms or medicines discussed days ago):\n" + past_summary_block
        )

    return "\n".join(parts)


class ChatService:
    """Orchestrates persistent multi-turn AI health consultations."""

    def __init__(self, db: AsyncSession, settings: Settings) -> None:
        self.db = db
        self.settings = settings
        self.chat_repo = ChatRepository(db)
        self.family_repo = FamilyRepository(db)
        self.gemini = GeminiChatClient(settings)

    def get_status(self) -> ChatStatusResponse:
        return ChatStatusResponse(
            configured=bool(self.settings.GEMINI_API_KEY.strip()),
            provider="google_gemini",
            model=(self.settings.GEMINI_MODEL or "gemini-3.5-flash-lite").strip(),
        )

    async def _resolve_accessible_profile(
        self,
        user: User,
        profile_id: uuid.UUID | None,
    ) -> CareProfile | None:
        if profile_id is None:
            return None
        found = await self.family_repo.get_profile_with_membership(profile_id, user.id)
        if found is None:
            raise AppException(
                code="PROFILE_NOT_FOUND",
                message="Selected family member profile not found.",
                status_code=404,
            )
        return found[0]

    def _to_member_context(self, profile: CareProfile | None) -> ChatMemberContextSummary | None:
        if profile is None:
            return None
        return ChatMemberContextSummary(
            id=profile.id,
            display_name=profile.full_name,
            relationship_label=profile.relationship_label,
            age_years=compute_age_years(profile.date_of_birth),
            gender=profile.gender,
            blood_group=profile.blood_group,
            allergies_summary=profile.allergies_summary,
            chronic_conditions=profile.chronic_conditions,
        )

    def _to_session_summary(
        self,
        session: ChatSession,
        profile_map: dict[uuid.UUID, CareProfile],
        msgs_map: dict[uuid.UUID, list[ChatMessage]],
    ) -> ChatSessionSummary:
        msgs = msgs_map.get(session.id) or []
        profile = profile_map.get(session.profile_id) if session.profile_id else None
        last_preview = None
        if msgs:
            last_preview = " ".join(msgs[-1].content.split())[:90]
        return ChatSessionSummary(
            id=session.id,
            profile_id=session.profile_id,
            member_name=profile.full_name if profile else None,
            title=session.title,
            message_count=len(msgs),
            last_message_preview=last_preview,
            created_at=session.created_at,
            updated_at=session.updated_at,
        )

    async def list_sessions(self, user: User) -> list[ChatSessionSummary]:
        sessions = await self.chat_repo.list_sessions(user.id)
        profiles = await self.family_repo.list_accessible_profiles(user.id)
        profile_map = {p.id: p for p in profiles}

        msgs = await self.chat_repo.list_recent_messages_for_sessions([s.id for s in sessions])
        msgs_map: dict[uuid.UUID, list[ChatMessage]] = {}
        for m in msgs:
            msgs_map.setdefault(m.session_id, []).append(m)

        return [self._to_session_summary(s, profile_map, msgs_map) for s in sessions]

    async def create_session(
        self,
        user: User,
        payload: ChatSessionCreatePayload,
    ) -> ChatSessionSummary:
        membership = await self.family_repo.ensure_primary_family(user)
        profile = await self._resolve_accessible_profile(user, payload.profile_id)

        title = (payload.title or "").strip() or (
            f"Consultation: {profile.full_name}" if profile else "New Health Consultation"
        )
        session = await self.chat_repo.create_session(
            user_id=user.id,
            family_id=membership.family_id,
            profile_id=profile.id if profile else None,
            title=title,
        )
        await self.db.commit()
        await self.db.refresh(session)

        profile_map = {profile.id: profile} if profile else {}
        return self._to_session_summary(session, profile_map, {})

    async def update_session(
        self,
        user: User,
        session_id: uuid.UUID,
        payload: ChatSessionUpdatePayload,
    ) -> ChatSessionSummary:
        session = await self.chat_repo.get_session_for_user(session_id, user.id)
        if session is None:
            raise AppException(
                code="CHAT_SESSION_NOT_FOUND",
                message="Chat conversation not found.",
                status_code=404,
            )

        updates = payload.model_dump(exclude_unset=True)
        if "profile_id" in updates:
            profile = await self._resolve_accessible_profile(user, updates["profile_id"])
            session.profile_id = profile.id if profile else None
        if "title" in updates and updates["title"]:
            session.title = updates["title"].strip()

        await self.chat_repo.touch_session(session)
        await self.db.commit()
        await self.db.refresh(session)

        profiles = await self.family_repo.list_accessible_profiles(user.id)
        profile_map = {p.id: p for p in profiles}
        msgs = await self.chat_repo.list_messages(session.id)
        return self._to_session_summary(session, profile_map, {session.id: msgs})

    async def get_session_messages(
        self,
        user: User,
        session_id: uuid.UUID,
    ) -> ChatSessionMessagesResponse:
        session = await self.chat_repo.get_session_for_user(session_id, user.id)
        if session is None:
            raise AppException(
                code="CHAT_SESSION_NOT_FOUND",
                message="Chat conversation not found.",
                status_code=404,
            )

        profile = await self._resolve_accessible_profile(user, session.profile_id)
        msgs = await self.chat_repo.list_messages(session.id)
        profile_map = {profile.id: profile} if profile else {}
        summary = self._to_session_summary(session, profile_map, {session.id: msgs})

        return ChatSessionMessagesResponse(
            session=summary,
            member_context=self._to_member_context(profile),
            messages=[ChatMessageDetail.model_validate(m) for m in msgs],
        )

    async def delete_session(self, user: User, session_id: uuid.UUID) -> None:
        session = await self.chat_repo.get_session_for_user(session_id, user.id)
        if session is None:
            raise AppException(
                code="CHAT_SESSION_NOT_FOUND",
                message="Chat conversation not found.",
                status_code=404,
            )
        await self.chat_repo.delete_session(session)
        await self.db.commit()

    async def send_message(
        self,
        user: User,
        session_id: uuid.UUID,
        raw_content: str,
        *,
        language: str = "English",
    ) -> ChatReplyResponse:
        session = await self.chat_repo.get_session_for_user(session_id, user.id)
        if session is None:
            raise AppException(
                code="CHAT_SESSION_NOT_FOUND",
                message="Chat conversation not found.",
                status_code=404,
            )

        content = raw_content.strip()
        if not content:
            raise AppException(
                code="INVALID_MESSAGE",
                message="Please enter a health question.",
                status_code=422,
            )

        profile = await self._resolve_accessible_profile(user, session.profile_id)
        existing_msgs = await self.chat_repo.list_messages(session.id, limit=50)

        # Gather recent other sessions (within last 30 days) for cross-session continuity.
        cutoff = utcnow() - timedelta(days=30)
        all_sessions = await self.chat_repo.list_sessions(user.id, limit=15)
        other_sessions = [
            s
            for s in all_sessions
            if s.id != session.id
            and ensure_utc(s.updated_at) >= cutoff
            and (session.profile_id is None or s.profile_id in {session.profile_id, None})
        ]
        # Prioritize matching profile_id first when a member is selected.
        if session.profile_id is not None:
            other_sessions.sort(
                key=lambda s: (0 if s.profile_id == session.profile_id else 1),
            )
        other_sessions = other_sessions[:5]
        other_msgs = await self.chat_repo.list_recent_messages_for_sessions(
            [s.id for s in other_sessions]
        )
        other_msgs_map: dict[uuid.UUID, list[ChatMessage]] = {}
        for m in other_msgs:
            other_msgs_map.setdefault(m.session_id, []).append(m)

        past_block = _build_cross_session_history_block(other_sessions, other_msgs_map)
        system_prompt = _build_system_prompt(
            profile=profile,
            past_summary_block=past_block,
            language=language,
        )

        turns = [{"role": m.role, "content": m.content} for m in existing_msgs[-24:]]
        turns.append({"role": "user", "content": content})

        raw_reply, model_used = await self.gemini.generate_reply(
            system_prompt=system_prompt,
            turns=turns,
        )
        cleaned_reply, urgency_level = _extract_urgency(content, raw_reply)

        user_urgency = "emergency" if _EMERGENCY_KEYWORDS_RE.search(content) else "routine"
        user_msg = await self.chat_repo.create_message(
            session_id=session.id,
            role="user",
            content=content,
            urgency_level=user_urgency,
        )
        assistant_msg = await self.chat_repo.create_message(
            session_id=session.id,
            role="assistant",
            content=cleaned_reply,
            urgency_level=urgency_level,
            model_name=model_used,
        )

        is_default_title = session.title == "New Health Consultation" or session.title.startswith(
            "Consultation: "
        )
        new_title = _derive_title(content) if not existing_msgs and is_default_title else None
        await self.chat_repo.touch_session(session, title=new_title)
        await self.db.commit()
        await self.db.refresh(session)
        await self.db.refresh(user_msg)
        await self.db.refresh(assistant_msg)

        profile_map = {profile.id: profile} if profile else {}
        all_msgs = [*existing_msgs, user_msg, assistant_msg]
        summary = self._to_session_summary(session, profile_map, {session.id: all_msgs})

        return ChatReplyResponse(
            session=summary,
            user_message=ChatMessageDetail.model_validate(user_msg),
            assistant_message=ChatMessageDetail.model_validate(assistant_msg),
            suggest_nearby_hospitals=urgency_level in {"emergency", "consult_doctor"},
        )
