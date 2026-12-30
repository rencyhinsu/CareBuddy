"""Pytest fixtures for isolated async FastAPI and database testing."""

from collections.abc import AsyncGenerator
from unittest.mock import AsyncMock

import pytest
from httpx import ASGITransport, AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine

from app.api.deps import limiter
from app.core.config import Settings, get_settings
from app.core.database import get_db
from app.integrations.notification_provider import OtpNotificationProvider
from app.main import create_app
from app.models import Base


@pytest.fixture
def test_settings() -> Settings:
    return Settings(
        ENVIRONMENT="development",
        DEBUG=False,
        SECRET_KEY="test-secret-key-at-least-32-bytes-long",
        DATABASE_URL="sqlite+aiosqlite:///:memory:",
        OTP_RESEND_COOLDOWN_SECONDS=60,
        OTP_MAX_ATTEMPTS=3,
        EMAIL_CHECK_DELIVERABILITY=False,
        GEMINI_API_KEY="",
    )


@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    engine = create_async_engine("sqlite+aiosqlite:///:memory:", echo=False)
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)

    session_factory = async_sessionmaker(engine, class_=AsyncSession, expire_on_commit=False)
    async with session_factory() as session:
        yield session

    await engine.dispose()


@pytest.fixture
def captured_otps(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, str]]:
    sent: list[dict[str, str]] = []

    async def fake_send_otp(channel: str, identifier: str, otp_code: str) -> str:
        sent.append({"channel": channel, "identifier": identifier, "otp_code": otp_code})
        return "sent"

    monkeypatch.setattr(OtpNotificationProvider, "send_otp", AsyncMock(side_effect=fake_send_otp))
    return sent


@pytest.fixture
def captured_emails(monkeypatch: pytest.MonkeyPatch) -> list[dict[str, str]]:
    sent: list[dict[str, str]] = []

    async def fake_dispatch(
        self,
        recipient: str,
        subject: str,
        body: str,
        fail_if_unconfigured: bool = True,
    ) -> str:
        sent.append({"recipient": recipient, "subject": subject, "body": body})
        return "sent"

    monkeypatch.setattr(OtpNotificationProvider, "_dispatch_email", fake_dispatch)
    return sent


@pytest.fixture
async def client(
    db_session: AsyncSession,
    test_settings: Settings,
    captured_otps: list[dict[str, str]],
    captured_emails: list[dict[str, str]],
) -> AsyncGenerator[AsyncClient, None]:
    limiter.reset()
    app = create_app(test_settings)

    async def override_get_db() -> AsyncGenerator[AsyncSession, None]:
        yield db_session

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_settings] = lambda: test_settings

    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://testserver") as async_client:
        yield async_client
