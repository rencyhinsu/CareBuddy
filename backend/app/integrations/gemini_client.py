"""Google Gemini REST API client for CareBuddy AI Health Chatbot."""

import logging

import httpx

from app.core.config import Settings
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)

_FALLBACK_MODELS = (
    "gemini-3.5-flash-lite",
    "gemini-3-flash-preview",
    "gemini-3.1-flash-lite-preview",
)


class GeminiChatClient:
    """Async wrapper over Google Gemini v1beta generateContent REST API."""

    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def generate_reply(
        self,
        *,
        system_prompt: str,
        turns: list[dict[str, str]],
        max_output_tokens: int = 1400,
        response_mime_type: str | None = None,
        timeout_seconds: float = 30.0,
    ) -> tuple[str, str]:
        """Send multi-turn conversation to Gemini and return (reply_text, model_name)."""
        api_key = self.settings.GEMINI_API_KEY.strip()
        primary_model = (self.settings.GEMINI_MODEL or "gemini-3.5-flash-lite").strip()

        if not api_key:
            raise AppException(
                code="AI_NOT_CONFIGURED",
                message=(
                    "Google Gemini API key is not configured. Add GEMINI_API_KEY in "
                    "backend/.env and restart the backend server."
                ),
                status_code=503,
            )

        candidate_models: list[str] = [primary_model]
        for fallback in _FALLBACK_MODELS:
            if fallback not in candidate_models:
                candidate_models.append(fallback)

        contents = [
            {
                "role": "model" if turn["role"] == "assistant" else "user",
                "parts": [{"text": turn["content"]}],
            }
            for turn in turns
        ]

        generation_config: dict[str, object] = {
            "temperature": 0.35,
            "maxOutputTokens": max_output_tokens,
        }
        if response_mime_type:
            generation_config["responseMimeType"] = response_mime_type

        payload = {
            "system_instruction": {"parts": [{"text": system_prompt}]},
            "contents": contents,
            "generationConfig": generation_config,
        }
        headers = {
            "Content-Type": "application/json",
            "x-goog-api-key": api_key,
        }

        response = None
        model_used = primary_model
        data: dict = {}

        async with httpx.AsyncClient(timeout=timeout_seconds) as client:
            for idx, model in enumerate(candidate_models):
                model_used = model
                url = (
                    f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
                )
                try:
                    response = await client.post(url, json=payload, headers=headers)
                except httpx.HTTPError as exc:
                    logger.error("Gemini network error (%s): %s", model, type(exc).__name__)
                    if idx < len(candidate_models) - 1:
                        continue
                    raise AppException(
                        code="AI_UNAVAILABLE",
                        message=(
                            "Unable to reach Google Gemini right now. Please try again shortly."
                        ),
                        status_code=502,
                    ) from exc

                try:
                    data = response.json()
                except ValueError:
                    data = {}

                if response.status_code in {404, 503} and idx < len(candidate_models) - 1:
                    logger.warning(
                        "Gemini model %s returned %s; falling back to next model.",
                        model,
                        response.status_code,
                    )
                    continue
                break

        assert response is not None

        if response.status_code in {401, 403}:
            logger.error("Gemini authentication rejected status=%s", response.status_code)
            raise AppException(
                code="AI_AUTH_ERROR",
                message="Google Gemini rejected the API key. Check GEMINI_API_KEY in backend/.env.",
                status_code=502,
            )

        if response.status_code == 429:
            raise AppException(
                code="AI_RATE_LIMITED",
                message="Gemini API rate limit reached. Please wait a few seconds and try again.",
                status_code=429,
            )

        if response.status_code >= 400:
            err_detail = (data.get("error") or {}).get("message")
            err_msg = str(err_detail or f"HTTP {response.status_code}")
            logger.error("Gemini API error status=%s message=%s", response.status_code, err_msg)
            raise AppException(
                code="AI_UNAVAILABLE",
                message=f"AI service returned an error: {err_msg}",
                status_code=502,
            )

        candidates = data.get("candidates") or []
        if not candidates:
            logger.warning("Gemini returned empty candidates: %s", data)
            raise AppException(
                code="AI_EMPTY_RESPONSE",
                message=(
                    "The AI assistant could not generate a response for that message. "
                    "Please rephrase your health question."
                ),
                status_code=502,
            )

        parts = ((candidates[0].get("content") or {}).get("parts")) or []
        reply_text = "".join(str(part.get("text", "")) for part in parts).strip()
        if not reply_text:
            raise AppException(
                code="AI_EMPTY_RESPONSE",
                message="The AI assistant returned an empty response. Please try again.",
                status_code=502,
            )

        return reply_text, model_used
