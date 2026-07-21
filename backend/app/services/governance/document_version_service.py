"""
Document Version Service.

Manages immutable document versions with checksum deduplication,
current version tracking, and version history preservation.
"""

import logging
from uuid import UUID

from app.models.governance.document_version import DocumentVersion
from app.repositories.document_registry.document_version import DocumentVersionRepository
from app.repositories.document_registry.document import DocumentRepository
from app.repositories.base import NotFoundError, IntegrityError, DatabaseError

logger = logging.getLogger(__name__)


class DuplicateChecksumError(Exception):
    """Raised when attempting to upload file with duplicate checksum."""

    def __init__(self, message: str, checksum: str):
        self.message = message
        self.checksum = checksum
        super().__init__(message)


class VersionServiceError(Exception):
    """Base exception for version service errors."""

    pass


class DocumentVersionService:
    """
    Manages immutable document versions.

    Responsibilities:
    - Create immutable versions
    - Maintain current version pointer (single active per document)
    - Verify checksum uniqueness (no duplicate uploads)
    - Preserve complete history
    """

    def __init__(
        self,
        version_repo: DocumentVersionRepository,
        doc_repo: DocumentRepository,
    ) -> None:
        """
        Initialize DocumentVersionService.

        Args:
            version_repo: DocumentVersionRepository instance
            doc_repo: DocumentRepository instance
        """
        self.version_repo = version_repo
        self.doc_repo = doc_repo
        logger.debug("Initialized DocumentVersionService")

    async def create_version(
        self,
        document_id: UUID,
        original_filename: str,
        storage_filename: str,
        blob_location: str,
        mime_type: str,
        file_size: int,
        sha256_checksum: str,
        uploaded_by: str,
    ) -> DocumentVersion:
        """
        Create immutable document version.

        Business rules:
        - SHA-256 checksum must be globally unique (no duplicate uploads)
        - Version number auto-incremented per document
        - file_size must be > 0
        - mime_type must be valid
        - Document must exist
        - New versions are not marked as current (must be explicitly set)

        Args:
            document_id: Parent document UUID
            original_filename: Original filename from upload
            storage_filename: Filename in blob storage
            blob_location: Full blob storage location (e.g., s3://bucket/path)
            mime_type: Content type (e.g., application/pdf)
            file_size: File size in bytes (must be > 0)
            sha256_checksum: SHA-256 checksum as hex string (64 chars)
            uploaded_by: User ID who uploaded

        Returns:
            Created DocumentVersion entity

        Raises:
            DuplicateChecksumError: If checksum already exists
            NotFoundError: If document not found
            VersionServiceError: For other validation errors
        """
        try:
            # Validate document exists
            document = await self.doc_repo.read_by_id(document_id)
            if document is None:
                logger.error(f"Document not found: {document_id}")
                raise NotFoundError(f"Document not found", document_id)

            # Check for duplicate checksum (global uniqueness)
            if await self.version_repo.check_checksum_exists(sha256_checksum):
                logger.warning(f"Duplicate checksum detected: {sha256_checksum}")
                raise DuplicateChecksumError(
                    f"File already uploaded (duplicate checksum)", sha256_checksum
                )

            # Get next version number
            version_number = await self.version_repo.get_version_number(document_id)

            # Validate inputs
            if file_size <= 0:
                raise VersionServiceError("file_size must be > 0")

            if not mime_type or "/" not in mime_type:
                raise VersionServiceError(
                    "mime_type must be valid (e.g., 'application/pdf')"
                )

            if len(sha256_checksum) != 64:
                raise VersionServiceError("sha256_checksum must be 64 hex characters")

            # Create version (not marked as current)
            version = await self.version_repo.create(
                document_id=document_id,
                version_number=version_number,
                original_filename=original_filename,
                storage_filename=storage_filename,
                blob_location=blob_location,
                mime_type=mime_type,
                file_size=file_size,
                sha256_checksum=sha256_checksum,
                uploaded_by=uploaded_by,
                is_current_version=False,
            )

            logger.info(
                f"Created version {version_number} for document {document_id}: {version.id}"
            )
            return version

        except (DuplicateChecksumError, NotFoundError, VersionServiceError):
            raise
        except IntegrityError as e:
            logger.error(f"Integrity error creating version: {str(e)}")
            raise VersionServiceError(f"Version creation failed: {str(e)}") from e
        except Exception as e:
            logger.error(f"Error creating version: {str(e)}")
            raise VersionServiceError(f"Version creation failed: {str(e)}") from e

    async def set_current_version(
        self, version_id: UUID, document_id: UUID
    ) -> DocumentVersion:
        """
        Make version the active version for document.

        Business rule: Only one version per document can be current.
        This method automatically unmarked the previous current version.

        Args:
            version_id: DocumentVersion UUID to mark as current
            document_id: Parent document UUID

        Returns:
            Updated DocumentVersion

        Raises:
            NotFoundError: If version or document not found
            VersionServiceError: For other errors
        """
        try:
            # Validate version exists and belongs to document
            version = await self.version_repo.read_by_id(version_id)
            if version is None:
                logger.error(f"Version not found: {version_id}")
                raise NotFoundError("Version not found", version_id)

            if version.document_id != document_id:
                logger.error(
                    f"Version {version_id} does not belong to document {document_id}"
                )
                raise VersionServiceError(
                    f"Version does not belong to document {document_id}"
                )

            # Mark as current (automatically unmaps previous)
            await self.version_repo.mark_current(version_id, document_id)

            # Fetch updated version
            updated_version = await self.version_repo.read_by_id(version_id)
            logger.info(f"Set version {version_id} as current for document {document_id}")

            return updated_version

        except (NotFoundError, VersionServiceError):
            raise
        except Exception as e:
            logger.error(f"Error setting current version: {str(e)}")
            raise VersionServiceError(f"Failed to set current version: {str(e)}") from e

    async def get_current_version(
        self, document_id: UUID
    ) -> DocumentVersion | None:
        """
        Get the currently active version for a document.

        Args:
            document_id: Parent document UUID

        Returns:
            Current DocumentVersion if exists, None otherwise
        """
        try:
            current = await self.version_repo.find_current_version(document_id)
            if current:
                logger.debug(f"Found current version for document {document_id}")
            else:
                logger.debug(f"No current version for document {document_id}")
            return current
        except Exception as e:
            logger.error(f"Error getting current version: {str(e)}")
            raise VersionServiceError(f"Failed to get current version: {str(e)}") from e

    async def get_versions(
        self, document_id: UUID, skip: int = 0, limit: int = 100
    ) -> tuple[list[DocumentVersion], int]:
        """
        Get all versions for document with pagination.

        Args:
            document_id: Parent document UUID
            skip: Pagination skip
            limit: Pagination limit

        Returns:
            Tuple of (versions, total_count)
        """
        try:
            return await self.version_repo.find_by_document_paginated(
                document_id, skip=skip, limit=limit
            )
        except Exception as e:
            logger.error(f"Error getting versions: {str(e)}")
            raise VersionServiceError(f"Failed to get versions: {str(e)}") from e

    async def get_version(self, version_id: UUID) -> DocumentVersion:
        """
        Fetch version by ID.

        Args:
            version_id: DocumentVersion UUID

        Returns:
            DocumentVersion entity

        Raises:
            NotFoundError: If version not found
        """
        try:
            version = await self.version_repo.read_by_id(version_id)
            if version is None:
                logger.error(f"Version not found: {version_id}")
                raise NotFoundError("Version not found", version_id)
            return version
        except NotFoundError:
            raise
        except Exception as e:
            logger.error(f"Error getting version: {str(e)}")
            raise VersionServiceError(f"Failed to get version: {str(e)}") from e

    async def check_duplicate_checksum(self, sha256_checksum: str) -> bool:
        """
        Check if checksum already exists (duplicate upload detection).

        Args:
            sha256_checksum: SHA-256 checksum to check

        Returns:
            True if checksum exists, False otherwise
        """
        try:
            exists = await self.version_repo.check_checksum_exists(sha256_checksum)
            return exists
        except Exception as e:
            logger.error(f"Error checking checksum: {str(e)}")
            raise VersionServiceError(f"Failed to check checksum: {str(e)}") from e
