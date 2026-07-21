"""Add foreign key constraints for Governance entities.

Revision ID: 20260722_005
Revises: 20260722_004
Create Date: 2026-07-22 09:00:00.000000

Adds all foreign key constraints linking:
- Document to 1B lookup entities and to Template, DocumentVersion
- DocumentVersion to Document
- Template to 1B lookup entities
- TemplateSection to Template and self (parent-child)
- TemplateSection to EvidenceType (future use)

Foreign key policies:
- Document → Template: RESTRICT (cannot delete template if documents reference it)
- Document → DocumentVersion (current_version_id): RESTRICT
- DocumentVersion → Document: CASCADE (soft-delete cascades)
- TemplateSection → Template: CASCADE (soft-delete cascades)
- All FK to 1B lookups: RESTRICT (protect reference data)
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa

revision: str = '20260722_005'
down_revision: Union[str, Sequence[str], None] = '20260722_004'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade: Add foreign key constraints."""

    # Document FK to 1B lookup entities (all RESTRICT to protect reference data)
    op.create_foreign_key(
        'fk_document_document_type',
        'document', 'document_type',
        ['document_type_id'], ['id'],
        ondelete='RESTRICT',
    )

    op.create_foreign_key(
        'fk_document_submission_type',
        'document', 'submission_type',
        ['submission_type_id'], ['id'],
        ondelete='RESTRICT',
    )

    op.create_foreign_key(
        'fk_document_regulatory_authority',
        'document', 'regulatory_authority',
        ['regulatory_authority_id'], ['id'],
        ondelete='RESTRICT',
    )

    op.create_foreign_key(
        'fk_document_processing_stage',
        'document', 'processing_stage',
        ['processing_stage_id'], ['id'],
        ondelete='RESTRICT',
    )

    op.create_foreign_key(
        'fk_document_validation_status',
        'document', 'validation_status',
        ['validation_status_id'], ['id'],
        ondelete='RESTRICT',
    )

    # Document FK to Template (RESTRICT - cannot delete active template)
    op.create_foreign_key(
        'fk_document_template',
        'document', 'template',
        ['template_id'], ['id'],
        ondelete='RESTRICT',
    )

    # Document FK to current version (RESTRICT - must manage version pointer carefully)
    op.create_foreign_key(
        'fk_document_current_version',
        'document', 'document_version',
        ['current_version_id'], ['id'],
        ondelete='RESTRICT',
    )

    # DocumentVersion FK to Document (CASCADE - deleting document soft-deletes versions)
    op.create_foreign_key(
        'fk_document_version_document',
        'document_version', 'document',
        ['document_id'], ['id'],
        ondelete='CASCADE',
    )

    # Template FK to 1B lookup entities (RESTRICT to protect reference data)
    op.create_foreign_key(
        'fk_template_type',
        'template', 'template_type',
        ['template_type_id'], ['id'],
        ondelete='RESTRICT',
    )

    op.create_foreign_key(
        'fk_template_regulatory_authority',
        'template', 'regulatory_authority',
        ['regulatory_authority_id'], ['id'],
        ondelete='RESTRICT',
    )

    # TemplateSection FK to Template (CASCADE - delete template deletes sections)
    op.create_foreign_key(
        'fk_template_section_template',
        'template_section', 'template',
        ['template_id'], ['id'],
        ondelete='CASCADE',
    )

    # TemplateSection self-referential FK (RESTRICT - cannot delete parent while children exist)
    op.create_foreign_key(
        'fk_template_section_parent',
        'template_section', 'template_section',
        ['parent_section_id'], ['id'],
        ondelete='RESTRICT',
    )

    # TemplateSection FK to EvidenceType (future use, RESTRICT)
    op.create_foreign_key(
        'fk_template_section_evidence_type',
        'template_section', 'evidence_type',
        ['expected_evidence_type_id'], ['id'],
        ondelete='RESTRICT',
    )


def downgrade() -> None:
    """Downgrade: Drop foreign key constraints."""
    op.drop_constraint('fk_template_section_evidence_type', 'template_section', type_='foreignkey')
    op.drop_constraint('fk_template_section_parent', 'template_section', type_='foreignkey')
    op.drop_constraint('fk_template_section_template', 'template_section', type_='foreignkey')
    op.drop_constraint('fk_template_regulatory_authority', 'template', type_='foreignkey')
    op.drop_constraint('fk_template_type', 'template', type_='foreignkey')
    op.drop_constraint('fk_document_version_document', 'document_version', type_='foreignkey')
    op.drop_constraint('fk_document_current_version', 'document', type_='foreignkey')
    op.drop_constraint('fk_document_template', 'document', type_='foreignkey')
    op.drop_constraint('fk_document_validation_status', 'document', type_='foreignkey')
    op.drop_constraint('fk_document_processing_stage', 'document', type_='foreignkey')
    op.drop_constraint('fk_document_regulatory_authority', 'document', type_='foreignkey')
    op.drop_constraint('fk_document_submission_type', 'document', type_='foreignkey')
    op.drop_constraint('fk_document_document_type', 'document', type_='foreignkey')
