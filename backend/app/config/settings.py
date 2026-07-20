"""
Enterprise Configuration Framework - Settings Management.

This module implements a strongly-typed, validated configuration system using
Pydantic v2 and pydantic-settings. It serves as the single source of truth for
all application configuration across environments.

The Settings class is organized into logical sections:
- Application (general app metadata)
- API (HTTP API configuration)
- Database (PostgreSQL configuration)
- pgvector (Vector database configuration)
- Claude (Anthropic Claude API)
- UMLS (Unified Medical Language System)
- Azure Blob Storage
- Azure Document Intelligence
- Logging (structured logging configuration)

All secrets use Pydantic's SecretStr type and are never logged or displayed.
Configuration is validated at startup and environment-specific defaults are applied.

Usage:
    from app.config import settings

    # Access configuration
    db_url = settings.database.url
    api_port = settings.api.port

    # Configuration is strongly typed with IDE support
    # and validated against Pydantic schemas
"""

from typing import Optional

from pydantic import Field, SecretStr, field_validator, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

from .constants import (
    API_HEALTH_PREFIX,
    API_MAX_CONTENT_LENGTH_MB,
    API_TIMEOUT_SECONDS,
    API_V1_PREFIX,
    APP_DESCRIPTION,
    APP_NAME,
    APP_VERSION,
    AZURE_MAX_RETRIES,
    AZURE_TIMEOUT_SECONDS,
    CLAUDE_DEFAULT_MAX_TOKENS,
    CLAUDE_DEFAULT_TEMPERATURE,
    CLAUDE_REQUEST_TIMEOUT_SECONDS,
    DB_ECHO_ENABLED,
    DB_ECHO_POOL_ENABLED,
    DB_POOL_MAX_SIZE,
    DB_POOL_MIN_SIZE,
    DB_POOL_RECYCLE_SECONDS,
    DOCUMENT_PROCESSING_TIMEOUT_SECONDS,
    Environment,
    LOG_FORMAT_DETAILED,
    LogLevel,
    MAX_DOCUMENT_SIZE_MB,
    PGVECTOR_DIMENSION,
    PGVECTOR_INDEX_LISTS,
    PGVECTOR_PROBE_LISTS,
    PGVECTOR_SIMILARITY_METRIC,
    UMLS_API_TIMEOUT_SECONDS,
    UMLS_CACHE_TTL_HOURS,
)
from .environments import ENVIRONMENT_CONFIGS


class ApplicationSettings(BaseSettings):
    """Application-level configuration.

    Defines general application metadata and behavior.
    """

    name: str = Field(
        default=APP_NAME,
        description="Application name",
    )
    version: str = Field(
        default=APP_VERSION,
        description="Application version",
    )
    description: str = Field(
        default=APP_DESCRIPTION,
        description="Application description",
    )
    environment: Environment = Field(
        default=Environment.DEVELOPMENT,
        description="Deployment environment (development, testing, production)",
    )
    debug: bool = Field(
        default=False,
        description="Enable debug mode",
    )


class APISettings(BaseSettings):
    """API configuration.

    Configures FastAPI HTTP server and endpoint settings.
    """

    host: str = Field(
        default="0.0.0.0",
        description="API server host address",
    )
    port: int = Field(
        default=8000,
        ge=1,
        le=65535,
        description="API server port",
    )
    prefix_v1: str = Field(
        default=API_V1_PREFIX,
        description="API v1 endpoint prefix",
    )
    health_prefix: str = Field(
        default=API_HEALTH_PREFIX,
        description="Health check endpoint prefix",
    )
    timeout_seconds: int = Field(
        default=API_TIMEOUT_SECONDS,
        ge=1,
        description="API request timeout in seconds",
    )
    max_content_length_mb: int = Field(
        default=API_MAX_CONTENT_LENGTH_MB,
        ge=1,
        description="Maximum request body size in MB",
    )
    cors_enabled: bool = Field(
        default=True,
        description="Enable CORS middleware",
    )
    cors_allow_origins: list[str] = Field(
        default=["*"],
        description="CORS allowed origins",
    )
    cors_allow_credentials: bool = Field(
        default=True,
        description="CORS allow credentials",
    )


class DatabaseSettings(BaseSettings):
    """Database configuration.

    PostgreSQL connection and pool settings.
    """

    url: SecretStr = Field(
        description="PostgreSQL connection URL",
    )
    pool_min_size: int = Field(
        default=DB_POOL_MIN_SIZE,
        ge=1,
        description="Minimum connection pool size",
    )
    pool_max_size: int = Field(
        default=DB_POOL_MAX_SIZE,
        ge=1,
        description="Maximum connection pool size",
    )
    pool_recycle_seconds: int = Field(
        default=DB_POOL_RECYCLE_SECONDS,
        ge=60,
        description="Connection pool recycle interval in seconds",
    )
    echo: bool = Field(
        default=DB_ECHO_ENABLED,
        description="Enable SQL query logging",
    )
    echo_pool: bool = Field(
        default=DB_ECHO_POOL_ENABLED,
        description="Enable connection pool logging",
    )

    @field_validator("pool_min_size", "pool_max_size")
    @classmethod
    def validate_pool_sizes(cls, v: int) -> int:
        """Ensure pool sizes are reasonable."""
        if v < 1 or v > 100:
            raise ValueError("Pool size must be between 1 and 100")
        return v

    @model_validator(mode="after")
    def validate_pool_configuration(self) -> "DatabaseSettings":
        """Ensure min_size <= max_size."""
        if self.pool_min_size > self.pool_max_size:
            raise ValueError(
                f"pool_min_size ({self.pool_min_size}) cannot exceed "
                f"pool_max_size ({self.pool_max_size})"
            )
        return self


class PgVectorSettings(BaseSettings):
    """pgvector configuration.

    Vector database (PostgreSQL pgvector extension) settings.
    """

    enabled: bool = Field(
        default=True,
        description="Enable pgvector support",
    )
    dimension: int = Field(
        default=PGVECTOR_DIMENSION,
        ge=1,
        le=65536,
        description="Vector dimension size (must match embedding model)",
    )
    index_lists: int = Field(
        default=PGVECTOR_INDEX_LISTS,
        ge=1,
        description="HNSW index lists parameter",
    )
    probe_lists: int = Field(
        default=PGVECTOR_PROBE_LISTS,
        ge=1,
        description="HNSW probe lists parameter",
    )
    similarity_metric: str = Field(
        default=PGVECTOR_SIMILARITY_METRIC,
        pattern="^(cosine|l2|inner_product)$",
        description="Vector similarity metric (cosine, l2, inner_product)",
    )


class ClaudeSettings(BaseSettings):
    """Anthropic Claude API configuration.

    Settings for Claude LLM integration.
    """

    api_key: SecretStr = Field(
        description="Anthropic API key",
    )
    model: str = Field(
        default="claude-3-sonnet-20240229",
        description="Claude model ID",
    )
    default_temperature: float = Field(
        default=CLAUDE_DEFAULT_TEMPERATURE,
        ge=0.0,
        le=1.0,
        description="Default temperature for Claude requests",
    )
    default_max_tokens: int = Field(
        default=CLAUDE_DEFAULT_MAX_TOKENS,
        ge=1,
        le=200000,
        description="Default max tokens for Claude responses",
    )
    request_timeout_seconds: int = Field(
        default=CLAUDE_REQUEST_TIMEOUT_SECONDS,
        ge=1,
        description="Request timeout in seconds",
    )
    enable_batching: bool = Field(
        default=False,
        description="Enable batch processing mode",
    )


class UMLSSettings(BaseSettings):
    """UMLS Integration configuration.

    Unified Medical Language System API settings.
    """

    api_key: SecretStr = Field(
        description="UMLS API key",
    )
    api_url: str = Field(
        default="https://uts-ws.nlm.nih.gov/rest",
        description="UMLS API base URL",
    )
    api_timeout_seconds: int = Field(
        default=UMLS_API_TIMEOUT_SECONDS,
        ge=1,
        description="API request timeout in seconds",
    )
    cache_ttl_hours: int = Field(
        default=UMLS_CACHE_TTL_HOURS,
        ge=1,
        description="Cache time-to-live in hours",
    )
    enable_caching: bool = Field(
        default=True,
        description="Enable UMLS response caching",
    )
    source_vocabularies: list[str] = Field(
        default=["SNOMEDCT_US", "LNC", "RXNORM"],
        description="Primary source vocabularies to use",
    )


class AzureBlobSettings(BaseSettings):
    """Azure Blob Storage configuration.

    Settings for document storage in Azure Blob Storage.
    """

    account_name: str = Field(
        description="Azure Storage account name",
    )
    account_key: SecretStr = Field(
        description="Azure Storage account key",
    )
    container_name: str = Field(
        default="medical-documents",
        description="Blob container name",
    )
    connection_string: Optional[SecretStr] = Field(
        default=None,
        description="Full connection string (alternative to account_name/key)",
    )
    timeout_seconds: int = Field(
        default=AZURE_TIMEOUT_SECONDS,
        ge=1,
        description="Operation timeout in seconds",
    )
    max_retries: int = Field(
        default=AZURE_MAX_RETRIES,
        ge=0,
        description="Maximum retry attempts",
    )


class AzureDocumentIntelligenceSettings(BaseSettings):
    """Azure Document Intelligence configuration.

    Settings for intelligent document processing.
    """

    api_key: SecretStr = Field(
        description="Document Intelligence API key",
    )
    endpoint: str = Field(
        description="Document Intelligence endpoint URL",
    )
    model_id: str = Field(
        default="prebuilt-document",
        description="Document Intelligence model ID",
    )
    api_version: str = Field(
        default="2024-02-29-preview",
        description="API version",
    )
    timeout_seconds: int = Field(
        default=DOCUMENT_PROCESSING_TIMEOUT_SECONDS,
        ge=1,
        description="Processing timeout in seconds",
    )
    max_retries: int = Field(
        default=AZURE_MAX_RETRIES,
        ge=0,
        description="Maximum retry attempts",
    )


class LoggingSettings(BaseSettings):
    """Logging configuration.

    Structured logging and monitoring settings.
    """

    level: LogLevel = Field(
        default=LogLevel.INFO,
        description="Logging level",
    )
    format: str = Field(
        default=LOG_FORMAT_DETAILED,
        description="Log message format",
    )
    use_json: bool = Field(
        default=False,
        description="Use JSON logging format",
    )
    file_output_enabled: bool = Field(
        default=False,
        description="Enable file logging",
    )
    file_path: Optional[str] = Field(
        default=None,
        description="Log file path",
    )
    max_file_size_mb: int = Field(
        default=10,
        ge=1,
        description="Max log file size in MB",
    )
    backup_count: int = Field(
        default=10,
        ge=1,
        description="Number of backup log files to keep",
    )


class Settings(BaseSettings):
    """
    Master Settings class - Single source of truth for application configuration.

    This class aggregates all configuration sections and provides centralized,
    validated access to settings across the application. It uses Pydantic v2's
    BaseSettings for environment variable support and validation.

    Environment variables should follow the pattern: {SECTION}_{KEY}
    Example: API_PORT=9000, DATABASE_URL=postgresql://...

    Configuration validation happens at startup, ensuring that all required
    settings are present and valid before the application starts.

    Example:
        from app.config import settings

        # Access nested settings
        db_url = settings.database.url.get_secret_value()
        api_port = settings.api.port
        claude_key = settings.claude.api_key.get_secret_value()
    """

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_nested_delimiter="__",
        case_sensitive=False,
    )

    # Application settings
    application: ApplicationSettings = Field(
        default_factory=ApplicationSettings,
        description="Application configuration",
    )

    # API settings
    api: APISettings = Field(
        default_factory=APISettings,
        description="API server configuration",
    )

    # Database settings
    database: DatabaseSettings = Field(
        description="PostgreSQL database configuration",
    )

    # pgvector settings
    pgvector: PgVectorSettings = Field(
        default_factory=PgVectorSettings,
        description="pgvector configuration",
    )

    # Claude settings
    claude: ClaudeSettings = Field(
        description="Claude API configuration",
    )

    # UMLS settings
    umls: UMLSSettings = Field(
        description="UMLS integration configuration",
    )

    # Azure Blob Storage settings
    azure_blob: AzureBlobSettings = Field(
        description="Azure Blob Storage configuration",
    )

    # Azure Document Intelligence settings
    azure_document_intelligence: AzureDocumentIntelligenceSettings = Field(
        description="Azure Document Intelligence configuration",
    )

    # Logging settings
    logging: LoggingSettings = Field(
        default_factory=LoggingSettings,
        description="Logging configuration",
    )

    @model_validator(mode="after")
    def apply_environment_defaults(self) -> "Settings":
        """Apply environment-specific configuration defaults.

        This validator applies default values from the environment configuration
        profiles (development, testing, production) to settings that should
        differ between environments.

        The environment-specific settings can be overridden by explicit
        environment variables.
        """
        env_config = ENVIRONMENT_CONFIGS.get(
            self.application.environment.value,
            ENVIRONMENT_CONFIGS["development"],
        )

        # Apply debug setting
        if not self.application.debug:
            self.application.debug = env_config.debug

        # Apply logging level
        if self.logging.level == LogLevel.INFO:
            self.logging.level = env_config.log_level

        # Apply CORS settings
        if self.api.cors_allow_origins == ["*"]:
            self.api.cors_allow_origins = (
                ["*"]
                if env_config.cors_allow_all_origins
                else ["http://localhost:3000"]
            )

        # Apply database settings
        if self.database.echo == DB_ECHO_ENABLED:
            self.database.echo = env_config.database_echo

        if self.database.pool_min_size == DB_POOL_MIN_SIZE:
            self.database.pool_min_size = env_config.database_pool_min_size

        if self.database.pool_max_size == DB_POOL_MAX_SIZE:
            self.database.pool_max_size = env_config.database_pool_max_size

        return self

    def validate_startup(self) -> None:
        """
        Validate critical configuration at application startup.

        This method performs comprehensive validation of critical settings
        that need to be verified before the application starts serving requests.

        Raises:
            ValueError: If critical settings are invalid
        """
        # Validate database connection
        if not self.database.url.get_secret_value():
            raise ValueError("DATABASE_URL is required")

        # Validate Claude API key
        if not self.claude.api_key.get_secret_value():
            raise ValueError("CLAUDE_API_KEY is required")

        # Validate UMLS API key
        if not self.umls.api_key.get_secret_value():
            raise ValueError("UMLS_API_KEY is required")

        # Validate Azure Blob Storage
        if not self.azure_blob.account_name:
            raise ValueError("AZURE_BLOB_ACCOUNT_NAME is required")
        if not (
            self.azure_blob.account_key.get_secret_value()
            or self.azure_blob.connection_string
        ):
            raise ValueError(
                "AZURE_BLOB_ACCOUNT_KEY or AZURE_BLOB_CONNECTION_STRING is required"
            )

        # Validate Azure Document Intelligence
        if not self.azure_document_intelligence.api_key.get_secret_value():
            raise ValueError("AZURE_DOCUMENT_INTELLIGENCE_API_KEY is required")
        if not self.azure_document_intelligence.endpoint:
            raise ValueError("AZURE_DOCUMENT_INTELLIGENCE_ENDPOINT is required")

        # Validate pgvector dimension matches Claude embeddings
        if self.pgvector.dimension != PGVECTOR_DIMENSION:
            raise ValueError(
                f"pgvector dimension must be {PGVECTOR_DIMENSION} to match Claude embeddings"
            )

    def __repr__(self) -> str:
        """Return a safe string representation without secrets."""
        return (
            f"Settings("
            f"app={self.application.name} v{self.application.version}, "
            f"env={self.application.environment.value}, "
            f"debug={self.application.debug})"
        )
