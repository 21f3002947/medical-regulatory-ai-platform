"""
Governance Domain Schemas.

This package contains Pydantic v2 request/response schemas for the
Document Governance domain (Milestone 1C).

Modules:
- shared: Common enums, pagination, base models
- document: Document request/response schemas
- document_version: DocumentVersion request/response schemas
- template: Template request/response schemas
- template_section: TemplateSection request/response schemas
- errors: Error response models
"""

from app.schemas.governance.shared import (
    LifecycleState,
    PaginationParams,
    PaginatedResponse,
    ErrorDetail,
    ErrorResponse,
)

from app.schemas.governance.document import (
    DocumentCreateRequest,
    DocumentUpdateRequest,
    DocumentTransitionRequest,
    DocumentTemplateAssociationRequest,
    DocumentBase,
    DocumentResponse,
    DocumentListResponse,
)

from app.schemas.governance.document_version import (
    DocumentVersionCreateRequest,
    DocumentVersionBase,
    DocumentVersionResponse,
    DocumentVersionListResponse,
)

from app.schemas.governance.template import (
    TemplateCreateRequest,
    TemplateUpdateRequest,
    TemplateActivateRequest,
    TemplateBase,
    TemplateResponse,
    TemplateListResponse,
)

from app.schemas.governance.template_section import (
    TemplateSectionCreateRequest,
    TemplateSectionUpdateRequest,
    TemplateSectionMoveRequest,
    TemplateSectionBase,
    TemplateSectionResponse,
    TemplateSectionTreeResponse,
)

__all__ = [
    # Shared
    "LifecycleState",
    "PaginationParams",
    "PaginatedResponse",
    "ErrorDetail",
    "ErrorResponse",
    # Document
    "DocumentCreateRequest",
    "DocumentUpdateRequest",
    "DocumentTransitionRequest",
    "DocumentTemplateAssociationRequest",
    "DocumentBase",
    "DocumentResponse",
    "DocumentListResponse",
    # Version
    "DocumentVersionCreateRequest",
    "DocumentVersionBase",
    "DocumentVersionResponse",
    "DocumentVersionListResponse",
    # Template
    "TemplateCreateRequest",
    "TemplateUpdateRequest",
    "TemplateActivateRequest",
    "TemplateBase",
    "TemplateResponse",
    "TemplateListResponse",
    # Section
    "TemplateSectionCreateRequest",
    "TemplateSectionUpdateRequest",
    "TemplateSectionMoveRequest",
    "TemplateSectionBase",
    "TemplateSectionResponse",
    "TemplateSectionTreeResponse",
]
