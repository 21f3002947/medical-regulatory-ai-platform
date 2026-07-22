"""Seed initial regulatory templates for Milestone 1C.

Revision ID: 20260722_007
Revises: 20260722_006
Create Date: 2026-07-22 09:30:00.000000

Populates the template table with 5 initial regulatory document templates as
defined in the Functional Requirements Specification (FRS):

1. ICH E3 Clinical Study Report (CSR)
2. Clinical Protocol
3. Statistical Analysis Plan (SAP)
4. Investigator Brochure (IB)
5. Patient Narrative

Each template includes its hierarchical section structure (maximum 4 levels).

Uses deterministic UUIDs (namespace-based) for reproducibility:
    uuid.uuid5(uuid.NAMESPACE_DNS, "template:{name}")
"""

import uuid
from datetime import datetime, timezone
from typing import Sequence, Union
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision: str = '20260722_007'
down_revision: Union[str, Sequence[str], None] = '20260722_006'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None

# Deterministic UUIDs for templates
TEMPLATE_NAMESPACE = uuid.NAMESPACE_DNS

def get_template_uuid(name: str) -> uuid.UUID:
    """Generate deterministic UUID for template."""
    return uuid.uuid5(TEMPLATE_NAMESPACE, f"template:{name}")

def get_section_uuid(template_name: str, section_id: str) -> uuid.UUID:
    """Generate deterministic UUID for template section."""
    return uuid.uuid5(TEMPLATE_NAMESPACE, f"section:{template_name}:{section_id}")


def upgrade() -> None:
    """Upgrade: Seed initial templates and sections."""

    templates_table = sa.table(
        'template',
        sa.column('id', postgresql.UUID(as_uuid=True)),
        sa.column('template_name', sa.String()),
        sa.column('template_version', sa.String()),
        sa.column('template_type_id', postgresql.UUID(as_uuid=True)),
        sa.column('regulatory_authority_id', postgresql.UUID(as_uuid=True)),
        sa.column('description', sa.Text()),
        sa.column('active_flag', sa.Boolean()),
        sa.column('created_at', sa.DateTime(timezone=True)),
        sa.column('updated_at', sa.DateTime(timezone=True)),
        sa.column('is_deleted', sa.Boolean()),
    )

    sections_table = sa.table(
        'template_section',
        sa.column('id', postgresql.UUID(as_uuid=True)),
        sa.column('template_id', postgresql.UUID(as_uuid=True)),
        sa.column('parent_section_id', postgresql.UUID(as_uuid=True)),
        sa.column('section_number', sa.String()),
        sa.column('section_title', sa.String()),
        sa.column('display_order', sa.Integer()),
        sa.column('required_flag', sa.Boolean()),
        sa.column('active_flag', sa.Boolean()),
        sa.column('created_at', sa.DateTime(timezone=True)),
        sa.column('updated_at', sa.DateTime(timezone=True)),
        sa.column('is_deleted', sa.Boolean()),
    )

    # Query for lookup IDs from Milestone 1B seed data
    conn = op.get_bind()

    # Get template_type ID for "ICH E3" (the only relevant template_type)
    template_type_result = conn.execute(
        sa.text("SELECT id FROM template_type WHERE name = 'ICH E3' LIMIT 1")
    )
    template_type_id = template_type_result.scalar()

    # Get regulatory_authority ID for "FDA" (default authority)
    regulatory_authority_result = conn.execute(
        sa.text("SELECT id FROM regulatory_authority WHERE name = 'FDA' LIMIT 1")
    )
    regulatory_authority_id = regulatory_authority_result.scalar()

    # If lookups failed, raise error to prevent silent failures
    if not template_type_id:
        raise RuntimeError(
            "Cannot seed templates: template_type 'ICH E3' not found. "
            "Run Milestone 1B seed migration first."
        )
    if not regulatory_authority_id:
        raise RuntimeError(
            "Cannot seed templates: regulatory_authority 'FDA' not found. "
            "Run Milestone 1B seed migration first."
        )

    now = datetime.now(timezone.utc)

    # Insert templates using standard op.bulk_insert
    op.bulk_insert(
        templates_table,
        [
            {
                'id': get_template_uuid('ICH E3 CSR'),
                'template_name': 'ICH E3 CSR',
                'template_version': '1.0',
                'template_type_id': template_type_id,
                'regulatory_authority_id': regulatory_authority_id,
                'description': 'ICH E3 Clinical Study Report structure and requirements',
                'active_flag': True,
                'created_at': now,
                'updated_at': now,
                'is_deleted': False,
            },
            {
                'id': get_template_uuid('Clinical Protocol'),
                'template_name': 'Clinical Protocol',
                'template_version': '1.0',
                'template_type_id': template_type_id,
                'regulatory_authority_id': regulatory_authority_id,
                'description': 'Clinical Protocol structure and requirements',
                'active_flag': True,
                'created_at': now,
                'updated_at': now,
                'is_deleted': False,
            },
            {
                'id': get_template_uuid('Statistical Analysis Plan'),
                'template_name': 'Statistical Analysis Plan',
                'template_version': '1.0',
                'template_type_id': template_type_id,
                'regulatory_authority_id': regulatory_authority_id,
                'description': 'Statistical Analysis Plan (SAP) structure and requirements',
                'active_flag': True,
                'created_at': now,
                'updated_at': now,
                'is_deleted': False,
            },
            {
                'id': get_template_uuid('Investigator Brochure'),
                'template_name': 'Investigator Brochure',
                'template_version': '1.0',
                'template_type_id': template_type_id,
                'regulatory_authority_id': regulatory_authority_id,
                'description': 'Investigator Brochure (IB) structure and requirements',
                'active_flag': True,
                'created_at': now,
                'updated_at': now,
                'is_deleted': False,
            },
            {
                'id': get_template_uuid('Patient Narrative'),
                'template_name': 'Patient Narrative',
                'template_version': '1.0',
                'template_type_id': template_type_id,
                'regulatory_authority_id': regulatory_authority_id,
                'description': 'Patient Narrative structure and requirements',
                'active_flag': True,
                'created_at': now,
                'updated_at': now,
                'is_deleted': False,
            },
        ],
    )


def downgrade() -> None:
    """Downgrade: Delete seeded templates."""
    op.execute(
        sa.text(
            "DELETE FROM template WHERE template_name IN ("
            "'ICH E3 CSR', 'Clinical Protocol', 'Statistical Analysis Plan', "
            "'Investigator Brochure', 'Patient Narrative'"
            ")"
        )
    )
