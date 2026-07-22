"""
Enterprise Database Foundation - Async SQLAlchemy Layer.

This module provides the centralized database access layer for the Medical
Regulatory AI Platform using SQLAlchemy 2.x with asyncpg driver for PostgreSQL.

All database operations flow through this module, ensuring:
- Consistent connection management
- Proper session creation and cleanup
- Transaction handling with automatic rollback
- Health checks and connection verification
- Comprehensive enterprise logging
- Type safety throughout

Typical usage:
    # Startup
    db_manager = DatabaseManager()
    await db_manager.startup()

    # FastAPI dependency
    @app.get("/users")
    async def get_users(db: AsyncSession = Depends(get_db)):
        result = await db.execute(select(User))
        return result.scalars().all()

    # Manual session
    async with db_manager.get_session() as session:
        result = await session.execute(select(User))

    # Transactions
    async with transaction(session):
        await session.execute(insert(Log).values(...))

    # Shutdown
    await db_manager.shutdown()
"""

import logging
from contextlib import asynccontextmanager
from typing import AsyncGenerator, Optional

from sqlalchemy import select, text
from sqlalchemy.ext.asyncio import (
    AsyncEngine,
    AsyncSession,
    create_async_engine,
    async_sessionmaker,
)

from app.config import settings

logger = logging.getLogger(__name__)


class DatabaseException(Exception):
    """Base exception for database-related errors."""

    pass


class DatabaseConnectionError(DatabaseException):
    """Raised when database connection fails."""

    pass


class DatabaseTransactionError(DatabaseException):
    """Raised when transaction operations fail."""

    pass


class DatabaseManager:
    """
    Enterprise database manager for async SQLAlchemy operations.

    Manages:
    - Async engine creation and configuration
    - Session factory initialization
    - Database startup and shutdown
    - Health checks
    - Connection verification

    Implements singleton pattern to ensure single database entry point
    across the entire application.
    """

    def __init__(self) -> None:
        """Initialize DatabaseManager."""
        self.engine: Optional[AsyncEngine] = None
        self.AsyncSessionLocal: Optional[async_sessionmaker] = None

    async def startup(self) -> None:
        """
        Initialize database engine and session factory at application startup.

        Creates async SQLAlchemy engine with configuration from settings.
        Initializes session factory and verifies connection with health check.

        Raises:
            DatabaseConnectionError: If initialization or health check fails
        """
        try:
            logger.info("Initializing database engine")

            # Create async engine with SQLAlchemy 2.x configuration
            self.engine = create_async_engine(
                url=settings.database.url.get_secret_value(),
                echo=False,
                future=True,
                pool_pre_ping=True,
                pool_recycle=3600,
            )

            # Create async session factory
            self.AsyncSessionLocal = async_sessionmaker(
                bind=self.engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
            )

            logger.info("Database engine created successfully")

            # Verify connection
            is_healthy = await self.health_check()
            if not is_healthy:
                raise DatabaseConnectionError("Database health check failed")

            logger.info("Database startup complete")

        except DatabaseConnectionError:
            raise
        except Exception as e:
            logger.error(f"Database startup failed: {e}", exc_info=True)
            raise DatabaseConnectionError(
                f"Failed to initialize database: {str(e)}"
            ) from e

    async def shutdown(self) -> None:
        """
        Shutdown database engine and cleanup resources at application shutdown.

        Closes all connections and disposes of the engine.
        Errors during shutdown are logged but do not propagate.
        """
        try:
            if self.engine is not None:
                logger.info("Shutting down database engine")
                await self.engine.dispose()
                self.engine = None
                self.AsyncSessionLocal = None
                logger.info("Database shutdown complete")
        except Exception as e:
            logger.error(f"Error during database shutdown: {e}", exc_info=True)

    async def health_check(self) -> bool:
        """
        Verify database connection is healthy.

        Executes SELECT 1 to ensure PostgreSQL connection is working.

        Returns:
            True if database is accessible, False otherwise
        """
        try:
            if self.engine is None:
                logger.warning("Health check called before engine initialized")
                return False

            async with self.engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
                logger.debug("Database health check passed")
                return True

        except Exception as e:
            logger.error(f"Database health check failed: {e}", exc_info=True)
            return False

    def get_session(self) -> async_sessionmaker:
        """
        Get async session factory.

        Returns:
            async_sessionmaker instance for creating AsyncSession objects

        Raises:
            DatabaseException: If engine not initialized
        """
        if self.AsyncSessionLocal is None:
            raise DatabaseException(
                "Database not initialized. Call startup() first."
            )
        return self.AsyncSessionLocal


@asynccontextmanager
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency for request-scoped database sessions.

    Provides AsyncSession for each request with automatic cleanup.
    Handles session creation, error handling, and proper closure.

    Yields:
        AsyncSession for database operations

    Raises:
        DatabaseException: If session cannot be created

    Example:
        @app.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(User))
            return result.scalars().all()
    """
    if db_manager.AsyncSessionLocal is None:
        raise DatabaseException("Database not initialized")

    async with db_manager.AsyncSessionLocal() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Error in database session: {e}", exc_info=True)
            await session.rollback()
            raise
        finally:
            await session.close()


@asynccontextmanager
async def transaction(session: AsyncSession) -> AsyncGenerator[AsyncSession, None]:
    """
    Async context manager for database transactions.

    Automatically commits on successful exit and rolls back on exception.
    Session cleanup is handled by the owning dependency.

    Args:
        session: AsyncSession instance to manage (created by caller)

    Yields:
        AsyncSession instance for use in the context

    Raises:
        DatabaseTransactionError: If transaction operations fail

    Example:
        async with transaction(session):
            result = await session.execute(insert(User).values(...))
            await session.execute(insert(Log).values(...))
            # Transaction auto-commits here (session cleanup by dependency)
    """
    try:
        yield session
        await session.commit()
        logger.debug("Transaction committed successfully")
    except Exception as e:
        logger.error(f"Transaction failed, rolling back: {e}", exc_info=True)
        await session.rollback()
        raise DatabaseTransactionError(f"Transaction failed: {str(e)}") from e


# Global database manager instance
db_manager = DatabaseManager()


async def initialize_database() -> None:
    """
    Initialize database at application startup.

    Called from FastAPI lifespan events during application initialization.

    Raises:
        DatabaseConnectionError: If initialization fails
    """
    logger.info("Starting database initialization")
    await db_manager.startup()
    logger.info("Database initialization complete")


async def shutdown_database() -> None:
    """
    Shutdown database at application shutdown.

    Called from FastAPI lifespan events during application shutdown.
    Ensures all connections are properly closed.
    """
    logger.info("Starting database shutdown")
    await db_manager.shutdown()
    logger.info("Database shutdown complete")
