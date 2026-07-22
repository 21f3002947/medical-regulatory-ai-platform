"""
Metadata Validation Service.

Validates references to Milestone 1B lookup entities and ensures metadata
consistency across the platform.
"""

import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.base import NotFoundError, DatabaseError
from app.models.reference.document_type import DocumentType
from app.models.reference.evidence_type import EvidenceType
from app.models.reference.processing_stage import ProcessingStage
from app.models.regulatory.submission_type import SubmissionType
from app.models.regulatory.regulatory_authority import RegulatoryAuthority
from app.models.regulatory.template_type import TemplateType
from app.models.validation.validation_status import ValidationStatus

logger = logging.getLogger(__name__)


class MetadataValidationError(Exception):
    """Raised when metadata validation fails."""

    def __init__(self, message: str, errors: list[str] | None = None):
        self.message = message
        self.errors = errors or []
        super().__init__(message)


class MetadataValidationService:
    """
    Validates metadata references to Milestone 1B lookup entities.

    Ensures all document, template, and version metadata references
    valid, active lookup values.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize MetadataValidationService."""
        self.session = session
        logger.debug("Initialized MetadataValidationService")

    async def validate_document_type(
        self, document_type_id: UUID, require_active: bool = True
    ) -> bool:
        """
        Validate document type exists and is active (if required).

        Args:
            document_type_id: DocumentType UUID
            require_active: Require is_active=true (default True)

        Returns:
            True if valid, False otherwise
        """
        try:
            from sqlalchemy import select

            query = select(DocumentType).where(DocumentType.id == document_type_id)
            result = await self.session.execute(query)
            doc_type = result.scalar_one_or_none()

            if doc_type is None:
                logger.warning(f"DocumentType not found: {document_type_id}")
                return False

            if require_active and not doc_type.is_active:
                logger.warning(f"DocumentType not active: {document_type_id}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error validating document type: {str(e)}")
            raise DatabaseError(f"Error validating document type: {str(e)}") from e

    async def validate_submission_type(
        self, submission_type_id: UUID, require_active: bool = True
    ) -> bool:
        """Validate submission type exists and is active (if required)."""
        try:
            from sqlalchemy import select

            query = select(SubmissionType).where(SubmissionType.id == submission_type_id)
            result = await self.session.execute(query)
            sub_type = result.scalar_one_or_none()

            if sub_type is None:
                logger.warning(f"SubmissionType not found: {submission_type_id}")
                return False

            if require_active and not sub_type.is_active:
                logger.warning(f"SubmissionType not active: {submission_type_id}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error validating submission type: {str(e)}")
            raise DatabaseError(f"Error validating submission type: {str(e)}") from e

    async def validate_regulatory_authority(
        self, regulatory_authority_id: UUID, require_active: bool = True
    ) -> bool:
        """Validate regulatory authority exists and is active (if required)."""
        try:
            from sqlalchemy import select

            query = select(RegulatoryAuthority).where(
                RegulatoryAuthority.id == regulatory_authority_id
            )
            result = await self.session.execute(query)
            authority = result.scalar_one_or_none()

            if authority is None:
                logger.warning(
                    f"RegulatoryAuthority not found: {regulatory_authority_id}"
                )
                return False

            if require_active and not authority.is_active:
                logger.warning(f"RegulatoryAuthority not active: {regulatory_authority_id}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error validating regulatory authority: {str(e)}")
            raise DatabaseError(f"Error validating authority: {str(e)}") from e

    async def validate_template_type(
        self, template_type_id: UUID, require_active: bool = True
    ) -> bool:
        """Validate template type exists and is active (if required)."""
        try:
            from sqlalchemy import select

            query = select(TemplateType).where(TemplateType.id == template_type_id)
            result = await self.session.execute(query)
            temp_type = result.scalar_one_or_none()

            if temp_type is None:
                logger.warning(f"TemplateType not found: {template_type_id}")
                return False

            if require_active and not temp_type.is_active:
                logger.warning(f"TemplateType not active: {template_type_id}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error validating template type: {str(e)}")
            raise DatabaseError(f"Error validating template type: {str(e)}") from e

    async def validate_processing_stage(
        self, processing_stage_id: UUID, require_active: bool = True
    ) -> bool:
        """Validate processing stage exists and is active (if required)."""
        try:
            from sqlalchemy import select

            query = select(ProcessingStage).where(ProcessingStage.id == processing_stage_id)
            result = await self.session.execute(query)
            stage = result.scalar_one_or_none()

            if stage is None:
                logger.warning(f"ProcessingStage not found: {processing_stage_id}")
                return False

            if require_active and not stage.is_active:
                logger.warning(f"ProcessingStage not active: {processing_stage_id}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error validating processing stage: {str(e)}")
            raise DatabaseError(f"Error validating stage: {str(e)}") from e

    async def validate_validation_status(
        self, validation_status_id: UUID, require_active: bool = True
    ) -> bool:
        """Validate validation status exists and is active (if required)."""
        try:
            from sqlalchemy import select

            query = select(ValidationStatus).where(ValidationStatus.id == validation_status_id)
            result = await self.session.execute(query)
            status = result.scalar_one_or_none()

            if status is None:
                logger.warning(f"ValidationStatus not found: {validation_status_id}")
                return False

            if require_active and not status.is_active:
                logger.warning(f"ValidationStatus not active: {validation_status_id}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error validating validation status: {str(e)}")
            raise DatabaseError(f"Error validating status: {str(e)}") from e

    async def validate_evidence_type(
        self, evidence_type_id: UUID | None, require_active: bool = True
    ) -> bool:
        """Validate evidence type exists and is active (if required)."""
        if evidence_type_id is None:
            return True  # Optional field

        try:
            from sqlalchemy import select

            query = select(EvidenceType).where(EvidenceType.id == evidence_type_id)
            result = await self.session.execute(query)
            etype = result.scalar_one_or_none()

            if etype is None:
                logger.warning(f"EvidenceType not found: {evidence_type_id}")
                return False

            if require_active and not etype.is_active:
                logger.warning(f"EvidenceType not active: {evidence_type_id}")
                return False

            return True
        except Exception as e:
            logger.error(f"Error validating evidence type: {str(e)}")
            raise DatabaseError(f"Error validating evidence type: {str(e)}") from e

    async def validate_all_document_metadata(
        self,
        document_type_id: UUID,
        submission_type_id: UUID,
        regulatory_authority_id: UUID,
        processing_stage_id: UUID | None = None,
        validation_status_id: UUID | None = None,
    ) -> tuple[bool, list[str]]:
        """
        Validate all document metadata references.

        Args:
            document_type_id: DocumentType UUID
            submission_type_id: SubmissionType UUID
            regulatory_authority_id: RegulatoryAuthority UUID
            processing_stage_id: ProcessingStage UUID (optional - skipped if None)
            validation_status_id: ValidationStatus UUID (optional - skipped if None)

        Returns:
            Tuple of (is_valid, list_of_errors)
        """
        errors = []

        # Validate each reference
        if not await self.validate_document_type(document_type_id):
            errors.append(f"Invalid or inactive DocumentType: {document_type_id}")

        if not await self.validate_submission_type(submission_type_id):
            errors.append(f"Invalid or inactive SubmissionType: {submission_type_id}")

        if not await self.validate_regulatory_authority(regulatory_authority_id):
            errors.append(
                f"Invalid or inactive RegulatoryAuthority: {regulatory_authority_id}"
            )

        if processing_stage_id is not None and not await self.validate_processing_stage(processing_stage_id):
            errors.append(f"Invalid or inactive ProcessingStage: {processing_stage_id}")

        if validation_status_id is not None and not await self.validate_validation_status(validation_status_id):
            errors.append(f"Invalid or inactive ValidationStatus: {validation_status_id}")

        is_valid = len(errors) == 0

        if is_valid:
            logger.debug("All document metadata validated successfully")
        else:
            logger.warning(f"Document metadata validation failed: {errors}")

        return is_valid, errors

    async def validate_authority_compatibility(
        self, regulatory_authority_id: UUID, template_type_id: UUID
    ) -> bool:
        """
        Check if template type is valid for regulatory authority.

        Currently implemented as a simple existence check.
        Future: Could implement cross-reference validation if needed.

        Args:
            regulatory_authority_id: RegulatoryAuthority UUID
            template_type_id: TemplateType UUID

        Returns:
            True if compatible, False otherwise
        """
        try:
            # Validate both exist and are active
            authority_valid = await self.validate_regulatory_authority(
                regulatory_authority_id
            )
            template_type_valid = await self.validate_template_type(template_type_id)

            if not authority_valid or not template_type_valid:
                return False

            # Currently: any active authority works with any active template type
            # Future: Implement cross-reference table if needed
            return True
        except Exception as e:
            logger.error(f"Error validating authority compatibility: {str(e)}")
            raise DatabaseError(f"Error validating compatibility: {str(e)}") from e

    async def get_default_processing_stage(self) -> UUID | None:
        """
        Retrieve the default processing stage (Uploaded) for new documents.

        Returns:
            UUID of the 'Uploaded' processing stage, or None if not found
        """
        try:
            from sqlalchemy import select

            query = select(ProcessingStage).where(
                ProcessingStage.name == "Uploaded"
            )
            result = await self.session.execute(query)
            stage = result.scalar_one_or_none()

            if stage is None:
                logger.error("Default ProcessingStage 'Uploaded' not found in database")
                return None

            if not stage.is_active:
                logger.error("Default ProcessingStage 'Uploaded' is not active")
                return None

            return stage.id
        except Exception as e:
            logger.error(f"Error retrieving default processing stage: {str(e)}")
            return None

    async def get_default_validation_status(self) -> UUID | None:
        """
        Retrieve the default validation status (Pending) for new documents.

        Returns:
            UUID of the 'Pending' validation status, or None if not found
        """
        try:
            from sqlalchemy import select

            query = select(ValidationStatus).where(
                ValidationStatus.name == "Pending"
            )
            result = await self.session.execute(query)
            status = result.scalar_one_or_none()

            if status is None:
                logger.error("Default ValidationStatus 'Pending' not found in database")
                return None

            if not status.is_active:
                logger.error("Default ValidationStatus 'Pending' is not active")
                return None

            return status.id
        except Exception as e:
            logger.error(f"Error retrieving default validation status: {str(e)}")
            return None
