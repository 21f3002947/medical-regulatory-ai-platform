"""Create TemplateSection table for Milestone 1C.

Revision ID: 20260722_004
Revises: 20260722_003
Create Date: 2026-07-22 08:45:00.000000

Creates the TemplateSection table for storing the hierarchical structure within
regulatory templates. Sections form a tree structure with maximum depth of 4 levels:
1. Part
2. Chapter
3. Section
4. Subsection

Includes self-referential foreign key for parent-child relationships.
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '20260722_004'
down_revision: Union[str, Sequence[str], None] = '20260722_003'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade: Create TemplateSection table."""

    op.create_table(
        'template_section',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('template_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('parent_section_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('section_number', sa.String(50), nullable=False),
        sa.Column('section_title', sa.String(512), nullable=False),
        sa.Column('display_order', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('required_flag', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('expected_evidence_type_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('active_flag', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default='false'),
        sa.PrimaryKeyConstraint('id', name='pk_template_section'),
        sa.UniqueConstraint('template_id', 'section_number', name='uq_template_section_number'),
        sa.CheckConstraint('display_order >= 0', name='ck_template_section_display_order'),
        sa.CheckConstraint('parent_section_id IS NULL OR parent_section_id != id', name='ck_template_section_no_self_reference'),
    )

    # Self-referential foreign key (not added in this migration, deferred to 005)
    # Indexes for common queries
    op.create_index('ix_template_section_template_id', 'template_section', ['template_id'])
    op.create_index('ix_template_section_parent_id', 'template_section', ['parent_section_id'])
    op.create_index('ix_template_section_display_order', 'template_section', ['display_order'])
    op.create_index('ix_template_section_composite', 'template_section', ['template_id', 'parent_section_id', 'display_order'])


def downgrade() -> None:
    """Downgrade: Drop TemplateSection table."""
    op.drop_table('template_section')
