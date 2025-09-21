"""Database session management with async SQLAlchemy."""

from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from typing import AsyncGenerator
from ..core.config import settings
import logging

logger = logging.getLogger(__name__)


class DatabaseManager:
    """Manages database connections and sessions."""

    def __init__(self):
        # Engine configuration based on database type
        engine_kwargs = {
            "echo": settings.debug,  # Log SQL queries in debug mode
            "pool_pre_ping": True,
            "pool_recycle": 3600,  # Recycle connections every hour
        }

        # SQLite-specific configuration
        if settings.database_url.startswith("sqlite"):
            from sqlalchemy.pool import StaticPool

            engine_kwargs.update(
                {
                    "poolclass": StaticPool,
                    "connect_args": {"check_same_thread": False, "timeout": 20},
                }
            )

        self.engine = create_async_engine(settings.database_url, **engine_kwargs)

        self.async_session_maker = async_sessionmaker(
            self.engine, class_=AsyncSession, expire_on_commit=False
        )

    async def get_session(self) -> AsyncGenerator[AsyncSession, None]:
        """Get database session with automatic cleanup."""
        async with self.async_session_maker() as session:
            try:
                yield session
                await session.commit()
            except Exception as e:
                await session.rollback()
                logger.error(f"Database session error: {e}")
                raise
            finally:
                await session.close()

    async def create_tables(self):
        """Create all database tables."""
        from ..database.base import Base

        # Import models to ensure they're registered with Base metadata
        from ..database.models import task  # noqa: F401
        from ..database.models import user  # noqa: F401
        from ..database.models import category  # noqa: F401
        from ..database.models import department  # noqa: F401
        from ..database.models import organization  # noqa: F401
        from ..database.models import project  # noqa: F401
        from ..database.models import werkgroep  # noqa: F401

        async with self.engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
            logger.info("✅ Database tables created")

    async def close(self):
        """Close database engine."""
        await self.engine.dispose()
        logger.info("Database engine closed")


# Global database manager instance
db_manager = DatabaseManager()


# Dependency for FastAPI
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Database dependency for FastAPI endpoints."""
    async for session in db_manager.get_session():
        yield session
