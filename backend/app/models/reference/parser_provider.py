"""Parser Provider Reference Entity.

Stores supported document parser engines.
Examples: Docling, Azure Document Intelligence, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class ParserProvider(BaseORMModel):
    """Document parser engine provider.

    Specifies the parser technology/service used for document
    extraction and parsing (e.g., Docling, Azure Document Intelligence).
    """

    __tablename__ = "parser_provider"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Parser provider name (e.g., Docling, Azure Document Intelligence)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the parser provider",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this parser provider is available for use",
    )
