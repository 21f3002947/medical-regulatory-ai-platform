"""
Base Repository for All Domain Entities.

This module provides the abstract repository pattern implementation for async
SQLAlchemy operations. All domain repositories inherit from BaseRepository to
ensure consistent data access patterns, soft-delete handling, pagination,
and error management.

Features:
- Generic CRUD operations (create, read, update, delete)
- Automatic soft-delete filtering (is_deleted=false by default)
- Optional include_deleted parameter for compliance queries
- Pagination with skip/limit
- Type-safe operations using Generic[T]
- Comprehensive error handling

Typical usage:
    from app.repositories.base import BaseRepository
    from app.models.governance import Document

    repo = DocumentRepository(session)
    doc = await repo.create(
        document_number="DOC-001",
        title="My Document",
        ...
    )
    docs = await repo.read_all(skip=0, limit=100, include_deleted=False)
"""

import logging
from typing import Generic, TypeVar, Type, List, Optional
from uuid import UUID

from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.exc import IntegrityError as SQLAlchemyIntegrityError
from sqlalchemy.exc import NoResultFound

from app.models.base import BaseORMModel

logger = logging.getLogger(__name__)

T = TypeVar("T", bound=BaseORMModel)


class RepositoryException(Exception):
    """Base exception for repository-level errors."""

    pass


class NotFoundError(RepositoryException):
    """Raised when entity is not found."""

    def __init__(self, message: str, entity_id: Optional[UUID] = None):
        self.message = message
        self.entity_id = entity_id
        super().__init__(message)


class IntegrityError(RepositoryException):
    """Raised when constraint violation occurs."""

    def __init__(self, message: str, constraint_name: Optional[str] = None):
        self.message = message
        self.constraint_name = constraint_name
        super().__init__(message)


class DatabaseError(RepositoryException):
    """Raised for other database-level errors."""

    pass


class BaseRepository(Generic[T]):
    """
    Base repository for CRUD operations with soft-delete support.

    Provides generic type-safe data access for all domain entities.
    Automatically filters soft-deleted records unless explicitly requested.

    Type Parameters:
        T: Model class that inherits from BaseORMModel
    """

    def __init__(self, model: Type[T], session: AsyncSession) -> None:
        """
        Initialize repository.

        Args:
            model: SQLAlchemy model class
            session: AsyncSession instance
        """
        self.model = model
        self.session = session
        logger.debug(f"Initialized repository for {model.__name__}")

    def _get_base_query(self, include_deleted: bool = False):
        """
        Get base query with soft-delete filter applied.

        Args:
            include_deleted: If True, return all records including deleted.
                           If False (default), exclude deleted records.

        Returns:
            SQLAlchemy select() query with appropriate filters
        """
        query = select(self.model)

        if not include_deleted:
            if hasattr(self.model, "is_deleted"):
                query = query.where(self.model.is_deleted == False)

        return query

    async def create(self, **kwargs) -> T:
        """
        Create and persist a new entity.

        Args:
            **kwargs: Column values to set on entity

        Returns:
            Persisted entity with id and timestamps set

        Raises:
            IntegrityError: If constraint violation (unique, FK, check)
            DatabaseError: For other database errors
        """
        try:
            entity = self.model(**kwargs)
            self.session.add(entity)
            await self.session.flush()
            logger.debug(f"Created {self.model.__name__} with id {entity.id}")
            return entity
        except SQLAlchemyIntegrityError as e:
            await self.session.rollback()
            logger.error(f"Integrity constraint violated: {str(e)}")
            raise IntegrityError(f"Constraint violation: {str(e)}") from e
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error creating {self.model.__name__}: {str(e)}")
            raise DatabaseError(f"Error creating entity: {str(e)}") from e

    async def read_by_id(self, id: UUID, include_deleted: bool = False) -> Optional[T]:
        """
        Fetch entity by UUID primary key.

        Args:
            id: UUID of entity to fetch
            include_deleted: If True, return deleted records too

        Returns:
            Entity if found, None otherwise
        """
        try:
            query = self._get_base_query(include_deleted)
            query = query.where(self.model.id == id)
            result = await self.session.execute(query)
            entity = result.scalar_one_or_none()
            return entity
        except Exception as e:
            logger.error(f"Error reading {self.model.__name__} by id {id}: {str(e)}")
            raise DatabaseError(f"Error reading entity: {str(e)}") from e

    async def read_all(
        self, skip: int = 0, limit: int = 100, include_deleted: bool = False
    ) -> List[T]:
        """
        Fetch all entities with pagination.

        Default behavior excludes soft-deleted records.

        Args:
            skip: Number of records to skip (default 0)
            limit: Maximum records to return (default 100, max 1000)
            include_deleted: If True, include deleted records

        Returns:
            List of entities (maximum count = limit)

        Raises:
            DatabaseError: For query errors
        """
        try:
            if limit > 1000:
                limit = 1000
                logger.warning("Limit capped at 1000")

            query = self._get_base_query(include_deleted)
            query = query.offset(skip).limit(limit)
            result = await self.session.execute(query)
            entities = result.scalars().all()
            return entities
        except Exception as e:
            logger.error(f"Error reading all {self.model.__name__}: {str(e)}")
            raise DatabaseError(f"Error reading entities: {str(e)}") from e

    async def read_by_filter(
        self, include_deleted: bool = False, **filters
    ) -> List[T]:
        """
        Query entities by column filters.

        Args:
            include_deleted: If True, include deleted records
            **filters: Column=value pairs to filter by
                     e.g., read_by_filter(name='test', status='active')

        Returns:
            List of matching entities

        Raises:
            DatabaseError: For query errors
        """
        try:
            query = self._get_base_query(include_deleted)

            for column_name, value in filters.items():
                if hasattr(self.model, column_name):
                    column = getattr(self.model, column_name)
                    query = query.where(column == value)
                else:
                    logger.warning(
                        f"Filter column {column_name} not found on {self.model.__name__}"
                    )

            result = await self.session.execute(query)
            entities = result.scalars().all()
            return entities
        except Exception as e:
            logger.error(f"Error filtering {self.model.__name__}: {str(e)}")
            raise DatabaseError(f"Error filtering entities: {str(e)}") from e

    async def exists(self, **filters) -> bool:
        """
        Check if entity matching filters exists (excluding deleted).

        Args:
            **filters: Column=value pairs to match

        Returns:
            True if any entity matches, False otherwise
        """
        try:
            query = self._get_base_query(include_deleted=False)

            for column_name, value in filters.items():
                if hasattr(self.model, column_name):
                    column = getattr(self.model, column_name)
                    query = query.where(column == value)

            query = query.limit(1)
            result = await self.session.execute(query)
            entity = result.scalar_one_or_none()
            return entity is not None
        except Exception as e:
            logger.error(f"Error checking existence of {self.model.__name__}: {str(e)}")
            raise DatabaseError(f"Error checking entity existence: {str(e)}") from e

    async def update(self, id: UUID, **kwargs) -> T:
        """
        Update entity by id.

        Args:
            id: UUID of entity to update
            **kwargs: Column values to update

        Returns:
            Updated entity

        Raises:
            NotFoundError: If entity not found or already deleted
            IntegrityError: If constraint violation
            DatabaseError: For other database errors
        """
        try:
            entity = await self.read_by_id(id, include_deleted=False)
            if entity is None:
                raise NotFoundError(f"{self.model.__name__} not found", id)

            for column_name, value in kwargs.items():
                if hasattr(entity, column_name):
                    setattr(entity, column_name, value)

            await self.session.flush()
            logger.debug(f"Updated {self.model.__name__} with id {id}")
            return entity
        except NotFoundError:
            raise
        except SQLAlchemyIntegrityError as e:
            await self.session.rollback()
            logger.error(f"Integrity constraint violated updating {id}: {str(e)}")
            raise IntegrityError(f"Constraint violation: {str(e)}") from e
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error updating {self.model.__name__} {id}: {str(e)}")
            raise DatabaseError(f"Error updating entity: {str(e)}") from e

    async def delete(self, id: UUID) -> None:
        """
        Soft delete entity (mark is_deleted=true).

        Entity remains in database but is excluded from default queries.

        Args:
            id: UUID of entity to delete

        Raises:
            NotFoundError: If entity not found or already deleted
            DatabaseError: For other database errors
        """
        try:
            entity = await self.read_by_id(id, include_deleted=False)
            if entity is None:
                raise NotFoundError(f"{self.model.__name__} not found", id)

            if hasattr(entity, "is_deleted"):
                entity.is_deleted = True
                await self.session.flush()
                logger.debug(f"Soft-deleted {self.model.__name__} with id {id}")
            else:
                logger.warning(
                    f"{self.model.__name__} does not support soft delete (no is_deleted column)"
                )
        except NotFoundError:
            raise
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error deleting {self.model.__name__} {id}: {str(e)}")
            raise DatabaseError(f"Error deleting entity: {str(e)}") from e

    async def hard_delete(self, id: UUID) -> None:
        """
        Permanently delete entity from database (admin only).

        WARNING: This operation is irreversible. Use only in exceptional cases.

        Args:
            id: UUID of entity to hard delete

        Raises:
            NotFoundError: If entity not found
            DatabaseError: For other database errors
        """
        try:
            entity = await self.read_by_id(id, include_deleted=True)
            if entity is None:
                raise NotFoundError(f"{self.model.__name__} not found", id)

            await self.session.delete(entity)
            await self.session.flush()
            logger.warning(f"Hard-deleted {self.model.__name__} with id {id}")
        except NotFoundError:
            raise
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error hard-deleting {self.model.__name__} {id}: {str(e)}")
            raise DatabaseError(f"Error hard-deleting entity: {str(e)}") from e

    async def count(self, include_deleted: bool = False) -> int:
        """
        Count entities.

        Args:
            include_deleted: If True, count deleted records too

        Returns:
            Total count of entities
        """
        try:
            query = self._get_base_query(include_deleted)
            query = select(func.count()).select_from(self.model)

            if not include_deleted and hasattr(self.model, "is_deleted"):
                query = query.where(self.model.is_deleted == False)

            result = await self.session.execute(query)
            count = result.scalar_one()
            return count
        except Exception as e:
            logger.error(f"Error counting {self.model.__name__}: {str(e)}")
            raise DatabaseError(f"Error counting entities: {str(e)}") from e

    async def flush(self) -> None:
        """
        Flush pending changes to database (no commit).

        Useful for ensuring generated IDs are available before commit.

        Raises:
            DatabaseError: If flush fails
        """
        try:
            await self.session.flush()
            logger.debug("Session flushed")
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error flushing session: {str(e)}")
            raise DatabaseError(f"Error flushing session: {str(e)}") from e

    async def commit(self) -> None:
        """
        Commit transaction.

        Raises:
            DatabaseError: If commit fails
        """
        try:
            await self.session.commit()
            logger.debug("Transaction committed")
        except Exception as e:
            await self.session.rollback()
            logger.error(f"Error committing transaction: {str(e)}")
            raise DatabaseError(f"Error committing transaction: {str(e)}") from e
