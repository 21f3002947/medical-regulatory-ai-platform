"""
Enterprise SQLAlchemy Declarative Base.

This module defines the declarative base class used by all ORM models
within the Medical Regulatory AI Platform.

Every SQLAlchemy model must inherit from Base.

Example:
    from app.db.base import Base

    class User(Base):
        __tablename__ = "users"

        ...

This centralized approach enables:

- Alembic migration discovery
- Metadata management
- Consistent ORM behavior
- Future extensibility
- Alembic-compatible constraint naming
"""

from sqlalchemy import MetaData
from sqlalchemy.orm import DeclarativeBase

from app.db.naming import naming_convention


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM models.

    Configured with Alembic-compatible naming conventions for constraints
    and indexes. All database entities should inherit from this class.

    Features:
    - Alembic auto-migration support
    - Consistent constraint naming across schema
    - Type-safe ORM operations
    """

    metadata = MetaData(naming_convention=naming_convention)