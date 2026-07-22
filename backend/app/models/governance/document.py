"""
Document Business Entity Model.

Represents a regulated medical document in the platform. Each document
is registered once and maintains immutable version history. Documents
are always associated with exactly one regulatory template.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)

Relationships:
- One document → Many DocumentVersions (immutable history)
- One document → One Template (always associated)
- One document → References Lookup entities from Milestone 1B
"""

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import String, Text, Boolean, ForeignKey, BigInteger
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseORMModel

if TYPE_CHECKING:
    from app.models.governance.document_version import DocumentVersion
    from app.models.governance.template import Template
    from app.models.reference.document_type import DocumentType
    from app.models.regulatory.submission_type import SubmissionType
    from app.models.regulatory.regulatory_authority import RegulatoryAuthority
    from app.models.reference.processing_stage import ProcessingStage
    from app.models.validation.validation_status import ValidationStatus


class Document(BaseORMModel):
    """
    Regulated medical document.

    Stores the authoritative record for every document entering the
    platform. Documents maintain complete version history and are
    associated with exactly one regulatory template.

    Business Rules:
    - document_number is globally unique
    - Every document references exactly one active template
    - Only one version can be marked as current per document
    - Soft-delete cascades to all versions
    """

    __tablename__ = "document"

    # Business identifiers and metadata
    document_number: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        unique=True,
        doc="Business identifier for document (e.g., DOC-20260721-001)",
    )

    title: Mapped[str] = mapped_column(
        String(512),
        nullable=False,
        doc="Document title or name",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Long-form description of document content and purpose",
    )

    # Foreign keys to Milestone 1B lookup entities
    document_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("document_type.id"),
        nullable=False,
        doc="Reference to DocumentType (1B lookup)",
    )

    submission_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("submission_type.id"),
        nullable=False,
        doc="Reference to SubmissionType (1B lookup)",
    )

    regulatory_authority_id: Mapped[UUID] = mapped_column(
        ForeignKey("regulatory_authority.id"),
        nullable=False,
        doc="Reference to RegulatoryAuthority (1B lookup)",
    )

    # Foreign key to Template (Milestone 1C) - NEW
    template_id: Mapped[UUID] = mapped_column(
        ForeignKey("template.id"),
        nullable=False,
        doc="Reference to Template (1C) - every document has exactly one template",
    )

    # Processing metadata
    processing_stage_id: Mapped[UUID] = mapped_column(
        ForeignKey("processing_stage.id"),
        nullable=False,
        doc="Current processing stage (DRAFT, REGISTERED, VALIDATING, PARSING, PROCESSING, COMPLETED, FAILED)",
    )

    validation_status_id: Mapped[UUID] = mapped_column(
        ForeignKey("validation_status.id"),
        nullable=False,
        doc="Current validation status (1B lookup)",
    )

    # Version pointer
    current_version_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("document_version.id"),
        nullable=True,
        doc="Pointer to currently active DocumentVersion (null until first version uploaded)",
    )

    # Audit fields
    created_by: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc="User ID who registered document",
    )

    updated_by: Mapped[str] = mapped_column(
        String(255),
        nullable=False,
        doc="User ID who last updated document",
    )

    # Soft delete flag
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        doc="Soft delete flag (true = deleted, excluded from default queries)",
    )

    # Relationships
    versions: Mapped[list["DocumentVersion"]] = relationship(
        back_populates="document",
        cascade="all, delete-orphan",
        lazy="selectin",
        foreign_keys="[DocumentVersion.document_id]",
        doc="All immutable versions of this document",
    )

    template: Mapped["Template"] = relationship(
        back_populates="documents",
        lazy="joined",
        doc="Associated regulatory template (1C)",
    )

    document_type: Mapped["DocumentType"] = relationship(
        lazy="joined",
        doc="Document type classification (1B lookup)",
    )

    processing_stage: Mapped["ProcessingStage"] = relationship(
        lazy="joined",
        doc="Current processing stage (1B lookup)",
    )

    validation_status: Mapped["ValidationStatus"] = relationship(
        lazy="joined",
        doc="Current validation status (1B lookup)",
    )

    current_version: Mapped["DocumentVersion | None"] = relationship(
        foreign_keys=[current_version_id],
        lazy="joined",
        viewonly=True,
        doc="Currently active version (if any)",
    )
