# Configuration

Application configuration management.

## Files

- **settings.py** - Main settings using Pydantic BaseSettings
- **env_settings.py** - Environment-specific settings
- **constants.py** - Application constants

## Pattern

All configuration is loaded from environment variables through Pydantic models, enabling:
- Type validation
- Documentation
- IDE autocomplete
- Easy testing
