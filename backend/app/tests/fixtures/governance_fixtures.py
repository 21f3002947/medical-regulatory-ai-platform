"""Fixtures for Governance domain testing.

Provides factories and fixtures for creating test documents, templates,
versions, sections, and other governance entities.
"""

import uuid
from datetime import datetime, timezone
import pytest
import pytest_asyncio
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.governance import Document, DocumentVersion, Template, TemplateSection
from app.models.reference.document_type import DocumentType
from app.models.regulatory.submission_type import SubmissionType
from app.models.regulatory.regulatory_authority import RegulatoryAuthority
from app.models.regulatory.template_type import TemplateType
from app.models.reference.processing_stage import ProcessingStage
from app.models.validation.validation_status import ValidationStatus


@pytest_asyncio.fixture
async def document_type(db_session: AsyncSession) -> DocumentType:
    """Create test DocumentType."""
    doc_type = DocumentType(
        name="Test CSR",
        description="Test Clinical Study Report",
        is_active=True,
    )
    db_session.add(doc_type)
    await db_session.flush()
    return doc_type


@pytest_asyncio.fixture
async def submission_type(db_session: AsyncSession) -> SubmissionType:
    """Create test SubmissionType."""
    sub_type = SubmissionType(
        name="Test NDA",
        description="Test New Drug Application",
        is_active=True,
    )
    db_session.add(sub_type)
    await db_session.flush()
    return sub_type


@pytest_asyncio.fixture
async def regulatory_authority(db_session: AsyncSession) -> RegulatoryAuthority:
    """Create test RegulatoryAuthority."""
    authority = RegulatoryAuthority(
        name="Test FDA",
        description="Test Food and Drug Administration",
        is_active=True,
    )
    db_session.add(authority)
    await db_session.flush()
    return authority


@pytest_asyncio.fixture
async def template_type(db_session: AsyncSession) -> TemplateType:
    """Create test TemplateType."""
    temp_type = TemplateType(
        name="Test CSR Template",
        description="Test CSR Template Type",
        is_active=True,
    )
    db_session.add(temp_type)
    await db_session.flush()
    return temp_type


@pytest_asyncio.fixture
async def processing_stage(db_session: AsyncSession) -> ProcessingStage:
    """Create test ProcessingStage."""
    stage = ProcessingStage(
        name="DRAFT",
        description="Document in draft state",
        is_active=True,
    )
    db_session.add(stage)
    await db_session.flush()
    return stage


@pytest_asyncio.fixture
async def validation_status(db_session: AsyncSession) -> ValidationStatus:
    """Create test ValidationStatus."""
    status = ValidationStatus(
        name="PENDING",
        description="Awaiting validation",
        is_active=True,
    )
    db_session.add(status)
    await db_session.flush()
    return status


@pytest_asyncio.fixture
async def template(
    db_session: AsyncSession,
    template_type: TemplateType,
    regulatory_authority: RegulatoryAuthority,
) -> Template:
    """Create test Template."""
    tmpl = Template(
        template_name="Test ICH E3 CSR",
        template_version="1.0",
        template_type_id=template_type.id,
        regulatory_authority_id=regulatory_authority.id,
        description="Test template for ICH E3 CSR",
        active_flag=True,
    )
    db_session.add(tmpl)
    await db_session.flush()
    return tmpl


@pytest_asyncio.fixture
async def template_section(db_session: AsyncSession, template: Template) -> TemplateSection:
    """Create test TemplateSection."""
    section = TemplateSection(
        template_id=template.id,
        parent_section_id=None,
        section_number="1",
        section_title="Title Page",
        display_order=0,
        required_flag=True,
        active_flag=True,
    )
    db_session.add(section)
    await db_session.flush()
    return section


@pytest_asyncio.fixture
async def document(
    db_session: AsyncSession,
    document_type: DocumentType,
    submission_type: SubmissionType,
    regulatory_authority: RegulatoryAuthority,
    template: Template,
    processing_stage: ProcessingStage,
    validation_status: ValidationStatus,
) -> Document:
    """Create test Document."""
    doc = Document(
        document_number=f"DOC-{uuid.uuid4().hex[:8].upper()}",
        title="Test Document",
        description="Test document for unit tests",
        document_type_id=document_type.id,
        submission_type_id=submission_type.id,
        regulatory_authority_id=regulatory_authority.id,
        template_id=template.id,
        processing_stage_id=processing_stage.id,
        validation_status_id=validation_status.id,
        created_by="test_user",
        updated_by="test_user",
    )
    db_session.add(doc)
    await db_session.flush()
    return doc


@pytest_asyncio.fixture
async def document_version(db_session: AsyncSession, document: Document) -> DocumentVersion:
    """Create test DocumentVersion."""
    version = DocumentVersion(
        document_id=document.id,
        version_number=1,
        original_filename="test_document.pdf",
        storage_filename="test_document_v1.pdf",
        blob_location="s3://test-bucket/test_document_v1.pdf",
        mime_type="application/pdf",
        file_size=12345,
        sha256_checksum="a" * 64,  # 64 'a' characters
        uploaded_by="test_user",
        uploaded_at=datetime.now(timezone.utc),
    )
    db_session.add(version)
    await db_session.flush()
    return version


@pytest_asyncio.fixture
async def document_with_current_version(
    db_session: AsyncSession,
    document: Document,
    document_version: DocumentVersion,
) -> tuple[Document, DocumentVersion]:
    """Create document with current version set."""
    document.current_version_id = document_version.id
    await db_session.flush()
    return document, document_version
