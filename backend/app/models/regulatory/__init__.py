"""Regulatory Metadata Models.

This package contains ORM models for regulatory compliance and
submission metadata in the Medical Regulatory AI Platform.

Includes:
- RegulatoryAuthority: Regulatory agencies (FDA, EMA, etc.)
- SubmissionType: Submission classifications (NDA, BLA, IND, CTA)
- TemplateType: Document templates and standards
"""

from app.models.regulatory.regulatory_authority import RegulatoryAuthority
from app.models.regulatory.submission_type import SubmissionType
from app.models.regulatory.template_type import TemplateType

__all__ = [
    "RegulatoryAuthority",
    "SubmissionType",
    "TemplateType",
]
