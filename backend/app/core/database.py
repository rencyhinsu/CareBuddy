"""Async SQLAlchemy database engine and session lifecycle."""

from collections.abc import AsyncGenerator
from urllib.parse import parse_qs, urlencode, urlparse, urlunparse

from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)

from app.core.config import Settings, get_settings


def _prepare_database_url(raw_url: str) -> tuple[str, dict]:
    """Normalize PostgreSQL/Supabase URIs for asyncpg and extract SSL settings."""
    url = raw_url.strip()
    connect_args: dict = {}

    if url.startswith("postgresql://"):
        url = url.replace("postgresql://", "postgresql+asyncpg://", 1)
    elif url.startswith("postgres://"):
        url = url.replace("postgres://", "postgresql+asyncpg://", 1)

    if url.startswith("postgresql+asyncpg"):
        parsed = urlparse(url)
        query = parse_qs(parsed.query)
        sslmode = query.pop("sslmode", [None])[0]
        clean_query = urlencode(query, doseq=True)
        url = urlunparse(parsed._replace(query=clean_query))

        is_supabase = "supabase.co" in (parsed.hostname or "") or "supabase.com" in (
            parsed.hostname or ""
        )
        if is_supabase or sslmode in {"require", "verify-ca", "verify-full"}:
            connect_args["ssl"] = "require"

        # Disable asyncpg statement cache when connecting via Supabase PgBouncer pooler (port 6543).
        if parsed.port == 6543:
            connect_args["statement_cache_size"] = 0

    return url, connect_args


def build_engine(settings: Settings) -> AsyncEngine:
    """Create the async SQLAlchemy engine configured for Supabase PostgreSQL or SQLite."""
    db_url, connect_args = _prepare_database_url(settings.DATABASE_URL)
    kwargs: dict = {
        "echo": settings.DEBUG and settings.ENVIRONMENT == "development",
        "pool_pre_ping": True,
    }

    if connect_args:
        kwargs["connect_args"] = connect_args

    if db_url.startswith("postgresql+asyncpg"):
        kwargs["pool_size"] = 10
        kwargs["max_overflow"] = 20

    return create_async_engine(db_url, **kwargs)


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
