---
name: testing-qa
description: Use this skill when implementing any new feature, refactoring existing code, or setting up CI/CD pipelines. Apply before merging code to ensure proper test coverage, during code reviews to validate test quality, and when establishing testing conventions for the project. Essential for maintaining code quality and preventing regressions.
---

# Testing & QA Skill

## Purpose

Establish production-grade testing practices through consistent unit, integration, and end-to-end test strategies that enable rapid development, prevent regressions, and ensure code quality across the full-stack Todo application.

---

## Core Principles

### 1. Testing Pyramid
- **Base (70%):** Unit tests - Fast, isolated, abundant
- **Middle (20%):** Integration tests - Moderate speed, component interactions
- **Top (10%):** E2E tests - Slow, critical user journeys only

### 2. Test Independence
- **Isolated:** Each test runs independently, no shared state
- **Deterministic:** Same input always produces same output
- **Fast Feedback:** Unit tests < 10ms, integration < 100ms, E2E < 5s per test

### 3. Maintainability First
- **Self-Documenting:** Test names describe behavior, not implementation
- **DRY Principle:** Reusable fixtures, helpers, and utilities
- **Refactor-Friendly:** Tests survive implementation changes

### 4. Coverage with Purpose
- **Minimum 80% code coverage** for all new code
- **100% coverage** for critical paths (auth, payment, data loss scenarios)
- **Focus on behavior**, not lines of code

---

## Testing Strategy

### Unit Tests (70% of test suite)

**What to Test:**
- Pure functions and business logic
- Component rendering (frontend)
- Service methods (backend)
- Utility functions
- Input validation
- Edge cases and error handling

**What NOT to Test:**
- External dependencies (mock them)
- Framework internals
- Third-party libraries
- Trivial getters/setters

**Coverage Target:** 80-90%

### Integration Tests (20% of test suite)

**What to Test:**
- API endpoints with database
- Authentication flows
- Component interactions
- Service layer with repository layer
- State management with API calls
- Form submissions with validation

**What NOT to Test:**
- Full user workflows (use E2E)
- UI styling and layout
- External API integrations (use stubs)

**Coverage Target:** 70-80% of integration points

### End-to-End Tests (10% of test suite)

**What to Test:**
- Critical user journeys (happy paths)
- Sign-up → Login → Create Todo → Complete Todo → Logout
- Error recovery scenarios
- Cross-browser compatibility (if required)

**What NOT to Test:**
- Every possible user interaction
- Edge cases (use unit/integration)
- Performance (use dedicated performance tests)

**Coverage Target:** 5-10 critical user flows

---

## Test Organization

### Backend (Python/pytest)

**Directory Structure:**
```
tests/
├── unit/
│   ├── test_services.py
│   ├── test_models.py
│   ├── test_validators.py
│   └── test_utils.py
├── integration/
│   ├── test_api_todos.py
│   ├── test_api_auth.py
│   ├── test_database.py
│   └── test_repositories.py
├── e2e/
│   └── test_user_journeys.py
├── fixtures/
│   ├── database.py
│   ├── users.py
│   └── todos.py
└── conftest.py
```

**conftest.py (Shared Fixtures):**
```python
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.main import app
from app.database import Base, get_db

# Test database setup
SQLALCHEMY_TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_TEST_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture(scope="function")
def db_session():
    """Create a fresh database for each test"""
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(db_session):
    """FastAPI test client with test database"""
    def override_get_db():
        try:
            yield db_session
        finally:
            db_session.close()

    app.dependency_overrides[get_db] = override_get_db
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()

@pytest.fixture
def auth_headers(client, test_user):
    """Authenticated request headers"""
    response = client.post("/api/auth/login", json={
        "email": test_user.email,
        "password": "password123"
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def test_user(db_session):
    """Create a test user"""
    from app.models import User
    from app.services.auth_service import hash_password

    user = User(
        email="test@example.com",
        password_hash=hash_password("password123"),
        username="testuser"
    )
    db_session.add(user)
    db_session.commit()
    db_session.refresh(user)
    return user
```

### Frontend (JavaScript/Vitest + React Testing Library)

**Directory Structure:**
```
src/
├── components/
│   ├── TodoList.jsx
│   └── TodoList.test.jsx
├── features/
│   ├── todos/
│   │   ├── TodosPage.jsx
│   │   └── TodosPage.test.jsx
├── services/
│   ├── api.js
│   └── api.test.js
├── hooks/
│   ├── useTodos.js
│   └── useTodos.test.js
└── test/
    ├── setup.js
    ├── mocks/
    │   ├── handlers.js
    │   └── server.js
    └── utils/
        └── test-utils.jsx
```

**test/setup.js:**
```javascript
import { afterEach, beforeAll, afterAll } from 'vitest';
import { cleanup } from '@testing-library/react';
import '@testing-library/jest-dom';
import { server } from './mocks/server';

// MSW server setup
beforeAll(() => server.listen({ onUnhandledRequest: 'error' }));
afterEach(() => {
  cleanup();
  server.resetHandlers();
});
afterAll(() => server.close());
```

**test/utils/test-utils.jsx:**
```javascript
import { render } from '@testing-library/react';
import { BrowserRouter } from 'react-router-dom';
import { AuthProvider } from '@/contexts/AuthContext';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';

const createTestQueryClient = () => new QueryClient({
  defaultOptions: {
    queries: { retry: false },
    mutations: { retry: false },
  },
});

export function renderWithProviders(ui, { queryClient, ...options } = {}) {
  const testQueryClient = queryClient || createTestQueryClient();

  function Wrapper({ children }) {
    return (
      <QueryClientProvider client={testQueryClient}>
        <BrowserRouter>
          <AuthProvider>
            {children}
          </AuthProvider>
        </BrowserRouter>
      </QueryClientProvider>
    );
  }

  return {
    ...render(ui, { wrapper: Wrapper, ...options }),
    queryClient: testQueryClient,
  };
}

// Re-export everything
export * from '@testing-library/react';
```

**test/mocks/handlers.js:**
```javascript
import { http, HttpResponse } from 'msw';

export const handlers = [
  http.get('/api/todos', () => {
    return HttpResponse.json([
      { id: 1, title: 'Test Todo', completed: false, user_id: 1 },
      { id: 2, title: 'Another Todo', completed: true, user_id: 1 },
    ]);
  }),

  http.post('/api/todos', async ({ request }) => {
    const body = await request.json();
    return HttpResponse.json(
      { id: 3, ...body, completed: false, user_id: 1 },
      { status: 201 }
    );
  }),

  http.delete('/api/todos/:id', ({ params }) => {
    return HttpResponse.json({ success: true }, { status: 204 });
  }),
];
```

**test/mocks/server.js:**
```javascript
import { setupServer } from 'msw/node';
import { handlers } from './handlers';

export const server = setupServer(...handlers);
```

---

## Test Patterns

### AAA Pattern (Arrange, Act, Assert)

**Backend Example:**
```python
def test_create_todo_success(client, auth_headers):
    # Arrange
    todo_data = {
        "title": "Buy groceries",
        "description": "Milk, eggs, bread"
    }

    # Act
    response = client.post(
        "/api/todos",
        json=todo_data,
        headers=auth_headers
    )

    # Assert
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == todo_data["title"]
    assert data["completed"] is False
    assert "id" in data
```

**Frontend Example:**
```javascript
import { describe, it, expect } from 'vitest';
import { renderWithProviders, screen, waitFor } from '@/test/utils/test-utils';
import { userEvent } from '@testing-library/user-event';
import TodoList from './TodoList';

describe('TodoList', () => {
  it('should create a new todo when form is submitted', async () => {
    // Arrange
    const user = userEvent.setup();
    renderWithProviders(<TodoList />);

    // Act
    const input = screen.getByPlaceholderText(/add a new todo/i);
    await user.type(input, 'Buy groceries');
    await user.click(screen.getByRole('button', { name: /add/i }));

    // Assert
    await waitFor(() => {
      expect(screen.getByText('Buy groceries')).toBeInTheDocument();
    });
  });
});
```

### Test Naming Convention

**Format:** `test_<what>_<condition>_<expected_result>`

**Examples:**
```python
# Backend (pytest)
def test_create_todo_with_valid_data_returns_201():
def test_create_todo_without_authentication_returns_401():
def test_create_todo_with_empty_title_returns_422():
def test_get_todos_with_pagination_returns_correct_count():
def test_delete_todo_that_does_not_exist_returns_404():
```

**Frontend (Vitest):**
```javascript
// Format: should <expected_result> when <condition>
it('should display todos when data is loaded')
it('should show error message when API call fails')
it('should disable submit button when form is invalid')
it('should call onDelete when delete button is clicked')
it('should update todo status when checkbox is toggled')
```

### Test Fixtures and Factories

**Backend (pytest fixtures):**
```python
# tests/fixtures/todos.py
import pytest
from app.models import Todo

@pytest.fixture
def todo_factory(db_session):
    """Factory for creating test todos"""
    def _create_todo(user_id, **kwargs):
        defaults = {
            "title": "Test Todo",
            "description": "Test description",
            "completed": False,
            "user_id": user_id,
        }
        defaults.update(kwargs)
        todo = Todo(**defaults)
        db_session.add(todo)
        db_session.commit()
        db_session.refresh(todo)
        return todo
    return _create_todo

@pytest.fixture
def completed_todo(todo_factory, test_user):
    """Pre-created completed todo"""
    return todo_factory(test_user.id, completed=True)

@pytest.fixture
def pending_todos(todo_factory, test_user):
    """Create 3 pending todos"""
    return [
        todo_factory(test_user.id, title=f"Todo {i}")
        for i in range(1, 4)
    ]
```

**Frontend (test data factories):**
```javascript
// src/test/factories/todoFactory.js
export function createTodo(overrides = {}) {
  return {
    id: Math.floor(Math.random() * 10000),
    title: 'Test Todo',
    description: 'Test description',
    completed: false,
    user_id: 1,
    created_at: new Date().toISOString(),
    updated_at: new Date().toISOString(),
    ...overrides,
  };
}

export function createTodos(count = 3, overrides = {}) {
  return Array.from({ length: count }, (_, i) =>
    createTodo({ id: i + 1, title: `Todo ${i + 1}`, ...overrides })
  );
}

// Usage in tests
import { createTodo, createTodos } from '@/test/factories/todoFactory';

const completedTodo = createTodo({ completed: true });
const multipleTodos = createTodos(5);
```

---

## Unit Testing Best Practices

### Backend Unit Tests (Python/pytest)

**Testing Services:**
```python
# tests/unit/test_todo_service.py
import pytest
from app.services.todo_service import TodoService
from app.models import Todo

class TestTodoService:
    def test_create_todo_with_valid_data_creates_todo(self, db_session, test_user):
        # Arrange
        service = TodoService(db_session)
        data = {"title": "Buy milk", "description": "2% milk"}

        # Act
        todo = service.create_todo(user_id=test_user.id, data=data)

        # Assert
        assert todo.id is not None
        assert todo.title == "Buy milk"
        assert todo.completed is False
        assert todo.user_id == test_user.id

    def test_get_user_todos_returns_only_user_todos(
        self, db_session, test_user, todo_factory
    ):
        # Arrange
        service = TodoService(db_session)
        user_todos = [todo_factory(test_user.id) for _ in range(3)]
        other_user_todos = [todo_factory(user_id=999) for _ in range(2)]

        # Act
        result = service.get_user_todos(test_user.id)

        # Assert
        assert len(result) == 3
        assert all(todo.user_id == test_user.id for todo in result)

    def test_complete_todo_updates_status(self, db_session, test_user, todo_factory):
        # Arrange
        service = TodoService(db_session)
        todo = todo_factory(test_user.id, completed=False)

        # Act
        updated = service.complete_todo(todo.id, test_user.id)

        # Assert
        assert updated.completed is True
```

**Testing Validators:**
```python
# tests/unit/test_validators.py
import pytest
from app.validators import validate_email, validate_password

class TestValidators:
    @pytest.mark.parametrize("email,expected", [
        ("valid@example.com", True),
        ("user+tag@domain.co.uk", True),
        ("invalid", False),
        ("@example.com", False),
        ("user@", False),
        ("", False),
    ])
    def test_validate_email(self, email, expected):
        assert validate_email(email) == expected

    @pytest.mark.parametrize("password,expected,reason", [
        ("Str0ng!Pass", True, None),
        ("weak", False, "too_short"),
        ("alllowercase123", False, "no_uppercase"),
        ("ALLUPPERCASE123", False, "no_lowercase"),
        ("NoNumbers!", False, "no_digit"),
    ])
    def test_validate_password(self, password, expected, reason):
        result = validate_password(password)
        assert result["valid"] == expected
        if not expected:
            assert result["reason"] == reason
```

### Frontend Unit Tests (JavaScript/Vitest)

**Testing Components:**
```javascript
// src/components/TodoItem.test.jsx
import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@/test/utils/test-utils';
import { userEvent } from '@testing-library/user-event';
import TodoItem from './TodoItem';
import { createTodo } from '@/test/factories/todoFactory';

describe('TodoItem', () => {
  it('should render todo title and description', () => {
    const todo = createTodo({ title: 'Buy milk', description: 'Organic' });
    render(<TodoItem todo={todo} />);

    expect(screen.getByText('Buy milk')).toBeInTheDocument();
    expect(screen.getByText('Organic')).toBeInTheDocument();
  });

  it('should call onToggle when checkbox is clicked', async () => {
    const user = userEvent.setup();
    const onToggle = vi.fn();
    const todo = createTodo();

    render(<TodoItem todo={todo} onToggle={onToggle} />);

    await user.click(screen.getByRole('checkbox'));

    expect(onToggle).toHaveBeenCalledWith(todo.id);
    expect(onToggle).toHaveBeenCalledTimes(1);
  });

  it('should apply completed style when todo is completed', () => {
    const todo = createTodo({ completed: true });
    render(<TodoItem todo={todo} />);

    const title = screen.getByText(todo.title);
    expect(title).toHaveClass('line-through');
  });
});
```

**Testing Hooks:**
```javascript
// src/hooks/useTodos.test.js
import { describe, it, expect } from 'vitest';
import { renderHook, waitFor } from '@testing-library/react';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { useTodos } from './useTodos';
import { createTodos } from '@/test/factories/todoFactory';

const createWrapper = () => {
  const queryClient = new QueryClient({
    defaultOptions: { queries: { retry: false } },
  });
  return ({ children }) => (
    <QueryClientProvider client={queryClient}>
      {children}
    </QueryClientProvider>
  );
};

describe('useTodos', () => {
  it('should fetch todos successfully', async () => {
    const { result } = renderHook(() => useTodos(), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isSuccess).toBe(true));

    expect(result.current.data).toHaveLength(2);
    expect(result.current.data[0]).toHaveProperty('title');
  });

  it('should handle fetch error', async () => {
    // Override MSW handler to return error
    server.use(
      http.get('/api/todos', () => {
        return HttpResponse.json(
          { detail: 'Internal server error' },
          { status: 500 }
        );
      })
    );

    const { result } = renderHook(() => useTodos(), {
      wrapper: createWrapper(),
    });

    await waitFor(() => expect(result.current.isError).toBe(true));
    expect(result.current.error).toBeDefined();
  });
});
```

**Testing Services:**
```javascript
// src/services/api.test.js
import { describe, it, expect, beforeEach } from 'vitest';
import { api } from './api';
import { createTodo } from '@/test/factories/todoFactory';

describe('API Service', () => {
  describe('getTodos', () => {
    it('should fetch todos and return data', async () => {
      const todos = await api.getTodos();

      expect(todos).toHaveLength(2);
      expect(todos[0]).toHaveProperty('id');
      expect(todos[0]).toHaveProperty('title');
    });
  });

  describe('createTodo', () => {
    it('should create todo and return created item', async () => {
      const newTodo = { title: 'New Todo', description: 'Description' };
      const created = await api.createTodo(newTodo);

      expect(created).toMatchObject(newTodo);
      expect(created).toHaveProperty('id');
      expect(created.completed).toBe(false);
    });

    it('should throw error when title is missing', async () => {
      await expect(api.createTodo({})).rejects.toThrow();
    });
  });
});
```

---

## Integration Testing Best Practices

### Backend Integration Tests

**Testing API Endpoints:**
```python
# tests/integration/test_api_todos.py
import pytest

class TestTodosAPI:
    def test_get_todos_without_auth_returns_401(self, client):
        response = client.get("/api/todos")
        assert response.status_code == 401

    def test_get_todos_with_auth_returns_user_todos(
        self, client, auth_headers, todo_factory, test_user
    ):
        # Create 3 todos for test user
        todos = [todo_factory(test_user.id) for _ in range(3)]

        response = client.get("/api/todos", headers=auth_headers)

        assert response.status_code == 200
        data = response.json()
        assert len(data["items"]) == 3

    def test_create_todo_with_valid_data_returns_201(self, client, auth_headers):
        todo_data = {"title": "Buy groceries", "description": "Weekly shopping"}

        response = client.post("/api/todos", json=todo_data, headers=auth_headers)

        assert response.status_code == 201
        data = response.json()
        assert data["title"] == todo_data["title"]
        assert "id" in data
        assert "created_at" in data

    def test_update_todo_of_other_user_returns_403(
        self, client, auth_headers, todo_factory
    ):
        other_user_todo = todo_factory(user_id=999)

        response = client.put(
            f"/api/todos/{other_user_todo.id}",
            json={"title": "Updated"},
            headers=auth_headers,
        )

        assert response.status_code == 403
        assert "not authorized" in response.json()["detail"].lower()

    def test_delete_nonexistent_todo_returns_404(self, client, auth_headers):
        response = client.delete("/api/todos/99999", headers=auth_headers)
        assert response.status_code == 404
```

**Testing Database Operations:**
```python
# tests/integration/test_repositories.py
import pytest
from app.repositories.todo_repository import TodoRepository

class TestTodoRepository:
    def test_create_and_retrieve_todo(self, db_session, test_user):
        repo = TodoRepository(db_session)

        # Create
        todo = repo.create(user_id=test_user.id, title="Test", description="Desc")
        assert todo.id is not None

        # Retrieve
        retrieved = repo.get_by_id(todo.id)
        assert retrieved.title == "Test"

    def test_filter_by_completed_status(self, db_session, test_user, todo_factory):
        repo = TodoRepository(db_session)

        completed = [todo_factory(test_user.id, completed=True) for _ in range(2)]
        pending = [todo_factory(test_user.id, completed=False) for _ in range(3)]

        completed_todos = repo.filter_by_status(test_user.id, completed=True)
        pending_todos = repo.filter_by_status(test_user.id, completed=False)

        assert len(completed_todos) == 2
        assert len(pending_todos) == 3
```

### Frontend Integration Tests

**Testing Form Submission:**
```javascript
// src/features/todos/TodoForm.test.jsx
import { describe, it, expect } from 'vitest';
import { renderWithProviders, screen, waitFor } from '@/test/utils/test-utils';
import { userEvent } from '@testing-library/user-event';
import TodoForm from './TodoForm';

describe('TodoForm Integration', () => {
  it('should submit form and create todo via API', async () => {
    const user = userEvent.setup();
    const onSuccess = vi.fn();

    renderWithProviders(<TodoForm onSuccess={onSuccess} />);

    // Fill form
    await user.type(screen.getByLabelText(/title/i), 'Buy groceries');
    await user.type(screen.getByLabelText(/description/i), 'Milk and bread');

    // Submit
    await user.click(screen.getByRole('button', { name: /add todo/i }));

    // Verify API call and callback
    await waitFor(() => {
      expect(onSuccess).toHaveBeenCalled();
    });
  });

  it('should show validation error when title is empty', async () => {
    const user = userEvent.setup();
    renderWithProviders(<TodoForm />);

    // Submit without filling title
    await user.click(screen.getByRole('button', { name: /add todo/i }));

    expect(await screen.findByText(/title is required/i)).toBeInTheDocument();
  });
});
```

---

## End-to-End Testing

### E2E with Playwright

**Setup (playwright.config.js):**
```javascript
import { defineConfig } from '@playwright/test';

export default defineConfig({
  testDir: './e2e',
  timeout: 30000,
  use: {
    baseURL: 'http://localhost:3000',
    screenshot: 'only-on-failure',
    video: 'retain-on-failure',
  },
  projects: [
    { name: 'chromium', use: { browserName: 'chromium' } },
    { name: 'firefox', use: { browserName: 'firefox' } },
  ],
});
```

**Critical User Journey:**
```javascript
// e2e/todo-journey.spec.js
import { test, expect } from '@playwright/test';

test.describe('Todo Management Journey', () => {
  test.beforeEach(async ({ page }) => {
    // Setup: Login
    await page.goto('/login');
    await page.fill('input[name="email"]', 'test@example.com');
    await page.fill('input[name="password"]', 'password123');
    await page.click('button[type="submit"]');
    await expect(page).toHaveURL('/todos');
  });

  test('should complete full todo lifecycle', async ({ page }) => {
    // Create todo
    await page.fill('input[placeholder*="Add a new todo"]', 'Buy groceries');
    await page.click('button:has-text("Add")');

    await expect(page.locator('text=Buy groceries')).toBeVisible();

    // Mark as completed
    await page.click('[data-testid="todo-checkbox"]');
    await expect(page.locator('[data-testid="todo-item"]')).toHaveClass(/completed/);

    // Delete todo
    await page.click('[data-testid="delete-button"]');
    await page.click('button:has-text("Confirm")');

    await expect(page.locator('text=Buy groceries')).not.toBeVisible();
  });

  test('should handle errors gracefully', async ({ page }) => {
    // Simulate network error
    await page.route('/api/todos', (route) => route.abort());

    await page.fill('input[placeholder*="Add a new todo"]', 'Test');
    await page.click('button:has-text("Add")');

    await expect(page.locator('text=Failed to create todo')).toBeVisible();
  });
});
```

---

## Test Coverage

### Coverage Goals

| Test Type | Minimum Coverage | Target Coverage |
|-----------|-----------------|-----------------|
| Overall | 80% | 90% |
| Critical paths | 100% | 100% |
| Services/Business logic | 90% | 95% |
| API endpoints | 85% | 90% |
| Components (frontend) | 75% | 85% |
| Utilities | 90% | 95% |

### Coverage Configuration

**Backend (pytest-cov):**
```ini
# pytest.ini
[tool:pytest]
testpaths = tests
python_files = test_*.py
python_classes = Test*
python_functions = test_*
addopts =
    --cov=app
    --cov-report=html
    --cov-report=term-missing
    --cov-fail-under=80
```

**Frontend (Vitest):**
```javascript
// vitest.config.js
import { defineConfig } from 'vitest/config';

export default defineConfig({
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: './src/test/setup.js',
    coverage: {
      provider: 'v8',
      reporter: ['text', 'html', 'json'],
      include: ['src/**/*.{js,jsx}'],
      exclude: ['src/test/**', 'src/**/*.test.{js,jsx}'],
      all: true,
      lines: 80,
      functions: 80,
      branches: 80,
      statements: 80,
    },
  },
});
```

### Coverage Analysis

**What Coverage Measures:**
- **Lines:** Percentage of code lines executed
- **Functions:** Percentage of functions called
- **Branches:** Percentage of if/else branches taken
- **Statements:** Percentage of statements executed

**What Coverage Doesn't Measure:**
- Code quality or correctness
- Edge case handling
- Business logic accuracy
- User experience

**Focus on behavior coverage, not just line coverage.**

---

## CI/CD Integration

### GitHub Actions Workflow

```yaml
# .github/workflows/test.yml
name: Tests

on:
  push:
    branches: [main, develop]
  pull_request:
    branches: [main]

jobs:
  backend-tests:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
          POSTGRES_DB: todo_test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov

      - name: Run unit tests
        run: pytest tests/unit -v --cov=app --cov-report=xml

      - name: Run integration tests
        run: pytest tests/integration -v
        env:
          DATABASE_URL: postgresql://test:test@localhost:5432/todo_test

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage.xml
          flags: backend

  frontend-tests:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'

      - name: Install dependencies
        run: npm ci

      - name: Run unit tests
        run: npm run test:unit -- --coverage

      - name: Run integration tests
        run: npm run test:integration

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage/coverage-final.json
          flags: frontend

  e2e-tests:
    runs-on: ubuntu-latest
    needs: [backend-tests, frontend-tests]

    steps:
      - uses: actions/checkout@v3

      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'

      - name: Install dependencies
        run: npm ci && npx playwright install --with-deps

      - name: Start services
        run: docker-compose up -d

      - name: Wait for services
        run: npx wait-on http://localhost:3000 http://localhost:8000

      - name: Run E2E tests
        run: npm run test:e2e

      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: playwright-report
          path: playwright-report/
```

### Pre-commit Hooks

```yaml
# .pre-commit-config.yaml
repos:
  - repo: local
    hooks:
      - id: backend-unit-tests
        name: Backend Unit Tests
        entry: pytest tests/unit -v
        language: system
        pass_filenames: false
        always_run: false
        files: '^(app/|tests/unit/).*\.py$'

      - id: frontend-unit-tests
        name: Frontend Unit Tests
        entry: npm run test:unit
        language: system
        pass_filenames: false
        always_run: false
        files: '^src/.*\.(js|jsx)$'
```

---

## Mocking and Stubbing

### When to Mock

**DO Mock:**
- External APIs (payment gateways, third-party services)
- Database calls in unit tests
- Time-dependent functions (datetime.now(), Date.now())
- File system operations
- Network requests

**DON'T Mock:**
- Code you're testing
- Simple data transformations
- Internal methods in the same class (test behavior, not implementation)

### Backend Mocking (Python)

**Using pytest-mock:**
```python
def test_create_todo_sends_notification(client, auth_headers, mocker):
    # Mock external notification service
    mock_send = mocker.patch('app.services.notification_service.send_email')

    todo_data = {"title": "Important Task"}
    response = client.post("/api/todos", json=todo_data, headers=auth_headers)

    assert response.status_code == 201
    mock_send.assert_called_once()
    assert "Important Task" in mock_send.call_args[0][1]  # Email body

def test_get_user_with_timeout(mocker):
    # Mock slow external API
    mock_get = mocker.patch('requests.get', side_effect=requests.Timeout)

    with pytest.raises(ExternalAPIError):
        service.fetch_user_profile(user_id=123)
```

**Using unittest.mock:**
```python
from unittest.mock import Mock, patch
from datetime import datetime

def test_todo_created_at_uses_current_time():
    fixed_time = datetime(2026, 1, 1, 12, 0, 0)

    with patch('app.utils.get_current_time', return_value=fixed_time):
        todo = create_todo(title="Test")
        assert todo.created_at == fixed_time
```

### Frontend Mocking

**Using MSW (Mock Service Worker):**
```javascript
// Already configured in test/mocks/server.js

// Override handler for specific test
import { server } from '@/test/mocks/server';
import { http, HttpResponse } from 'msw';

it('should handle API error', async () => {
  server.use(
    http.get('/api/todos', () => {
      return HttpResponse.json(
        { detail: 'Server error' },
        { status: 500 }
      );
    })
  );

  // Test error handling...
});
```

**Using vi.fn() for Functions:**
```javascript
import { vi } from 'vitest';

it('should call callback on success', async () => {
  const onSuccess = vi.fn();
  const onError = vi.fn();

  render(<TodoForm onSuccess={onSuccess} onError={onError} />);

  // Submit form...

  await waitFor(() => {
    expect(onSuccess).toHaveBeenCalledWith(expect.objectContaining({
      title: 'Buy groceries'
    }));
    expect(onError).not.toHaveBeenCalled();
  });
});
```

---

## Test Data Management

### Test Database

**Strategy:**
1. Use separate test database (SQLite for speed, Postgres for production-like)
2. Reset database before each test (clean slate)
3. Use transactions that rollback after each test
4. Seed minimal data required for test

**Backend:**
```python
@pytest.fixture(scope="function", autouse=True)
def reset_database(db_session):
    """Reset database before each test"""
    yield
    db_session.rollback()
    db_session.close()
```

**Frontend:**
```javascript
// Use MSW to mock API responses - no real database needed
// Reset handlers after each test
afterEach(() => {
  server.resetHandlers();
});
```

### Test Data Builders

**Backend:**
```python
# tests/builders/user_builder.py
class UserBuilder:
    def __init__(self):
        self._email = "test@example.com"
        self._username = "testuser"
        self._password = "password123"

    def with_email(self, email):
        self._email = email
        return self

    def with_username(self, username):
        self._username = username
        return self

    def build(self, db_session):
        from app.models import User
        from app.services.auth_service import hash_password

        user = User(
            email=self._email,
            username=self._username,
            password_hash=hash_password(self._password)
        )
        db_session.add(user)
        db_session.commit()
        db_session.refresh(user)
        return user

# Usage
user = UserBuilder().with_email("admin@example.com").build(db_session)
```

---

## Common Anti-Patterns

### 1. **Testing Implementation Instead of Behavior**
**Problem:** Tests break when refactoring, even though behavior is unchanged
**Solution:** Test public API and outcomes, not internal implementation
```python
# BAD: Testing implementation
def test_create_todo_calls_repository_save():
    mock_repo = Mock()
    service = TodoService(mock_repo)
    service.create_todo(data)
    mock_repo.save.assert_called_once()  # Brittle!

# GOOD: Testing behavior
def test_create_todo_returns_todo_with_id():
    service = TodoService(db_session)
    todo = service.create_todo(data)
    assert todo.id is not None
    assert todo.title == data["title"]
```

### 2. **Test Interdependence**
**Problem:** Tests pass when run together, fail when run individually
**Solution:** Each test should be independent, no shared state
```python
# BAD: Tests depend on order
def test_create_user():
    global user  # Shared state!
    user = create_user()

def test_create_todo():
    create_todo(user.id)  # Depends on previous test

# GOOD: Independent tests
def test_create_todo(test_user):  # Fixture provides user
    create_todo(test_user.id)
```

### 3. **Excessive Mocking**
**Problem:** Mocking everything makes tests meaningless
**Solution:** Only mock external dependencies, test real code
```python
# BAD: Over-mocking
def test_create_todo(mocker):
    mocker.patch('app.services.validate_title', return_value=True)
    mocker.patch('app.repository.save', return_value=mock_todo)
    mocker.patch('app.services.generate_id', return_value=123)
    # What are we even testing?

# GOOD: Mock only external dependencies
def test_create_todo(client, auth_headers):
    # Test real code with real database
    response = client.post("/api/todos", json=data, headers=auth_headers)
    assert response.status_code == 201
```

### 4. **Flaky Tests**
**Problem:** Tests pass sometimes, fail randomly
**Solution:** Eliminate time dependencies, race conditions, shared state
```javascript
// BAD: Time-dependent test
it('should show notification for 3 seconds', async () => {
  render(<Notification />);
  expect(screen.getByText('Success')).toBeInTheDocument();

  await new Promise(resolve => setTimeout(resolve, 3100));  // Flaky!
  expect(screen.queryByText('Success')).not.toBeInTheDocument();
});

// GOOD: Use fake timers
it('should show notification for 3 seconds', () => {
  vi.useFakeTimers();
  render(<Notification />);

  expect(screen.getByText('Success')).toBeInTheDocument();

  vi.advanceTimersByTime(3100);
  expect(screen.queryByText('Success')).not.toBeInTheDocument();

  vi.useRealTimers();
});
```

### 5. **Slow Test Suites**
**Problem:** Tests take 10+ minutes, developers skip them
**Solution:** Optimize fixtures, parallelize, use appropriate test types
```python
# BAD: Creating full database for unit test
def test_validate_email():
    db = create_test_database()  # Slow!
    user = create_user(db, email="test@example.com")
    assert validate_email(user.email)

# GOOD: Pure function test
def test_validate_email():
    assert validate_email("test@example.com") is True
    assert validate_email("invalid") is False
```

### 6. **No Assertions or Too Many Assertions**
**Problem:** Tests don't verify anything, or test too much at once
**Solution:** Each test should have clear, focused assertions
```python
# BAD: No assertion
def test_create_todo(client, auth_headers):
    client.post("/api/todos", json=data, headers=auth_headers)
    # What are we testing?

# BAD: Too many assertions (tests multiple things)
def test_todo_lifecycle(client, auth_headers):
    # Create
    create_response = client.post("/api/todos", json=data, headers=auth_headers)
    assert create_response.status_code == 201
    # Update
    update_response = client.put(f"/api/todos/{todo_id}", ...)
    assert update_response.status_code == 200
    # Delete
    delete_response = client.delete(f"/api/todos/{todo_id}", ...)
    assert delete_response.status_code == 204
    # Should be 3 separate tests!

# GOOD: Focused test
def test_create_todo_with_valid_data_returns_201(client, auth_headers):
    response = client.post("/api/todos", json=data, headers=auth_headers)

    assert response.status_code == 201
    assert response.json()["title"] == data["title"]
```

### 7. **Missing Edge Cases**
**Problem:** Tests only cover happy path
**Solution:** Test error conditions, boundaries, edge cases
```python
# GOOD: Comprehensive edge case testing
@pytest.mark.parametrize("title,expected_status", [
    ("", 422),  # Empty
    ("a" * 500, 422),  # Too long
    ("  ", 422),  # Whitespace only
    ("Valid Title", 201),  # Happy path
    ("🎉 Unicode ✅", 201),  # Unicode
])
def test_create_todo_with_various_titles(client, auth_headers, title, expected_status):
    response = client.post("/api/todos", json={"title": title}, headers=auth_headers)
    assert response.status_code == expected_status
```

### 8. **Ignoring Test Failures**
**Problem:** "It's just a flaky test, ignore it"
**Solution:** Fix or delete failing tests immediately
- Failing tests erode trust in the test suite
- Fix the root cause (race condition, incorrect assertion)
- If test is no longer relevant, delete it

### 9. **Not Testing Error Paths**
**Problem:** Only test success scenarios
**Solution:** Test how code handles errors
```javascript
// GOOD: Testing error handling
it('should show error message when API fails', async () => {
  server.use(
    http.post('/api/todos', () => {
      return HttpResponse.json(
        { detail: 'Title is required' },
        { status: 422 }
      );
    })
  );

  const user = userEvent.setup();
  renderWithProviders(<TodoForm />);

  await user.click(screen.getByRole('button', { name: /add/i }));

  expect(await screen.findByText(/title is required/i)).toBeInTheDocument();
});
```

### 10. **Hard-Coded Test Data in Multiple Places**
**Problem:** Changing test data requires updates in many places
**Solution:** Use factories and builders for reusable test data
```javascript
// BAD: Hard-coded data
it('test 1', () => {
  const todo = { id: 1, title: 'Test', completed: false, user_id: 1 };
  // ...
});
it('test 2', () => {
  const todo = { id: 1, title: 'Test', completed: false, user_id: 1 };  // Duplicated!
  // ...
});

// GOOD: Use factory
import { createTodo } from '@/test/factories/todoFactory';

it('test 1', () => {
  const todo = createTodo();
  // ...
});
it('test 2', () => {
  const todo = createTodo({ completed: true });  // Override only what's needed
  // ...
});
```

---

## Explicit Non-Goals

This skill does NOT cover:

1. **Performance Testing**
   - Load testing, stress testing, endurance testing
   - Tools like JMeter, Gatling, k6
   (Consider creating a separate Performance-Testing-Skill if needed)

2. **Security Testing**
   - Penetration testing, vulnerability scanning
   - OWASP Top 10 testing
   - Security audit procedures
   (Consult security specialists)

3. **Accessibility Testing**
   - Automated a11y testing tools (axe, Pa11y)
   - Manual screen reader testing
   (Covered in Accessibility-Skill)

4. **Visual Regression Testing**
   - Screenshot comparison testing
   - Tools like Percy, Chromatic, BackstopJS
   (Add if visual consistency becomes critical)

5. **Mutation Testing**
   - Tools like mutmut, Stryker
   - Measuring test suite effectiveness
   (Advanced topic, not essential for MVP)

6. **Contract Testing**
   - API contract testing (Pact, Spring Cloud Contract)
   - Schema validation testing
   (Add if microservices architecture is adopted)

7. **Chaos Engineering**
   - Fault injection, resilience testing
   - Tools like Chaos Monkey
   (Overkill for Todo app)

---

## Skill Authority

- **Version:** 1.0.0
- **Created:** 2026-01-01
- **Target:** Full-stack Todo application (production-grade)
- **Scope:** Unit, integration, and E2E testing strategies, coverage goals, CI/CD integration, test patterns and anti-patterns
- **Audience:** Developers implementing features, QA engineers writing tests, Teams setting up CI/CD pipelines, Code reviewers validating test quality
