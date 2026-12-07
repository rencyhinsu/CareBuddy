"""Async SQLAlchemy database engine and session lifecycle."""

from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import Settings, get_settings


def build_engine(settings: Settings) -> AsyncEngine:
    """Create the async SQLAlchemy engine configured for Supabase PostgreSQL or SQLite."""
    kwargs: dict = {
        "echo": settings.DEBUG and settings.ENVIRONMENT == "development",
        "pool_pre_ping": True,
    }

    if settings.DATABASE_URL.startswith("postgresql+asyncpg"):
        # Disable asyncpg statement cache when connecting via Supabase PgBouncer pooler (port 6543).
        if ":6543/" in settings.DATABASE_URL:
            kwargs["connect_args"] = {"statement_cache_size": 0}
        kwargs["pool_size"] = 10
        kwargs["max_overflow"] = 20

    return create_async_engine(settings.DATABASE_URL, **kwargs)


_settings = get_settings()
engine: AsyncEngine = build_engine(_settings)
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield a scoped async database session per request."""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
