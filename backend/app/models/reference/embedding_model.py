"""Embedding Model Reference Entity.

Stores approved embedding models for vector search functionality.
Examples: text-embedding-3-large, BGE, Instructor, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class EmbeddingModel(BaseORMModel):
    """Embedding model specification for vector search.

    Stores approved embedding models that can be used for generating
    vector embeddings for similarity search and retrieval.
    """

    __tablename__ = "embedding_model"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Embedding model name (e.g., text-embedding-3-large, BGE, Instructor)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the embedding model",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this embedding model is available for use",
    )
