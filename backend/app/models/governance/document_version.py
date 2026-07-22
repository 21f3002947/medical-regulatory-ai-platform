"""
Document Version Immutable Model.

Represents an immutable snapshot of a document upload. Documents can have
multiple versions, but each version record is never modified after creation.
Versions maintain checksums for integrity and deduplication.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)

Relationships:
- Many versions → One Document
"""

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import String, BigInteger, Boolean, ForeignKey, DateTime, func
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseORMModel

if TYPE_CHECKING:
    from app.models.governance.document import Document


class DocumentVersion(BaseORMModel):
    """
    Immutable document version snapshot.

    Each version represents a single file upload. Versions are never
    modified after creation, maintaining an immutable audit trail.

    Business Rules:
    - SHA-256 checksums are globally unique (prevents duplicate uploads)
    - Version numbers are sequential per document (1, 2, 3, ...)
    - Only one version per document can have is_current_version=true
    - Versions are immutable after creation
    """

    __tablename__ = "document_version"

    # Document association
    document_id: Mapped[UUID] = mapped_column(
        ForeignKey("document.id"),
        nullable=False,
        doc="Parent document",
    )

    # Version sequence
    version_number: Mapped[int] = mapped_column(
        nullable=False,
        doc="Sequential version number (1, 2, 3, ...) per document",
    )

    # File metadata (from upload)
    original_filename: Mapped[str] = mapped_column(
        String(512),
        nullable=False,
        doc="Original filename provided by user at upload",
    )

    storage_filename: Mapped[str] = mapped_column(
        String(512),
        nullable=False,
        doc="Filename as stored in blob storage (e.g., S3 key)",
    )

    blob_location: Mapped[str] = mapped_column(
        String(1024),
        nullable=False,
        doc="Full blob storage location (e.g., s3://bucket/path/file.pdf)",
    )

    mime_type: Mapped[str] = mapped_column(
        String(127),
        nullable=False,
        doc="Content type (e.g., application/pdf, text/plain)",
    )

    file_size: Mapped[int] = mapped_column(
        BigInteger,
        nullable=False,
        doc="File size in bytes",
    )

    # Integrity verification
    sha256_checksum: Mapped[str] = mapped_column(
        String(64),
        nullable=False,
        unique=True,
        doc="SHA-256 checksum as hex string (64 chars) for integrity and deduplication",
    )

    # Upload metadata
    uploaded_by: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc="User ID who uploaded this version",
    )

    uploaded_at: Mapped[object] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        default=func.now(),
        doc="Timestamp when version was uploaded (UTC)",
    )

    # Version state
    is_current_version: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        doc="Is this the active version for the document? (only one true per document)",
    )

    # Soft delete
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        doc="Soft delete flag (cascaded from Document)",
    )

    # Relationship
    document: Mapped["Document"] = relationship(
        back_populates="versions",
        lazy="joined",
        foreign_keys=[document_id],
        doc="Parent document",
    )
