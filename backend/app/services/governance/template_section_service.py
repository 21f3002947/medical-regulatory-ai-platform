"""
Template Section Service.

Manages template section hierarchies with validation of depth constraints
and parent-child relationships.
"""

import logging
from uuid import UUID
from typing import Optional

from app.models.governance.template_section import TemplateSection
from app.repositories.document_registry.template_section import TemplateSectionRepository
from app.repositories.document_registry.template import TemplateRepository
from app.repositories.base import NotFoundError, IntegrityError, DatabaseError

logger = logging.getLogger(__name__)

MAX_SECTION_DEPTH = 4


class HierarchyDepthError(Exception):
    """Raised when section hierarchy exceeds maximum depth."""

    def __init__(self, message: str, section_id: UUID, current_depth: int):
        self.message = message
        self.section_id = section_id
        self.current_depth = current_depth
        super().__init__(message)


class SectionServiceError(Exception):
    """Base exception for section service errors."""

    pass


class TemplateSectionService:
    """
    Manages template section hierarchies.

    Responsibilities:
    - Manage parent-child relationships
    - Validate maximum depth (4 levels: Part > Chapter > Section > Subsection)
    - Preserve section ordering
    - Enforce template ownership constraints
    """

    def __init__(
        self,
        section_repo: TemplateSectionRepository,
        template_repo: TemplateRepository,
    ) -> None:
        """
        Initialize TemplateSectionService.

        Args:
            section_repo: TemplateSectionRepository instance
            template_repo: TemplateRepository instance
        """
        self.section_repo = section_repo
        self.template_repo = template_repo
        logger.debug("Initialized TemplateSectionService")

    async def create_section(
        self,
        template_id: UUID,
        section_number: str,
        section_title: str,
        parent_section_id: Optional[UUID] = None,
        display_order: int = 0,
        required_flag: bool = True,
        expected_evidence_type_id: Optional[UUID] = None,
    ) -> TemplateSection:
        """
        Create template section.

        Business rules:
        - Template must exist
        - section_number must be unique within template
        - Parent section (if provided) must belong to same template
        - Hierarchy depth must not exceed 4 levels
        - display_order must be >= 0

        Args:
            template_id: Parent template UUID
            section_number: Section number (e.g., "2.1.3")
            section_title: Display title
            parent_section_id: Parent section UUID (None for root sections)
            display_order: Sort order (default 0)
            required_flag: Is section mandatory? (default True)
            expected_evidence_type_id: Expected evidence type (future use, optional)

        Returns:
            Created TemplateSection

        Raises:
            NotFoundError: If template or parent section not found
            HierarchyDepthError: If hierarchy exceeds max depth
            SectionServiceError: For other validation errors
        """
        try:
            # Validate template exists
            template = await self.template_repo.read_by_id(template_id)
            if template is None:
                logger.error(f"Template not found: {template_id}")
                raise NotFoundError("Template not found", template_id)

            # Validate section_number is unique within template
            existing = await self.section_repo.find_by_section_number(
                template_id, section_number
            )
            if existing is not None:
                logger.error(
                    f"Section number {section_number} already exists in template {template_id}"
                )
                raise SectionServiceError(
                    f"Section number {section_number} already exists in this template"
                )

            # Validate parent section (if provided)
            if parent_section_id:
                parent = await self.section_repo.read_by_id(parent_section_id)
                if parent is None:
                    logger.error(f"Parent section not found: {parent_section_id}")
                    raise NotFoundError("Parent section not found", parent_section_id)

                # Validate parent belongs to same template
                if parent.template_id != template_id:
                    logger.error(
                        f"Parent section {parent_section_id} does not belong to template {template_id}"
                    )
                    raise SectionServiceError(
                        f"Parent section must belong to same template"
                    )

                # Validate hierarchy depth (parent will be N, so this section will be N+1)
                parent_depth = await self.section_repo.calculate_depth(parent_section_id)
                if parent_depth >= MAX_SECTION_DEPTH:
                    logger.error(
                        f"Cannot add section to parent at depth {parent_depth} (max {MAX_SECTION_DEPTH})"
                    )
                    raise HierarchyDepthError(
                        f"Hierarchy exceeds maximum depth of {MAX_SECTION_DEPTH}",
                        parent_section_id,
                        parent_depth,
                    )

            # Validate display_order
            if display_order < 0:
                raise SectionServiceError("display_order must be >= 0")

            # Create section
            section = await self.section_repo.create(
                template_id=template_id,
                parent_section_id=parent_section_id,
                section_number=section_number,
                section_title=section_title,
                display_order=display_order,
                required_flag=required_flag,
                expected_evidence_type_id=expected_evidence_type_id,
                active_flag=True,
            )

            logger.info(
                f"Created section {section_number} in template {template_id}: {section.id}"
            )
            return section

        except (NotFoundError, HierarchyDepthError, SectionServiceError):
            raise
        except IntegrityError as e:
            logger.error(f"Integrity error creating section: {str(e)}")
            raise SectionServiceError(f"Section creation failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Error creating section: {str(e)}")
            raise SectionServiceError(f"Section creation failed: {str(e)}") from e

    async def update_section(
        self,
        section_id: UUID,
        section_title: Optional[str] = None,
        display_order: Optional[int] = None,
        required_flag: Optional[bool] = None,
    ) -> TemplateSection:
        """
        Update section metadata.

        Args:
            section_id: TemplateSection UUID
            section_title: Update title (optional)
            display_order: Update sort order (optional)
            required_flag: Update required flag (optional)

        Returns:
            Updated TemplateSection

        Raises:
            NotFoundError: If section not found
            SectionServiceError: For validation errors
        """
        try:
            section = await self.section_repo.read_by_id(section_id)
            if section is None:
                logger.error(f"Section not found: {section_id}")
                raise NotFoundError("Section not found", section_id)

            # Build update dict
            updates = {}
            if section_title is not None:
                updates["section_title"] = section_title
            if display_order is not None:
                if display_order < 0:
                    raise SectionServiceError("display_order must be >= 0")
                updates["display_order"] = display_order
            if required_flag is not None:
                updates["required_flag"] = required_flag

            if not updates:
                logger.debug(f"No updates for section {section_id}")
                return section

            updated = await self.section_repo.update(section_id, **updates)
            logger.info(f"Updated section {section_id}")
            return updated

        except (NotFoundError, SectionServiceError):
            raise
        except Exception as e:
            logger.error(f"Error updating section: {str(e)}")
            raise SectionServiceError(f"Failed to update section: {str(e)}") from e

    async def move_section(
        self,
        section_id: UUID,
        new_parent_section_id: Optional[UUID] = None,
        new_display_order: Optional[int] = None,
    ) -> TemplateSection:
        """
        Move section in hierarchy (change parent and/or order).

        Args:
            section_id: TemplateSection UUID
            new_parent_section_id: New parent (None for root)
            new_display_order: New sort order (optional)

        Returns:
            Updated TemplateSection

        Raises:
            NotFoundError: If section or parent not found
            HierarchyDepthError: If would exceed max depth
            SectionServiceError: For other errors
        """
        try:
            section = await self.section_repo.read_by_id(section_id)
            if section is None:
                logger.error(f"Section not found: {section_id}")
                raise NotFoundError("Section not found", section_id)

            # If parent is changing, validate new parent
            if new_parent_section_id is not None:
                new_parent = await self.section_repo.read_by_id(new_parent_section_id)
                if new_parent is None:
                    logger.error(f"Parent section not found: {new_parent_section_id}")
                    raise NotFoundError("Parent section not found", new_parent_section_id)

                # Validate parent belongs to same template
                if new_parent.template_id != section.template_id:
                    raise SectionServiceError(
                        "Parent section must belong to same template"
                    )

                # Validate hierarchy depth
                parent_depth = await self.section_repo.calculate_depth(
                    new_parent_section_id
                )
                if parent_depth >= MAX_SECTION_DEPTH:
                    logger.error(
                        f"Cannot move section to parent at depth {parent_depth} (max {MAX_SECTION_DEPTH})"
                    )
                    raise HierarchyDepthError(
                        f"Hierarchy exceeds maximum depth of {MAX_SECTION_DEPTH}",
                        new_parent_section_id,
                        parent_depth,
                    )

            # Build update dict
            updates = {}
            if new_parent_section_id is not None:
                updates["parent_section_id"] = new_parent_section_id
            if new_display_order is not None:
                if new_display_order < 0:
                    raise SectionServiceError("display_order must be >= 0")
                updates["display_order"] = new_display_order

            if not updates:
                logger.debug(f"No moves for section {section_id}")
                return section

            updated = await self.section_repo.update(section_id, **updates)
            logger.info(f"Moved section {section_id}")
            return updated

        except (NotFoundError, HierarchyDepthError, SectionServiceError):
            raise
        except Exception as e:
            logger.error(f"Error moving section: {str(e)}")
            raise SectionServiceError(f"Failed to move section: {str(e)}") from e

    async def get_section(self, section_id: UUID) -> TemplateSection:
        """Fetch section by ID."""
        try:
            section = await self.section_repo.read_by_id(section_id)
            if section is None:
                logger.error(f"Section not found: {section_id}")
                raise NotFoundError("Section not found", section_id)
            return section
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting section: {str(e)}")
            raise SectionServiceError(f"Failed to get section: {str(e)}") from e

    async def get_sections(
        self, template_id: UUID, parent_section_id: Optional[UUID] = None
    ) -> list[TemplateSection]:
        """Get sections for template (or children of parent)."""
        try:
            sections = await self.section_repo.find_by_parent(
                parent_section_id, template_id
            )
            return sections
        except Exception as e:
            logger.error(f"Error getting sections: {str(e)}")
            raise SectionServiceError(f"Failed to get sections: {str(e)}") from e

    async def validate_hierarchy_depth(self, section_id: UUID) -> bool:
        """Check if section depth is within limit (max 4 levels)."""
        try:
            is_valid = await self.section_repo.check_hierarchy_depth(
                section_id, max_depth=MAX_SECTION_DEPTH
            )
            return is_valid
        except Exception as e:
            logger.error(f"Error validating hierarchy depth: {str(e)}")
            raise SectionServiceError(f"Failed to validate depth: {str(e)}") from e

    async def deactivate_section(self, section_id: UUID) -> TemplateSection:
        """Deactivate section (set active_flag=false)."""
        try:
            section = await self.section_repo.update(section_id, active_flag=False)
            logger.info(f"Deactivated section {section_id}")
            return section
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error deactivating section: {str(e)}")
            raise SectionServiceError(f"Failed to deactivate section: {str(e)}") from e

    async def activate_section(self, section_id: UUID) -> TemplateSection:
        """Activate section (set active_flag=true)."""
        try:
            section = await self.section_repo.update(section_id, active_flag=True)
            logger.info(f"Activated section {section_id}")
            return section
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error activating section: {str(e)}")
            raise SectionServiceError(f"Failed to activate section: {str(e)}") from e
