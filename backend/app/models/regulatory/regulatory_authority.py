"""Regulatory Authority Reference Entity.

Stores regulatory agencies and their classification.
Examples: FDA, EMA, PMDA, MHRA, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class RegulatoryAuthority(BaseORMModel):
    """Regulatory agency classification.

    Represents regulatory authorities (FDA, EMA, PMDA, etc.) that
    govern medical product submissions and compliance requirements.
    """

    __tablename__ = "regulatory_authority"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Regulatory authority name (e.g., FDA, EMA, PMDA, MHRA)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the regulatory authority",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this regulatory authority is available for use",
    )
