"""
Document Governance Domain Models.

This package contains the core business entities for Milestone 1C:
- Document: Represents regulated documents
- DocumentVersion: Immutable versions of documents
- Template: Regulatory document templates
- TemplateSection: Structural hierarchy within templates

All models inherit from BaseORMModel (UUID PK, created_at, updated_at).
"""

from app.models.governance.document import Document
from app.models.governance.document_version import DocumentVersion
from app.models.governance.template import Template
from app.models.governance.template_section import TemplateSection

__all__ = [
    "Document",
    "DocumentVersion",
    "Template",
    "TemplateSection",
]
