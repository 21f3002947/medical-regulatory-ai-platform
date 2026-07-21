"""Create Document table for Milestone 1C.

Revision ID: 20260722_001
Revises: 20260721_seed_reference_data
Create Date: 2026-07-22 08:00:00.000000

Creates the core Document business entity table that stores all regulated
documents entering the platform. Documents are the primary business entity
and reference lookup tables from Milestone 1B.
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '20260722_001'
down_revision: Union[str, Sequence[str], None] = '20260721_seed_reference_data'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade: Create Document table."""

    op.create_table(
        'document',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('document_number', sa.String(255), nullable=False),
        sa.Column('title', sa.String(512), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('document_type_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('submission_type_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('regulatory_authority_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('template_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('processing_stage_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('validation_status_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('current_version_id', postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column('created_by', sa.String(255), nullable=False),
        sa.Column('updated_by', sa.String(255), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default='false'),
        sa.PrimaryKeyConstraint('id', name='pk_document'),
        sa.UniqueConstraint('document_number', name='uq_document_number'),
    )

    # Indexes for common queries
    op.create_index('ix_document_number', 'document', ['document_number'])
    op.create_index('ix_document_document_type_id', 'document', ['document_type_id'])
    op.create_index('ix_document_template_id', 'document', ['template_id'])
    op.create_index('ix_document_processing_stage_id', 'document', ['processing_stage_id'])
    op.create_index('ix_document_regulatory_authority_id', 'document', ['regulatory_authority_id'])
    op.create_index('ix_document_is_deleted', 'document', ['is_deleted'])


def downgrade() -> None:
    """Downgrade: Drop Document table."""
    op.drop_table('document')
