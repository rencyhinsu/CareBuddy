"""Unit tests for security helpers and identifier normalization."""

import pytest

from app.core.config import Settings
from app.core.database import _prepare_database_url
from app.core.exceptions import AppException
from app.core.security import (
    create_access_token,
    decode_access_token,
    generate_otp_code,
    hash_otp,
    hash_password,
    verify_otp_hash,
    verify_password,
)
from app.utils.validators import mask_identifier, normalize_identifier


def test_otp_generation_and_verification():
    secret = "unit-test-secret-key-minimum-length"
    code = generate_otp_code(6)
    assert len(code) == 6
    assert code.isdigit()

    digest = hash_otp("user@example.com", code, secret)
    assert verify_otp_hash("user@example.com", code, digest, secret)
    assert not verify_otp_hash("user@example.com", "000000", digest, secret)
    assert not verify_otp_hash("other@example.com", code, digest, secret)


def test_jwt_roundtrip():
    settings = Settings(SECRET_KEY="unit-test-secret-key-minimum-length")
    token = create_access_token("user-123", settings)
    decoded = decode_access_token(token, settings)
    assert decoded["sub"] == "user-123"
    assert decoded["type"] == "access"


def test_identifier_normalization_and_masking():
    assert normalize_identifier("email", "  Alice@Example.COM ") == "alice@example.com"
    assert normalize_identifier("sms", "+1 (415) 555-2671") == "+14155552671"
    assert normalize_identifier("sms", "9876543210") == "+919876543210"
    assert mask_identifier("email", "alice@example.com") == "al***@example.com"
    assert mask_identifier("sms", "+14155552671") == "+14*****2671"

    with pytest.raises(AppException):
        normalize_identifier("email", "not-an-email")

    with pytest.raises(AppException):
        normalize_identifier("sms", "12345")


def test_password_hashing_and_verification():
    hashed = hash_password("CareBuddy123")
    assert hashed.startswith("pbkdf2_sha256$")
    assert verify_password("CareBuddy123", hashed)
    assert not verify_password("WrongPass", hashed)
    assert not verify_password("CareBuddy123", None)


def test_supabase_database_url_preparation():
    url, args = _prepare_database_url(
        "postgresql://postgres.ref:pw@aws-0-ap-south-1.pooler.supabase.com:6543/postgres?sslmode=require"
    )
    assert url.startswith("postgresql+asyncpg://")
    assert "sslmode=" not in url
    assert args["ssl"] == "require"
    assert args["statement_cache_size"] == 0
