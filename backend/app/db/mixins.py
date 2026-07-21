"""
SQLAlchemy ORM Mixins for Enterprise Domain Models.

This module provides reusable mixin classes that encapsulate common ORM patterns:
- UUIDMixin: Auto-generates UUID primary keys for all entities
- TimestampMixin: Manages created_at and updated_at timestamps automatically

All domain models should inherit from mixins provided here to ensure:
- Consistent primary key strategy (UUID)
- Immutable creation timestamps and mutable update timestamps
- UTC timezone awareness
- Alembic migration compatibility

Typical usage:
    from app.db.mixins import UUIDMixin, TimestampMixin
    from app.db.base import Base

    class Study(Base, UUIDMixin, TimestampMixin):
        __tablename__ = "studies"
        # domain-specific columns follow

Or use the composed BaseORMModel in app.models.base instead.
"""

from datetime import datetime, timezone
from typing import Any

from sqlalchemy import Column, DateTime, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
import uuid


class UUIDMixin:
    """
    Mixin providing UUID primary key generation.

    Adds a `id` column as the primary key using PostgreSQL UUID type.
    Automatically generates a UUID v4 on insert if not provided.

    This ensures:
    - Globally unique identifiers across all environments
    - No collisions even when distributing data
    - Privacy (opaque IDs that don't reveal sequence)
    - Compatibility with distributed systems

    Attributes:
        id: UUID primary key, auto-generated as uuid4()
    """

    id = Column(
        PGUUID(as_uuid=True),
        primary_key=True,
        default=uuid.uuid4,
        nullable=False,
        doc="UUID primary key, auto-generated on insert",
    )


class TimestampMixin:
    """
    Mixin providing immutable creation timestamp and mutable update timestamp.

    Adds two columns:
    - created_at: Set once on insert, never modified
    - updated_at: Set on insert, updated on every modification

    Both timestamps are UTC, managed server-side by the database for accuracy.
    This ensures audit trail integrity and consistent ordering across services.

    Attributes:
        created_at: Immutable creation timestamp (UTC)
        updated_at: Mutable last-modified timestamp (UTC)
    """

    created_at = Column(
        DateTime(timezone=True),
        default=func.now(),
        nullable=False,
        doc="Immutable creation timestamp (UTC)",
    )

    updated_at = Column(
        DateTime(timezone=True),
        default=func.now(),
        onupdate=func.now(),
        nullable=False,
        doc="Last modified timestamp (UTC), updated on every change",
    )
