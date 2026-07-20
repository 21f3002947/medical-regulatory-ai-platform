# Configuration Framework

Enterprise-grade configuration management for the Medical Regulatory AI Platform.

## Overview

The configuration framework is the single source of truth for all application settings. It uses **Pydantic v2** with `pydantic-settings` to provide:

- **Strongly typed configuration** with full IDE support
- **Automatic validation** at startup
- **Secure secret management** using `SecretStr`
- **Environment-specific profiles** (development, testing, production)
- **Clear documentation** in docstrings and comments

All configuration is loaded from environment variables and optional `.env` files, following 12-factor app principles.

## Architecture

The configuration framework is organized into three tiers:

### 1. Constants (`constants.py`)
Fixed application values that don't change based on environment:
- Environment names (DEVELOPMENT, TESTING, PRODUCTION)
- Logging levels and formats
- Default timeouts, limits, and dimensions
- API endpoints and paths
- Database and vector store constants

### 2. Environment Profiles (`environments.py`)
Pre-configured settings for different deployment environments:
- Debug flags
- Logging levels
- CORS policies
- Database pool sizes
- Validation rules per environment

### 3. Settings Classes (`settings.py`)
Pydantic v2 models organized into logical sections:
- **ApplicationSettings** - App metadata and environment
- **APISettings** - HTTP server and endpoint configuration
- **DatabaseSettings** - PostgreSQL connection and pooling
- **PgVectorSettings** - Vector database (pgvector)
- **ClaudeSettings** - Anthropic Claude API
- **UMLSSettings** - Medical terminology system
- **AzureBlobSettings** - Document storage
- **AzureDocumentIntelligenceSettings** - Document processing
- **LoggingSettings** - Structured logging

## Usage

### Basic Usage

```python
from app.config import settings

# Access configuration with full type safety
api_port = settings.api.port
db_url = settings.database.url.get_secret_value()
log_level = settings.logging.level

# Configuration is strongly typed
assert isinstance(api_port, int)
assert api_port > 0 and api_port <= 65535
```

### Startup Validation

```python
from app.config import settings

# Validate all critical settings at application startup
try:
    settings.validate_startup()
except ValueError as e:
    print(f"Configuration error: {e}")
    sys.exit(1)
```

### Secret Management

```python
from app.config import settings

# Access secrets safely (never logged)
claude_key = settings.claude.api_key.get_secret_value()
db_password = settings.database.url.get_secret_value()

# Secrets are masked in string representations
print(settings)  # Shows "Settings(...)" without exposing secrets
```

### Environment-Specific Configuration

The framework automatically applies environment-specific defaults based on the `APPLICATION__ENVIRONMENT` setting:

**Development:**
- Debug mode enabled
- SQL query logging enabled
- All CORS origins allowed
- Smaller database pool

**Testing:**
- Debug mode disabled
- No query logging
- Restrictive CORS
- Minimal database pool

**Production:**
- Debug mode disabled
- Restricted logging
- No CORS by default
- Full database pool

```python
from app.config import settings

# Environment automatically applied
if settings.application.environment == "production":
    # Production-specific logic
    pass
```

## Configuration Files

### Environment Variables

Set configuration via environment variables (highest priority):

```bash
# Application
export APPLICATION__ENVIRONMENT=production
export APPLICATION__DEBUG=false

# API
export API__HOST=0.0.0.0
export API__PORT=8000

# Database
export DATABASE__URL=postgresql://user:pass@host:5432/db

# Claude
export CLAUDE__API_KEY=sk-ant-xxx

# UMLS
export UMLS__API_KEY=xxx

# Azure
export AZURE_BLOB__ACCOUNT_NAME=xxx
export AZURE_BLOB__ACCOUNT_KEY=xxx
export AZURE_DOCUMENT_INTELLIGENCE__API_KEY=xxx
export AZURE_DOCUMENT_INTELLIGENCE__ENDPOINT=xxx
```

### .env File

Create `.env` from `.env.example` for local development:

```bash
# Copy template
cp .env.example .env

# Edit with your local values
nano .env

# Never commit .env to version control
```

**Note:** `.env` is automatically loaded if present and has lower priority than environment variables.

### .env.example

The `.env.example` file shows all available settings with:
- Default values
- Descriptions
- Where to find credentials (URLs, documentation links)
- Format specifications
- Important notes

Always keep `.env.example` up to date as the reference for configuration.

## Configuration Sections

### Application Settings

```python
settings.application.name        # App name
settings.application.version     # Version
settings.application.environment # deployment env
settings.application.debug       # Debug flag
```

### API Settings

```python
settings.api.host                    # Server host
settings.api.port                    # Server port
settings.api.timeout_seconds         # Request timeout
settings.api.max_content_length_mb   # Body size limit
settings.api.cors_enabled            # CORS support
settings.api.cors_allow_origins      # Allowed origins
```

### Database Settings

```python
settings.database.url              # PostgreSQL connection URL
settings.database.pool_min_size    # Minimum connections
settings.database.pool_max_size    # Maximum connections
settings.database.pool_recycle_seconds  # Recycle interval
settings.database.echo             # SQL logging
```

### pgvector Settings

```python
settings.pgvector.enabled          # Vector store enabled
settings.pgvector.dimension        # Embedding dimension (1536 for Claude)
settings.pgvector.similarity_metric # cosine, l2, inner_product
```

### Claude Settings

```python
settings.claude.api_key            # Anthropic API key
settings.claude.model              # Model ID
settings.claude.default_temperature # Creativity (0.0-1.0)
settings.claude.default_max_tokens # Response length
```

### UMLS Settings

```python
settings.umls.api_key              # UMLS API key
settings.umls.api_url              # API base URL
settings.umls.cache_ttl_hours      # Cache duration
settings.umls.enable_caching       # Cache enabled
settings.umls.source_vocabularies  # Ontologies to use
```

### Azure Blob Settings

```python
settings.azure_blob.account_name   # Storage account
settings.azure_blob.account_key    # Storage key
settings.azure_blob.container_name # Container name
settings.azure_blob.timeout_seconds # Operation timeout
```

### Azure Document Intelligence Settings

```python
settings.azure_document_intelligence.api_key    # API key
settings.azure_document_intelligence.endpoint   # Service endpoint
settings.azure_document_intelligence.model_id   # Model to use
settings.azure_document_intelligence.timeout_seconds  # Timeout
```

### Logging Settings

```python
settings.logging.level             # Log level
settings.logging.format            # Message format
settings.logging.use_json          # JSON logging
settings.logging.file_output_enabled # File logging
settings.logging.file_path         # Log file path
```

## Validation

Settings are validated automatically when the configuration is loaded:

```python
# Field-level validation
- API port must be 1-65535
- Database pool sizes must be 1-100
- min_size must not exceed max_size
- pgvector dimension must be 1-65536
- Claude temperature must be 0.0-1.0

# Startup validation (call explicitly)
settings.validate_startup()

# Checks:
- DATABASE_URL is provided
- CLAUDE_API_KEY is provided
- UMLS_API_KEY is provided
- Azure credentials are provided
- pgvector dimension matches Claude embeddings (1536)
```

## Best Practices

### 1. Load Configuration Once

```python
# At application startup
from app.config import settings

# Use the global instance throughout the application
# Never create multiple Settings instances
```

### 2. Validate at Startup

```python
def main():
    try:
        settings.validate_startup()
    except ValueError as e:
        logger.error(f"Configuration error: {e}")
        sys.exit(1)
```

### 3. Access Safely

```python
# ✓ Good: Type-safe access
port = settings.api.port

# ✗ Bad: Direct environment variable access
port = os.getenv("API__PORT")
```

### 4. Never Log Secrets

```python
# ✓ Good: Masked automatically
logger.info(f"Config: {settings}")  # Shows Settings(...) 

# ✗ Bad: Exposes secrets
logger.info(f"Database URL: {settings.database.url}")
```

### 5. Document Configuration Changes

```python
# When adding new settings:
# 1. Add to constants.py with explanation
# 2. Create field in appropriate Settings class
# 3. Add to .env.example with comments
# 4. Update this README with usage examples
```

### 6. Environment-Specific Code

```python
from app.config import settings

if settings.application.environment == "production":
    # Production-specific logic
    logger.setLevel(logging.WARNING)
elif settings.application.environment == "testing":
    # Testing-specific logic
    logger.setLevel(logging.INFO)
else:  # development
    # Development-specific logic
    logger.setLevel(logging.DEBUG)
```

## Testing Configuration

For testing, use environment variables or fixtures:

```python
# pytest fixture
@pytest.fixture
def test_settings():
    return Settings(
        application=ApplicationSettings(environment="testing"),
        database=DatabaseSettings(url="postgresql://test:test@localhost/test"),
        # ... other settings
    )
```

## Migration Guide

### From os.getenv() to Settings

Before:
```python
db_url = os.getenv("DATABASE_URL")
port = int(os.getenv("API_PORT", "8000"))
```

After:
```python
from app.config import settings

db_url = settings.database.url.get_secret_value()
port = settings.api.port
```

## Troubleshooting

### "Failed to load application settings"

Check that all required environment variables are set:
```bash
# Copy and fill template
cp .env.example .env

# Or set environment variables
export DATABASE__URL=postgresql://...
export CLAUDE__API_KEY=sk-ant-...
```

### "Validation error on startup"

Run validation explicitly to see which settings are missing:
```python
from app.config import settings

try:
    settings.validate_startup()
except ValueError as e:
    print(f"Missing/invalid setting: {e}")
```

### Settings not loading from .env

- Ensure `.env` is in the project root
- Check file permissions
- Verify variable names (case-insensitive, but use uppercase)

## Related Files

- `constants.py` - Application-wide constants
- `environments.py` - Environment profiles
- `settings.py` - Configuration classes
- `.env.example` - Configuration template

## See Also

- [Pydantic v2 Documentation](https://docs.pydantic.dev/latest/)
- [pydantic-settings](https://docs.pydantic.dev/latest/concepts/pydantic_settings/)
- [12 Factor App Config](https://12factor.net/config)
