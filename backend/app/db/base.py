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
"""

from sqlalchemy.orm import DeclarativeBase


class Base(DeclarativeBase):
    """
    Base class for all SQLAlchemy ORM models.

    All database entities should inherit from this class.
    """

    pass