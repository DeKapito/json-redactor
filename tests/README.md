# JSON Redactor Tests

This directory contains the test suite for the JSON Redactor project.


## Running Tests

### Install test dependencies

```bash
# Using uv
uv pip install -e ".[dev]"

# Or using pip
pip install -e ".[dev]"
```

### Run all tests

```bash
pytest
```

### Run with coverage

```bash
pytest --cov=json_redactor --cov-report=html --cov-report=term
```

### Run specific test files

```bash
pytest tests/test_redactors.py
pytest tests/test_matchers.py
pytest tests/test_integration.py
```

### Run specific test classes or functions

```bash
pytest tests/test_redactors.py::TestMaskRedactor
pytest tests/test_redactors.py::TestMaskRedactor::test_redact_string
```

### Run with verbose output

```bash
pytest -v
```

### Run only integration tests

```bash
pytest -m integration
```

### Run only unit tests

```bash
pytest -m unit
```

## Test Coverage

The test suite aims for high coverage of:

- All redactor implementations
- All matcher implementations
- JSON processing logic
- CLI argument parsing
- Error handling
- Edge cases (empty arrays, deeply nested structures, etc.)

## Writing New Tests

When adding new features, please add corresponding tests:

1. Unit tests for individual components
2. Integration tests for end-to-end functionality
3. Edge case tests for error handling

Follow the existing test patterns and use descriptive test names.

