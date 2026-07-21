"""
Document Repository.

Specialized repository for Document entities with domain-specific queries.
Extends BaseRepository with lookups, filtering, and counts by various criteria.
"""

import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.governance.document import Document
from app.repositories.base import BaseRepository, DatabaseError

logger = logging.getLogger(__name__)


class DocumentRepository(BaseRepository[Document]):
    """
    Repository for Document entity.

    Provides CRUD operations plus specialized queries for documents
    including filtering by type, stage, template, authority, etc.
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize DocumentRepository."""
        super().__init__(Document, session)

    async def find_by_document_number(
        self, document_number: str, include_deleted: bool = False
    ) -> Optional[Document]:
        """
        Find document by unique document_number.

        Args:
            document_number: Business identifier
            include_deleted: Include soft-deleted records

        Returns:
            Document if found, None otherwise
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(Document.document_number == document_number)
            result = await self.session.execute(query)
            document = result.scalar_one_or_none()
            return document
        except Exception as e:
            logger.error(f"Error finding document by number {document_number}: {str(e)}")
            raise DatabaseError(f"Error finding document: {str(e)}") from e

    async def find_by_template(
        self, template_id: UUID, skip: int = 0, limit: int = 100, include_deleted: bool = False
    ) -> tuple[list[Document], int]:
        """
        Find all documents linked to template.

        Args:
            template_id: Template UUID
            skip: Pagination skip
            limit: Pagination limit
            include_deleted: Include soft-deleted records

        Returns:
            Tuple of (documents, total_count)
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(Document.template_id == template_id)

            # Count total
            count_query = select(Document).where(Document.template_id == template_id)
            if not include_deleted:
                count_query = count_query.where(Document.is_deleted == False)
            count_result = await self.session.execute(count_query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            documents = result.scalars().all()

            return documents, total
        except Exception as e:
            logger.error(f"Error finding documents by template {template_id}: {str(e)}")
            raise DatabaseError(f"Error finding documents: {str(e)}") from e

    async def find_by_processing_stage(
        self, stage_id: UUID, skip: int = 0, limit: int = 100, include_deleted: bool = False
    ) -> tuple[list[Document], int]:
        """
        Find all documents in processing stage.

        Args:
            stage_id: ProcessingStage UUID
            skip: Pagination skip
            limit: Pagination limit
            include_deleted: Include soft-deleted records

        Returns:
            Tuple of (documents, total_count)
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(Document.processing_stage_id == stage_id)

            # Count total
            count_query = select(Document).where(Document.processing_stage_id == stage_id)
            if not include_deleted:
                count_query = count_query.where(Document.is_deleted == False)
            count_result = await self.session.execute(count_query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            documents = result.scalars().all()

            return documents, total
        except Exception as e:
            logger.error(f"Error finding documents by stage {stage_id}: {str(e)}")
            raise DatabaseError(f"Error finding documents: {str(e)}") from e

    async def find_by_regulatory_authority(
        self, authority_id: UUID, skip: int = 0, limit: int = 100, include_deleted: bool = False
    ) -> tuple[list[Document], int]:
        """
        Find all documents from regulatory authority.

        Args:
            authority_id: RegulatoryAuthority UUID
            skip: Pagination skip
            limit: Pagination limit
            include_deleted: Include soft-deleted records

        Returns:
            Tuple of (documents, total_count)
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(Document.regulatory_authority_id == authority_id)

            # Count total
            count_query = select(Document).where(Document.regulatory_authority_id == authority_id)
            if not include_deleted:
                count_query = count_query.where(Document.is_deleted == False)
            count_result = await self.session.execute(count_query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            documents = result.scalars().all()

            return documents, total
        except Exception as e:
            logger.error(f"Error finding documents by authority {authority_id}: {str(e)}")
            raise DatabaseError(f"Error finding documents: {str(e)}") from e

    async def find_by_document_type(
        self, document_type_id: UUID, skip: int = 0, limit: int = 100, include_deleted: bool = False
    ) -> tuple[list[Document], int]:
        """
        Find all documents of specific type.

        Args:
            document_type_id: DocumentType UUID
            skip: Pagination skip
            limit: Pagination limit
            include_deleted: Include soft-deleted records

        Returns:
            Tuple of (documents, total_count)
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(Document.document_type_id == document_type_id)

            # Count total
            count_query = select(Document).where(Document.document_type_id == document_type_id)
            if not include_deleted:
                count_query = count_query.where(Document.is_deleted == False)
            count_result = await self.session.execute(count_query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            documents = result.scalars().all()

            return documents, total
        except Exception as e:
            logger.error(f"Error finding documents by type {document_type_id}: {str(e)}")
            raise DatabaseError(f"Error finding documents: {str(e)}") from e

    async def find_by_filters(
        self,
        document_type_id: Optional[UUID] = None,
        submission_type_id: Optional[UUID] = None,
        regulatory_authority_id: Optional[UUID] = None,
        template_id: Optional[UUID] = None,
        processing_stage_id: Optional[UUID] = None,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False,
    ) -> tuple[list[Document], int]:
        """
        Advanced filtering with multiple optional criteria.

        Args:
            document_type_id: Filter by document type (optional)
            submission_type_id: Filter by submission type (optional)
            regulatory_authority_id: Filter by authority (optional)
            template_id: Filter by template (optional)
            processing_stage_id: Filter by stage (optional)
            skip: Pagination skip
            limit: Pagination limit
            include_deleted: Include soft-deleted records

        Returns:
            Tuple of (documents, total_count)
        """
        try:
            query = self._get_base_query(include_deleted)
            filters = []

            if document_type_id:
                filters.append(Document.document_type_id == document_type_id)
            if submission_type_id:
                filters.append(Document.submission_type_id == submission_type_id)
            if regulatory_authority_id:
                filters.append(Document.regulatory_authority_id == regulatory_authority_id)
            if template_id:
                filters.append(Document.template_id == template_id)
            if processing_stage_id:
                filters.append(Document.processing_stage_id == processing_stage_id)

            if filters:
                query = query.where(and_(*filters))

            # Count total
            count_query = select(Document)
            if filters:
                count_query = count_query.where(and_(*filters))
            if not include_deleted:
                count_query = count_query.where(Document.is_deleted == False)
            count_result = await self.session.execute(count_query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            documents = result.scalars().all()

            return documents, total
        except Exception as e:
            logger.error(f"Error filtering documents: {str(e)}")
            raise DatabaseError(f"Error filtering documents: {str(e)}") from e

    async def count_by_template(self, template_id: UUID) -> int:
        """
        Count documents using specific template.

        Args:
            template_id: Template UUID

        Returns:
            Count of documents
        """
        try:
            query = select(Document).where(
                and_(
                    Document.template_id == template_id,
                    Document.is_deleted == False,
                )
            )
            result = await self.session.execute(query)
            documents = result.scalars().all()
            return len(documents)
        except Exception as e:
            logger.error(f"Error counting documents by template {template_id}: {str(e)}")
            raise DatabaseError(f"Error counting documents: {str(e)}") from e

    async def count_by_processing_stage(self, stage_id: UUID) -> int:
        """
        Count documents in specific processing stage.

        Args:
            stage_id: ProcessingStage UUID

        Returns:
            Count of documents
        """
        try:
            query = select(Document).where(
                and_(
                    Document.processing_stage_id == stage_id,
                    Document.is_deleted == False,
                )
            )
            result = await self.session.execute(query)
            documents = result.scalars().all()
            return len(documents)
        except Exception as e:
            logger.error(f"Error counting documents by stage {stage_id}: {str(e)}")
            raise DatabaseError(f"Error counting documents: {str(e)}") from e
