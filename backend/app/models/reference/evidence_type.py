"""Evidence Type Reference Entity.

Stores evidence classifications for the evidence-first architecture.
Examples: Clinical, Regulatory, Literature, Statistical, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class EvidenceType(BaseORMModel):
    """Evidence classification for evidence-first architecture.

    Categorizes the type of evidence (clinical, regulatory, literature,
    statistical, etc.) used to support regulatory submissions.
    """

    __tablename__ = "evidence_type"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Evidence type name (e.g., Clinical, Regulatory, Literature, Statistical)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the evidence type",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this evidence type is available for use",
    )
