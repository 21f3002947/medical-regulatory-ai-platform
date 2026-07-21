"""Create Template table for Milestone 1C.

Revision ID: 20260722_003
Revises: 20260722_002
Create Date: 2026-07-22 08:30:00.000000

Creates the Template table for storing approved regulatory document templates.
Templates define the structural and content requirements for regulated documents.
Examples: ICH E3 CSR, Clinical Protocol, SAP, Investigator Brochure, Patient Narrative.
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '20260722_003'
down_revision: Union[str, Sequence[str], None] = '20260722_002'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade: Create Template table."""

    op.create_table(
        'template',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('template_name', sa.String(512), nullable=False),
        sa.Column('template_version', sa.String(50), nullable=False),
        sa.Column('template_type_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('regulatory_authority_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('active_flag', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default='false'),
        sa.PrimaryKeyConstraint('id', name='pk_template'),
        sa.UniqueConstraint('template_name', name='uq_template_name'),
    )

    # Indexes for common queries
    op.create_index('ix_template_name', 'template', ['template_name'])
    op.create_index('ix_template_type_id', 'template', ['template_type_id'])
    op.create_index('ix_template_regulatory_authority_id', 'template', ['regulatory_authority_id'])
    op.create_index('ix_template_active_flag', 'template', ['active_flag'])
    op.create_index('ix_template_is_deleted', 'template', ['is_deleted'])


def downgrade() -> None:
    """Downgrade: Drop Template table."""
    op.drop_table('template')
