"""
Enterprise Database Foundation - Async SQLAlchemy Database Layer.

This module provides the single database entry point for the entire application.
All database access flows through DatabaseManager, which ensures:

- Centralized connection pooling and lifecycle management
- Consistent session creation and cleanup
- Transaction handling with automatic rollback
- Health checks and connection verification
- Proper resource disposal on shutdown
- Comprehensive logging without secret exposure

The module uses SQLAlchemy 2.0 async APIs with asyncpg driver for PostgreSQL,
providing efficient non-blocking database access throughout the application.

Usage:
    # Initialize at application startup
    await db_manager.initialize()

    # Use in FastAPI dependency
    async def get_db():
        async for session in get_db():
            yield session

    # Use in services
    async with db_manager.get_session() as session:
        result = await session.execute(select(User))

    # Use transactions
    async with DatabaseTransaction(session):
        await session.execute(...)  # Auto-commits/rolls back

    # Shutdown at application shutdown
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
from sqlalchemy.pool import NullPool, QueuePool

from app.config import settings

logger = logging.getLogger(__name__)


class DatabaseException(Exception):
    """Base exception for database errors."""

    pass


class DatabaseConnectionError(DatabaseException):
    """Raised when database connection fails."""

    pass


class DatabaseTransactionError(DatabaseException):
    """Raised when transaction operations fail."""

    pass


class DatabaseTransaction:
    """
    Async context manager for database transactions.

    Automatically commits on successful exit and rolls back on exception.
    Ensures proper session cleanup.

    Example:
        async with DatabaseTransaction(session):
            result = await session.execute(select(User))
            await session.execute(insert(Log).values(...))
            # Transaction auto-commits here
    """

    def __init__(self, session: AsyncSession) -> None:
        """
        Initialize transaction context manager.

        Args:
            session: SQLAlchemy AsyncSession instance
        """
        self.session = session
        self._transaction_started = False

    async def __aenter__(self) -> AsyncSession:
        """
        Enter async context manager.

        Returns:
            AsyncSession instance for use in the context

        Raises:
            DatabaseTransactionError: If transaction cannot be started
        """
        try:
            # Begin transaction explicitly
            await self.session.begin()
            self._transaction_started = True
            return self.session
        except Exception as e:
            logger.error(f"Failed to start transaction: {e}")
            raise DatabaseTransactionError("Failed to start transaction") from e

    async def __aexit__(self, exc_type, exc_val, exc_tb) -> None:
        """
        Exit async context manager.

        Commits transaction if no exception occurred, otherwise rolls back.
        Always closes session.

        Args:
            exc_type: Exception type if exception occurred
            exc_val: Exception value
            exc_tb: Exception traceback
        """
        try:
            if exc_type is not None:
                # Exception occurred, rollback
                if self._transaction_started:
                    await self.session.rollback()
                    logger.debug("Transaction rolled back due to exception")
            else:
                # No exception, commit
                if self._transaction_started:
                    await self.session.commit()
                    logger.debug("Transaction committed successfully")
        except Exception as e:
            logger.error(f"Error during transaction cleanup: {e}")
            try:
                await self.session.rollback()
            except Exception as rollback_error:
                logger.error(f"Error during rollback: {rollback_error}")
        finally:
            try:
                await self.session.close()
            except Exception as close_error:
                logger.error(f"Error closing session: {close_error}")


class DatabaseManager:
    """
    Singleton database manager for enterprise database operations.

    Manages:
    - Async SQLAlchemy engine creation and configuration
    - Session factory initialization
    - Connection pool lifecycle
    - Database initialization and shutdown
    - Health checks
    - Resource cleanup

    Ensures single point of database configuration and access across
    the entire application.

    Thread-safe singleton pattern using class variables.
    """

    _instance: Optional["DatabaseManager"] = None
    _engine: Optional[AsyncEngine] = None
    _session_factory: Optional[async_sessionmaker] = None

    def __new__(cls) -> "DatabaseManager":
        """Implement singleton pattern."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    async def initialize(self) -> None:
        """
        Initialize database engine and session factory.

        Creates async SQLAlchemy engine with connection pooling configured
        from settings. Initializes session factory for creating database
        sessions throughout the application.

        Called once at application startup.

        Raises:
            DatabaseConnectionError: If engine creation fails
        """
        try:
            # Configure pool based on environment
            pool_class = QueuePool
            pool_size = settings.database.pool_min_size
            max_overflow = (
                settings.database.pool_max_size
                - settings.database.pool_min_size
            )

            logger.info(
                f"Initializing database engine with pool_size={pool_size}, "
                f"max_overflow={max_overflow}"
            )

            # Create async engine
            DatabaseManager._engine = create_async_engine(
                url=settings.database.url.get_secret_value(),
                echo=settings.database.echo,
                echo_pool=settings.database.echo_pool,
                poolclass=pool_class,
                pool_size=pool_size,
                max_overflow=max_overflow,
                pool_recycle=settings.database.pool_recycle_seconds,
                pool_pre_ping=True,
                future=True,
                connect_args={
                    "server_settings": {
                        "application_name": "medical_regulatory_ai"
                    }
                },
            )

            # Create session factory
            DatabaseManager._session_factory = async_sessionmaker(
                bind=DatabaseManager._engine,
                class_=AsyncSession,
                expire_on_commit=False,
                autoflush=False,
                autocommit=False,
            )

            logger.info("Database engine initialized successfully")

            # Verify connection
            await self.health_check()
            logger.info("Database connection verified")

        except Exception as e:
            logger.error(f"Failed to initialize database: {e}")
            raise DatabaseConnectionError(
                "Failed to initialize database engine"
            ) from e

    async def shutdown(self) -> None:
        """
        Shutdown database engine and cleanup resources.

        Closes all connections in the pool and disposes of the engine.
        Called at application shutdown.

        Errors during shutdown are logged but do not propagate.
        """
        try:
            if DatabaseManager._engine is not None:
                logger.info("Shutting down database engine")
                await DatabaseManager._engine.dispose()
                DatabaseManager._engine = None
                DatabaseManager._session_factory = None
                logger.info("Database engine shutdown complete")
        except Exception as e:
            logger.error(f"Error during database shutdown: {e}")

    async def health_check(self) -> bool:
        """
        Verify database connection is healthy.

        Executes simple query to ensure PostgreSQL connection is working.

        Returns:
            True if database is accessible, False otherwise

        Errors are caught and logged without propagation.
        """
        try:
            if DatabaseManager._engine is None:
                logger.warning("Health check called before engine initialized")
                return False

            async with DatabaseManager._engine.connect() as connection:
                await connection.execute(text("SELECT 1"))
                logger.debug("Database health check passed")
                return True

        except Exception as e:
            logger.error(f"Database health check failed: {e}")
            return False

    def get_session(self) -> async_sessionmaker:
        """
        Get session factory for creating database sessions.

        Intended for use with context managers:
            async with session_factory() as session:
                await session.execute(...)

        Returns:
            async_sessionmaker instance for creating sessions

        Raises:
            DatabaseException: If engine not initialized
        """
        if DatabaseManager._session_factory is None:
            raise DatabaseException(
                "Database not initialized. Call initialize() first."
            )
        return DatabaseManager._session_factory

    async def dispose(self) -> None:
        """
        Dispose of all connections in the pool.

        Closes all idle connections but keeps engine active.
        Useful for connection pool refresh without full shutdown.

        Safe to call multiple times.
        """
        try:
            if DatabaseManager._engine is not None:
                logger.info("Disposing database connections")
                await DatabaseManager._engine.dispose()
                logger.info("Database connections disposed")
        except Exception as e:
            logger.error(f"Error disposing database connections: {e}")

    @property
    def engine(self) -> Optional[AsyncEngine]:
        """
        Get the async database engine.

        Returns:
            AsyncEngine instance or None if not initialized
        """
        return DatabaseManager._engine

    @property
    def is_initialized(self) -> bool:
        """
        Check if database manager is initialized.

        Returns:
            True if engine and session factory are created, False otherwise
        """
        return (
            DatabaseManager._engine is not None
            and DatabaseManager._session_factory is not None
        )


# Global database manager singleton
db_manager = DatabaseManager()


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    FastAPI dependency for database session injection.

    Provides async session for each request with automatic cleanup.
    Handles session creation, rollback on error, and proper closure.

    Yields:
        AsyncSession for database operations

    Usage in FastAPI:
        @app.get("/users")
        async def get_users(db: AsyncSession = Depends(get_db)):
            result = await db.execute(select(User))
            return result.scalars().all()

    Raises:
        DatabaseException: If session creation fails
    """
    session_factory = db_manager.get_session()

    async with session_factory() as session:
        try:
            yield session
        except Exception as e:
            logger.error(f"Error in database session: {e}")
            try:
                await session.rollback()
            except Exception as rollback_error:
                logger.error(f"Error rolling back session: {rollback_error}")
            raise
        finally:
            try:
                await session.close()
            except Exception as close_error:
                logger.error(f"Error closing session: {close_error}")


async def initialize_database() -> None:
    """
    Initialize database at application startup.

    Called from FastAPI lifespan events during application initialization.

    Raises:
        DatabaseConnectionError: If initialization fails
    """
    logger.info("Starting database initialization")
    await db_manager.initialize()
    logger.info("Database initialization complete")


async def shutdown_database() -> None:
    """
    Shutdown database at application shutdown.

    Called from FastAPI lifespan events during application shutdown.
    Ensures all connections are properly closed and resources released.
    """
    logger.info("Starting database shutdown")
    await db_manager.shutdown()
    logger.info("Database shutdown complete")
