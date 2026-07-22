"""
Regulatory Template Model.

Stores approved regulatory document templates that define the structure
and requirements for regulated documents. Templates include ICH E3 CSR,
Clinical Protocol, SAP, Investigator Brochure, Patient Narrative, etc.

Templates contain TemplateSections that define their hierarchical structure.
Multiple documents can reference the same template.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)

Relationships:
- One template → Many TemplateSections (structure definition)
- One template → Many Documents (documents using this template)
- References Milestone 1B lookup entities (TemplateType, RegulatoryAuthority)
"""

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import String, Text, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseORMModel

if TYPE_CHECKING:
    from app.models.governance.template_section import TemplateSection
    from app.models.governance.document import Document
    from app.models.regulatory.template_type import TemplateType
    from app.models.regulatory.regulatory_authority import RegulatoryAuthority


class Template(BaseORMModel):
    """
    Approved regulatory document template.

    Defines the structural and content requirements for a specific type
    of regulated document. Examples: ICH E3 CSR, Clinical Protocol, SAP.

    Every document in the platform must be associated with exactly one
    active template from day one.

    Business Rules:
    - template_name is globally unique
    - Only one active version of each template
    - Historical versions remain immutable
    - Templates can never be hard-deleted (regulatory traceability)
    """

    __tablename__ = "template"

    # Template identification
    template_name: Mapped[str] = mapped_column(
        String(512),
        nullable=False,
        unique=True,
        doc="Template name (e.g., 'ICH E3 CSR', 'Clinical Protocol', 'SAP')",
    )

    template_version: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        doc="Version identifier (e.g., '1.0', '2.1')",
    )

    # Foreign keys to Milestone 1B
    template_type_id: Mapped[UUID] = mapped_column(
        ForeignKey("template_type.id"),
        nullable=False,
        doc="Template type classification (1B lookup)",
    )

    regulatory_authority_id: Mapped[UUID] = mapped_column(
        ForeignKey("regulatory_authority.id"),
        nullable=False,
        doc="Regulatory authority for this template (1B lookup)",
    )

    # Description
    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Description of template purpose and scope",
    )

    # Template state
    active_flag: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        doc="Is this template available for new document associations?",
    )

    # Soft delete flag
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        doc="Soft delete flag (for compliance, templates are never hard-deleted)",
    )

    # Relationships
    sections: Mapped[list["TemplateSection"]] = relationship(
        back_populates="template",
        cascade="all, delete-orphan",
        lazy="selectin",
        doc="Sections defining the hierarchical structure of this template",
    )

    documents: Mapped[list["Document"]] = relationship(
        back_populates="template",
        cascade="none",
        lazy="select",
        doc="Documents using this template",
    )

    template_type: Mapped["TemplateType"] = relationship(
        lazy="joined",
        doc="Template type classification (1B lookup)",
    )

    regulatory_authority: Mapped["RegulatoryAuthority"] = relationship(
        lazy="joined",
        doc="Regulatory authority (1B lookup)",
    )
