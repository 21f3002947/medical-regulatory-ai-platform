"""
Template Section Hierarchy Model.

Represents the structural components of a regulatory template. Sections
form a tree hierarchy (maximum 4 levels deep):
1. Part
2. Chapter
3. Section
4. Subsection

Sections define what information a document must contain.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)

Relationships:
- Many sections → One Template
- Self-referential: Parent-Child (for hierarchy)
"""

from typing import TYPE_CHECKING
from uuid import UUID

from sqlalchemy import String, Integer, Boolean, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.models.base import BaseORMModel

if TYPE_CHECKING:
    from app.models.governance.template import Template
    from app.models.validation.validation_status import ValidationStatus


class TemplateSection(BaseORMModel):
    """
    Section within a regulatory template hierarchy.

    Represents a logical section of a template document structure.
    Sections can be nested to create hierarchies up to 4 levels deep
    (Part > Chapter > Section > Subsection).

    Business Rules:
    - Maximum hierarchy depth is 4 levels (enforced in service layer)
    - section_number is unique within template
    - Parent section must belong to same template
    - Sections can be marked inactive without deletion
    """

    __tablename__ = "template_section"

    # Template association
    template_id: Mapped[UUID] = mapped_column(
        ForeignKey("template.id"),
        nullable=False,
        doc="Parent template",
    )

    # Hierarchy (self-referential)
    parent_section_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("template_section.id"),
        nullable=True,
        doc="Parent section (null for root/top-level sections)",
    )

    # Section identification
    section_number: Mapped[str] = mapped_column(
        String(50),
        nullable=False,
        doc="Section number (e.g., '2.1.3') - unique within template",
    )

    section_title: Mapped[str] = mapped_column(
        String(512),
        nullable=False,
        doc="Display title for section (e.g., 'Safety Summary')",
    )

    # Ordering
    display_order: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
        default=0,
        doc="Sort order among siblings (0-based, ascending)",
    )

    # Requirements
    required_flag: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        doc="Is this section mandatory in the template?",
    )

    # Future integration point (for Milestone 1F)
    expected_evidence_type_id: Mapped[UUID | None] = mapped_column(
        ForeignKey("evidence_type.id"),
        nullable=True,
        doc="Expected evidence type for this section (future use, 1F)",
    )

    # Section state
    active_flag: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=True,
        doc="Is this section available for use?",
    )

    # Soft delete flag
    is_deleted: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=False,
        doc="Soft delete flag",
    )

    # Relationships
    template: Mapped["Template"] = relationship(
        back_populates="sections",
        lazy="joined",
        doc="Parent template",
    )

    parent_section: Mapped["TemplateSection | None"] = relationship(
        back_populates="children",
        remote_side="[TemplateSection.id]",
        lazy="joined",
        foreign_keys=[parent_section_id],
        doc="Parent section (if any)",
    )

    children: Mapped[list["TemplateSection"]] = relationship(
        back_populates="parent_section",
        cascade="all, delete-orphan",
        lazy="selectin",
        foreign_keys=[parent_section_id],
        doc="Child sections (if any)",
    )
