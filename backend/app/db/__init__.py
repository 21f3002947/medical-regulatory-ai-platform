"""
Database package - Enterprise async SQLAlchemy foundation.

This package provides the single database entry point for the entire application:

- DatabaseManager: Singleton for engine and session lifecycle
- DatabaseTransaction: Async context manager for transactions
- get_db(): FastAPI dependency for request-scoped sessions
- initialize_database(): Startup initialization
- shutdown_database(): Shutdown cleanup

All database access flows through this module, ensuring:
- Consistent connection pooling
- Proper session lifecycle
- Transaction handling
- Resource cleanup
- Health checks
- Comprehensive logging

Usage:
    from app.db import db_manager, get_db, DatabaseTransaction

    # Startup
    await initialize_database()

    # In FastAPI
    @app.get("/")
    async def endpoint(db: AsyncSession = Depends(get_db)):
        async with DatabaseTransaction(db):
            result = await db.execute(select(User))

    # Shutdown
    await shutdown_database()
"""

from app.db.database import (
    DatabaseManager,
    DatabaseException,
    DatabaseConnectionError,
    DatabaseTransaction,
    DatabaseTransactionError,
    db_manager,
    get_db,
    initialize_database,
    shutdown_database,
)

__all__ = [
    "DatabaseManager",
    "DatabaseException",
    "DatabaseConnectionError",
    "DatabaseTransaction",
    "DatabaseTransactionError",
    "db_manager",
    "get_db",
    "initialize_database",
    "shutdown_database",
]
