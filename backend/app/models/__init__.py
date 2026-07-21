"""
Domain ORM Models for the Medical Regulatory AI Platform.

This package contains all SQLAlchemy ORM model definitions for the platform.
Every model should inherit from BaseORMModel.

Core Infrastructure:
    BaseORMModel: Base class for all domain models
        - Provides UUID primary keys (UUIDMixin)
        - Provides created_at and updated_at timestamps (TimestampMixin)

Milestone 1B Models:
    Reference Data: DocumentType, EvidenceType, ProcessingStage, ParserProvider, EmbeddingModel
    Regulatory Metadata: RegulatoryAuthority, SubmissionType, TemplateType
    Validation Metadata: ValidationRule, ValidationSeverity, ValidationStatus

Typical usage:
    from app.models import BaseORMModel, DocumentType

    class Study(BaseORMModel):
        __tablename__ = "studies"
        # domain-specific columns
"""

from app.models.base import BaseORMModel
from app.models.reference import (
    DocumentType,
    EvidenceType,
    ProcessingStage,
    ParserProvider,
    EmbeddingModel,
)
from app.models.regulatory import (
    RegulatoryAuthority,
    SubmissionType,
    TemplateType,
)
from app.models.validation import (
    ValidationRule,
    ValidationSeverity,
    ValidationStatus,
)

__all__ = [
    "BaseORMModel",
    "DocumentType",
    "EvidenceType",
    "ProcessingStage",
    "ParserProvider",
    "EmbeddingModel",
    "RegulatoryAuthority",
    "SubmissionType",
    "TemplateType",
    "ValidationRule",
    "ValidationSeverity",
    "ValidationStatus",
]
