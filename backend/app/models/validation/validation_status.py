"""Validation Status Reference Entity.

Stores validation execution status values.
Examples: Pending, Passed, Failed, Waived, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class ValidationStatus(BaseORMModel):
    """Validation execution status classification.

    Represents the current status of validation check execution
    (Pending, Passed, Failed, Waived, etc.).
    """

    __tablename__ = "validation_status"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Status name (e.g., Pending, Passed, Failed, Waived)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the validation status",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this validation status is available for use",
    )
