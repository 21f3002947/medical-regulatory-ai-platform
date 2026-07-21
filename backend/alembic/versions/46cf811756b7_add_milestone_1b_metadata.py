"""Add Milestone 1B reference, regulatory, validation metadata tables.

Revision ID: 46cf811756b7
Revises: 46cf811756b6
Create Date: 2026-07-21 14:00:00.000000

This migration creates all Milestone 1B lookup and metadata tables:
- Reference Data: document_type, evidence_type, processing_stage, parser_provider, embedding_model
- Regulatory Metadata: regulatory_authority, submission_type, template_type
- Validation Metadata: validation_rule, validation_severity, validation_status
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '46cf811756b7'
down_revision: Union[str, Sequence[str], None] = '46cf811756b6'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade: Create Milestone 1B metadata tables."""

    # Reference Data Tables

    op.create_table(
        'document_type',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_document_type'),
        sa.UniqueConstraint('name', name='uq_document_type_name'),
    )
    op.create_index('ix_document_type_is_active', 'document_type', ['is_active'])

    op.create_table(
        'evidence_type',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_evidence_type'),
        sa.UniqueConstraint('name', name='uq_evidence_type_name'),
    )
    op.create_index('ix_evidence_type_is_active', 'evidence_type', ['is_active'])

    op.create_table(
        'processing_stage',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_processing_stage'),
        sa.UniqueConstraint('name', name='uq_processing_stage_name'),
    )
    op.create_index('ix_processing_stage_is_active', 'processing_stage', ['is_active'])

    op.create_table(
        'parser_provider',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_parser_provider'),
        sa.UniqueConstraint('name', name='uq_parser_provider_name'),
    )
    op.create_index('ix_parser_provider_is_active', 'parser_provider', ['is_active'])

    op.create_table(
        'embedding_model',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_embedding_model'),
        sa.UniqueConstraint('name', name='uq_embedding_model_name'),
    )
    op.create_index('ix_embedding_model_is_active', 'embedding_model', ['is_active'])

    # Regulatory Metadata Tables

    op.create_table(
        'regulatory_authority',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_regulatory_authority'),
        sa.UniqueConstraint('name', name='uq_regulatory_authority_name'),
    )
    op.create_index('ix_regulatory_authority_is_active', 'regulatory_authority', ['is_active'])

    op.create_table(
        'submission_type',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_submission_type'),
        sa.UniqueConstraint('name', name='uq_submission_type_name'),
    )
    op.create_index('ix_submission_type_is_active', 'submission_type', ['is_active'])

    op.create_table(
        'template_type',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_template_type'),
        sa.UniqueConstraint('name', name='uq_template_type_name'),
    )
    op.create_index('ix_template_type_is_active', 'template_type', ['is_active'])

    # Validation Metadata Tables

    op.create_table(
        'validation_rule',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_validation_rule'),
        sa.UniqueConstraint('name', name='uq_validation_rule_name'),
    )
    op.create_index('ix_validation_rule_is_active', 'validation_rule', ['is_active'])

    op.create_table(
        'validation_severity',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_validation_severity'),
        sa.UniqueConstraint('name', name='uq_validation_severity_name'),
    )
    op.create_index('ix_validation_severity_is_active', 'validation_severity', ['is_active'])

    op.create_table(
        'validation_status',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('name', sa.String(100), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('is_active', sa.Boolean(), nullable=False, server_default='true'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_validation_status'),
        sa.UniqueConstraint('name', name='uq_validation_status_name'),
    )
    op.create_index('ix_validation_status_is_active', 'validation_status', ['is_active'])


def downgrade() -> None:
    """Downgrade: Drop Milestone 1B metadata tables."""

    # Validation Metadata Tables
    op.drop_index('ix_validation_status_is_active', table_name='validation_status')
    op.drop_table('validation_status')

    op.drop_index('ix_validation_severity_is_active', table_name='validation_severity')
    op.drop_table('validation_severity')

    op.drop_index('ix_validation_rule_is_active', table_name='validation_rule')
    op.drop_table('validation_rule')

    # Regulatory Metadata Tables
    op.drop_index('ix_template_type_is_active', table_name='template_type')
    op.drop_table('template_type')

    op.drop_index('ix_submission_type_is_active', table_name='submission_type')
    op.drop_table('submission_type')

    op.drop_index('ix_regulatory_authority_is_active', table_name='regulatory_authority')
    op.drop_table('regulatory_authority')

    # Reference Data Tables
    op.drop_index('ix_embedding_model_is_active', table_name='embedding_model')
    op.drop_table('embedding_model')

    op.drop_index('ix_parser_provider_is_active', table_name='parser_provider')
    op.drop_table('parser_provider')

    op.drop_index('ix_processing_stage_is_active', table_name='processing_stage')
    op.drop_table('processing_stage')

    op.drop_index('ix_evidence_type_is_active', table_name='evidence_type')
    op.drop_table('evidence_type')

    op.drop_index('ix_document_type_is_active', table_name='document_type')
    op.drop_table('document_type')
