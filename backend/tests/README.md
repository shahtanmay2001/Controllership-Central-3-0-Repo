# Testing Guide

## Overview

This directory contains comprehensive tests for the Controllership Central application backend.

## Test Structure

```
tests/
├── conftest.py          # Pytest configuration and fixtures
├── test_auth.py         # Authentication and security tests
├── test_api.py          # API endpoint tests
└── README.md           # This file
```

## Prerequisites

Install test dependencies:

```bash
pip install pytest pytest-asyncio httpx
```

## Running Tests

### Run All Tests

```bash
cd backend
pytest
```

### Run Specific Test File

```bash
pytest tests/test_auth.py
pytest tests/test_api.py
```

### Run Specific Test Class

```bash
pytest tests/test_auth.py::TestPasswordHashing
pytest tests/test_api.py::TestActivitiesEndpoints
```

### Run Specific Test Method

```bash
pytest tests/test_auth.py::TestPasswordHashing::test_password_hash
pytest tests/test_api.py::TestAuthEndpoints::test_login_success
```

### Run with Verbose Output

```bash
pytest -v
```

### Run with Coverage Report

```bash
pytest --cov=app --cov-report=html
```

Coverage report will be generated in `htmlcov/index.html`

### Run Tests Matching Pattern

```bash
pytest -k "password"  # Run tests with "password" in name
pytest -k "auth"      # Run tests with "auth" in name
```

## Test Categories

### Unit Tests (test_auth.py)

**TestPasswordHashing:**
- ✅ Password hashing functionality
- ✅ Password verification (success/failure)
- ✅ Different passwords produce different hashes

**TestJWTTokens:**
- ✅ Access token creation
- ✅ Refresh token creation
- ✅ Token verification (valid/invalid/expired)
- ✅ Token payload validation

**TestTokenExpiration:**
- ✅ Default access token expiration (8 hours)
- ✅ Default refresh token expiration (7 days)
- ✅ Custom token expiration

### Integration Tests (test_api.py)

**TestAuthEndpoints:**
- ✅ Login (success/failure/validation)
- ✅ Token refresh
- ✅ Logout

**TestActivitiesEndpoints:**
- ✅ Get activities list (with pagination)
- ✅ Get activities with filters
- ✅ Get single activity by ID
- ✅ Handle not found errors
- ✅ Unauthorized access protection

**TestWorkTransitionsEndpoints:**
- ✅ Get work transitions list
- ✅ Get single work transition by ID

**TestIssuesEndpoints:**
- ✅ Get issues list
- ✅ Get issues with filters

**TestPaginationAndSorting:**
- ✅ Pagination first page
- ✅ Different page sizes (10, 25, 50, 100)
- ✅ Last page access

## Test Fixtures

### client (test_api.py)
Provides async HTTP client for API testing

### auth_headers (test_api.py)
Provides authenticated headers with valid JWT token

### event_loop (conftest.py)
Provides event loop for async tests

## Writing New Tests

### Unit Test Example

```python
def test_my_function():
    """Test description"""
    result = my_function("input")
    assert result == "expected"
```

### Async Test Example

```python
@pytest.mark.asyncio
async def test_my_async_function():
    """Test description"""
    result = await my_async_function()
    assert result is not None
```

### API Test Example

```python
@pytest.mark.asyncio
async def test_my_endpoint(client, auth_headers):
    """Test description"""
    response = await client.get(
        "/api/my-endpoint",
        headers=auth_headers
    )
    
    assert response.status_code == 200
    data = response.json()
    assert "expected_field" in data
```

## Best Practices

1. **Test Names**: Use descriptive names starting with `test_`
2. **Docstrings**: Add docstring to each test explaining what it tests
3. **Arrange-Act-Assert**: Follow AAA pattern
   - Arrange: Set up test data
   - Act: Execute the function/endpoint
   - Assert: Verify the result
4. **One Assertion Per Test**: Focus on testing one thing
5. **Independent Tests**: Each test should be independent
6. **Clean Up**: Use fixtures for setup/teardown
7. **Mock External Services**: Don't call real external APIs

## Continuous Integration

### GitHub Actions Example

```yaml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.11
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
        pip install pytest pytest-asyncio httpx pytest-cov
    
    - name: Run tests
      run: pytest --cov=app
```

## Test Database

For integration tests with database:

1. Create test database configuration
2. Use test fixtures to create/destroy test data
3. Use transactions for test isolation
4. Clean up after tests

Example:

```python
@pytest.fixture
async def db_session():
    """Create test database session"""
    # Create test database
    session = create_test_session()
    yield session
    # Clean up
    await session.close()
```

## Known Issues

1. **Port conflicts**: Ensure test server port is available
2. **Database connections**: Close connections after tests
3. **Async warnings**: Use `pytest-asyncio` plugin

## Next Steps

Additional tests to implement:

1. **Database tests**: Test SQLAlchemy models directly
2. **Celery task tests**: Test background jobs
3. **Performance tests**: Load testing with locust
4. **Security tests**: SQL injection, XSS, CSRF
5. **Error handling tests**: Test error responses

## Resources

- [Pytest Documentation](https://docs.pytest.org/)
- [Pytest-Asyncio](https://github.com/pytest-dev/pytest-asyncio)
- [HTTPX Testing](https://www.python-httpx.org/async/)
- [FastAPI Testing](https://fastapi.tiangolo.com/tutorial/testing/)
