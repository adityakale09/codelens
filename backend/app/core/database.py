"""
CodeLens - Database Configuration
Async SQLAlchemy 2.0 setup with PostgreSQL + pgvector support.
"""

from typing import AsyncGenerator

from sqlalchemy.ext.asyncio import (
    AsyncSession,
    async_sessionmaker,
    create_async_engine,
)
from sqlalchemy.orm import DeclarativeBase

from app.core.config import settings


class Base(DeclarativeBase):
    """Base declarative class for all ORM models.

    All models inherit from this. SQLAlchemy 2.0 uses DeclarativeBase
    instead of the older declarative_base() function.
    """
    pass


# ---------------------------------------------------------------------------
# Engine
# ---------------------------------------------------------------------------
# pool_pre_ping=True: verifies connections before checking out from pool.
# This prevents "connection closed" errors after idle periods.
engine = create_async_engine(
    settings.database_url,
    echo=settings.db_echo,          # SQL logging toggle
    pool_pre_ping=True,             # Health-check connections
    pool_size=10,                   # Default connection pool size
    max_overflow=20,                # Extra connections under load
    future=True,                    # SQLAlchemy 2.0 behaviour
)

# ---------------------------------------------------------------------------
# Session Factory
# ---------------------------------------------------------------------------
# expire_on_commit=False: keeps objects usable after session commit.
# Essential for FastAPI patterns where we commit then return the object.
AsyncSessionLocal = async_sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False,
    autoflush=False,
    autocommit=False,
)


# ---------------------------------------------------------------------------
# Dependency
# ---------------------------------------------------------------------------
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Yield an async database session for FastAPI dependency injection.

    Usage:
        @router.get("/items")
        async def list_items(db: AsyncSession = Depends(get_db)):
            ...
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
            await session.commit()
        except Exception:
            await session.rollback()
            raise
        finally:
            await session.close()


# ---------------------------------------------------------------------------
# Lifecycle helpers
# ---------------------------------------------------------------------------
async def init_db() -> None:
    """Create all tables (dev convenience only).

    In production, use Alembic migrations. This is useful for tests
    and local development bootstrapping.
    """
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)


async def close_db() -> None:
    """Dispose the engine and close all pooled connections.

    Call this on application shutdown to release resources cleanly.
    """
    await engine.dispose()


# Import all ORM models so SQLAlchemy can resolve inter-model relationships
# before the first query or metadata creation.
import app.models  # noqa: E402,F401
