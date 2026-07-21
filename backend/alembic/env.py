"""
Alembic Migration Environment Configuration.

This module configures the Alembic migration environment for the Medical
Regulatory AI Platform.

Responsibilities:
- Load the database URL from the centralized application settings
- Convert async PostgreSQL URLs to synchronous URLs for Alembic
- Register SQLAlchemy metadata for autogeneration
- Support both offline and online migration modes
- Preserve Alembic logging configuration

Migration Flow:
    settings.py
          │
          ▼
    DATABASE_URL
          │
          ▼
  Convert async → sync URL
          │
          ▼
      Base.metadata
          │
          ▼
        Alembic
          │
          ▼
      PostgreSQL
"""

from logging.config import fileConfig

from alembic import context
from sqlalchemy import engine_from_config, pool

from app.config import settings
from app.db.base import Base
from app import models  # noqa: F401  # Ensures ORM models are imported


# Alembic configuration object
config = context.config


# Configure logging from alembic.ini
if config.config_file_name is not None:
    fileConfig(config.config_file_name)


# Alembic uses Base.metadata to discover ORM models.
target_metadata = Base.metadata


def get_sync_database_url() -> str:
    """
    Retrieve the database URL from application settings and convert the
    asynchronous PostgreSQL URL into a synchronous SQLAlchemy URL required
    by Alembic.

    Example:
        postgresql+asyncpg://...
            ↓
        postgresql://...
    """

    db_url = settings.database.url.get_secret_value()

    if not db_url:
        raise ValueError(
            "DATABASE_URL is not configured. "
            "Please verify your .env configuration."
        )

    return db_url.replace(
        "postgresql+asyncpg://",
        "postgresql://",
        1,
    )


def run_migrations_offline() -> None:
    """
    Run migrations in offline mode.

    Generates SQL migration scripts without connecting to the database.
    Useful for:
    - CI/CD pipelines
    - Migration review
    - Script generation
    """

    url = get_sync_database_url()

    context.configure(
        url=url,
        target_metadata=target_metadata,
        literal_binds=True,
        dialect_opts={"paramstyle": "named"},
        compare_type=True,
    )

    with context.begin_transaction():
        context.run_migrations()


def run_migrations_online() -> None:
    """
    Run migrations in online mode.

    Connects directly to PostgreSQL and executes migration scripts.
    """

    sync_url = get_sync_database_url()

    engine_config = config.get_section(
        config.config_ini_section,
        {},
    )

    engine_config["sqlalchemy.url"] = sync_url

    connectable = engine_from_config(
        engine_config,
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    with connectable.connect() as connection:

        context.configure(
            connection=connection,
            target_metadata=target_metadata,
            compare_type=True,
        )

        with context.begin_transaction():
            context.run_migrations()


if context.is_offline_mode():
    run_migrations_offline()
else:
    run_migrations_online()