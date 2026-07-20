"""
Environment-specific configuration definitions.

This module defines configuration profiles for different environments
(development, testing, production), making it easy to understand what
differs between environments and ensuring consistency.
"""

from dataclasses import dataclass

from .constants import LogLevel


@dataclass
class EnvironmentConfig:
    """Base environment configuration profile."""

    debug: bool
    log_level: LogLevel
    cors_allow_all_origins: bool
    database_echo: bool
    database_pool_min_size: int
    database_pool_max_size: int


# Development environment configuration
DEVELOPMENT_CONFIG = EnvironmentConfig(
    debug=True,
    log_level=LogLevel.DEBUG,
    cors_allow_all_origins=True,
    database_echo=True,
    database_pool_min_size=2,
    database_pool_max_size=5,
)

# Testing environment configuration
TESTING_CONFIG = EnvironmentConfig(
    debug=False,
    log_level=LogLevel.INFO,
    cors_allow_all_origins=False,
    database_echo=False,
    database_pool_min_size=1,
    database_pool_max_size=3,
)

# Production environment configuration
PRODUCTION_CONFIG = EnvironmentConfig(
    debug=False,
    log_level=LogLevel.WARNING,
    cors_allow_all_origins=False,
    database_echo=False,
    database_pool_min_size=5,
    database_pool_max_size=20,
)

# Environment configuration mapping
ENVIRONMENT_CONFIGS = {
    "development": DEVELOPMENT_CONFIG,
    "testing": TESTING_CONFIG,
    "production": PRODUCTION_CONFIG,
}
