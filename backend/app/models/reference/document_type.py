"""Document Type Reference Entity.

Stores supported document categories for medical regulatory submissions.
Examples: CSR, Protocol, SAP, IB, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class DocumentType(BaseORMModel):
    """Document type classification for medical submissions.

    Represents the category or classification of a document within the
    regulatory submission context.
    """

    __tablename__ = "document_type"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Document type name (e.g., CSR, Protocol, SAP, IB)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the document type",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this document type is available for use",
    )
