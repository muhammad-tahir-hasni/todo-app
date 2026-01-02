---
name: coding-standards
description: Use this skill before writing or reviewing any production code, during refactoring, or when multiple agents are contributing to the codebase. Enforces project-specific naming, structure, and quality conventions that ensure consistency across frontend and backend.
---

# Coding Standards Skill

## Global Principles

### 1. Explicit Over Implicit
- Type hints required in Python (all function signatures)
- PropTypes or TypeScript required in frontend
- No magic numbers or strings (use named constants)
- Configuration via environment variables (never hardcoded)

### 2. Single Responsibility
- Functions do one thing (max 50 lines)
- Classes have one reason to change
- Components render one concept
- Modules export related functionality only

### 3. Fail Fast
- Validate inputs at entry points (API, component props)
- Raise exceptions early (don't pass invalid state)
- Return early from functions (avoid deep nesting)

### 4. No Premature Abstraction
- Three instances before extracting (rule of three)
- Concrete first, abstract only when proven necessary
- Inline small, used-once logic
- No "utils" dumping ground (specific modules only)

## Naming Conventions

### General Rules
- **Descriptive**: `getUserTodos()` not `get()`
- **No abbreviations**: `description` not `desc`, except: `id`, `url`, `api`, `http`, `db`
- **Boolean naming**: `isComplete`, `hasError`, `canEdit`, `shouldRender`
- **Positive names**: `isEnabled` not `isDisabled` (prefer affirmative)

### Frontend (JavaScript/React)

#### Files and Folders
```
components/
  TodoList/
    TodoList.jsx          (PascalCase for components)
    TodoList.test.jsx     (co-located tests)
    TodoList.module.css   (CSS modules)
    index.js              (barrel export)
hooks/
  useTodos.js             (camelCase with 'use' prefix)
utils/
  formatDate.js           (camelCase for utilities)
constants/
  apiEndpoints.js         (camelCase file, SCREAMING_SNAKE exports)
```

#### Code Naming
- **Components**: `PascalCase` (TodoList, TodoItem, AddTodoForm)
- **Functions/Variables**: `camelCase` (fetchTodos, todoList, isLoading)
- **Constants**: `SCREAMING_SNAKE_CASE` (API_BASE_URL, MAX_TODO_LENGTH)
- **Private/Internal**: Prefix with `_` (\_validateInput, \_internalState)
- **Event Handlers**: `handle` prefix (handleSubmit, handleDelete, handleChange)
- **Boolean Variables**: `is/has/can/should` prefix (isLoading, hasError, canSubmit)

#### Component Structure
```jsx
// 1. Imports (grouped: external, internal, styles)
import React, { useState, useEffect } from 'react';
import PropTypes from 'prop-types';

import { useTodos } from '../../hooks';
import { API_BASE_URL } from '../../constants';
import styles from './TodoList.module.css';

// 2. Constants (component-level)
const MAX_DISPLAY_ITEMS = 50;

// 3. Component definition
export function TodoList({ userId, onComplete }) {
  // 3a. Hooks (useState, useEffect, custom hooks)
  const [filter, setFilter] = useState('all');
  const { todos, loading, error } = useTodos(userId);

  // 3b. Derived state
  const filteredTodos = todos.filter(/* ... */);

  // 3c. Event handlers
  const handleFilterChange = (newFilter) => {
    setFilter(newFilter);
  };

  // 3d. Effects
  useEffect(() => {
    // Side effects
  }, [userId]);

  // 3e. Early returns (loading, error states)
  if (loading) return <Spinner />;
  if (error) return <ErrorMessage error={error} />;

  // 3f. Main render
  return (
    <div className={styles.container}>
      {/* JSX */}
    </div>
  );
}

// 4. PropTypes (or TypeScript types)
TodoList.propTypes = {
  userId: PropTypes.string.isRequired,
  onComplete: PropTypes.func,
};

// 5. Default props (if needed)
TodoList.defaultProps = {
  onComplete: () => {},
};
```

### Backend (Python)

#### Files and Folders
```
backend/
  app/
    __init__.py
    main.py                   (FastAPI app entry)
    config.py                 (settings, env vars)
  api/
    __init__.py
    todos.py                  (snake_case for modules)
    health.py
  models/
    __init__.py
    todo.py                   (one model per file)
  schemas/
    __init__.py
    todo_schema.py            (Pydantic schemas)
  services/
    __init__.py
    todo_service.py           (business logic)
  repositories/
    __init__.py
    todo_repository.py        (database operations)
  tests/
    __init__.py
    test_todos.py             (test_ prefix)
    fixtures/
      todo_fixtures.py
```

#### Code Naming
- **Modules/Packages**: `snake_case` (todo_service, api_routes)
- **Classes**: `PascalCase` (TodoService, TodoRepository, TodoSchema)
- **Functions/Variables**: `snake_case` (get_todos, create_todo, is_valid)
- **Constants**: `SCREAMING_SNAKE_CASE` (MAX_TITLE_LENGTH, DEFAULT_STATUS)
- **Private/Internal**: Prefix with `_` (_validate_todo, _internal_helper)
- **Database Models**: Singular `PascalCase` (Todo, not Todos)
- **API Routes**: Plural lowercase (todos, not todo)

#### Module Structure (API Endpoint Example)
```python
"""
API routes for todo operations.

This module defines all REST endpoints for CRUD operations on todos.
"""

# 1. Standard library imports
from typing import List, Optional
from datetime import datetime

# 2. Third-party imports
from fastapi import APIRouter, HTTPException, status
from pydantic import ValidationError

# 3. Local imports
from app.schemas.todo_schema import TodoCreate, TodoUpdate, TodoResponse
from app.services.todo_service import TodoService
from app.models.todo import TodoStatus

# 4. Module-level constants
MAX_TODOS_PER_REQUEST = 100
DEFAULT_OFFSET = 0

# 5. Router initialization
router = APIRouter(prefix="/api/todos", tags=["todos"])

# 6. Dependency injection setup (if needed)
def get_todo_service() -> TodoService:
    return TodoService()

# 7. Route handlers (grouped logically)
@router.get("/", response_model=List[TodoResponse])
async def list_todos(
    status: Optional[TodoStatus] = None,
    limit: int = MAX_TODOS_PER_REQUEST,
    offset: int = DEFAULT_OFFSET,
    service: TodoService = Depends(get_todo_service),
) -> List[TodoResponse]:
    """
    List all todos with optional filtering.

    Args:
        status: Filter by todo status (optional)
        limit: Maximum number of results (default: 100)
        offset: Number of results to skip (default: 0)
        service: Injected todo service

    Returns:
        List of todo items

    Raises:
        HTTPException: If validation or service error occurs
    """
    try:
        todos = await service.get_todos(status, limit, offset)
        return todos
    except ValidationError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Validation error: {str(e)}"
        )

# 8. Helper functions (private, at bottom)
def _validate_pagination(limit: int, offset: int) -> None:
    """Validate pagination parameters."""
    if limit < 1 or limit > MAX_TODOS_PER_REQUEST:
        raise ValueError(f"Limit must be between 1 and {MAX_TODOS_PER_REQUEST}")
    if offset < 0:
        raise ValueError("Offset must be non-negative")
```

## File and Folder Structure

### Frontend Structure
```
frontend/
  public/                   # Static assets (index.html, favicon)
  src/
    components/             # Reusable UI components
      common/               # Shared across features (Button, Input)
      todos/                # Feature-specific (TodoList, TodoItem)
    hooks/                  # Custom React hooks (useTodos, useApi)
    services/               # API client code (todoService.js)
    utils/                  # Pure utility functions (formatDate, validators)
    constants/              # App-wide constants (apiEndpoints, routes)
    styles/                 # Global styles (variables.css, reset.css)
    App.jsx                 # Root component
    index.js                # Entry point
  .env.example              # Environment template
  package.json
```

### Backend Structure
```
backend/
  app/
    api/                    # API route handlers (controllers)
    models/                 # Database models (SQLAlchemy)
    schemas/                # Pydantic schemas (validation, serialization)
    services/               # Business logic layer
    repositories/           # Data access layer (DB queries)
    core/                   # Core utilities (config, logging, dependencies)
    middleware/             # Custom middleware (CORS, error handling)
  tests/                    # Mirror app structure
    api/
    services/
    repositories/
    fixtures/               # Test data and fixtures
  alembic/                  # Database migrations
    versions/
  .env.example              # Environment template
  requirements.txt          # Python dependencies
  main.py                   # Application entry point
```

## Code Organization Rules

### Import Ordering
Both frontend and backend follow this order:
1. Standard library / Built-in modules
2. Third-party libraries / Frameworks
3. Local application imports (absolute paths preferred)
4. Relative imports (only within same feature)
5. Blank line between groups

```python
# Python example
import os
from typing import List

from fastapi import APIRouter
from sqlalchemy.orm import Session

from app.models.todo import Todo
from app.schemas.todo_schema import TodoCreate
```

```javascript
// JavaScript example
import React from 'react';
import { useState } from 'react';

import axios from 'axios';

import { TodoItem } from './TodoItem';
import { API_BASE_URL } from '../../constants';
```

### Module Exports
- **Frontend**: Named exports preferred (easier to refactor)
  ```javascript
  export function TodoList() { }  // Good
  export default TodoList;         // Avoid unless required
  ```

- **Backend**: Explicit `__all__` in `__init__.py`
  ```python
  # api/__init__.py
  from .todos import router as todos_router
  from .health import router as health_router

  __all__ = ["todos_router", "health_router"]
  ```

## Comments and Documentation

### When to Comment
**DO comment:**
- Non-obvious business logic
- Performance optimizations (why this approach)
- Workarounds for bugs (link to issue)
- Complex algorithms (explain the approach)
- Public API functions (docstrings)

**DON'T comment:**
- What the code does (code should be self-documenting)
- Obvious operations (`i++  // increment i`)
- Commented-out code (delete it, use git history)
- TODO without ticket reference

### Documentation Format

**Frontend (JSDoc):**
```javascript
/**
 * Fetches todos from the API with optional filtering.
 *
 * @param {Object} options - Query options
 * @param {string} [options.status] - Filter by status
 * @param {number} [options.limit=50] - Max results
 * @returns {Promise<Array<Todo>>} List of todos
 * @throws {ApiError} If request fails
 */
export async function fetchTodos({ status, limit = 50 } = {}) {
  // Implementation
}
```

**Backend (Google-style docstrings):**
```python
def get_todos(
    status: Optional[TodoStatus] = None,
    limit: int = 100
) -> List[Todo]:
    """
    Retrieve todos with optional filtering.

    Args:
        status: Filter by todo status (pending, in_progress, completed)
        limit: Maximum number of results to return

    Returns:
        List of Todo objects matching criteria

    Raises:
        ValueError: If limit is invalid
        DatabaseError: If query fails

    Example:
        >>> todos = get_todos(status=TodoStatus.PENDING, limit=10)
        >>> len(todos) <= 10
        True
    """
    pass
```

## Error Handling Patterns

### Frontend
```javascript
// Consistent error handling in async functions
async function createTodo(todoData) {
  try {
    const response = await todoService.create(todoData);
    return { data: response, error: null };
  } catch (error) {
    console.error('Failed to create todo:', error);
    return {
      data: null,
      error: {
        message: error.response?.data?.message || 'Failed to create todo',
        code: error.response?.status || 500
      }
    };
  }
}

// Use in components
const handleSubmit = async (data) => {
  const { data: newTodo, error } = await createTodo(data);
  if (error) {
    setError(error.message);
    return;
  }
  // Success path
};
```

### Backend
```python
# Custom exceptions in app/core/exceptions.py
class TodoNotFoundError(Exception):
    """Raised when a todo item is not found."""
    pass

class TodoValidationError(Exception):
    """Raised when todo data is invalid."""
    pass

# Use in services
def get_todo_by_id(todo_id: int) -> Todo:
    todo = repository.find_by_id(todo_id)
    if not todo:
        raise TodoNotFoundError(f"Todo with id {todo_id} not found")
    return todo

# Handle in API layer
@router.get("/{todo_id}")
async def get_todo(todo_id: int):
    try:
        todo = service.get_todo_by_id(todo_id)
        return todo
    except TodoNotFoundError:
        raise HTTPException(status_code=404, detail="Todo not found")
    except Exception as e:
        logger.error(f"Unexpected error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error")
```

## Testing Conventions

### File Naming and Location
- **Frontend**: Co-locate tests with components (`TodoList.test.jsx`)
- **Backend**: Mirror structure in `tests/` directory (`tests/api/test_todos.py`)

### Test Naming
```python
# Backend - descriptive test names
def test_get_todos_returns_all_todos_when_no_filter():
    pass

def test_get_todos_filters_by_status_correctly():
    pass

def test_create_todo_raises_error_when_title_too_long():
    pass
```

```javascript
// Frontend - describe blocks and it statements
describe('TodoList', () => {
  describe('rendering', () => {
    it('displays all todos when filter is "all"', () => {});
    it('displays only completed todos when filter is "completed"', () => {});
  });

  describe('interactions', () => {
    it('calls onComplete when todo is clicked', () => {});
  });
});
```

### Test Structure (AAA Pattern)
```python
def test_create_todo_successfully():
    # Arrange
    todo_data = TodoCreate(
        title="Test todo",
        description="Test description"
    )

    # Act
    result = service.create_todo(todo_data)

    # Assert
    assert result.id is not None
    assert result.title == "Test todo"
    assert result.status == TodoStatus.PENDING
```

## Code Quality Enforcement

### Pre-commit Requirements
- **Frontend**: ESLint (no warnings), Prettier formatting
- **Backend**: Ruff/Black formatting, mypy type checking, no flake8 errors
- All tests must pass
- No console.log or print statements in production code
- No unused imports or variables

### Line Length and Complexity
- **Max line length**: 100 characters (both frontend and backend)
- **Max function complexity**: Cyclomatic complexity ≤ 10
- **Max function length**: 50 lines (excluding blank lines and comments)
- **Max file length**: 400 lines (split if exceeded)

### Prohibited Patterns

**Frontend:**
- No `var` (use `const` or `let`)
- No `any` in TypeScript (use proper types)
- No inline styles (use CSS modules or styled-components)
- No direct DOM manipulation (use React state)
- No `.bind(this)` in render (use arrow functions)

**Backend:**
- No `except Exception: pass` (handle or log errors)
- No mutable default arguments (`def func(items=[]):`)
- No `import *` (explicit imports only)
- No SQL string concatenation (use parameterized queries)
- No global state (use dependency injection)

## Performance Patterns

### Frontend
```javascript
// Memoization for expensive computations
const sortedTodos = useMemo(
  () => todos.sort((a, b) => a.createdAt - b.createdAt),
  [todos]
);

// Callback memoization
const handleDelete = useCallback(
  (id) => deleteTodo(id),
  [deleteTodo]
);

// Component memoization (only when proven necessary)
export const TodoItem = React.memo(({ todo, onComplete }) => {
  // Component
}, (prevProps, nextProps) => {
  // Custom comparison
});
```

### Backend
```python
# Query optimization
def get_todos_with_count(status: Optional[TodoStatus] = None):
    """Select only needed fields, avoid N+1 queries."""
    query = db.query(Todo).options(
        load_only(Todo.id, Todo.title, Todo.status)
    )
    if status:
        query = query.filter(Todo.status == status)
    return query.limit(100).all()

# Caching (when appropriate)
from functools import lru_cache

@lru_cache(maxsize=128)
def get_todo_by_id(todo_id: int) -> Todo:
    """Cache frequently accessed todos."""
    return repository.find_by_id(todo_id)
```

## Version Control Conventions

### Commit Messages
```
type(scope): subject

body (optional)

footer (optional)
```

**Types**: `feat`, `fix`, `refactor`, `test`, `docs`, `chore`
**Scope**: `frontend`, `backend`, `api`, `db`, `ci`

**Examples:**
- `feat(api): add GET /api/todos endpoint`
- `fix(frontend): resolve todo deletion race condition`
- `refactor(backend): extract todo validation to service layer`

### Branch Naming
- **Features**: `feature/todo-filtering`
- **Bugs**: `fix/todo-update-error`
- **Refactoring**: `refactor/extract-todo-service`

## Environment Configuration

### Required Variables

**Frontend (.env):**
```bash
VITE_API_BASE_URL=http://localhost:8000
VITE_APP_ENV=development
VITE_MAX_TODOS=100
```

**Backend (.env):**
```bash
# Application
APP_ENV=development
DEBUG=true
LOG_LEVEL=INFO

# Database
DATABASE_URL=postgresql://user:pass@localhost:5432/todos
DB_POOL_SIZE=5

# API
API_HOST=0.0.0.0
API_PORT=8000
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

### Configuration Loading
```python
# backend/app/core/config.py
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    app_env: str
    database_url: str
    api_host: str = "0.0.0.0"
    api_port: int = 8000

    class Config:
        env_file = ".env"
        case_sensitive = False

settings = Settings()
```

## Skill Authority

This skill overrides generic best practices when they conflict with project-specific decisions defined here. All generated code must comply with these standards.

**Version**: 1.0.0
**Created**: 2025-12-31
**Precedence**: Supersedes language-default conventions for this project
