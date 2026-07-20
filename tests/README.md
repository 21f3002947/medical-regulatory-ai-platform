# Tests

Test suite for the Medical Regulatory AI Platform.

## Organization

- **unit/** - Unit tests for individual components
- **integration/** - Integration tests for multi-component workflows
- **e2e/** - End-to-end system tests
- **fixtures/** - Test fixtures and mocks

## Running Tests

```bash
# Run all tests
pytest

# Run with coverage
pytest --cov=backend

# Run specific test file
pytest tests/unit/test_something.py
```

## Standards

- Aim for >80% code coverage
- Use fixtures for test data
- Mock external dependencies
- Keep tests fast and isolated
