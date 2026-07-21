"""
Domain ORM Models for the Medical Regulatory AI Platform.

This package contains all SQLAlchemy ORM model definitions for the platform.
Every model should inherit from BaseORMModel.

Core Infrastructure:
    BaseORMModel: Base class for all domain models
        - Provides UUID primary keys (UUIDMixin)
        - Provides created_at and updated_at timestamps (TimestampMixin)

Typical usage:
    from app.models import BaseORMModel

    class Study(BaseORMModel):
        __tablename__ = "studies"
        # domain-specific columns
"""

from app.models.base import BaseORMModel

__all__ = [
    "BaseORMModel",
]
