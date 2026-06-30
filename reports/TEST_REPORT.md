# Test Reports

## Backend Tests (Unit, Integration, API)

### Summary
- **Total Tests:** 67 passed, 1 warning
- **Test Files:** 3 (test_agents.py, test_services.py, test_integration.py, test_api.py)
- **Execution Time:** ~0.49s

### Test Categories

#### Unit Tests (test_agents.py) - 25 tests
- Schema validation for all agent result types (Electrical, Mechanical, Safety, Maintenance)
- Diagnostic state schema validation
- Node factory function testing
- Base agent JSON parsing
- Agent reasoning prompt building

#### Service Tests (test_services.py) - 14 tests
- Gemini service initialization
- VectorStore confidence computation
- FAISS index normalization
- Metadata structure testing
- Embedding generation

#### Integration Tests (test_integration.py) - 20 tests
- Diagnostic graph workflow
- Consensus agent context building
- Agent prompt generation
- Edge cases (no images/videos/machine_id)
- Graph node registration

#### API Tests (test_api.py) - 19 tests
- Request/response schema validation
- Confidence field validation
- Serialization testing
- Health endpoint structure

---

## Frontend Tests

### Summary
- **Total Tests:** 13 passed
- **Test Files:** 2 (components.test.tsx, hooks.test.tsx)

### Test Categories
- UI component rendering
- StatCard, StatusBadge, HealthRing logic
- Hook state management
- Utility functions

---

## Load Tests

Load tests are configured in `tests/load_tests.py` using Locust:

```python
# Run load tests
locust -f tests/load_tests.py --host http://localhost:8000
```

### Load Test Scenarios
- Health check endpoint
- Machine CRUD operations
- Swarm diagnosis API
- Reports and diagnoses listing

---

## Running All Tests

```bash
# Backend tests
.venv/bin/python -m pytest app/tests/ -v

# Frontend tests
npm test

# All tests with coverage
.venv/bin/python -m pytest app/tests/ -v --cov=app --cov-report=term-missing
npm test -- --coverage
```