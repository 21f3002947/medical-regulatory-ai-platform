"""Template Type Reference Entity.

Stores document template specifications for regulatory submissions.
Examples: ICH E3, Company Standard, etc.

Inherited from BaseORMModel:
- id: UUID primary key (auto-generated)
- created_at: Immutable creation timestamp (UTC)
- updated_at: Mutable last-modified timestamp (UTC)
"""

from sqlalchemy import String, Text, Boolean
from sqlalchemy.orm import Mapped, mapped_column

from app.models.base import BaseORMModel


class TemplateType(BaseORMModel):
    """Document template specification.

    Represents document templates and standards that govern the
    format and structure of regulatory submissions.
    """

    __tablename__ = "template_type"

    name: Mapped[str] = mapped_column(
        String(100),
        nullable=False,
        unique=True,
        doc="Template type name (e.g., ICH E3, Company Standard)",
    )

    description: Mapped[str | None] = mapped_column(
        Text,
        nullable=True,
        doc="Detailed description of the template type",
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean,
        nullable=False,
        default=lambda: True,
        doc="Whether this template type is available for use",
    )
