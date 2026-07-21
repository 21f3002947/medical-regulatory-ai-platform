"""
Template Service.

Manages regulatory document templates that define structure and requirements
for regulated documents.
"""

import logging
from uuid import UUID
from typing import Optional

from app.models.governance.template import Template
from app.repositories.document_registry.template import TemplateRepository
from app.repositories.document_registry.template_section import TemplateSectionRepository
from app.repositories.base import NotFoundError, IntegrityError, DatabaseError
from app.services.governance.metadata_validation_service import MetadataValidationService

logger = logging.getLogger(__name__)


class TemplateServiceError(Exception):
    """Base exception for template service errors."""

    pass


class TemplateService:
    """
    Manages regulatory templates.

    Responsibilities:
    - Register templates
    - Activate/deactivate templates
    - Validate template compatibility
    - Prevent duplicate template names
    """

    def __init__(
        self,
        template_repo: TemplateRepository,
        section_repo: TemplateSectionRepository,
        validation_service: MetadataValidationService,
    ) -> None:
        """
        Initialize TemplateService.

        Args:
            template_repo: TemplateRepository instance
            section_repo: TemplateSectionRepository instance
            validation_service: MetadataValidationService instance
        """
        self.template_repo = template_repo
        self.section_repo = section_repo
        self.validation_service = validation_service
        logger.debug("Initialized TemplateService")

    async def register_template(
        self,
        template_name: str,
        template_version: str,
        template_type_id: UUID,
        regulatory_authority_id: UUID,
        description: Optional[str] = None,
    ) -> Template:
        """
        Register new regulatory template.

        Business rules:
        - template_name must be unique
        - template_type_id must be valid and active
        - regulatory_authority_id must be valid and active

        Args:
            template_name: Template name (e.g., "ICH E3 CSR")
            template_version: Version identifier (e.g., "1.0")
            template_type_id: TemplateType UUID
            regulatory_authority_id: RegulatoryAuthority UUID
            description: Template description (optional)

        Returns:
            Created Template

        Raises:
            TemplateServiceError: If validation fails or name already exists
        """
        try:
            # Check name uniqueness
            if await self.template_repo.check_name_exists(template_name):
                logger.warning(f"Template name already exists: {template_name}")
                raise TemplateServiceError(
                    f"Template name '{template_name}' already exists"
                )

            # Validate metadata
            is_valid, errors = await self.validation_service.validate_all_document_metadata(
                document_type_id=template_type_id,  # type_id used as doc_type_id
                submission_type_id=template_type_id,  # placeholder, not really used
                regulatory_authority_id=regulatory_authority_id,
                processing_stage_id=template_type_id,  # placeholder
                validation_status_id=template_type_id,  # placeholder
            )

            # Simpler validation: just check type and authority
            type_valid = await self.validation_service.validate_template_type(
                template_type_id
            )
            authority_valid = await self.validation_service.validate_regulatory_authority(
                regulatory_authority_id
            )

            if not type_valid or not authority_valid:
                errors = []
                if not type_valid:
                    errors.append(f"Invalid or inactive TemplateType: {template_type_id}")
                if not authority_valid:
                    errors.append(
                        f"Invalid or inactive RegulatoryAuthority: {regulatory_authority_id}"
                    )
                logger.error(f"Template validation failed: {errors}")
                raise TemplateServiceError(f"Template validation failed: {', '.join(errors)}")

            # Create template
            template = await self.template_repo.create(
                template_name=template_name,
                template_version=template_version,
                template_type_id=template_type_id,
                regulatory_authority_id=regulatory_authority_id,
                description=description,
                active_flag=True,
            )

            logger.info(f"Registered template: {template_name} (v{template_version})")
            return template

        except TemplateServiceError:
            raise
        except IntegrityError as e:
            logger.error(f"Integrity error registering template: {str(e)}")
            raise TemplateServiceError(f"Template registration failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Error registering template: {str(e)}")
            raise TemplateServiceError(f"Template registration failed: {str(e)}") from e

    async def activate_template(self, template_id: UUID) -> Template:
        """
        Activate template (set active_flag=true).

        Makes template available for new document associations.

        Args:
            template_id: Template UUID

        Returns:
            Updated Template

        Raises:
            NotFoundError: If template not found
            TemplateServiceError: For other errors
        """
        try:
            template = await self.template_repo.update(template_id, active_flag=True)
            logger.info(f"Activated template: {template_id}")
            return template
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error activating template: {str(e)}")
            raise TemplateServiceError(f"Failed to activate template: {str(e)}") from e

    async def deactivate_template(self, template_id: UUID) -> Template:
        """
        Deactivate template (set active_flag=false).

        Prevents new document associations but preserves existing ones.

        Args:
            template_id: Template UUID

        Returns:
            Updated Template

        Raises:
            NotFoundError: If template not found
            TemplateServiceError: For other errors
        """
        try:
            template = await self.template_repo.update(template_id, active_flag=False)
            logger.info(f"Deactivated template: {template_id}")
            return template
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error deactivating template: {str(e)}")
            raise TemplateServiceError(f"Failed to deactivate template: {str(e)}") from e

    async def get_template(self, template_id: UUID) -> Template:
        """
        Fetch template by ID.

        Args:
            template_id: Template UUID

        Returns:
            Template entity

        Raises:
            NotFoundError: If template not found
        """
        try:
            template = await self.template_repo.read_by_id(template_id)
            if template is None:
                logger.error(f"Template not found: {template_id}")
                raise NotFoundError("Template not found", template_id)
            return template
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting template: {str(e)}")
            raise TemplateServiceError(f"Failed to get template: {str(e)}") from e

    async def get_templates(
        self,
        skip: int = 0,
        limit: int = 100,
        template_type_id: Optional[UUID] = None,
        regulatory_authority_id: Optional[UUID] = None,
        active_only: bool = True,
    ) -> tuple[list[Template], int]:
        """
        List templates with optional filtering.

        Args:
            skip: Pagination skip
            limit: Pagination limit
            template_type_id: Filter by type (optional)
            regulatory_authority_id: Filter by authority (optional)
            active_only: Only active templates (default True)

        Returns:
            Tuple of (templates, total_count)
        """
        try:
            # Use filtering based on provided parameters
            if template_type_id:
                return await self.template_repo.find_by_template_type(
                    template_type_id, skip=skip, limit=limit, active_only=active_only
                )
            elif regulatory_authority_id:
                return await self.template_repo.find_by_regulatory_authority(
                    regulatory_authority_id, skip=skip, limit=limit, active_only=active_only
                )
            else:
                if active_only:
                    return await self.template_repo.find_active_templates(
                        skip=skip, limit=limit
                    )
                else:
                    return await self.template_repo.read_all(skip=skip, limit=limit)
        except Exception as e:
            logger.error(f"Error listing templates: {str(e)}")
            raise TemplateServiceError(f"Failed to list templates: {str(e)}") from e

    async def get_template_with_sections(self, template_id: UUID) -> Template:
        """
        Fetch template with all sections eagerly loaded.

        Args:
            template_id: Template UUID

        Returns:
            Template with sections

        Raises:
            NotFoundError: If template not found
        """
        try:
            template = await self.template_repo.find_with_sections(template_id)
            if template is None:
                logger.error(f"Template not found: {template_id}")
                raise NotFoundError("Template not found", template_id)
            return template
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting template with sections: {str(e)}")
            raise TemplateServiceError(f"Failed to get template: {str(e)}") from e

    async def update_template(
        self, template_id: UUID, description: Optional[str] = None
    ) -> Template:
        """
        Update template metadata (name and version are immutable).

        Args:
            template_id: Template UUID
            description: Update description (optional)

        Returns:
            Updated Template

        Raises:
            NotFoundError: If template not found
            TemplateServiceError: For other errors
        """
        try:
            if description is None:
                logger.debug(f"No updates for template {template_id}")
                return await self.get_template(template_id)

            template = await self.template_repo.update(template_id, description=description)
            logger.info(f"Updated template: {template_id}")
            return template
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error updating template: {str(e)}")
            raise TemplateServiceError(f"Failed to update template: {str(e)}") from e

    async def validate_template_compatibility(
        self, template_id: UUID, regulatory_authority_id: UUID
    ) -> bool:
        """
        Check if template matches regulatory authority.

        Args:
            template_id: Template UUID
            regulatory_authority_id: RegulatoryAuthority UUID

        Returns:
            True if compatible, False otherwise
        """
        try:
            template = await self.get_template(template_id)
            return template.regulatory_authority_id == regulatory_authority_id
        except NotFoundError:
            logger.warning(f"Template not found for compatibility check: {template_id}")
            return False
        except Exception as e:
            logger.error(f"Error validating template compatibility: {str(e)}")
            raise TemplateServiceError(f"Failed to validate compatibility: {str(e)}") from e
