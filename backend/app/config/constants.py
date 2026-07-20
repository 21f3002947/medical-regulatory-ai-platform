"""
Application-wide constants and configuration values.

This module defines constants that are used throughout the application,
providing a single source of truth for configuration values that should
remain consistent across the application lifecycle.

These constants are distinct from settings - they are fixed values that
don't change based on environment configuration.
"""

from enum import Enum


class Environment(str, Enum):
    """Supported application environments."""

    DEVELOPMENT = "development"
    TESTING = "testing"
    PRODUCTION = "production"


class LogLevel(str, Enum):
    """Supported logging levels."""

    DEBUG = "DEBUG"
    INFO = "INFO"
    WARNING = "WARNING"
    ERROR = "ERROR"
    CRITICAL = "CRITICAL"


# Application metadata
APP_NAME = "Medical Regulatory AI Platform"
APP_VERSION = "0.1.0"
APP_DESCRIPTION = "Enterprise-grade AI platform for medical regulatory document management"

# API configuration constants
API_V1_PREFIX = "/api/v1"
API_HEALTH_PREFIX = "/health"
API_TIMEOUT_SECONDS = 30
API_MAX_CONTENT_LENGTH_MB = 100

# Database configuration constants
DB_POOL_MIN_SIZE = 5
DB_POOL_MAX_SIZE = 20
DB_POOL_RECYCLE_SECONDS = 3600
DB_ECHO_ENABLED = False
DB_ECHO_POOL_ENABLED = False

# Vector database (pgvector) constants
PGVECTOR_DIMENSION = 1536  # Claude embeddings dimension
PGVECTOR_INDEX_LISTS = 100
PGVECTOR_PROBE_LISTS = 10
PGVECTOR_SIMILARITY_METRIC = "cosine"

# Claude API constants
CLAUDE_DEFAULT_TEMPERATURE = 0.7
CLAUDE_DEFAULT_MAX_TOKENS = 4096
CLAUDE_REQUEST_TIMEOUT_SECONDS = 120

# UMLS API constants
UMLS_API_TIMEOUT_SECONDS = 30
UMLS_CACHE_TTL_HOURS = 24
UMLS_MAX_BATCH_SIZE = 100

# Azure configuration constants
AZURE_TIMEOUT_SECONDS = 30
AZURE_MAX_RETRIES = 3
AZURE_RETRY_DELAY_SECONDS = 1

# Document processing constants
MAX_DOCUMENT_SIZE_MB = 100
ALLOWED_DOCUMENT_TYPES = {"application/pdf", "application/vnd.openxmlformats-officedocument.wordprocessingml.document"}
DOCUMENT_PROCESSING_TIMEOUT_SECONDS = 300

# Evidence store constants
EVIDENCE_MAX_BATCH_INSERT = 1000
EVIDENCE_AUDIT_RETENTION_DAYS = 2555  # ~7 years
EVIDENCE_SEARCH_TOP_K = 10

# Workflow constants
WORKFLOW_STEP_TIMEOUT_SECONDS = 300
WORKFLOW_MAX_RETRIES = 3
WORKFLOW_RETRY_DELAY_SECONDS = 5

# Logging constants
LOG_FORMAT_STANDARD = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FORMAT_DETAILED = "%(asctime)s - %(name)s - %(levelname)s - %(filename)s:%(lineno)d - %(funcName)s() - %(message)s"
LOG_MAX_BYTES = 10485760  # 10MB
LOG_BACKUP_COUNT = 10
LOG_DIR_NAME = "logs"

# Security constants
PASSWORD_MIN_LENGTH = 12
PASSWORD_HASH_ALGORITHM = "bcrypt"
JWT_ALGORITHM = "HS256"
JWT_EXPIRATION_HOURS = 24
CORS_ALLOW_CREDENTIALS = True

# Pagination constants
DEFAULT_PAGE_SIZE = 20
MAX_PAGE_SIZE = 100

# Cache constants
CACHE_DEFAULT_TTL_SECONDS = 300
CACHE_REDIS_TTL_SECONDS = 3600
