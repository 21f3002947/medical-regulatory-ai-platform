# Configuration Framework - Design Decisions

This document explains the architectural decisions made in the Enterprise Configuration Framework and the rationale behind them.

## Table of Contents

1. [Pydantic v2 Choice](#pydantic-v2-choice)
2. [Single Settings Instance](#single-settings-instance)
3. [Hierarchical Organization](#hierarchical-organization)
4. [Field-Level Validation](#field-level-validation)
5. [Environment Profiles](#environment-profiles)
6. [Secret Handling](#secret-handling)
7. [No Direct os.getenv()](#no-direct-osgetenv)
8. [Separate Constants Module](#separate-constants-module)

## Pydantic v2 Choice

**Decision:** Use Pydantic v2 with `pydantic-settings` for configuration management.

**Rationale:**

1. **Type Safety:** Pydantic provides compile-time and runtime type validation, catching configuration errors before they reach production.

2. **Validation Framework:** Built-in field validators and model validators allow complex validation logic without boilerplate:
   ```python
   @field_validator("port")
   def validate_port(cls, v):
       if not (1 <= v <= 65535):
           raise ValueError("Invalid port")
       return v
   ```

3. **IDE Support:** Pydantic models provide full IDE autocompletion and inline documentation, improving developer experience.

4. **Automatic Docs:** Pydantic can generate OpenAPI-compatible documentation from settings.

5. **Environment Variable Support:** `pydantic-settings` handles environment variable loading, parsing, and nested field mapping automatically:
   ```
   DATABASE__URL=postgresql://...  # Automatically maps to settings.database.url
   ```

6. **JSON Schema:** Pydantic generates JSON schemas for documentation and validation.

7. **Standard Python:** Pydantic is the industry-standard for Python configuration, aligned with FastAPI and other modern frameworks.

**Alternative Considered:** Direct `os.getenv()` with type casting
- **Rejected:** No validation, error-prone type conversion, no IDE support, boilerplate code required.

## Single Settings Instance

**Decision:** Create a global singleton instance loaded at module import time.

**Code:**
```python
# In __init__.py
try:
    settings = Settings()
except Exception as e:
    raise RuntimeError("Failed to load application settings") from e
```

**Rationale:**

1. **Fail Fast:** Configuration errors are caught at import time, before any business logic runs.

2. **Single Source of Truth:** All modules use the same `settings` instance, guaranteeing consistency.

3. **Dependency Injection:** Modules can import and use `settings` without passing it through constructor chains.

4. **Startup Validation:** Calling `settings.validate_startup()` happens once, ensuring all critical settings exist.

5. **Memory Efficient:** Settings object is loaded once and reused throughout application lifetime.

6. **Simple API:** `from app.config import settings` is cleaner than factory functions or dependency injection containers.

**How It Works:**
- Settings loads from .env and environment variables at import
- Validation errors raise immediately, preventing silent failures
- All modules see the same validated instance
- Testing can monkeypatch the singleton for test-specific configuration

## Hierarchical Organization

**Decision:** Organize settings into 9 logical sections: Application, API, Database, pgvector, Claude, UMLS, Azure Blob, Azure Document Intelligence, Logging.

**Rationale:**

1. **Logical Grouping:** Related settings are together, making configuration easier to understand:
   ```python
   settings.api.host
   settings.api.port
   settings.api.timeout_seconds
   ```
   vs
   ```python
   settings.api_host
   settings.api_port
   settings.api_timeout_seconds
   ```

2. **Namespace Clarity:** Prevents naming conflicts and makes it obvious which subsystem owns a setting.

3. **Scalability:** Adding new subsystems (e.g., Redis integration) is straightforward:
   ```python
   redis: RedisSettings = Field(...)
   ```

4. **Documentation:** Hierarchy naturally documents relationships:
   ```
   settings.database.*  # All database-related settings
   settings.azure_blob.*  # All Azure Blob settings
   ```

5. **Testing:** Easy to mock specific subsystems:
   ```python
   test_settings.database = TestDatabaseSettings(...)
   ```

6. **Environment Variables:** Nested structure maps naturally to environment variable naming:
   ```
   DATABASE__URL → settings.database.url
   CLAUDE__API_KEY → settings.claude.api_key
   ```

## Field-Level Validation

**Decision:** Implement validation constraints on individual fields using Pydantic validators.

**Examples:**
```python
port: int = Field(ge=1, le=65535, description="...")
temperature: float = Field(ge=0.0, le=1.0, description="...")
pool_size: int = Field(ge=1, le=100, description="...")
```

**Rationale:**

1. **Immediate Feedback:** Invalid configuration is caught at load time.

2. **Documentation:** Constraints document acceptable value ranges:
   - `ge=1` means "greater than or equal to 1"
   - `le=65535` means "less than or equal to 65535"

3. **Single Source of Truth:** Validation rules live with field definitions, not scattered in code.

4. **Type Safety:** Validators work with Python's type system:
   ```python
   port: int = Field(ge=1, le=65535)  # Guarantees int in valid range
   ```

5. **Error Messages:** Pydantic provides clear error messages:
   ```
   "port" -> ensure this value is less than or equal to 65535
   ```

## Model-Level Validation

**Decision:** Implement cross-field validation using Pydantic model validators.

**Example:**
```python
@model_validator(mode="after")
def validate_pool_configuration(self) -> "DatabaseSettings":
    if self.pool_min_size > self.pool_max_size:
        raise ValueError("min_size cannot exceed max_size")
    return self
```

**Rationale:**

1. **Cross-Field Constraints:** Some rules depend on multiple fields:
   - `pool_min_size` must not exceed `pool_max_size`
   - `pgvector.dimension` must match Claude embedding dimension

2. **Complex Validation:** Validators can implement business logic:
   ```python
   # Ensure pgvector dimension matches Claude embeddings
   if self.pgvector.dimension != 1536:
       raise ValueError("pgvector must be 1536-dimensional for Claude")
   ```

3. **Fail Early:** Impossible configurations are rejected at startup.

4. **Clear Intent:** Model validators document which constraints are critical.

## Environment Profiles

**Decision:** Pre-define configuration profiles for development, testing, and production environments.

**Design:**
```python
DEVELOPMENT_CONFIG = EnvironmentConfig(
    debug=True,
    log_level=LogLevel.DEBUG,
    database_pool_min_size=2,
    ...
)

PRODUCTION_CONFIG = EnvironmentConfig(
    debug=False,
    log_level=LogLevel.WARNING,
    database_pool_min_size=5,
    ...
)
```

**Applied in Settings:**
```python
@model_validator(mode="after")
def apply_environment_defaults(self) -> "Settings":
    env_config = ENVIRONMENT_CONFIGS[self.application.environment]
    # Apply defaults from profile
    self.logging.level = env_config.log_level
    ...
```

**Rationale:**

1. **Explicit Defaults:** Different environments have different requirements:
   - Development: Debug enabled, verbose logging
   - Testing: Fast execution, minimal overhead
   - Production: Security-first, minimal logging

2. **Prevents Mistakes:** Reduces chance of deploying with development settings.

3. **Documentation:** Profiles document what's appropriate for each environment.

4. **Override Capability:** Environment variables can still override profile defaults.

5. **Consistency:** All developers use same settings for development environment.

## Secret Handling

**Decision:** Use Pydantic's `SecretStr` for all secrets and always call `get_secret_value()`.

**Implementation:**
```python
api_key: SecretStr = Field(description="...")

# Access
actual_key = settings.claude.api_key.get_secret_value()
```

**Rationale:**

1. **Never Logged:** SecretStr automatically masks itself in logs and exceptions:
   ```python
   print(settings)  # Shows: SecretStr('***')
   log.info(settings)  # Secrets are masked
   ```

2. **Explicit Intent:** Calling `get_secret_value()` signals that you're working with sensitive data.

3. **Accidental Prevention:** SecretStr makes it harder to accidentally log secrets:
   ```python
   # Bad: Would expose secret with regular str
   api_key: str = Field(...)
   logger.info(f"API key: {api_key}")
   
   # Good: SecretStr masks the secret
   api_key: SecretStr = Field(...)
   logger.info(f"API key: {api_key}")  # Logs: 'SecretStr(...)'
   ```

4. **Security Best Practice:** Aligns with OWASP and security guidelines.

5. **Pydantic Standard:** Built into Pydantic for exactly this purpose.

## No Direct os.getenv()

**Decision:** Never use `os.getenv()` outside the Settings class; always use `settings` singleton.

**Bad:**
```python
db_url = os.getenv("DATABASE_URL")  # ✗ Avoid
port = int(os.getenv("API_PORT", "8000"))  # ✗ Avoid
```

**Good:**
```python
db_url = settings.database.url.get_secret_value()  # ✓
port = settings.api.port  # ✓
```

**Rationale:**

1. **Validation:** `settings` provides validated, type-safe access. Direct `os.getenv()` requires manual validation.

2. **Type Safety:** Settings are strongly typed; direct env vars are strings requiring manual conversion.

3. **Single Source of Truth:** All environment variable parsing happens in one place.

4. **IDE Support:** IDE can't help with string-based environment variable names.

5. **Testing:** Easy to mock `settings` for tests; harder to mock `os.getenv()`.

6. **Security:** Secrets are never accidentally exposed when using `settings`.

7. **Consistency:** Enforces that all modules use the same configuration system.

**Exception:** Settings implementation itself uses environment variables, but in a contained, validated manner.

## Separate Constants Module

**Decision:** Create separate `constants.py` for application-wide constants distinct from `settings.py`.

**Distinction:**

**Constants** (don't change per environment):
```python
API_V1_PREFIX = "/api/v1"
PGVECTOR_DIMENSION = 1536
JWT_ALGORITHM = "HS256"
```

**Settings** (change per environment):
```python
api_port: int  # Changes: 8000 (dev) → 443 (prod)
debug: bool    # Changes: True (dev) → False (prod)
log_level: LogLevel  # Changes: DEBUG → WARNING
```

**Rationale:**

1. **Clarity:** Constants are fixed application facts; settings are configuration.

2. **Import Safety:** Constants are safe to import anywhere; settings require validation.

3. **Documentation:** Constants document application-level decisions:
   - Why is pgvector 1536-dimensional?
   - What are the default timeouts?
   - What JWT algorithm do we use?

4. **Reusability:** Constants can be imported without loading settings:
   ```python
   from app.config import JWT_ALGORITHM  # Safe, no validation needed
   from app.config import settings  # Requires environment variables
   ```

5. **Stability:** Constants never change; settings change per deployment.

6. **Performance:** Constants are defined at module load time; no overhead.

## Startup Validation Strategy

**Decision:** Defer critical validation to explicit `settings.validate_startup()` call.

**Why Not Validate at Import?**
- Some environments might be incomplete (e.g., running migrations)
- Tests might want partial configuration
- Clearer error messages when validation runs in context

**Implementation:**
```python
# In main.py
try:
    settings.validate_startup()
except ValueError as e:
    logger.error(f"Configuration error: {e}")
    sys.exit(1)
```

**Checks:**
- Required API keys are set
- Database credentials are provided
- Azure credentials are configured
- pgvector dimension matches Claude embeddings

## Related Decisions

### Environment Variable Naming
**Decision:** Use double underscores for nesting (`DATABASE__URL` not `DATABASE_URL`)

**Reason:** Pydantic's `env_nested_delimiter` feature parses nested structures automatically.

### .env File
**Decision:** Support `.env` file for local development, but environment variables take priority.

**Reason:** Developers can work without setting environment variables, but production uses env vars for security.

### No Hardcoded Defaults
**Decision:** All configuration must be explicitly set or have Pydantic-defined defaults, never hardcoded in code.

**Reason:** Configuration is centralized in one place, making it easy to see what's configured.

## Trade-offs

### Trade-off: Complexity vs. Validation
- **Pro:** Comprehensive validation catches errors early
- **Con:** More boilerplate for simple values
- **Decision:** Complexity is worth the safety

### Trade-off: Singleton vs. Dependency Injection
- **Pro:** Singleton is simpler, no constructor injection needed
- **Con:** Makes testing more complex (requires monkeypatching)
- **Decision:** Singleton is worth the testing complexity

### Trade-off: Environment Profiles vs. Pure Flexibility
- **Pro:** Profiles provide sensible defaults
- **Con:** Less flexible than complete environment variable override
- **Decision:** Profiles are worth the simplification

## Future Considerations

1. **Secret Management:** Integrate Azure Key Vault or AWS Secrets Manager for production secrets.

2. **Hot Reload:** Add capability to reload configuration without restart (with care for validation).

3. **Configuration UI:** Build admin panel to view/update non-secret settings.

4. **Feature Flags:** Extend framework to support feature flags based on environment.

5. **Metrics:** Collect configuration usage metrics to identify unused settings.

## Conclusion

The configuration framework balances:
- **Safety** through validation
- **Simplicity** through sensible defaults
- **Flexibility** through environment variables
- **Security** through secret handling
- **Maintainability** through clear organization

These design decisions make the framework production-ready while remaining straightforward for developers to use.
