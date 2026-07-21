"""Validation Rule Reference Entity.

Stores quality validation rules for content validation engine.
Examples: Missing Citation, Terminology Check, Numerical Consistency, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class ValidationRule(BaseORMModel):
    """Quality validation rule specification.

    Defines business rules that can be executed by the quality review
    engine to validate content, terminology, consistency, and compliance.
    """

    __tablename__ = "validation_rule"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Validation rule name (e.g., Missing Citation, Terminology Check)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the validation rule",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this validation rule is active for use",
    )
