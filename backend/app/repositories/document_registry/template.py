"""
Template Repository.

Specialized repository for Template entities with lookups,
filtering, and template-specific queries.
"""

import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.governance.template import Template
from app.repositories.base import BaseRepository, DatabaseError

logger = logging.getLogger(__name__)


class TemplateRepository(BaseRepository[Template]):
    """
    Repository for Template entity.

    Provides CRUD operations plus specialized queries for templates
    including lookups by name, type, authority, and active status.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize TemplateRepository."""
        super().__init__(Template, session)

    async def find_by_name(
        self, template_name: str, include_deleted: bool = False
    ) -> Optional[Template]:
        """
        Find template by unique name.

        Args:
            template_name: Template name (e.g., "ICH E3 CSR")
            include_deleted: Include soft-deleted records

        Returns:
            Template if found, None otherwise
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(Template.template_name == template_name)
            result = await self.session.execute(query)
            template = result.scalar_one_or_none()
            return template
        except Exception as e:
            logger.error(f"Error finding template by name {template_name}: {str(e)}")
            raise DatabaseError(f"Error finding template: {str(e)}") from e

    async def find_active_templates(
        self, skip: int = 0, limit: int = 100
    ) -> tuple[list[Template], int]:
        """
        Get all active templates.

        Args:
            skip: Pagination skip
            limit: Pagination limit

        Returns:
            Tuple of (templates, total_count)
        """
        try:
            query = select(Template).where(
                and_(
                    Template.active_flag == True,
                    Template.is_deleted == False,
                )
            )

            # Count total
            count_result = await self.session.execute(query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            templates = result.scalars().all()

            return templates, total
        except Exception as e:
            logger.error(f"Error finding active templates: {str(e)}")
            raise DatabaseError(f"Error finding templates: {str(e)}") from e

    async def find_by_regulatory_authority(
        self,
        authority_id: UUID,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True,
        include_deleted: bool = False,
    ) -> tuple[list[Template], int]:
        """
        Get templates for regulatory authority.

        Args:
            authority_id: RegulatoryAuthority UUID
            skip: Pagination skip
            limit: Pagination limit
            active_only: Only active templates
            include_deleted: Include soft-deleted records

        Returns:
            Tuple of (templates, total_count)
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(Template.regulatory_authority_id == authority_id)

            if active_only:
                query = query.where(Template.active_flag == True)

            # Count total
            count_query = select(Template).where(
                Template.regulatory_authority_id == authority_id
            )
            if active_only:
                count_query = count_query.where(Template.active_flag == True)
            if not include_deleted:
                count_query = count_query.where(Template.is_deleted == False)
            count_result = await self.session.execute(count_query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            templates = result.scalars().all()

            return templates, total
        except Exception as e:
            logger.error(f"Error finding templates by authority {authority_id}: {str(e)}")
            raise DatabaseError(f"Error finding templates: {str(e)}") from e

    async def find_by_template_type(
        self,
        template_type_id: UUID,
        skip: int = 0,
        limit: int = 100,
        active_only: bool = True,
        include_deleted: bool = False,
    ) -> tuple[list[Template], int]:
        """
        Get templates of specific type.

        Args:
            template_type_id: TemplateType UUID
            skip: Pagination skip
            limit: Pagination limit
            active_only: Only active templates
            include_deleted: Include soft-deleted records

        Returns:
            Tuple of (templates, total_count)
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(Template.template_type_id == template_type_id)

            if active_only:
                query = query.where(Template.active_flag == True)

            # Count total
            count_query = select(Template).where(
                Template.template_type_id == template_type_id
            )
            if active_only:
                count_query = count_query.where(Template.active_flag == True)
            if not include_deleted:
                count_query = count_query.where(Template.is_deleted == False)
            count_result = await self.session.execute(count_query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            templates = result.scalars().all()

            return templates, total
        except Exception as e:
            logger.error(f"Error finding templates by type {template_type_id}: {str(e)}")
            raise DatabaseError(f"Error finding templates: {str(e)}") from e

    async def check_name_exists(
        self, template_name: str, exclude_id: Optional[UUID] = None
    ) -> bool:
        """
        Check if template name already exists (for uniqueness validation).

        Args:
            template_name: Template name to check
            exclude_id: Exclude specific template ID (for updates)

        Returns:
            True if name exists, False otherwise
        """
        try:
            query = select(Template).where(
                and_(
                    Template.template_name == template_name,
                    Template.is_deleted == False,
                )
            )

            if exclude_id:
                query = query.where(Template.id != exclude_id)

            result = await self.session.execute(query)
            template = result.scalar_one_or_none()
            return template is not None
        except Exception as e:
            logger.error(f"Error checking template name existence: {str(e)}")
            raise DatabaseError(f"Error checking name: {str(e)}") from e

    async def count_active(self) -> int:
        """
        Count active templates.

        Returns:
            Count of active templates
        """
        try:
            query = select(Template).where(
                and_(
                    Template.active_flag == True,
                    Template.is_deleted == False,
                )
            )
            result = await self.session.execute(query)
            templates = result.scalars().all()
            return len(templates)
        except Exception as e:
            logger.error(f"Error counting active templates: {str(e)}")
            raise DatabaseError(f"Error counting templates: {str(e)}") from e

    async def find_with_sections(self, template_id: UUID) -> Optional[Template]:
        """
        Fetch template with all sections eagerly loaded.

        Args:
            template_id: Template UUID

        Returns:
            Template with sections if found, None otherwise
        """
        try:
            # BaseRepository with joined relationships should already load sections
            # due to lazy="selectin" in Template model
            template = await self.read_by_id(template_id, include_deleted=False)
            return template
        except Exception as e:
            logger.error(f"Error finding template with sections {template_id}: {str(e)}")
            raise DatabaseError(f"Error finding template: {str(e)}") from e
