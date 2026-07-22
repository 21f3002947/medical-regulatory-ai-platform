"""Seed Milestone 1B reference data.

Revision ID: 20260721_seed_reference_data
Revises: 46cf811756b7
Create Date: 2026-07-21

This migration populates the Milestone 1B lookup tables with initial
reference data for the Medical Regulatory AI Platform.
"""

from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql
import uuid


revision: str = '20260721_seed_reference_data'
down_revision: Union[str, Sequence[str], None] = '46cf811756b7'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Populate initial reference data."""

    # Reference: DocumentType
    op.execute(
        """
        INSERT INTO document_type (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'CSR', 'Clinical Study Report', TRUE, NOW(), NOW()),
            ('%(id2)s', 'Protocol', 'Study Protocol', TRUE, NOW(), NOW()),
            ('%(id3)s', 'SAP', 'Statistical Analysis Plan', TRUE, NOW(), NOW()),
            ('%(id4)s', 'IB', 'Investigator''s Brochure', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
            'id4': str(uuid.uuid4()),
        }
    )

    # Reference: EvidenceType
    op.execute(
        """
        INSERT INTO evidence_type (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'Clinical', 'Clinical trial evidence', TRUE, NOW(), NOW()),
            ('%(id2)s', 'Regulatory', 'Regulatory guidance', TRUE, NOW(), NOW()),
            ('%(id3)s', 'Literature', 'Published literature', TRUE, NOW(), NOW()),
            ('%(id4)s', 'Statistical', 'Statistical analysis', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
            'id4': str(uuid.uuid4()),
        }
    )

    # Reference: ProcessingStage
    op.execute(
        """
        INSERT INTO processing_stage (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'Uploaded', 'Document uploaded', TRUE, NOW(), NOW()),
            ('%(id2)s', 'Parsed', 'Document content extracted', TRUE, NOW(), NOW()),
            ('%(id3)s', 'Classified', 'Content classified', TRUE, NOW(), NOW()),
            ('%(id4)s', 'Embedded', 'Vector embeddings generated', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
            'id4': str(uuid.uuid4()),
        }
    )

    # Reference: ParserProvider
    op.execute(
        """
        INSERT INTO parser_provider (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'Docling', 'Document intelligence with Docling', TRUE, NOW(), NOW()),
            ('%(id2)s', 'Azure Document Intelligence', 'Microsoft Azure document parsing', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
        }
    )

    # Reference: EmbeddingModel
    op.execute(
        """
        INSERT INTO embedding_model (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'text-embedding-3-large', 'OpenAI embedding model', TRUE, NOW(), NOW()),
            ('%(id2)s', 'BGE', 'BGE embedding model', TRUE, NOW(), NOW()),
            ('%(id3)s', 'Instructor', 'Instructor embedding model', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
        }
    )

    # Regulatory: RegulatoryAuthority
    op.execute(
        """
        INSERT INTO regulatory_authority (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'FDA', 'United States Food and Drug Administration', TRUE, NOW(), NOW()),
            ('%(id2)s', 'EMA', 'European Medicines Agency', TRUE, NOW(), NOW()),
            ('%(id3)s', 'PMDA', 'Pharmaceuticals and Medical Devices Agency (Japan)', TRUE, NOW(), NOW()),
            ('%(id4)s', 'MHRA', 'Medicines and Healthcare products Regulatory Agency (UK)', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
            'id4': str(uuid.uuid4()),
        }
    )

    # Regulatory: SubmissionType
    op.execute(
        """
        INSERT INTO submission_type (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'NDA', 'New Drug Application', TRUE, NOW(), NOW()),
            ('%(id2)s', 'BLA', 'Biologics License Application', TRUE, NOW(), NOW()),
            ('%(id3)s', 'IND', 'Investigational New Drug', TRUE, NOW(), NOW()),
            ('%(id4)s', 'CTA', 'Clinical Trial Application', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
            'id4': str(uuid.uuid4()),
        }
    )

    # Regulatory: TemplateType
    op.execute(
        """
        INSERT INTO template_type (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'ICH E3', 'International Council for Harmonisation guideline E3', TRUE, NOW(), NOW()),
            ('%(id2)s', 'Company Standard', 'Company-defined template', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
        }
    )

    # Validation: ValidationRule
    op.execute(
        """
        INSERT INTO validation_rule (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'Missing Citation', 'Check for unreferenced claims', TRUE, NOW(), NOW()),
            ('%(id2)s', 'Terminology Check', 'Validate medical terminology', TRUE, NOW(), NOW()),
            ('%(id3)s', 'Numerical Consistency', 'Verify numerical data consistency', TRUE, NOW(), NOW()),
            ('%(id4)s', 'Cross-document Validation', 'Check consistency across documents', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
            'id4': str(uuid.uuid4()),
        }
    )

    # Validation: ValidationSeverity
    op.execute(
        """
        INSERT INTO validation_severity (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'Critical', 'Critical issue requiring immediate resolution', TRUE, NOW(), NOW()),
            ('%(id2)s', 'Major', 'Major issue requiring resolution', TRUE, NOW(), NOW()),
            ('%(id3)s', 'Minor', 'Minor issue for attention', TRUE, NOW(), NOW()),
            ('%(id4)s', 'Warning', 'Warning for awareness', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
            'id4': str(uuid.uuid4()),
        }
    )

    # Validation: ValidationStatus
    op.execute(
        """
        INSERT INTO validation_status (id, name, description, is_active, created_at, updated_at)
        VALUES
            ('%(id1)s', 'Pending', 'Validation check pending', TRUE, NOW(), NOW()),
            ('%(id2)s', 'Passed', 'Validation check passed', TRUE, NOW(), NOW()),
            ('%(id3)s', 'Failed', 'Validation check failed', TRUE, NOW(), NOW()),
            ('%(id4)s', 'Waived', 'Validation check waived', TRUE, NOW(), NOW())
        ON CONFLICT (name) DO NOTHING
        """ % {
            'id1': str(uuid.uuid4()),
            'id2': str(uuid.uuid4()),
            'id3': str(uuid.uuid4()),
            'id4': str(uuid.uuid4()),
        }
    )


def downgrade() -> None:
    """Remove seeded data."""

    # Delete all seeded data
    op.execute("DELETE FROM validation_status")
    op.execute("DELETE FROM validation_severity")
    op.execute("DELETE FROM validation_rule")
    op.execute("DELETE FROM template_type")
    op.execute("DELETE FROM submission_type")
    op.execute("DELETE FROM regulatory_authority")
    op.execute("DELETE FROM embedding_model")
    op.execute("DELETE FROM parser_provider")
    op.execute("DELETE FROM processing_stage")
    op.execute("DELETE FROM evidence_type")
    op.execute("DELETE FROM document_type")
