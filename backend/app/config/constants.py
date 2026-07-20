"""
Application-wide constants and configuration values.

This module defines immutable constants used throughout the application.

Environment-specific values (API keys, URLs, credentials, etc.) belong in
settings.py and should NEVER be defined here.
"""

from enum import Enum


# ============================================================
# Enums
# ============================================================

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


class SimilarityMetric(str, Enum):
    """Supported vector similarity metrics."""

    COSINE = "cosine"
    L2 = "l2"
    INNER_PRODUCT = "inner_product"


class DocumentType(str, Enum):
    """Supported document MIME types."""

    PDF = "application/pdf"

    DOCX = (
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )

    DOC = "application/msword"

    TXT = "text/plain"

    HTML = "text/html"

    XML = "application/xml"

    JSON = "application/json"


# ============================================================
# Application
# ============================================================

APP_NAME = "Medical Regulatory AI Platform"

APP_VERSION = "0.1.0"

APP_DESCRIPTION = (
    "Enterprise-grade AI platform for medical regulatory document management"
)


# ============================================================
# API
# ============================================================

API_V1_PREFIX = "/api/v1"

API_HEALTH_PREFIX = "/health"

API_TIMEOUT_SECONDS = 30

API_MAX_CONTENT_LENGTH_MB = 100


# ============================================================
# Database
# ============================================================

DB_POOL_MIN_SIZE = 5

DB_POOL_MAX_SIZE = 20

DB_POOL_RECYCLE_SECONDS = 3600

DB_ECHO_ENABLED = False

DB_ECHO_POOL_ENABLED = False


# ============================================================
# Embedding / Vector Search
# ============================================================

# Must match the embedding model configured for the platform.
EMBEDDING_DIMENSION = 1536

EMBEDDING_BATCH_SIZE = 32

EMBEDDING_MAX_TEXT_LENGTH = 8000

PGVECTOR_INDEX_LISTS = 100

PGVECTOR_PROBE_LISTS = 10

PGVECTOR_SIMILARITY_METRIC = SimilarityMetric.COSINE.value


# ============================================================
# Claude LLM
# ============================================================

CLAUDE_DEFAULT_TEMPERATURE = 0.7

CLAUDE_DEFAULT_MAX_TOKENS = 4096

CLAUDE_REQUEST_TIMEOUT_SECONDS = 120


# ============================================================
# UMLS
# ============================================================

UMLS_API_TIMEOUT_SECONDS = 30

UMLS_CACHE_TTL_HOURS = 24

UMLS_MAX_BATCH_SIZE = 100


# ============================================================
# Azure
# ============================================================

AZURE_TIMEOUT_SECONDS = 30

AZURE_MAX_RETRIES = 3

AZURE_RETRY_DELAY_SECONDS = 1


# ============================================================
# Document Processing
# ============================================================

MAX_DOCUMENT_SIZE_MB = 100

ALLOWED_DOCUMENT_TYPES = {
    DocumentType.PDF.value,
    DocumentType.DOCX.value,
    DocumentType.DOC.value,
    DocumentType.TXT.value,
    DocumentType.HTML.value,
    DocumentType.XML.value,
    DocumentType.JSON.value,
}

DOCUMENT_PROCESSING_TIMEOUT_SECONDS = 300


# ============================================================
# Evidence Store
# ============================================================

EVIDENCE_MAX_BATCH_INSERT = 1000

EVIDENCE_SEARCH_TOP_K = 10

# Default enterprise retention period (~7 years).
# Can be overridden through settings if required.
DEFAULT_AUDIT_RETENTION_DAYS = 2555


# ============================================================
# Workflow
# ============================================================

WORKFLOW_STEP_TIMEOUT_SECONDS = 300

WORKFLOW_MAX_RETRIES = 3

WORKFLOW_RETRY_DELAY_SECONDS = 5


# ============================================================
# Logging
# ============================================================

LOG_FORMAT_STANDARD = (
    "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

LOG_FORMAT_DETAILED = (
    "%(asctime)s - %(name)s - %(levelname)s - "
    "%(filename)s:%(lineno)d - %(funcName)s() - %(message)s"
)

LOG_MAX_BYTES = 10 * 1024 * 1024  # 10 MB

LOG_BACKUP_COUNT = 10

LOG_DIR_NAME = "logs"


# ============================================================
# Security
# ============================================================

PASSWORD_MIN_LENGTH = 12

PASSWORD_HASH_ALGORITHM = "bcrypt"

JWT_ALGORITHM = "HS256"

JWT_EXPIRATION_HOURS = 24

CORS_ALLOW_CREDENTIALS = True


# ============================================================
# Pagination
# ============================================================

DEFAULT_PAGE_SIZE = 20

MAX_PAGE_SIZE = 100


# ============================================================
# Cache
# ============================================================

CACHE_DEFAULT_TTL_SECONDS = 300

CACHE_REDIS_TTL_SECONDS = 3600