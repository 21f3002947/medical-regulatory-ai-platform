"""
Database package - Enterprise async SQLAlchemy foundation.

This package provides the single database entry point for the entire application.

Exports:

Database Management:
- DatabaseManager: Singleton for engine and session lifecycle
- transaction: Async context manager for database transactions
- get_db(): FastAPI dependency for request-scoped sessions
- initialize_database(): Startup initialization
- shutdown_database(): Shutdown cleanup

ORM Infrastructure:
- Base: Declarative base for all models
- BaseORMModel: Pre-configured base combining UUIDMixin and TimestampMixin
- UUIDMixin: Provides UUID primary keys
- TimestampMixin: Provides created_at and updated_at timestamps
- naming_convention: Alembic-compatible constraint naming

All database access should flow through this package to ensure:
- Consistent connection pooling
- Proper session lifecycle
- Transaction handling
- Resource cleanup
- Health checks
- Comprehensive logging

Usage:
    from app.db import db_manager, get_db, transaction
    from app.db import Base, BaseORMModel  # For models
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
from app.db.base import Base
from app.db.mixins import UUIDMixin, TimestampMixin
from app.db.naming import naming_convention

__all__ = [
    # Database management
    "DatabaseManager",
    "DatabaseException",
    "DatabaseConnectionError",
    "DatabaseTransactionError",
    "db_manager",
    "get_db",
    "initialize_database",
    "shutdown_database",
    "transaction",
    # ORM infrastructure
    "Base",
    "UUIDMixin",
    "TimestampMixin",
    "naming_convention",
]