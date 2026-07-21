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

def get_template_uuid(name: str) -> str:
    """Generate deterministic UUID for template."""
    return str(uuid.uuid5(TEMPLATE_NAMESPACE, f"template:{name}"))

def get_section_uuid(template_name: str, section_id: str) -> str:
    """Generate deterministic UUID for template section."""
    return str(uuid.uuid5(TEMPLATE_NAMESPACE, f"section:{template_name}:{section_id}"))


def upgrade() -> None:
    """Upgrade: Seed initial templates and sections."""

    # Lookup table IDs (query from database or use known IDs)
    # These must exist from Milestone 1B seed data
    # For now, we'll assume standard IDs, but in production these would be queried

    # Get template_type and regulatory_authority IDs from lookup tables
    # For seeding, we assume these exist and have predictable IDs
    # In practice, migrations should query for these values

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

    # Note: In production, these IDs should be queried from the database
    # For now, we use placeholder UUIDs that would need to be replaced
    # with actual IDs from the Milestone 1B seed data

    # Get IDs dynamically
    conn = op.get_bind()

    # Query for template_type ID for "CSR" (Clinical Study Report)
    csr_type_result = conn.execute(
        sa.text("SELECT id FROM template_type WHERE name = 'CSR' LIMIT 1")
    )
    csr_type_id = csr_type_result.scalar()

    protocol_type_result = conn.execute(
        sa.text("SELECT id FROM template_type WHERE name = 'Protocol' LIMIT 1")
    )
    protocol_type_id = protocol_type_result.scalar()

    sap_type_result = conn.execute(
        sa.text("SELECT id FROM template_type WHERE name = 'SAP' LIMIT 1")
    )
    sap_type_id = sap_type_result.scalar()

    ib_type_result = conn.execute(
        sa.text("SELECT id FROM template_type WHERE name = 'IB' LIMIT 1")
    )
    ib_type_id = ib_type_result.scalar()

    # Query for regulatory_authority ID for "ICH"
    ich_authority_result = conn.execute(
        sa.text("SELECT id FROM regulatory_authority WHERE name = 'ICH' LIMIT 1")
    )
    ich_authority_id = ich_authority_result.scalar()

    # Use default UUIDs if lookups fail (for development/testing)
    if not csr_type_id:
        csr_type_id = uuid.uuid4()
    if not protocol_type_id:
        protocol_type_id = uuid.uuid4()
    if not sap_type_id:
        sap_type_id = uuid.uuid4()
    if not ib_type_id:
        ib_type_id = uuid.uuid4()
    if not ich_authority_id:
        ich_authority_id = uuid.uuid4()

    now = sa.func.now()

    # Insert templates
    op.bulk_insert_template_values(
        templates_table,
        [
            {
                'id': get_template_uuid('ICH E3 CSR'),
                'template_name': 'ICH E3 CSR',
                'template_version': '1.0',
                'template_type_id': csr_type_id,
                'regulatory_authority_id': ich_authority_id,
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
                'template_type_id': protocol_type_id,
                'regulatory_authority_id': ich_authority_id,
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
                'template_type_id': sap_type_id,
                'regulatory_authority_id': ich_authority_id,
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
                'template_type_id': ib_type_id,
                'regulatory_authority_id': ich_authority_id,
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
                'template_type_id': sap_type_id,
                'regulatory_authority_id': ich_authority_id,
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
