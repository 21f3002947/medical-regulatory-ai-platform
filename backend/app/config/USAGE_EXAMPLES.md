# Configuration Framework - Usage Examples

This document provides practical examples of using the configuration framework in different scenarios.

## Table of Contents

1. [Basic Configuration Access](#basic-configuration-access)
2. [Application Startup](#application-startup)
3. [Database Configuration](#database-configuration)
4. [API Configuration](#api-configuration)
5. [Claude Integration](#claude-integration)
6. [UMLS Integration](#umls-integration)
7. [Azure Integration](#azure-integration)
8. [Logging Configuration](#logging-configuration)
9. [Environment-Specific Code](#environment-specific-code)
10. [Testing](#testing)

## Basic Configuration Access

### Simple Access

```python
from app.config import settings

# Access any configuration section
print(f"API running on {settings.api.host}:{settings.api.port}")
print(f"Environment: {settings.application.environment}")
print(f"Debug: {settings.application.debug}")

# Type-safe access with IDE support
api_port: int = settings.api.port
timeout: int = settings.api.timeout_seconds

# All settings are validated on load
assert settings.api.port > 0
assert settings.api.port <= 65535
```

### Accessing Nested Settings

```python
from app.config import settings

# Database settings
db_url = settings.database.url.get_secret_value()
pool_min = settings.database.pool_min_size
pool_max = settings.database.pool_max_size

# pgvector settings
embedding_dim = settings.pgvector.dimension
similarity = settings.pgvector.similarity_metric

# Logging settings
log_level = settings.logging.level
log_format = settings.logging.format
```

### Safe Secret Access

```python
from app.config import settings

# ALWAYS use get_secret_value() to access secrets
# This prevents accidental exposure in logs or errors

claude_key = settings.claude.api_key.get_secret_value()
umls_key = settings.umls.api_key.get_secret_value()
azure_key = settings.azure_blob.account_key.get_secret_value()

# Never do this:
# logger.info(f"Key: {settings.claude.api_key}")  # ✗ Could expose secret

# Safe alternative:
logger.info("Claude API configured")  # ✓ No secret exposed
```

## Application Startup

### Complete Startup Sequence

```python
import logging
import sys
from app.config import settings

def setup_application():
    """Initialize application with configuration validation."""
    
    # 1. Validate configuration at startup
    try:
        settings.validate_startup()
    except ValueError as e:
        logger.error(f"Configuration validation failed: {e}")
        sys.exit(1)
    
    # 2. Configure logging based on settings
    logging.basicConfig(
        level=settings.logging.level.value,
        format=settings.logging.format,
    )
    
    # 3. Log startup information
    logger = logging.getLogger(__name__)
    logger.info(f"Starting {settings.application.name} v{settings.application.version}")
    logger.info(f"Environment: {settings.application.environment}")
    logger.info(f"Debug mode: {settings.application.debug}")
    
    # 4. Initialize services with configuration
    # ... database connection, API setup, etc.
    
    return logger

# In main.py or __main__
if __name__ == "__main__":
    logger = setup_application()
    logger.info("Application started successfully")
```

### Configuration in FastAPI

```python
from fastapi import FastAPI
from app.config import settings

# Create FastAPI app with settings
app = FastAPI(
    title=settings.application.name,
    description=settings.application.description,
    version=settings.application.version,
    debug=settings.application.debug,
)

# Configure CORS
if settings.api.cors_enabled:
    from fastapi.middleware.cors import CORSMiddleware
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.api.cors_allow_origins,
        allow_credentials=settings.api.cors_allow_credentials,
        allow_methods=["*"],
        allow_headers=["*"],
    )

# Run with configuration
if __name__ == "__main__":
    import uvicorn
    
    uvicorn.run(
        app,
        host=settings.api.host,
        port=settings.api.port,
        log_level=settings.logging.level.value.lower(),
    )
```

## Database Configuration

### SQLAlchemy Setup

```python
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.pool import NullPool, QueuePool
from app.config import settings

# Create async engine with configuration
engine = create_async_engine(
    settings.database.url.get_secret_value(),
    echo=settings.database.echo,
    echo_pool=settings.database.echo_pool,
    pool_pre_ping=True,
    poolclass=QueuePool,
    pool_size=settings.database.pool_min_size,
    max_overflow=settings.database.pool_max_size - settings.database.pool_min_size,
    pool_recycle=settings.database.pool_recycle_seconds,
)

# Create session factory
from sqlalchemy.orm import sessionmaker

async_session = sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)
```

### Connection Testing

```python
from app.config import settings
from sqlalchemy import text

async def test_database_connection():
    """Verify database is accessible with current configuration."""
    try:
        async with engine.begin() as conn:
            result = await conn.execute(text("SELECT 1"))
            assert result.scalar() == 1
        print("✓ Database connection successful")
    except Exception as e:
        print(f"✗ Database connection failed: {e}")
        raise
```

## API Configuration

### Request Timeout

```python
from app.config import settings
import httpx

# Use configured timeout for external API calls
async def call_external_api():
    async with httpx.AsyncClient(
        timeout=settings.api.timeout_seconds
    ) as client:
        response = await client.get("https://api.example.com/endpoint")
        return response.json()
```

### Request Size Limits

```python
from fastapi import FastAPI, Request
from app.config import settings

app = FastAPI()

@app.post("/upload")
async def upload_document(request: Request):
    # Check content length
    content_length = request.headers.get("content-length")
    
    if content_length:
        size_mb = int(content_length) / (1024 * 1024)
        max_size = settings.api.max_content_length_mb
        
        if size_mb > max_size:
            return {
                "error": f"File too large. Maximum: {max_size}MB"
            }
    
    # Process request
    body = await request.body()
```

## Claude Integration

### LLM Calls

```python
from app.config import settings
from anthropic import Anthropic

client = Anthropic()

async def generate_document_summary(text: str) -> str:
    """Generate summary using Claude with configured settings."""
    
    response = client.messages.create(
        model=settings.claude.model,
        max_tokens=settings.claude.default_max_tokens,
        temperature=settings.claude.default_temperature,
        messages=[
            {
                "role": "user",
                "content": f"Summarize: {text}"
            }
        ],
        timeout=settings.claude.request_timeout_seconds,
    )
    
    return response.content[0].text
```

### Model Selection

```python
from app.config import settings

# Use configured model
MODEL = settings.claude.model  # "claude-3-sonnet-20240229"

# Different models for different environments
if settings.application.environment == "production":
    # Use Opus for production (most capable)
    model = "claude-3-opus-20240229"
elif settings.application.environment == "testing":
    # Use Haiku for testing (fastest)
    model = "claude-3-haiku-20240307"
else:
    # Use configured default for development
    model = settings.claude.model
```

### Batch Processing

```python
from app.config import settings

if settings.claude.enable_batching:
    # Use batch processing API for large-scale work
    # (More cost-effective for non-urgent processing)
    use_batch_api = True
else:
    # Use regular API for real-time requests
    use_batch_api = False
```

## UMLS Integration

### UMLS API Client

```python
from app.config import settings
import httpx

class UMLSClient:
    """UMLS API client with configuration."""
    
    def __init__(self):
        self.api_key = settings.umls.api_key.get_secret_value()
        self.base_url = settings.umls.api_url
        self.timeout = settings.umls.api_timeout_seconds
        self.cache_ttl = settings.umls.cache_ttl_hours * 3600
    
    async def search_concept(self, query: str):
        """Search UMLS with configured settings."""
        
        async with httpx.AsyncClient(
            timeout=self.timeout
        ) as client:
            response = await client.get(
                f"{self.base_url}/search",
                params={
                    "string": query,
                    "apiKey": self.api_key,
                    "sabs": ",".join(settings.umls.source_vocabularies),
                }
            )
            return response.json()
```

### Caching Strategy

```python
from app.config import settings
from functools import lru_cache
import time

class UMLSCache:
    """Cache UMLS responses with TTL from configuration."""
    
    def __init__(self):
        self.cache = {}
        self.ttl = settings.umls.cache_ttl_hours * 3600
        self.enabled = settings.umls.enable_caching
    
    def get(self, key: str):
        """Get cached value if TTL not exceeded."""
        if not self.enabled:
            return None
        
        if key in self.cache:
            value, timestamp = self.cache[key]
            if time.time() - timestamp < self.ttl:
                return value
            else:
                del self.cache[key]
        
        return None
```

## Azure Integration

### Blob Storage Client

```python
from app.config import settings
from azure.storage.blob.aio import BlobServiceClient

async def create_blob_client():
    """Create Azure Blob Storage client with configuration."""
    
    if settings.azure_blob.connection_string:
        # Use connection string if provided
        client = BlobServiceClient.from_connection_string(
            settings.azure_blob.connection_string.get_secret_value()
        )
    else:
        # Use account name and key
        client = BlobServiceClient(
            account_url=f"https://{settings.azure_blob.account_name}.blob.core.windows.net",
            credential=settings.azure_blob.account_key.get_secret_value(),
        )
    
    return client

# Usage
async def upload_document(file_data: bytes, filename: str):
    """Upload document with configured timeout and retries."""
    
    client = await create_blob_client()
    container_client = client.get_container_client(
        settings.azure_blob.container_name
    )
    
    # Upload with retry configuration
    blob_client = container_client.get_blob_client(filename)
    await blob_client.upload_blob(
        file_data,
        overwrite=True,
        timeout=settings.azure_blob.timeout_seconds,
        retry_total=settings.azure_blob.max_retries,
    )
```

### Document Intelligence

```python
from app.config import settings
from azure.ai.documentintelligence import DocumentIntelligenceClient
from azure.core.credentials import AzureKeyCredential

def create_document_intelligence_client():
    """Create Document Intelligence client with configuration."""
    
    return DocumentIntelligenceClient(
        endpoint=settings.azure_document_intelligence.endpoint,
        credential=AzureKeyCredential(
            settings.azure_document_intelligence.api_key.get_secret_value()
        ),
    )

async def process_document(file_url: str):
    """Process document with configured model and timeout."""
    
    client = create_document_intelligence_client()
    
    poller = client.begin_analyze_document_from_url(
        model_id=settings.azure_document_intelligence.model_id,
        document_url=file_url,
    )
    
    # Wait with configured timeout
    result = poller.result(
        timeout=settings.azure_document_intelligence.timeout_seconds
    )
    
    return result
```

## Logging Configuration

### Structured Logging

```python
import logging
from app.config import settings

# Configure logging from settings
logging.basicConfig(
    level=settings.logging.level.value,
    format=settings.logging.format,
)

if settings.logging.use_json:
    # Use JSON logging for production
    import json
    
    class JSONFormatter(logging.Formatter):
        def format(self, record):
            log_data = {
                "timestamp": record.created,
                "level": record.levelname,
                "message": record.getMessage(),
                "logger": record.name,
            }
            return json.dumps(log_data)
    
    handler = logging.StreamHandler()
    handler.setFormatter(JSONFormatter())
    logging.getLogger().addHandler(handler)

# File logging
if settings.logging.file_output_enabled:
    from logging.handlers import RotatingFileHandler
    
    handler = RotatingFileHandler(
        settings.logging.file_path,
        maxBytes=settings.logging.max_file_size_mb * 1024 * 1024,
        backupCount=settings.logging.backup_count,
    )
    logging.getLogger().addHandler(handler)

logger = logging.getLogger(__name__)
logger.info("Logging configured from settings")
```

### Context Logging

```python
import logging
from app.config import settings

logger = logging.getLogger(__name__)

def process_document(doc_id: str, doc_url: str):
    """Log with configuration context."""
    
    if settings.application.debug:
        logger.debug(f"Processing document {doc_id} from {doc_url}")
    
    if settings.logging.level.value in ["DEBUG", "INFO"]:
        logger.info(f"Document processing started for {doc_id}")
```

## Environment-Specific Code

### Development vs Production

```python
from app.config import settings

if settings.application.environment == "production":
    # Production configuration
    CACHE_TTL = 3600  # 1 hour cache
    MAX_RETRIES = 5
    LOG_VERBOSE = False
    SECURITY_STRICT = True
    
elif settings.application.environment == "testing":
    # Testing configuration
    CACHE_TTL = 60  # 1 minute cache
    MAX_RETRIES = 1
    LOG_VERBOSE = True
    SECURITY_STRICT = False
    
else:  # development
    # Development configuration
    CACHE_TTL = 0  # No cache
    MAX_RETRIES = 3
    LOG_VERBOSE = True
    SECURITY_STRICT = False
```

### Feature Flags

```python
from app.config import settings

# Enable features based on environment
FEATURES = {
    "advanced_analytics": settings.application.environment != "testing",
    "batch_processing": settings.claude.enable_batching,
    "file_logging": settings.logging.file_output_enabled,
    "detailed_tracing": settings.application.debug,
}

def is_feature_enabled(feature: str) -> bool:
    """Check if feature is enabled."""
    return FEATURES.get(feature, False)
```

## Testing

### Using Settings in Tests

```python
import pytest
from app.config import Settings, ApplicationSettings, DatabaseSettings

@pytest.fixture
def test_settings():
    """Create test settings with safe defaults."""
    return Settings(
        application=ApplicationSettings(environment="testing"),
        database=DatabaseSettings(
            url="postgresql://test:test@localhost/test_db"
        ),
        # ... other settings with test values
    )

@pytest.fixture
def app_with_test_config(test_settings, monkeypatch):
    """Inject test settings into application."""
    # Monkeypatch the global settings
    monkeypatch.setattr(
        "app.config.settings",
        test_settings,
    )
    
    from app.main import app
    return app

def test_api_endpoint(app_with_test_config):
    """Test API endpoint with test configuration."""
    from fastapi.testclient import TestClient
    
    client = TestClient(app_with_test_config)
    response = client.get("/health")
    assert response.status_code == 200
```

### Environment Variable Override

```python
import os
import pytest
from app.config import Settings

@pytest.fixture
def override_settings(monkeypatch):
    """Override specific settings for testing."""
    monkeypatch.setenv("DATABASE__URL", "postgresql://test:test@localhost/test")
    monkeypatch.setenv("CLAUDE__API_KEY", "test-key")
    
    # Reload settings with new environment
    import importlib
    import app.config
    importlib.reload(app.config)
    
    yield app.config.settings
```

## Summary

The configuration framework provides:

- **Type-safe access** with IDE support
- **Automatic validation** at startup
- **Secure secret handling** with SecretStr
- **Environment-specific defaults**
- **Comprehensive documentation**
- **Easy testing** support

Always use `from app.config import settings` instead of `os.getenv()` for configuration access throughout the application.
