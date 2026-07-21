"""
Specialized Error Response Models.

Pre-configured error response schemas for common governance API errors.
"""

from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field

from app.schemas.governance.shared import ErrorResponse, ErrorDetail


class NotFoundError(ErrorResponse):
    """Resource not found error (404)."""

    error: ErrorDetail = Field(
        default=ErrorDetail(
            code="NOT_FOUND",
            message="Resource not found",
        )
    )


class ValidationError(ErrorResponse):
    """Validation error (400)."""

    error: ErrorDetail = Field(
        default=ErrorDetail(
            code="VALIDATION_ERROR",
            message="Validation failed",
        )
    )

    errors: list[dict] = Field(
        default_factory=list,
        description="Field-level validation errors",
    )


class IntegrityError(ErrorResponse):
    """Constraint violation error (409)."""

    error: ErrorDetail = Field(
        default=ErrorDetail(
            code="INTEGRITY_ERROR",
            message="Constraint violation",
        )
    )


class ConflictError(ErrorResponse):
    """Resource conflict error (409)."""

    error: ErrorDetail = Field(
        default=ErrorDetail(
            code="CONFLICT",
            message="Resource conflict",
        )
    )


class InvalidStateTransition(ErrorResponse):
    """Invalid lifecycle state transition (422)."""

    error: ErrorDetail = Field(
        default=ErrorDetail(
            code="INVALID_STATE_TRANSITION",
            message="Invalid lifecycle transition",
        )
    )

    current_state: str = Field(
        description="Current processing stage",
    )

    requested_state: str = Field(
        description="Requested processing stage",
    )

    valid_transitions: list[str] = Field(
        default_factory=list,
        description="List of valid transitions from current state",
    )


class InvalidHierarchyError(ErrorResponse):
    """Invalid template section hierarchy (422)."""

    error: ErrorDetail = Field(
        default=ErrorDetail(
            code="INVALID_HIERARCHY",
            message="Invalid section hierarchy",
        )
    )

    section_id: Optional[UUID] = Field(
        default=None,
        description="Section UUID that violates hierarchy constraint",
    )

    reason: str = Field(
        description="Reason for hierarchy violation (e.g., 'exceeds maximum depth of 4')",
    )


class DuplicateChecksum(ErrorResponse):
    """Duplicate file checksum error (409)."""

    error: ErrorDetail = Field(
        default=ErrorDetail(
            code="DUPLICATE_CHECKSUM",
            message="File already uploaded",
        )
    )

    checksum: str = Field(
        description="SHA-256 checksum that was duplicated",
    )

    original_version_id: Optional[UUID] = Field(
        default=None,
        description="UUID of original version with same checksum",
    )
