"""
Shared Schema Models for Governance Domain.

Contains common models used across governance endpoints:
- Lifecycle state enum
- Pagination parameters and responses
- Standard error response structures
"""

from datetime import datetime
from enum import Enum
from typing import Generic, TypeVar, Optional
from uuid import UUID

from pydantic import BaseModel, Field

T = TypeVar("T")


class LifecycleState(str, Enum):
    """
    Document processing lifecycle states.

    Valid transitions:
    - DRAFT → REGISTERED
    - REGISTERED → VALIDATING
    - VALIDATING → PARSING
    - PARSING → PROCESSING
    - PROCESSING → COMPLETED
    - PROCESSING → FAILED (error path)

    No backward transitions allowed.
    """

    DRAFT = "DRAFT"
    REGISTERED = "REGISTERED"
    VALIDATING = "VALIDATING"
    PARSING = "PARSING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class PaginationParams(BaseModel):
    """
    Pagination query parameters.

    Standard pagination for list endpoints.
    """

    skip: int = Field(
        default=0,
        ge=0,
        description="Number of records to skip",
    )

    limit: int = Field(
        default=100,
        ge=1,
        le=1000,
        description="Maximum records to return (max 1000)",
    )


class PaginatedResponse(BaseModel, Generic[T]):
    """
    Generic paginated response wrapper.

    Contains items list, counts, and navigation info.
    """

    items: list[T] = Field(
        description="Page of items"
    )

    total: int = Field(
        description="Total count of items (ignoring skip/limit)"
    )

    skip: int = Field(
        description="Number of items skipped"
    )

    limit: int = Field(
        description="Page size limit"
    )

    has_more: bool = Field(
        default=False,
        description="Are there more items beyond this page?",
    )


class ErrorDetail(BaseModel):
    """
    Error detail information.

    Provides structured error information with code and message.
    """

    code: str = Field(
        description="Error code (e.g., 'NOT_FOUND', 'VALIDATION_ERROR')"
    )

    message: str = Field(
        description="Human-readable error message"
    )

    detail: Optional[str] = Field(
        default=None,
        description="Additional error details (optional)",
    )


class ErrorResponse(BaseModel):
    """
    Standard error response format.

    Used for all error responses (4xx, 5xx).
    """

    error: ErrorDetail = Field(
        description="Error details"
    )

    timestamp: datetime = Field(
        default_factory=datetime.utcnow,
        description="UTC timestamp when error occurred",
    )

    request_id: Optional[str] = Field(
        default=None,
        description="Request ID for tracing (optional)",
    )
