"""Email syntax, DNS MX deliverability, and optional mailbox verification."""

import asyncio
import logging

import httpx
from email_validator import EmailNotValidError, validate_email

from app.core.config import Settings
from app.core.exceptions import AppException

logger = logging.getLogger(__name__)


async def verify_email_exists(raw_email: str, settings: Settings) -> tuple[str, dict[str, bool]]:
    """Validate email syntax, DNS MX deliverability, and optional mailbox API."""
    cleaned = raw_email.strip()

    try:
        syntax_result = validate_email(cleaned, check_deliverability=False)
        normalized = syntax_result.normalized.lower()
    except EmailNotValidError as exc:
        raise AppException(
            code="INVALID_EMAIL",
            message="Please enter a valid email address.",
            status_code=422,
        ) from exc

    mx_checked = False
    if settings.EMAIL_CHECK_DELIVERABILITY:
        try:
            mx_result = await asyncio.to_thread(
                validate_email,
                normalized,
                check_deliverability=True,
            )
            normalized = mx_result.normalized.lower()
            mx_checked = True
        except EmailNotValidError as exc:
            raise AppException(
                code="EMAIL_NOT_FOUND",
                message=(
                    f"This email address could not be verified ({exc}). "
                    "Please enter a real, active email address."
                ),
                status_code=422,
            ) from exc

    if settings.EMAIL_VERIFY_API_URL and settings.EMAIL_VERIFY_API_KEY:
        await _verify_via_external_api(normalized, settings)

    return normalized, {
        "syntax_valid": True,
        "mx_checked": mx_checked,
        "deliverable": True,
    }


async def _verify_via_external_api(email: str, settings: Settings) -> None:
    """Optional external mailbox existence check (e.g., AbstractAPI, Kickbox, ZeroBounce)."""
    try:
        async with httpx.AsyncClient(timeout=8.0) as client:
            response = await client.get(
                settings.EMAIL_VERIFY_API_URL,
                params={"api_key": settings.EMAIL_VERIFY_API_KEY, "email": email},
            )
        if response.status_code >= 400:
            logger.warning("Email verification API returned HTTP %s", response.status_code)
            return

        data = response.json()
        deliverability = str(data.get("deliverability", "")).upper()
        result_status = str(data.get("result", "")).lower()
        smtp_valid = data.get("is_smtp_valid", {})
        if isinstance(smtp_valid, dict):
            smtp_ok = smtp_valid.get("value", True)
        else:
            smtp_ok = True

        if (
            deliverability == "UNDELIVERABLE"
            or result_status in {"undeliverable", "invalid"}
            or smtp_ok is False
        ):
            raise AppException(
                code="EMAIL_NOT_FOUND",
                message="This email mailbox does not appear to exist. Please check for typos.",
                status_code=422,
            )
    except AppException:
        raise
    except httpx.HTTPError as exc:
        logger.warning("Email verification API unreachable: %s", exc)
