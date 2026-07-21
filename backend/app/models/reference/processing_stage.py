"""Processing Stage Reference Entity.

Tracks the lifecycle stages of document processing.
Examples: Uploaded, Parsed, Classified, Embedded, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class ProcessingStage(BaseORMModel):
    """Processing lifecycle stage for document handling.

    Represents the current stage in the document processing pipeline
    (e.g., uploaded, parsed, classified, embedded).
    """

    __tablename__ = "processing_stage"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Processing stage name (e.g., Uploaded, Parsed, Classified, Embedded)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the processing stage",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this processing stage is available for use",
    )
