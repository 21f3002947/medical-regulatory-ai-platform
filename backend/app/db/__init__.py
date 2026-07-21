"""
Database package - Enterprise async SQLAlchemy foundation.

This package provides the single database entry point for the entire application.

Exports:
- DatabaseManager: Singleton for engine and session lifecycle
- transaction: Async context manager for database transactions
- get_db(): FastAPI dependency for request-scoped sessions
- initialize_database(): Startup initialization
- shutdown_database(): Shutdown cleanup

All database access should flow through this package to ensure:
- Consistent connection pooling
- Proper session lifecycle
- Transaction handling
- Resource cleanup
- Health checks
- Comprehensive logging

Usage:
    from app.db import db_manager, get_db, transaction
"""

from app.db.database import (
    DatabaseManager,
    DatabaseException,
    DatabaseConnectionError,
    DatabaseTransactionError,
    db_manager,
    get_db,
    initialize_database,
    shutdown_database,
    transaction,
)

__all__ = [
    "DatabaseManager",
    "DatabaseException",
    "DatabaseConnectionError",
    "DatabaseTransactionError",
    "db_manager",
    "get_db",
    "initialize_database",
    "shutdown_database",
    "transaction",
]