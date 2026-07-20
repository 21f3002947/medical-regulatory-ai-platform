# Models

Domain models and database entity definitions.

## Structure

- **domain_models.py** - Pure domain models (business logic)
- **db_models.py** - SQLAlchemy database models
- **entity_models.py** - Entity definitions

## Principles

- One model per domain concept
- Use Pydantic v2 for validation
- Include type hints
- Document model relationships
