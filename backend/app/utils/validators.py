"""Identifier normalization and masking helpers for Email and SMS OTP."""

import re
from typing import Literal

from email_validator import EmailNotValidError, validate_email

from app.core.exceptions import AppException

_PHONE_CLEAN_RE = re.compile(r"[\s\-().]+")
_E164_RE = re.compile(r"^\+[1-9]\d{7,14}$")
_IN_10_DIGIT_RE = re.compile(r"^[6-9]\d{9}$")
_IN_0_PREFIX_RE = re.compile(r"^0([6-9]\d{9})$")
_IN_91_PREFIX_RE = re.compile(r"^91([6-9]\d{9})$")


def normalize_identifier(channel: Literal["email", "sms"], raw_identifier: str) -> str:
    """Validate and normalize an email address or E.164 phone number."""
    cleaned = raw_identifier.strip()
    if channel == "email":
        try:
            result = validate_email(cleaned, check_deliverability=False)
            return result.normalized.lower()
        except EmailNotValidError as exc:
            raise AppException(
                code="INVALID_EMAIL",
                message="Please enter a valid email address.",
                status_code=422,
            ) from exc

    normalized_phone = _PHONE_CLEAN_RE.sub("", cleaned)
    if _IN_10_DIGIT_RE.match(normalized_phone):
        normalized_phone = f"+91{normalized_phone}"
    elif match := _IN_0_PREFIX_RE.match(normalized_phone):
        normalized_phone = f"+91{match.group(1)}"
    elif match := _IN_91_PREFIX_RE.match(normalized_phone):
        normalized_phone = f"+91{match.group(1)}"
    if not _E164_RE.match(normalized_phone):
        raise AppException(
            code="INVALID_PHONE",
            message="Please enter a valid phone number with country code (e.g., +91 98765 43210).",
            status_code=422,
        )
    return normalized_phone


def mask_identifier(channel: Literal["email", "sms"], identifier: str) -> str:
    """Return a privacy-safe masked representation of an email or phone number."""
    if channel == "email":
        local, _, domain = identifier.partition("@")
        prefix = local[:2] if len(local) > 2 else local[:1]
        return f"{prefix}***@{domain}"

    if len(identifier) <= 6:
        return "***"
    return f"{identifier[:3]}{'*' * (len(identifier) - 7)}{identifier[-4:]}"
