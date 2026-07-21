"""
Document Version Repository.

Specialized repository for DocumentVersion entities with version management,
checksum deduplication, and current version tracking.
"""

import logging
from typing import Optional
from uuid import UUID

from sqlalchemy import select, and_, func
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.governance.document_version import DocumentVersion
from app.repositories.base import BaseRepository, DatabaseError, NotFoundError

logger = logging.getLogger(__name__)


class DocumentVersionRepository(BaseRepository[DocumentVersion]):
    """
    Repository for DocumentVersion entity.

    Manages immutable document versions with:
    - Checksum uniqueness validation
    - Current version tracking (only one per document)
    - Version numbering (sequential per document)
    """

    def __init__(self, session: AsyncSession) -> None:
        """Initialize DocumentVersionRepository."""
        super().__init__(DocumentVersion, session)

    async def find_by_document(
        self, document_id: UUID, include_deleted: bool = False
    ) -> list[DocumentVersion]:
        """
        Get all versions for a document.

        Args:
            document_id: Parent document UUID
            include_deleted: Include soft-deleted versions

        Returns:
            List of DocumentVersion records
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(DocumentVersion.document_id == document_id)
            query = query.order_by(DocumentVersion.version_number.asc())
            result = await self.session.execute(query)
            versions = result.scalars().all()
            return versions
        except Exception as e:
            logger.error(f"Error finding versions for document {document_id}: {str(e)}")
            raise DatabaseError(f"Error finding versions: {str(e)}") from e

    async def find_by_document_paginated(
        self,
        document_id: UUID,
        skip: int = 0,
        limit: int = 100,
        include_deleted: bool = False,
    ) -> tuple[list[DocumentVersion], int]:
        """
        Get versions for document with pagination.

        Args:
            document_id: Parent document UUID
            skip: Pagination skip
            limit: Pagination limit
            include_deleted: Include soft-deleted versions

        Returns:
            Tuple of (versions, total_count)
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(DocumentVersion.document_id == document_id)

            # Count total
            count_query = select(DocumentVersion).where(
                DocumentVersion.document_id == document_id
            )
            if not include_deleted:
                count_query = count_query.where(DocumentVersion.is_deleted == False)
            count_result = await self.session.execute(count_query)
            total = len(count_result.scalars().all())

            # Get paginated results
            query = query.order_by(DocumentVersion.version_number.asc())
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            versions = result.scalars().all()

            return versions, total
        except Exception as e:
            logger.error(f"Error finding paginated versions for {document_id}: {str(e)}")
            raise DatabaseError(f"Error finding versions: {str(e)}") from e

    async def find_current_version(
        self, document_id: UUID
    ) -> Optional[DocumentVersion]:
        """
        Get the currently active version for a document.

        Args:
            document_id: Parent document UUID

        Returns:
            Current DocumentVersion if exists, None otherwise
        """
        try:
            query = select(DocumentVersion).where(
                and_(
                    DocumentVersion.document_id == document_id,
                    DocumentVersion.is_current_version == True,
                    DocumentVersion.is_deleted == False,
                )
            )
            result = await self.session.execute(query)
            version = result.scalar_one_or_none()
            return version
        except Exception as e:
            logger.error(f"Error finding current version for {document_id}: {str(e)}")
            raise DatabaseError(f"Error finding current version: {str(e)}") from e

    async def check_checksum_exists(self, sha256_checksum: str) -> bool:
        """
        Check if checksum already exists (duplicate upload prevention).

        Args:
            sha256_checksum: SHA-256 checksum (hex string, 64 chars)

        Returns:
            True if checksum exists, False otherwise
        """
        try:
            query = select(DocumentVersion).where(
                and_(
                    DocumentVersion.sha256_checksum == sha256_checksum,
                    DocumentVersion.is_deleted == False,
                )
            )
            result = await self.session.execute(query)
            version = result.scalar_one_or_none()
            return version is not None
        except Exception as e:
            logger.error(f"Error checking checksum: {str(e)}")
            raise DatabaseError(f"Error checking checksum: {str(e)}") from e

    async def get_version_number(self, document_id: UUID) -> int:
        """
        Get next version number for a document.

        Versions are sequential (1, 2, 3, ...).

        Args:
            document_id: Parent document UUID

        Returns:
            Next version number (1 for first version, increments from there)
        """
        try:
            query = select(func.max(DocumentVersion.version_number)).where(
                DocumentVersion.document_id == document_id
            )
            result = await self.session.execute(query)
            max_version = result.scalar()

            if max_version is None:
                return 1
            return max_version + 1
        except Exception as e:
            logger.error(f"Error getting version number for {document_id}: {str(e)}")
            raise DatabaseError(f"Error getting version number: {str(e)}") from e

    async def mark_current(self, version_id: UUID, document_id: UUID) -> None:
        """
        Mark a version as the current (active) version.

        Business rule: Only one version per document can have is_current_version=true.
        This method:
        1. Unmarks all other versions for this document
        2. Marks target version as current

        Args:
            version_id: Version to mark as current
            document_id: Parent document UUID

        Raises:
            NotFoundError: If version or document not found
            DatabaseError: For database errors
        """
        try:
            # Get the version
            version = await self.read_by_id(version_id, include_deleted=False)
            if version is None:
                raise NotFoundError(f"DocumentVersion not found", version_id)

            # Verify it belongs to the right document
            if version.document_id != document_id:
                raise NotFoundError(
                    f"Version {version_id} does not belong to document {document_id}",
                    version_id,
                )

            # Unmark all other versions for this document
            query = select(DocumentVersion).where(
                and_(
                    DocumentVersion.document_id == document_id,
                    DocumentVersion.id != version_id,
                    DocumentVersion.is_current_version == True,
                )
            )
            result = await self.session.execute(query)
            other_versions = result.scalars().all()

            for other in other_versions:
                other.is_current_version = False

            # Mark target as current
            version.is_current_version = True

            await self.session.flush()
            logger.debug(f"Marked version {version_id} as current for document {document_id}")
        except NotFoundError:
            raise
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error marking version as current: {str(e)}")
            raise DatabaseError(f"Error marking version as current: {str(e)}") from e

    async def unmark_current(self, version_id: UUID) -> None:
        """
        Mark a version as not current (is_current_version=false).

        Args:
            version_id: Version to unmark

        Raises:
            NotFoundError: If version not found
            DatabaseError: For database errors
        """
        try:
            version = await self.read_by_id(version_id, include_deleted=False)
            if version is None:
                raise NotFoundError(f"DocumentVersion not found", version_id)

            version.is_current_version = False
            await self.session.flush()
            logger.debug(f"Unmarked version {version_id} as current")
        except NotFoundError:
            raise
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error unmarking version: {str(e)}")
            raise DatabaseError(f"Error unmarking version: {str(e)}") from e

    async def find_all_by_checksum(
        self, sha256_checksum: str
    ) -> list[DocumentVersion]:
        """
        Find all uploads with same checksum (should be 0 or 1).

        Used to detect duplicate uploads globally.

        Args:
            sha256_checksum: SHA-256 checksum (hex string, 64 chars)

        Returns:
            List of DocumentVersion records (typically 0 or 1)
        """
        try:
            query = select(DocumentVersion).where(
                and_(
                    DocumentVersion.sha256_checksum == sha256_checksum,
                    DocumentVersion.is_deleted == False,
                )
            )
            result = await self.session.execute(query)
            versions = result.scalars().all()
            return versions
        except Exception as e:
            logger.error(f"Error finding versions by checksum: {str(e)}")
            raise DatabaseError(f"Error finding versions: {str(e)}") from e
