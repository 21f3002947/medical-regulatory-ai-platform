"""
Template Section Schema Models.

Request and response schemas for TemplateSection endpoints.
"""

from datetime import datetime
from typing import Optional
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class TemplateSectionCreateRequest(BaseModel):
    """Request to create a section within a template."""

    section_number: str = Field(
        min_length=1,
        max_length=50,
        description="Section number (e.g., '2.1.3')",
    )

    section_title: str = Field(
        min_length=1,
        max_length=512,
        description="Section title",
    )

    parent_section_id: Optional[UUID] = Field(
        default=None,
        description="Parent section UUID (null for root sections)",
    )

    display_order: int = Field(
        default=0,
        ge=0,
        description="Sort order among siblings (0-based)",
    )

    required_flag: bool = Field(
        default=True,
        description="Is this section mandatory?",
    )

    expected_evidence_type_id: Optional[UUID] = Field(
        default=None,
        description="Expected evidence type (future use, optional)",
    )


class TemplateSectionUpdateRequest(BaseModel):
    """Request to update section metadata."""

    section_title: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=512,
        description="Update title (optional)",
    )

    display_order: Optional[int] = Field(
        default=None,
        ge=0,
        description="Update sort order (optional)",
    )

    required_flag: Optional[bool] = Field(
        default=None,
        description="Update required flag (optional)",
    )


class TemplateSectionMoveRequest(BaseModel):
    """Request to move section in hierarchy."""

    parent_section_id: Optional[UUID] = Field(
        default=None,
        description="New parent section UUID (null to move to root)",
    )

    display_order: Optional[int] = Field(
        default=None,
        ge=0,
        description="New sort order (optional)",
    )


class TemplateSectionBase(BaseModel):
    """Base section fields (common to all responses)."""

    id: UUID = Field(description="Section UUID")

    section_number: str = Field(description="Section number")

    section_title: str = Field(description="Section title")

    display_order: int = Field(description="Sort order")

    required_flag: bool = Field(description="Is mandatory?")


class TemplateSectionResponse(TemplateSectionBase):
    """Full section response (GET single, POST, PUT)."""

    template_id: UUID = Field(description="Parent template UUID")

    parent_section_id: Optional[UUID] = Field(
        description="Parent section UUID (null for root)"
    )

    expected_evidence_type_id: Optional[UUID] = Field(
        description="Expected evidence type (future use)"
    )

    active_flag: bool = Field(description="Is section active?")

    created_at: datetime = Field(description="Creation timestamp (UTC)")

    updated_at: datetime = Field(description="Last update timestamp (UTC)")

    model_config = ConfigDict(from_attributes=True)


class TemplateSectionTreeResponse(TemplateSectionResponse):
    """Section response with hierarchical children (for tree views)."""

    children: list["TemplateSectionTreeResponse"] = Field(
        default_factory=list,
        description="Child sections (recursive structure)",
    )


# Enable forward references for recursive model
TemplateSectionTreeResponse.model_rebuild()
