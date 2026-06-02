# Testing Guide - Grub Reward Hub

## Backend Testing (Python/pytest)

### Setup

1. Install dependencies:
```bash
cd backend
pip install -r requirements.txt
```

2. Run all tests:
```bash
pytest
```

3. Run with verbose output:
```bash
pytest -v
```

4. Run specific test file:
```bash
pytest tests/test_auth_integration.py -v
```

5. Run with coverage report:
```bash
pytest --cov=app tests/
```

6. Run only unit tests:
```bash
pytest tests/ -m unit
```

7. Run only integration tests:
```bash
pytest tests/ -m integration
```

### Test Structure

**Backend Tests** (`backend/tests/`):
- `test_security_unit.py` - Unit tests for password hashing and JWT tokens
- `test_auth_integration.py` - Integration tests for auth endpoints (register, login)
- `test_endpoints_integration.py` - Integration tests for QR, loyalty, analytics endpoints
- `conftest.py` - Pytest configuration and fixtures

### Writing Tests

Test files follow the pattern `test_*.py` and use classes to group related tests:

```python
class TestAuthEndpoints:
    def test_login_success(self, client, test_headers):
        response = client.post("/api/v1/auth/login", json={...})
        assert response.status_code == 200
```

**Available Fixtures**:
- `client` - FastAPI TestClient for making requests
- `db` - Database session
- `test_token` - Valid JWT token for super_admin role
- `test_headers` - Headers with valid authorization token

---

## Frontend Testing (React/Vitest)

### Setup

1. Install dependencies:
```bash
cd frontend
npm install
```

2. Run all tests:
```bash
npm test
```

3. Run with UI:
```bash
npm run test:ui
```

4. Run with coverage:
```bash
npm run test:coverage
```

5. Run specific test file:
```bash
npm test AnalyticsCard.test.tsx
```

6. Watch mode (re-run on file changes):
```bash
npm test -- --watch
```

### Test Structure

**Frontend Tests** (`frontend/src/tests/`):
- `setup.ts` - Vitest configuration and global mocks
- `AnalyticsCard.test.tsx` - Component tests for AnalyticsCard
- `api.test.ts` - Unit tests for API utilities (fetchJson, postJson)
- `Customer.test.tsx` - Portal component tests
- `Staff.test.tsx` - Staff portal with tabs and QR scanning
- `Merchant.test.tsx` - Merchant portal with multiple tabs
- `SuperAdmin.test.tsx` - Super admin portal management

### Writing Tests

Use React Testing Library for component tests:

```typescript
import { render, screen, fireEvent } from '@testing-library/react'

describe('Component', () => {
  it('renders correctly', () => {
    render(<Component />)
    expect(screen.getByText('Expected text')).toBeTruthy()
  })

  it('handles user interaction', async () => {
    render(<Component />)
    fireEvent.click(screen.getByRole('button'))
    await waitFor(() => {
      expect(screen.getByText('Updated text')).toBeTruthy()
    })
  })
})
```

---

## CI/CD Integration

### Running Tests Locally

Before committing, run the full test suite:

```bash
# Backend
cd backend
pytest --cov=app tests/

# Frontend
cd frontend
npm run test:coverage
```

### Test Coverage Goals

- Backend: Aim for >80% code coverage
- Frontend: Aim for >70% component coverage
- Critical paths (auth, QR scanning, loyalty): 100% coverage

---

## Common Issues

### Backend

**Issue**: Tests fail with "No module named 'app'"
- **Solution**: Run pytest from the project root: `pytest`

**Issue**: Database locked during tests
- **Solution**: Use in-memory SQLite (default in conftest.py)

### Frontend

**Issue**: "Cannot find module" errors
- **Solution**: Check import paths and run `npm install` again

**Issue**: Tests timeout
- **Solution**: Increase timeout: `{ timeout: 10000 }` in waitFor

---

## Test Data

### Sample Test Data for API Tests

```json
{
  "email": "test@example.com",
  "password": "testpass123",
  "merchant_id": "merchant-1",
  "customer_id": "customer-123",
  "qr_code": "test-qr-code",
  "amount": 100
}
```

---

## Reporting

### Backend Coverage Report
```bash
pytest --cov=app --cov-report=html tests/
# Opens htmlcov/index.html
```

### Frontend Coverage Report
```bash
npm run test:coverage
# Coverage report in `coverage/` directory
```

---

## Future Enhancements

- [ ] Add E2E tests with Playwright
- [ ] Add performance benchmarks
- [ ] Add load testing for critical endpoints
- [ ] Add visual regression testing for UI
