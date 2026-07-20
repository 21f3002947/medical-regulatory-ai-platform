# Database

Database configuration and session management.

## Structure

- **session.py** - SQLAlchemy session factory
- **base.py** - Base model and ORM configuration
- **migrations/** - Alembic migration files

## Patterns

- Use async sessions for async support
- Implement connection pooling
- Version all schema changes via migrations
- Document migration purposes
