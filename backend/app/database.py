"""Database initialization and session management with pgvector support.

Provides:
- Base: SQLAlchemy declarative base for models
- init_db / close_db: lifecycle hooks for the async engine
- get_db: FastAPI dependency that yields an AsyncSession per request
- VectorStore model mixin for pgvector columns
"""
from typing import AsyncGenerator, Optional

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import text

from app.config import settings

# ── SQLAlchemy Declarative Base ──

class Base(DeclarativeBase):
    pass


# ── Async Engine & Session Factory ──

_engine = None
_session_factory: Optional[async_sessionmaker[AsyncSession]] = None


async def init_db() -> None:
    """Create the async engine and session factory.

    Also creates all tables defined by models that subclass Base,
    and ensures pgvector extension is installed.
    Call this once during application startup (lifespan).
    """
    global _engine, _session_factory

    if _engine is not None:
        return  # already initialised

    _engine = create_async_engine(
        settings.database_url,
        echo=settings.debug,
        pool_size=5,
        max_overflow=10,
        pool_pre_ping=True,
    )

    _session_factory = async_sessionmaker(
        bind=_engine,
        class_=AsyncSession,
        expire_on_commit=False,
    )

    # Create all tables that don't exist yet
    async with _engine.begin() as conn:
        # Enable pgvector extension
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS vector"))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS \"uuid-ossp\""))
        await conn.execute(text("CREATE EXTENSION IF NOT EXISTS \"pgcrypto\""))
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """Dispose of the async engine.

    Call this once during application shutdown.
    """
    global _engine, _session_factory
    if _engine is not None:
        await _engine.dispose()
        _engine = None
        _session_factory = None


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """FastAPI dependency that provides an async database session.

    Yields an AsyncSession and ensures it is closed (rolled back /
    returned to the pool) after the request finishes.
    """
    if _session_factory is None:
        await init_db()

    async with _session_factory() as session:  # type: ignore[arg-type]
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()
