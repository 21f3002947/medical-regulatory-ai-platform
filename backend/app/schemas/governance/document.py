"""
Document Schema Models.

Request and response schemas for Document endpoints.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class DocumentCreateRequest(BaseModel):
    """Request to create a new document."""

    document_number: str = Field(
        min_length=1,
        max_length=255,
        description="Business identifier (must be unique)",
    )

    title: str = Field(
        min_length=1,
        max_length=512,
        description="Document title",
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
        description="Document description (optional)",
    )

    template_id: UUID = Field(
        description="Template UUID (document must reference exactly one active template)",
    )

    document_type_id: UUID = Field(
        description="Document type ID (from 1B lookup)",
    )

    submission_type_id: UUID = Field(
        description="Submission type ID (from 1B lookup)",
    )

    regulatory_authority_id: UUID = Field(
        description="Regulatory authority ID (from 1B lookup)",
    )


class DocumentUpdateRequest(BaseModel):
    """Request to update document metadata."""

    title: str | None = Field(
        default=None,
        min_length=1,
        max_length=512,
        description="Update title (optional)",
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
        description="Update description (optional)",
    )


class DocumentTransitionRequest(BaseModel):
    """Request to transition document to new processing stage."""

    new_stage_id: UUID = Field(
        description="New processing stage ID (must be valid forward transition)",
    )


class DocumentTemplateAssociationRequest(BaseModel):
    """Request to associate document with a different template."""

    template_id: UUID = Field(
        description="New template UUID",
    )


class DocumentBase(BaseModel):
    """Base document fields (common to all responses)."""

    id: UUID = Field(description="Document UUID")

    document_number: str = Field(description="Business identifier")

    title: str = Field(description="Document title")

    description: str | None = Field(description="Document description")

    created_at: datetime = Field(description="Creation timestamp (UTC)")

    updated_at: datetime = Field(description="Last update timestamp (UTC)")


class DocumentResponse(DocumentBase):
    """Full document response (used for GET single, POST, PUT)."""

    document_type_id: UUID = Field(description="Document type (1B)")

    submission_type_id: UUID = Field(description="Submission type (1B)")

    regulatory_authority_id: UUID = Field(description="Regulatory authority (1B)")

    template_id: UUID = Field(description="Associated template (1C)")

    processing_stage_id: UUID = Field(description="Current processing stage (1B)")

    validation_status_id: UUID = Field(description="Current validation status (1B)")

    current_version_id: UUID | None = Field(
        description="Pointer to active version (if any)",
    )

    created_by: str = Field(description="User ID who registered document")

    updated_by: str = Field(description="User ID who last updated document")

    is_deleted: bool = Field(default=False, description="Soft delete flag")

    model_config = ConfigDict(from_attributes=True)


class DocumentListResponse(BaseModel):
    """Minimal document response (used for GET list)."""

    id: UUID = Field(description="Document UUID")

    document_number: str = Field(description="Business identifier")

    title: str = Field(description="Document title")

    document_type_id: UUID = Field(description="Document type")

    processing_stage_id: UUID = Field(description="Processing stage")

    current_version_id: UUID | None = Field(description="Active version (if any)")

    created_at: datetime = Field(description="Creation timestamp")

    model_config = ConfigDict(from_attributes=True)
