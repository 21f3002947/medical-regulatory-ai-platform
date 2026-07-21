"""Validation Severity Reference Entity.

Stores severity levels for validation findings.
Examples: Critical, Major, Minor, Warning, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class ValidationSeverity(BaseORMModel):
    """Validation finding severity classification.

    Categorizes the severity level of validation findings (Critical, Major,
    Minor, Warning) to help prioritize remediation efforts.
    """

    __tablename__ = "validation_severity"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Severity level name (e.g., Critical, Major, Minor, Warning)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the severity level",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this severity level is available for use",
    )
