"""Create DocumentVersion table for Milestone 1C.

Revision ID: 20260722_002
Revises: 20260722_001
Create Date: 2026-07-22 08:15:00.000000

Creates the DocumentVersion table for storing immutable versions of documents.
Each document can have multiple versions, but versions themselves are never
modified after creation. Versions maintain checksums for integrity and
deduplication.
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '20260722_002'
down_revision: Union[str, Sequence[str], None] = '20260722_001'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade: Create DocumentVersion table."""

    op.create_table(
        'document_version',
        sa.Column('id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('document_id', postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column('version_number', sa.Integer(), nullable=False),
        sa.Column('original_filename', sa.String(512), nullable=False),
        sa.Column('storage_filename', sa.String(512), nullable=False),
        sa.Column('blob_location', sa.String(1024), nullable=False),
        sa.Column('mime_type', sa.String(127), nullable=False),
        sa.Column('file_size', sa.BigInteger(), nullable=False),
        sa.Column('sha256_checksum', sa.String(64), nullable=False),
        sa.Column('uploaded_by', sa.String(255), nullable=False),
        sa.Column('uploaded_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('is_current_version', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('is_deleted', sa.Boolean(), nullable=False, server_default='false'),
        sa.Column('created_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(timezone=True), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_document_version'),
        sa.UniqueConstraint('sha256_checksum', name='uq_document_version_checksum'),
        sa.UniqueConstraint('document_id', 'version_number', name='uq_document_version_number'),
        sa.CheckConstraint('version_number > 0', name='ck_document_version_number_positive'),
        sa.CheckConstraint('file_size > 0', name='ck_document_version_file_size_positive'),
    )

    # Indexes for common queries
    op.create_index('ix_document_version_document_id', 'document_version', ['document_id'])
    op.create_index('ix_document_version_checksum', 'document_version', ['sha256_checksum'])
    op.create_index('ix_document_version_uploaded_at', 'document_version', ['uploaded_at'], postgresql_ops={'uploaded_at': 'DESC'})
    op.create_index('ix_document_version_is_current', 'document_version', ['document_id', 'is_current_version'])


def downgrade() -> None:
    """Downgrade: Drop DocumentVersion table."""
    op.drop_table('document_version')
