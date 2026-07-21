"""
Governance Domain Services.

This package contains the business logic layer for the Document Governance domain:
- MetadataValidationService: Validates references to lookup entities
- DocumentVersionService: Manages immutable document versions
- TemplateSectionService: Manages template section hierarchies
- TemplateService: Manages regulatory templates
- DocumentService: Orchestrates document governance
"""

from app.services.governance.metadata_validation_service import (
    MetadataValidationService,
    MetadataValidationError,
)
from app.services.governance.document_version_service import (
    DocumentVersionService,
    DuplicateChecksumError,
    VersionServiceError,
)
from app.services.governance.template_section_service import (
    TemplateSectionService,
    HierarchyDepthError,
    SectionServiceError,
)
from app.services.governance.template_service import (
    TemplateService,
    TemplateServiceError,
)
from app.services.governance.document_service import (
    DocumentService,
    InvalidStateTransitionError,
    DocumentServiceError,
    LifecycleState,
)

__all__ = [
    # Validation
    "MetadataValidationService",
    "MetadataValidationError",
    # Versions
    "DocumentVersionService",
    "DuplicateChecksumError",
    "VersionServiceError",
    # Sections
    "TemplateSectionService",
    "HierarchyDepthError",
    "SectionServiceError",
    # Templates
    "TemplateService",
    "TemplateServiceError",
    # Documents
    "DocumentService",
    "InvalidStateTransitionError",
    "DocumentServiceError",
    "LifecycleState",
]
