"""
Base ORM Model for All Domain Entities.

This module defines BaseORMModel, the parent class for all domain models in
the Medical Regulatory AI Platform. It combines essential mixins to provide:

- UUIDMixin: UUID primary keys (uuid4)
- TimestampMixin: created_at and updated_at timestamps (UTC, server-side)

All domain models (Study, Document, Evidence, etc.) should inherit from
BaseORMModel to ensure consistent structure and Alembic compatibility.

Typical usage:
    from app.models.base import BaseORMModel

    class Study(BaseORMModel):
        __tablename__ = "studies"
        protocol_number: Mapped[str] = mapped_column(String(255), unique=True)
        # ... additional columns

This inheritance pattern ensures:
- All entities have UUID primary keys (globally unique, privacy-friendly)
- All entities are timestamped (created_at is immutable, updated_at is mutable)
- Alembic migrations are generated correctly
- Type hints work with modern SQLAlchemy 2.x style
"""

from app.db.base import Base
from app.db.mixins import UUIDMixin, TimestampMixin


class BaseORMModel(Base, UUIDMixin, TimestampMixin):
    """
    Base class for all domain ORM models.

    Combines UUIDMixin and TimestampMixin to provide:
    - id (UUID, primary key, auto-generated)
    - created_at (DateTime, UTC, immutable)
    - updated_at (DateTime, UTC, auto-updated)

    All domain entities must inherit from this class.

    Example:
        class Evidence(BaseORMModel):
            __tablename__ = "evidence"
            evidence_type_id: Mapped[UUID] = mapped_column(
                ForeignKey("evidence_types.id")
            )
            source_text: Mapped[str] = mapped_column(Text)
    """

    __abstract__ = True
