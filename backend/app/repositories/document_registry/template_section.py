"""
Template Section Repository.

Specialized repository for TemplateSection entities with hierarchy
management, depth calculation, and parent-child relationship queries.
"""

import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.governance.template_section import TemplateSection
from app.repositories.base import BaseRepository, DatabaseError

logger = logging.getLogger(__name__)


class TemplateSectionRepository(BaseRepository[TemplateSection]):
    """
    Repository for TemplateSection entity.

    Manages template section hierarchies with:
    - Parent-child relationships
    - Depth calculation and validation
    - Sibling ordering
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize TemplateSectionRepository."""
        super().__init__(TemplateSection, session)

    async def find_by_template(
        self, template_id: UUID, include_deleted: bool = False
    ) -> list[TemplateSection]:
        """
        Get all sections for a template.

        Args:
            template_id: Template UUID
            include_deleted: Include soft-deleted sections

        Returns:
            List of TemplateSection records
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(TemplateSection.template_id == template_id)
            query = query.order_by(TemplateSection.display_order.asc())
            result = await self.session.execute(query)
            sections = result.scalars().all()
            return sections
        except Exception as e:
            logger.error(f"Error finding sections for template {template_id}: {str(e)}")
            raise DatabaseError(f"Error finding sections: {str(e)}") from e

    async def find_by_parent(
        self,
        parent_section_id: Optional[UUID],
        template_id: UUID,
        include_deleted: bool = False,
    ) -> list[TemplateSection]:
        """
        Get child sections of a parent (or root if parent_id is None).

        Args:
            parent_section_id: Parent section UUID (None for root sections)
            template_id: Template UUID (must match parent template)
            include_deleted: Include soft-deleted sections

        Returns:
            List of child TemplateSection records
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(
                and_(
                    TemplateSection.template_id == template_id,
                    TemplateSection.parent_section_id == parent_section_id,
                )
            )
            query = query.order_by(TemplateSection.display_order.asc())
            result = await self.session.execute(query)
            sections = result.scalars().all()
            return sections
        except Exception as e:
            logger.error(f"Error finding sections by parent {parent_section_id}: {str(e)}")
            raise DatabaseError(f"Error finding sections: {str(e)}") from e

    async def find_by_section_number(
        self, template_id: UUID, section_number: str, include_deleted: bool = False
    ) -> Optional[TemplateSection]:
        """
        Find section by section_number within template.

        Args:
            template_id: Template UUID
            section_number: Section number (e.g., "2.1.3")
            include_deleted: Include soft-deleted sections

        Returns:
            TemplateSection if found, None otherwise
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(
                and_(
                    TemplateSection.template_id == template_id,
                    TemplateSection.section_number == section_number,
                )
            )
            result = await self.session.execute(query)
            section = result.scalar_one_or_none()
            return section
        except Exception as e:
            logger.error(
                f"Error finding section {section_number} in template {template_id}: {str(e)}"
            )
            raise DatabaseError(f"Error finding section: {str(e)}") from e

    async def calculate_depth(self, section_id: UUID) -> int:
        """
        Calculate depth of section in hierarchy.

        Root sections = depth 1
        Children of root = depth 2
        Grandchildren = depth 3
        Great-grandchildren = depth 4

        Args:
            section_id: Section UUID

        Returns:
            Depth level (1-based)
        """
        try:
            depth = 1
            section = await self.read_by_id(section_id)

            while section and section.parent_section_id:
                depth += 1
                section = await self.read_by_id(section.parent_section_id)

            return depth
        except Exception as e:
            logger.error(f"Error calculating depth for section {section_id}: {str(e)}")
            raise DatabaseError(f"Error calculating depth: {str(e)}") from e

    async def check_hierarchy_depth(self, section_id: UUID, max_depth: int = 4) -> bool:
        """
        Check if section depth is within limit.

        Default max depth is 4 (Part > Chapter > Section > Subsection).

        Args:
            section_id: Section UUID
            max_depth: Maximum allowed depth (default 4)

        Returns:
            True if depth <= max_depth, False otherwise
        """
        try:
            depth = await self.calculate_depth(section_id)
            return depth <= max_depth
        except Exception as e:
            logger.error(f"Error checking hierarchy depth for section {section_id}: {str(e)}")
            raise DatabaseError(f"Error checking depth: {str(e)}") from e

    async def find_all_ancestors(self, section_id: UUID) -> list[TemplateSection]:
        """
        Get all parent sections up to root.

        Returns list ordered from direct parent to root.

        Args:
            section_id: Section UUID

        Returns:
            List of ancestor sections (may be empty for root)
        """
        try:
            ancestors = []
            section = await self.read_by_id(section_id)

            while section and section.parent_section_id:
                parent = await self.read_by_id(section.parent_section_id)
                if parent:
                    ancestors.append(parent)
                    section = parent
                else:
                    break

            return ancestors
        except Exception as e:
            logger.error(f"Error finding ancestors for section {section_id}: {str(e)}")
            raise DatabaseError(f"Error finding ancestors: {str(e)}") from e

    async def find_all_descendants(self, section_id: UUID) -> list[TemplateSection]:
        """
        Get all child sections recursively.

        Args:
            section_id: Section UUID

        Returns:
            List of all descendant sections
        """
        try:
            descendants = []

            async def collect_descendants(parent_id: UUID) -> None:
                """Recursively collect all children."""
                section = await self.read_by_id(parent_id)
                if section and section.children:
                    for child in section.children:
                        descendants.append(child)
                        await collect_descendants(child.id)

            await collect_descendants(section_id)
            return descendants
        except Exception as e:
            logger.error(f"Error finding descendants for section {section_id}: {str(e)}")
            raise DatabaseError(f"Error finding descendants: {str(e)}") from e

    async def count_children(self, parent_section_id: UUID) -> int:
        """
        Count direct children of a section.

        Args:
            parent_section_id: Parent section UUID

        Returns:
            Count of direct children
        """
        try:
            query = select(TemplateSection).where(
                and_(
                    TemplateSection.parent_section_id == parent_section_id,
                    TemplateSection.is_deleted == False,
                )
            )
            result = await self.session.execute(query)
            sections = result.scalars().all()
            return len(sections)
        except Exception as e:
            logger.error(f"Error counting children for section {parent_section_id}: {str(e)}")
            raise DatabaseError(f"Error counting children: {str(e)}") from e

    async def validate_parent_belongs_to_template(
        self, parent_section_id: UUID, template_id: UUID
    ) -> bool:
        """
        Ensure parent section belongs to same template.

        Business rule: parent_section_id must reference a section
        in the same template.

        Args:
            parent_section_id: Parent section UUID
            template_id: Template UUID

        Returns:
            True if parent belongs to template, False otherwise
        """
        try:
            parent = await self.read_by_id(parent_section_id)
            if parent is None:
                return False
            return parent.template_id == template_id
        except Exception as e:
            logger.error(f"Error validating parent template: {str(e)}")
            raise DatabaseError(f"Error validating parent: {str(e)}") from e
