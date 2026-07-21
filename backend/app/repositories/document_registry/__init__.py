"""
Document Registry Repositories.

This package contains repository implementations for the Document Governance domain:
- DocumentRepository: Document entity CRUD and lookups
- DocumentVersionRepository: Version management and deduplication
- TemplateRepository: Template lookups and filtering
- TemplateSectionRepository: Section hierarchy queries
"""

from app.repositories.document_registry.document import DocumentRepository
from app.repositories.document_registry.document_version import DocumentVersionRepository
from app.repositories.document_registry.template import TemplateRepository
from app.repositories.document_registry.template_section import TemplateSectionRepository

__all__ = [
    "DocumentRepository",
    "DocumentVersionRepository",
    "TemplateRepository",
    "TemplateSectionRepository",
]
