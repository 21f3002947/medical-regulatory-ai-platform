"""
Document Version Schema Models.

Request and response schemas for DocumentVersion endpoints.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, field_validator, ConfigDict


class DocumentVersionCreateRequest(BaseModel):
    """Request to upload a new document version."""

    original_filename: str = Field(
        min_length=1,
        max_length=512,
        description="Original filename from upload",
    )

    storage_filename: str = Field(
        min_length=1,
        max_length=512,
        description="Filename in blob storage",
    )

    blob_location: str = Field(
        min_length=1,
        max_length=1024,
        description="Full blob storage location (e.g., s3://bucket/path)",
    )

    mime_type: str = Field(
        min_length=1,
        max_length=127,
        description="Content type (e.g., application/pdf)",
    )

    file_size: int = Field(
        gt=0,
        description="File size in bytes (must be > 0)",
    )

    sha256_checksum: str = Field(
        pattern="^[a-f0-9]{64}$",
        description="SHA-256 checksum as hex string (64 chars)",
    )

    @field_validator("mime_type")
    @classmethod
    def validate_mime_type(cls, v: str) -> str:
        """Validate MIME type format."""
        if "/" not in v:
            raise ValueError("MIME type must contain '/' (e.g., 'application/pdf')")
        return v


class DocumentVersionBase(BaseModel):
    """Base version fields (common to all responses)."""

    id: UUID = Field(description="Version UUID")

    version_number: int = Field(
        description="Sequential version number per document",
    )

    original_filename: str = Field(
        description="Original filename",
    )

    is_current_version: bool = Field(
        description="Is this the active version?",
    )


class DocumentVersionResponse(DocumentVersionBase):
    """Full version response (GET single, POST)."""

    document_id: UUID = Field(description="Parent document UUID")

    storage_filename: str = Field(description="Filename in blob storage")

    blob_location: str = Field(description="Full blob storage location")

    mime_type: str = Field(description="Content type")

    file_size: int = Field(description="File size in bytes")

    sha256_checksum: str = Field(
        description="SHA-256 checksum (hex string, 64 chars)"
    )

    uploaded_by: str = Field(description="User ID who uploaded")

    uploaded_at: datetime = Field(description="Upload timestamp (UTC)")

    model_config = ConfigDict(from_attributes=True)


class DocumentVersionListResponse(DocumentVersionBase):
    """Minimal version response (used for GET list)."""

    mime_type: str = Field(description="Content type")

    file_size: int = Field(description="File size in bytes")

    uploaded_at: datetime = Field(description="Upload timestamp")

    model_config = ConfigDict(from_attributes=True)
