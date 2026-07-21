"""Create additional indexes for Governance entities.

Revision ID: 20260722_006
Revises: 20260722_005
Create Date: 2026-07-22 09:15:00.000000

Creates composite and search-specific indexes for query performance optimization.

Document indexes:
- Composite: (document_type_id, processing_stage_id) - find by type and stage
- Composite: (regulatory_authority_id, submission_type_id) - find by authority

DocumentVersion indexes:
- Composite: (document_id, is_current_version) - quickly find current version
- Descending: uploaded_at - recent uploads

TemplateSection indexes:
- Composite: (template_id, parent_section_id, display_order) - tree traversal
"""

from typing import Sequence, Union
from alembic import op

revision: str = '20260722_006'
down_revision: Union[str, Sequence[str], None] = '20260722_005'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade: Create performance indexes."""

    # Document composite indexes
    op.create_index(
        'ix_document_type_stage',
        'document',
        ['document_type_id', 'processing_stage_id'],
    )

    op.create_index(
        'ix_document_authority_submission',
        'document',
        ['regulatory_authority_id', 'submission_type_id'],
    )

    # DocumentVersion composite indexes
    op.create_index(
        'ix_document_version_current',
        'document_version',
        ['document_id', 'is_current_version'],
    )

    # TemplateSection composite index for tree traversal
    op.create_index(
        'ix_template_section_tree',
        'template_section',
        ['template_id', 'parent_section_id', 'display_order'],
    )


def downgrade() -> None:
    """Downgrade: Drop performance indexes."""
    op.drop_index('ix_template_section_tree', 'template_section')
    op.drop_index('ix_document_version_current', 'document_version')
    op.drop_index('ix_document_authority_submission', 'document')
    op.drop_index('ix_document_type_stage', 'document')
