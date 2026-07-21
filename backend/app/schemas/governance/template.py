"""
Template Schema Models.

Request and response schemas for Template endpoints.
"""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field, ConfigDict


class TemplateCreateRequest(BaseModel):
    """Request to create a new regulatory template."""

    template_name: str = Field(
        min_length=1,
        max_length=512,
        description="Template name (e.g., 'ICH E3 CSR', 'Clinical Protocol')",
    )

    template_version: str = Field(
        min_length=1,
        max_length=50,
        description="Version identifier (e.g., '1.0', '2.1')",
    )

    template_type_id: UUID = Field(
        description="Template type ID (from 1B lookup)",
    )

    regulatory_authority_id: UUID = Field(
        description="Regulatory authority ID (from 1B lookup)",
    )

    description: str | None = Field(
        default=None,
        max_length=5000,
        description="Template description (optional)",
    )


class TemplateUpdateRequest(BaseModel):
    """Request to update template metadata."""

    description: str | None = Field(
        default=None,
        max_length=5000,
        description="Update description (optional)",
    )


class TemplateActivateRequest(BaseModel):
    """Request to activate or deactivate a template."""

    active_flag: bool = Field(
        description="Set to true to activate, false to deactivate",
    )


class TemplateBase(BaseModel):
    """Base template fields (common to all responses)."""

    id: UUID = Field(description="Template UUID")

    template_name: str = Field(
        description="Template name",
    )

    template_version: str = Field(
        description="Version identifier",
    )

    active_flag: bool = Field(
        description="Is template available for use?",
    )


class TemplateResponse(TemplateBase):
    """Full template response (GET single, POST, PUT)."""

    template_type_id: UUID = Field(description="Template type (1B)")

    regulatory_authority_id: UUID = Field(description="Regulatory authority (1B)")

    description: str | None = Field(description="Template description")

    created_at: datetime = Field(description="Creation timestamp (UTC)")

    updated_at: datetime = Field(description="Last update timestamp (UTC)")

    model_config = ConfigDict(from_attributes=True)


class TemplateListResponse(TemplateBase):
    """Minimal template response (used for GET list)."""

    template_type_id: UUID = Field(description="Template type")

    regulatory_authority_id: UUID = Field(description="Regulatory authority")

    model_config = ConfigDict(from_attributes=True)
