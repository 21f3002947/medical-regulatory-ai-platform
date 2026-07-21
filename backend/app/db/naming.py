"""
SQLAlchemy Naming Conventions for Alembic Compatibility.

This module defines the naming convention for database constraints and indexes
to ensure that Alembic auto-migrations generate correct, consistent names.

Naming convention rules:
- Foreign keys: fk_{table}_{column}_from_{referred_table}
- Primary keys: pk_{table}
- Unique constraints: uq_{table}_{column}
- Indexes: ix_{table}_{column}
- Check constraints: ck_{table}_{constraint_name}

All domain models should configure their Base class to use this convention:

    from sqlalchemy import MetaData
    from app.db.naming import naming_convention

    metadata = MetaData(naming_convention=naming_convention)

This ensures:
- Consistent constraint naming across the schema
- Alembic can drop constraints by name in migrations
- Database schema remains readable and maintainable
- Prevents naming collisions

Reference:
    https://alembic.sqlalchemy.org/en/latest/naming.html
"""

from sqlalchemy import MetaData

naming_convention = {
    "ix": "ix_%(column_0_label)s",
    "uq": "uq_%(table_name)s_%(column_0_name)s",
    "ck": "ck_%(table_name)s_%(constraint_name)s",
    "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
    "pk": "pk_%(table_name)s",
}
"""
SQLAlchemy naming convention for Alembic compatibility.

Used by MetaData to automatically name constraints and indexes.
"""
