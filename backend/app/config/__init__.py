"""
Configuration package - Enterprise Configuration Framework.

This package provides centralized, strongly-typed configuration management
for the Medical Regulatory AI Platform using Pydantic v2.

The configuration framework is the single source of truth for all application
settings and is organized into logical sections:
- Application (metadata and environment)
- API (HTTP server and endpoint settings)
- Database (PostgreSQL connection and pooling)
- pgvector (Vector database configuration)
- Claude (Anthropic LLM integration)
- UMLS (Medical terminology system)
- Azure Blob Storage (Document storage)
- Azure Document Intelligence (Document processing)
- Logging (Structured logging)

Usage:
    from app.config import settings

    # Access configuration with full type safety
    api_port = settings.api.port
    db_url = settings.database.url.get_secret_value()
    claude_key = settings.claude.api_key.get_secret_value()

    # Validate configuration at startup
    settings.validate_startup()

Configuration is loaded from environment variables in the following priority:
1. Environment variables (highest priority)
2. .env file
3. Pydantic defaults
4. Environment-specific profiles (development, testing, production)

All secrets are handled securely using Pydantic's SecretStr type and are
never logged or displayed in string representations.
"""

from .constants import (
    APP_DESCRIPTION,
    APP_NAME,
    APP_VERSION,
    AZURE_MAX_RETRIES,
    AZURE_TIMEOUT_SECONDS,
    CACHE_DEFAULT_TTL_SECONDS,
    CLAUDE_DEFAULT_MAX_TOKENS,
    CLAUDE_DEFAULT_TEMPERATURE,
    CLAUDE_REQUEST_TIMEOUT_SECONDS,
    CORS_ALLOW_CREDENTIALS,
    DB_ECHO_ENABLED,
    DB_ECHO_POOL_ENABLED,
    DB_POOL_MAX_SIZE,
    DB_POOL_MIN_SIZE,
    DB_POOL_RECYCLE_SECONDS,
    DOCUMENT_PROCESSING_TIMEOUT_SECONDS,
    EVIDENCE_AUDIT_RETENTION_DAYS,
    EVIDENCE_MAX_BATCH_INSERT,
    EVIDENCE_SEARCH_TOP_K,
    JWT_ALGORITHM,
    JWT_EXPIRATION_HOURS,
    LOG_BACKUP_COUNT,
    LOG_DIR_NAME,
    LOG_FORMAT_DETAILED,
    LOG_FORMAT_STANDARD,
    LOG_MAX_BYTES,
    LogLevel,
    MAX_DOCUMENT_SIZE_MB,
    MAX_PAGE_SIZE,
    PASSWORD_HASH_ALGORITHM,
    PASSWORD_MIN_LENGTH,
    PGVECTOR_DIMENSION,
    PGVECTOR_INDEX_LISTS,
    PGVECTOR_PROBE_LISTS,
    PGVECTOR_SIMILARITY_METRIC,
    UMLS_API_TIMEOUT_SECONDS,
    UMLS_CACHE_TTL_HOURS,
    UMLS_MAX_BATCH_SIZE,
    WORKFLOW_MAX_RETRIES,
    WORKFLOW_RETRY_DELAY_SECONDS,
    WORKFLOW_STEP_TIMEOUT_SECONDS,
)
from .environments import (
    DEVELOPMENT_CONFIG,
    ENVIRONMENT_CONFIGS,
    PRODUCTION_CONFIG,
    TESTING_CONFIG,
)
from .settings import (
    ApplicationSettings,
    APISettings,
    AzureBlobSettings,
    AzureDocumentIntelligenceSettings,
    ClaudeSettings,
    DatabaseSettings,
    LoggingSettings,
    PgVectorSettings,
    Settings,
    UMLSSettings,
)

# Create the global settings instance
# This is loaded from environment variables and .env file
try:
    settings = Settings()
except Exception as e:
    # Re-raise with more context about configuration loading
    raise RuntimeError(
        "Failed to load application settings. Ensure all required environment "
        "variables are set. See .env.example for required variables."
    ) from e


__all__ = [
    # Settings classes
    "Settings",
    "ApplicationSettings",
    "APISettings",
    "DatabaseSettings",
    "PgVectorSettings",
    "ClaudeSettings",
    "UMLSSettings",
    "AzureBlobSettings",
    "AzureDocumentIntelligenceSettings",
    "LoggingSettings",
    # Environment configurations
    "DEVELOPMENT_CONFIG",
    "TESTING_CONFIG",
    "PRODUCTION_CONFIG",
    "ENVIRONMENT_CONFIGS",
    # Constants
    "APP_NAME",
    "APP_VERSION",
    "APP_DESCRIPTION",
    "LogLevel",
    "PGVECTOR_DIMENSION",
    "CLAUDE_DEFAULT_TEMPERATURE",
    "CLAUDE_DEFAULT_MAX_TOKENS",
    "JWT_ALGORITHM",
    "JWT_EXPIRATION_HOURS",
    "PASSWORD_MIN_LENGTH",
    "PASSWORD_HASH_ALGORITHM",
    "EVIDENCE_AUDIT_RETENTION_DAYS",
    "EVIDENCE_SEARCH_TOP_K",
    "CACHE_DEFAULT_TTL_SECONDS",
    # Global settings instance
    "settings",
]
