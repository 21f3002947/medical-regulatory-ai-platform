"""Submission Type Reference Entity.

Stores submission classifications for regulatory submissions.
Examples: NDA, BLA, IND, CTA, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class SubmissionType(BaseORMModel):
    """Regulatory submission type classification.

    Categorizes the type of submission being made to regulatory
    authorities (NDA, BLA, IND, CTA, etc.).
    """

    __tablename__ = "submission_type"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Submission type name (e.g., NDA, BLA, IND, CTA)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the submission type",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this submission type is available for use",
    )
