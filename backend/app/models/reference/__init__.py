"""Reference Data Models.

This package contains ORM models for enterprise reference data used
throughout the Medical Regulatory AI Platform.

Includes:
- DocumentType: Supported document categories
- EvidenceType: Evidence classifications
- ProcessingStage: Document processing lifecycle stages
- ParserProvider: Document parser engines
- EmbeddingModel: Approved embedding models for search
"""

from app.models.reference.document_type import DocumentType
from app.models.reference.evidence_type import EvidenceType
from app.models.reference.processing_stage import ProcessingStage
from app.models.reference.parser_provider import ParserProvider
from app.models.reference.embedding_model import EmbeddingModel

__all__ = [
    "DocumentType",
    "EvidenceType",
    "ProcessingStage",
    "ParserProvider",
    "EmbeddingModel",
]
