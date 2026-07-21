"""
Shared ORM Type Aliases and Custom Column Types.

This module defines type aliases and custom SQLAlchemy types used consistently
across domain models in the Medical Regulatory AI Platform.

Type Consistency:
- All domain models use the same UUID type for primary keys
- All timestamps are timezone-aware DateTime
- Domain-specific enums and constants are centralized

Typical usage:
    from app.db.types import IDType

    class Evidence(Base):
        id: IDType = Column(IDType, primary_key=True)
"""

from typing import TypeAlias
from uuid import UUID

IDType: TypeAlias = UUID
"""Type alias for all primary key ID columns (UUID)."""
