"""
Document Service.

Core service for document governance, managing registration, lifecycle,
versioning, and template associations.
"""

import logging
from uuid import UUID
from typing import Optional
from enum import Enum

from app.models.governance.document import Document
from app.repositories.document_registry.document import DocumentRepository
from app.repositories.document_registry.document_version import DocumentVersionRepository
from app.repositories.document_registry.template import TemplateRepository
from app.repositories.base import NotFoundError, IntegrityError, DatabaseError
from app.services.governance.metadata_validation_service import MetadataValidationService
from app.services.governance.document_version_service import (
    DocumentVersionService,
    DuplicateChecksumError,
)
from app.services.governance.template_service import TemplateService

logger = logging.getLogger(__name__)


class LifecycleState(str, Enum):
    """Document processing lifecycle states."""

    DRAFT = "DRAFT"
    REGISTERED = "REGISTERED"
    VALIDATING = "VALIDATING"
    PARSING = "PARSING"
    PROCESSING = "PROCESSING"
    COMPLETED = "COMPLETED"
    FAILED = "FAILED"


class InvalidStateTransitionError(Exception):
    """Raised when attempting invalid lifecycle transition."""

    def __init__(
        self, message: str, current_state: str, requested_state: str, valid_transitions: list[str]
    ):
        self.message = message
        self.current_state = current_state
        self.requested_state = requested_state
        self.valid_transitions = valid_transitions
        super().__init__(message)


class DocumentServiceError(Exception):
    """Base exception for document service errors."""

    pass


# Valid state transitions
VALID_TRANSITIONS = {
    LifecycleState.DRAFT: [LifecycleState.REGISTERED],
    LifecycleState.REGISTERED: [LifecycleState.VALIDATING],
    LifecycleState.VALIDATING: [LifecycleState.PARSING],
    LifecycleState.PARSING: [LifecycleState.PROCESSING],
    LifecycleState.PROCESSING: [LifecycleState.COMPLETED, LifecycleState.FAILED],
    LifecycleState.COMPLETED: [],  # Terminal state
    LifecycleState.FAILED: [],  # Terminal state
}


class DocumentService:
    """
    Core document governance service.

    Manages:
    - Document registration and lifecycle
    - Template associations
    - Version coordination
    - Metadata validation
    """

    def __init__(
        self,
        doc_repo: DocumentRepository,
        version_repo: DocumentVersionRepository,
        template_repo: TemplateRepository,
        version_service: DocumentVersionService,
        template_service: TemplateService,
        validation_service: MetadataValidationService,
    ) -> None:
        """
        Initialize DocumentService.

        Args:
            doc_repo: DocumentRepository
            version_repo: DocumentVersionRepository
            template_repo: TemplateRepository
            version_service: DocumentVersionService
            template_service: TemplateService
            validation_service: MetadataValidationService
        """
        self.doc_repo = doc_repo
        self.version_repo = version_repo
        self.template_repo = template_repo
        self.version_service = version_service
        self.template_service = template_service
        self.validation_service = validation_service
        logger.debug("Initialized DocumentService")

    async def register_document(
        self,
        document_number: str,
        title: str,
        template_id: UUID,
        document_type_id: UUID,
        submission_type_id: UUID,
        regulatory_authority_id: UUID,
        created_by: str,
        description: Optional[str] = None,
        processing_stage_id: Optional[UUID] = None,
        validation_status_id: Optional[UUID] = None,
    ) -> Document:
        """
        Register new regulated document.

        Business rules:
        - document_number must be unique
        - template must exist and be active
        - All metadata references must be valid and active
        - Documents start in DRAFT state

        Args:
            document_number: Business identifier
            title: Document title
            template_id: Template UUID (every document has exactly one)
            document_type_id: DocumentType UUID
            submission_type_id: SubmissionType UUID
            regulatory_authority_id: RegulatoryAuthority UUID
            processing_stage_id: ProcessingStage UUID (usually DRAFT)
            validation_status_id: ValidationStatus UUID
            created_by: User ID who registered
            description: Document description (optional)

        Returns:
            Created Document

        Raises:
            DocumentServiceError: If validation fails
        """
        try:
            # Check document_number uniqueness
            if await self.doc_repo.find_by_document_number(document_number) is not None:
                logger.warning(f"Document number already exists: {document_number}")
                raise DocumentServiceError(
                    f"Document number '{document_number}' already exists"
                )

            # Validate template exists and is active
            template = await self.template_repo.read_by_id(template_id)
            if template is None or not template.active_flag:
                logger.error(f"Template not found or inactive: {template_id}")
                raise DocumentServiceError(f"Template not found or not active")

            # Use default processing stage and validation status if not provided
            # Default: processing_stage='Uploaded', validation_status='Pending'
            if processing_stage_id is None:
                processing_stage_id = await self.validation_service.get_default_processing_stage()
                if processing_stage_id is None:
                    logger.error("Could not retrieve default processing stage 'Uploaded'")
                    raise DocumentServiceError(
                        "Default processing stage not configured. Please ensure reference data is seeded."
                    )
                logger.debug(f"Using default processing stage: {processing_stage_id}")

            if validation_status_id is None:
                validation_status_id = await self.validation_service.get_default_validation_status()
                if validation_status_id is None:
                    logger.error("Could not retrieve default validation status 'Pending'")
                    raise DocumentServiceError(
                        "Default validation status not configured. Please ensure reference data is seeded."
                    )
                logger.debug(f"Using default validation status: {validation_status_id}")

            # Validate all metadata
            is_valid, errors = await self.validation_service.validate_all_document_metadata(
                document_type_id=document_type_id,
                submission_type_id=submission_type_id,
                regulatory_authority_id=regulatory_authority_id,
                processing_stage_id=processing_stage_id,
                validation_status_id=validation_status_id,
            )

            if not is_valid:
                logger.error(f"Document metadata validation failed: {errors}")
                raise DocumentServiceError(f"Metadata validation failed: {', '.join(errors)}")

            # Create document
            document = await self.doc_repo.create(
                document_number=document_number,
                title=title,
                description=description,
                document_type_id=document_type_id,
                submission_type_id=submission_type_id,
                regulatory_authority_id=regulatory_authority_id,
                template_id=template_id,
                processing_stage_id=processing_stage_id,
                validation_status_id=validation_status_id,
                current_version_id=None,
                created_by=created_by,
                updated_by=created_by,
            )

            logger.info(f"Registered document: {document_number} ({document.id})")
            return document

        except DocumentServiceError:
            raise
        except IntegrityError as e:
            logger.error(f"Integrity error registering document: {str(e)}")
            raise DocumentServiceError(f"Document registration failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Error registering document: {str(e)}")
            raise DocumentServiceError(f"Document registration failed: {str(e)}") from e

    async def associate_template(
        self, document_id: UUID, template_id: UUID, updated_by: str
    ) -> Document:
        """
        Change document's template association.

        Business rule: Every document references exactly one active template.

        Args:
            document_id: Document UUID
            template_id: New template UUID
            updated_by: User ID making the change

        Returns:
            Updated Document

        Raises:
            DocumentServiceError: If validation fails
        """
        try:
            # Validate document exists
            document = await self.doc_repo.read_by_id(document_id)
            if document is None:
                logger.error(f"Document not found: {document_id}")
                raise NotFoundError("Document not found", document_id)

            # Validate new template exists and is active
            template = await self.template_repo.read_by_id(template_id)
            if template is None or not template.active_flag:
                logger.error(f"Template not found or inactive: {template_id}")
                raise DocumentServiceError("Template not found or not active")

            # Update template association
            updated = await self.doc_repo.update(
                document_id, template_id=template_id, updated_by=updated_by
            )

            logger.info(f"Associated document {document_id} with template {template_id}")
            return updated

        except (DocumentServiceError, NotFoundError):
            raise
        except Exception as e:
            logger.error(f"Error associating template: {str(e)}")
            raise DocumentServiceError(f"Failed to associate template: {str(e)}") from e

    async def transition_lifecycle(
        self, document_id: UUID, new_stage_id: UUID, updated_by: str
    ) -> Document:
        """
        Transition document to new processing stage.

        Business rule: Enforce state machine with valid transitions only.

        Args:
            document_id: Document UUID
            new_stage_id: New ProcessingStage UUID
            updated_by: User ID making the transition

        Returns:
            Updated Document

        Raises:
            InvalidStateTransitionError: If transition not allowed
            DocumentServiceError: For other errors
        """
        try:
            # Note: This simplified implementation updates the stage directly.
            # A full implementation would map stages to lifecycle states and validate transitions.
            # For now, we accept any valid processing stage ID.

            # Validate document exists
            document = await self.doc_repo.read_by_id(document_id)
            if document is None:
                logger.error(f"Document not found: {document_id}")
                raise NotFoundError("Document not found", document_id)

            # Validate new stage exists and is active
            is_valid = await self.validation_service.validate_processing_stage(new_stage_id)
            if not is_valid:
                logger.error(f"Invalid or inactive ProcessingStage: {new_stage_id}")
                raise DocumentServiceError("Invalid or inactive processing stage")

            # Update processing stage
            updated = await self.doc_repo.update(
                document_id, processing_stage_id=new_stage_id, updated_by=updated_by
            )

            logger.info(f"Transitioned document {document_id} to stage {new_stage_id}")
            return updated

        except (DocumentServiceError, NotFoundError):
            raise
        except Exception as e:
            logger.error(f"Error transitioning lifecycle: {str(e)}")
            raise DocumentServiceError(f"Failed to transition lifecycle: {str(e)}") from e

    async def check_duplicate(self, sha256_checksum: str) -> bool:
        """
        Check if file already uploaded (duplicate prevention).

        Args:
            sha256_checksum: SHA-256 checksum

        Returns:
            True if duplicate exists, False otherwise
        """
        try:
            return await self.version_service.check_duplicate_checksum(sha256_checksum)
        except Exception as e:
            logger.error(f"Error checking duplicate: {str(e)}")
            raise DocumentServiceError(f"Failed to check duplicate: {str(e)}") from e

    async def get_document(self, document_id: UUID) -> Document:
        """Fetch document by ID (excludes soft-deleted)."""
        try:
            document = await self.doc_repo.read_by_id(document_id, include_deleted=False)
            if document is None:
                logger.error(f"Document not found: {document_id}")
                raise NotFoundError("Document not found", document_id)
            return document
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting document: {str(e)}")
            raise DocumentServiceError(f"Failed to get document: {str(e)}") from e

    async def get_documents(
        self,
        skip: int = 0,
        limit: int = 100,
        document_type_id: Optional[UUID] = None,
        submission_type_id: Optional[UUID] = None,
        regulatory_authority_id: Optional[UUID] = None,
        template_id: Optional[UUID] = None,
        processing_stage_id: Optional[UUID] = None,
        include_deleted: bool = False,
    ) -> tuple[list[Document], int]:
        """
        List documents with optional filtering.

        Args:
            skip: Pagination skip
            limit: Pagination limit
            document_type_id: Filter by type (optional)
            submission_type_id: Filter by submission type (optional)
            regulatory_authority_id: Filter by authority (optional)
            template_id: Filter by template (optional)
            processing_stage_id: Filter by stage (optional)
            include_deleted: Include soft-deleted documents

        Returns:
            Tuple of (documents, total_count)
        """
        try:
            return await self.doc_repo.find_by_filters(
                document_type_id=document_type_id,
                submission_type_id=submission_type_id,
                regulatory_authority_id=regulatory_authority_id,
                template_id=template_id,
                processing_stage_id=processing_stage_id,
                skip=skip,
                limit=limit,
                include_deleted=include_deleted,
            )
        except Exception as e:
            logger.error(f"Error listing documents: {str(e)}")
            raise DocumentServiceError(f"Failed to list documents: {str(e)}") from e

    async def soft_delete(self, document_id: UUID, updated_by: str) -> None:
        """
        Soft delete document and all its versions.

        Args:
            document_id: Document UUID
            updated_by: User ID making the deletion

        Raises:
            NotFoundError: If document not found
            DocumentServiceError: For other errors
        """
        try:
            # Validate document exists
            document = await self.doc_repo.read_by_id(document_id)
            if document is None:
                logger.error(f"Document not found: {document_id}")
                raise NotFoundError("Document not found", document_id)

            # Soft delete the document (cascade will soft-delete versions)
            await self.doc_repo.delete(document_id)
            logger.info(f"Soft-deleted document: {document_id}")

        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error deleting document: {str(e)}")
            raise DocumentServiceError(f"Failed to delete document: {str(e)}") from e

    async def get_document_with_versions(self, document_id: UUID) -> Document:
        """
        Fetch document with all versions eagerly loaded.

        Args:
            document_id: Document UUID

        Returns:
            Document with versions

        Raises:
            NotFoundError: If document not found
        """
        try:
            document = await self.get_document(document_id)
            # Document model already eagerly loads versions via lazy="selectin"
            return document
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting document with versions: {str(e)}")
            raise DocumentServiceError(f"Failed to get document: {str(e)}") from e
