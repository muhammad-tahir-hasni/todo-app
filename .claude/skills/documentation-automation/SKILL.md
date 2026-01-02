---
name: Documentation-Automation-Skill
description: |
  Automate documentation generation and maintenance for the Todo application. Auto-generate API
  documentation from code (OpenAPI/Swagger), maintain consistent READMEs across modules, generate
  changelogs from git commits, and create developer onboarding guides. Use this skill when adding
  features, updating APIs, or onboarding developers to ensure documentation stays synchronized
  with code changes without manual effort.
---

# Documentation-Automation-Skill

## Purpose

This skill defines comprehensive patterns and best practices for automating documentation generation and maintenance. It ensures that documentation stays synchronized with code through automated generation from source code, comments, and version control history, minimizing manual effort and preventing documentation drift.

## When to Use This Skill

**Triggers:**
- Adding new features or services (auto-generate API docs, update README)
- Updating existing APIs or workflows (refresh OpenAPI specs, update changelogs)
- Releasing new versions (generate version-specific docs, update migration guides)
- Onboarding new developers (create getting started guides, architecture diagrams)
- Refactoring code (update code comments, regenerate documentation)
- Deprecating features (add deprecation notices, create migration paths)

**Examples:**
- "Add user authentication" → Auto-generate API docs for auth endpoints, update README with setup instructions
- "Release v2.0.0" → Generate changelog from commits, create migration guide, version documentation
- "Refactor task service" → Update docstrings, regenerate API documentation

## Core Principles

### 1. Documentation as Code
Treat documentation like code: version controlled, reviewed, tested, and automated.

**Principles:**
- **Source of Truth in Code**: Documentation lives in code comments, type annotations, and schemas
- **Version Controlled**: All docs in git, changes reviewed in PRs
- **Automated Generation**: Generate docs from code, don't duplicate manually
- **Tested**: Validate links, code examples, and consistency

**Example:**
```python
# ❌ Bad: Documentation separate from code
# API.md (separate file, manually maintained):
# POST /api/todos - Creates a new todo
# Parameters: title (string), description (string)

# ✅ Good: Documentation in code (auto-generates OpenAPI)
@router.post("/todos", response_model=TodoResponse, status_code=201)
async def create_todo(
    todo_data: TodoCreate,
    current_user: User = Depends(get_current_user),
):
    """
    Create a new todo.

    Args:
        todo_data: Todo creation data with title and description
        current_user: Authenticated user from JWT token

    Returns:
        TodoResponse: The created todo with ID and timestamps

    Raises:
        HTTPException: 401 if not authenticated
        HTTPException: 422 if validation fails
    """
    # Implementation...
```

### 2. Single Source of Truth
Each piece of information should exist in exactly one place.

**Anti-Pattern:**
```
❌ Database schema in: schema.sql + database.md + API.md + README.md
   → Four places to update, guaranteed to diverge
```

**Best Practice:**
```
✅ Database schema in: models.py (SQLAlchemy)
   → Auto-generate: database.md (schema docs), API.md (response schemas), README.md (overview)
```

### 3. Automation Over Manual Updates
Automate documentation updates whenever code changes.

**Automation Triggers:**
- **Pre-commit**: Generate docs before commit (ensures freshness)
- **CI/CD**: Build and deploy docs on merge (keeps docs in sync)
- **Release**: Generate changelog and migration guides (version history)
- **Nightly**: Update API coverage reports, check dead links

### 4. Progressive Disclosure
Provide information at the right level of detail for the audience.

**Layers:**
1. **Quick Start** (5 min): "Clone repo, run docker-compose up, visit http://localhost:3000"
2. **Tutorial** (30 min): Build a simple feature end-to-end
3. **How-To Guides** (10 min each): Solve specific problems
4. **Reference** (lookup): Complete API documentation, all configuration options
5. **Deep Dives** (60+ min): Architecture decisions, internals, advanced topics

## API Documentation Patterns

### OpenAPI/Swagger Auto-Generation

**FastAPI Automatic Documentation:**
```python
# FastAPI generates OpenAPI spec automatically from:
# 1. Route decorators
# 2. Pydantic models
# 3. Docstrings
# 4. Type annotations

from fastapi import FastAPI
from pydantic import BaseModel, Field

app = FastAPI(
    title="Todo API",
    description="Production-grade Todo application API",
    version="1.0.0",
    docs_url="/docs",           # Swagger UI at /docs
    redoc_url="/redoc",          # ReDoc UI at /redoc
    openapi_url="/openapi.json", # OpenAPI spec at /openapi.json
)

class TodoCreate(BaseModel):
    """Schema for creating a new todo"""
    title: str = Field(..., min_length=1, max_length=500, description="Todo title")
    description: str | None = Field(None, max_length=5000, description="Optional todo description")
    priority: Literal['low', 'medium', 'high'] = Field('medium', description="Task priority")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "title": "Buy groceries",
                    "description": "Milk, eggs, bread",
                    "priority": "high"
                }
            ]
        }
    }

class TodoResponse(TodoCreate):
    """Schema for todo responses"""
    id: UUID = Field(..., description="Unique todo identifier")
    user_id: UUID = Field(..., description="Owner's user ID")
    status: str = Field(..., description="Current status: pending, in_progress, completed")
    created_at: datetime = Field(..., description="Creation timestamp (UTC)")
    updated_at: datetime = Field(..., description="Last update timestamp (UTC)")

@router.post(
    "/todos",
    response_model=TodoResponse,
    status_code=201,
    summary="Create a new todo",
    tags=["Todos"],
    responses={
        201: {"description": "Todo created successfully"},
        401: {"description": "Not authenticated"},
        422: {"description": "Validation error"},
    }
)
async def create_todo(
    todo_data: TodoCreate,
    current_user: User = Depends(get_current_user),
) -> TodoResponse:
    """
    Create a new todo for the authenticated user.

    This endpoint creates a new todo and returns it with a unique ID.
    The todo will be in 'pending' status by default.

    **Authentication Required**: Bearer token in Authorization header

    **Example Request**:
    ```json
    {
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
        "priority": "high"
    }
    ```

    **Example Response**:
    ```json
    {
        "id": "550e8400-e29b-41d4-a716-446655440000",
        "user_id": "123e4567-e89b-12d3-a456-426614174000",
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
        "priority": "high",
        "status": "pending",
        "created_at": "2026-01-01T12:00:00Z",
        "updated_at": "2026-01-01T12:00:00Z"
    }
    ```
    """
    # Implementation...
```

**Generated Documentation:**
- **Swagger UI** (`/docs`): Interactive API testing, try endpoints with real requests
- **ReDoc** (`/redoc`): Clean, responsive API documentation
- **OpenAPI JSON** (`/openapi.json`): Machine-readable API specification

### Frontend API Documentation (TypeScript)

**TypeDoc Auto-Generation:**
```typescript
// src/api/todoApi.ts

/**
 * Todo API client for interacting with backend endpoints.
 *
 * @example
 * ```typescript
 * const todos = await todoApi.list({ status: 'pending' });
 * const newTodo = await todoApi.create({ title: 'Buy milk' });
 * ```
 *
 * @see {@link https://docs.todoapp.com/api | API Documentation}
 */
export class TodoApi {
  private baseUrl = '/api/todos';

  /**
   * List todos with optional filters.
   *
   * @param filters - Optional filters (status, priority, tags)
   * @returns Promise resolving to array of todos
   * @throws {ApiError} If request fails
   *
   * @example
   * ```typescript
   * // Get all pending high-priority todos
   * const todos = await todoApi.list({
   *   status: 'pending',
   *   priority: 'high'
   * });
   * ```
   */
  async list(filters?: TodoFilters): Promise<Todo[]> {
    const params = new URLSearchParams(filters as any);
    const response = await fetch(`${this.baseUrl}?${params}`);
    if (!response.ok) throw new ApiError(response);
    return response.json();
  }

  /**
   * Create a new todo.
   *
   * @param data - Todo creation data
   * @returns Promise resolving to created todo
   * @throws {ApiError} If validation fails or unauthorized
   *
   * @example
   * ```typescript
   * const todo = await todoApi.create({
   *   title: 'Buy groceries',
   *   priority: 'high'
   * });
   * console.log(todo.id); // "550e8400-..."
   * ```
   */
  async create(data: TodoCreate): Promise<Todo> {
    const response = await fetch(this.baseUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    if (!response.ok) throw new ApiError(response);
    return response.json();
  }
}

/**
 * Todo entity representing a task.
 *
 * @property {string} id - Unique identifier (UUID)
 * @property {string} title - Todo title (1-500 chars)
 * @property {string} [description] - Optional description
 * @property {TodoStatus} status - Current status
 * @property {TodoPriority} priority - Task priority
 */
export interface Todo {
  id: string;
  title: string;
  description?: string;
  status: TodoStatus;
  priority: TodoPriority;
  created_at: string;
  updated_at: string;
}
```

**Generate TypeDoc:**
```bash
# Install TypeDoc
npm install --save-dev typedoc

# Generate documentation
npx typedoc src/api/todoApi.ts --out docs/api

# Outputs to docs/api/index.html
```

### API Documentation Best Practices

**1. Document All Public APIs**
```python
# ❌ Bad: No documentation
@router.get("/todos")
async def list_todos(status: str = None):
    return db.query(Todo).filter_by(status=status).all()

# ✅ Good: Complete documentation
@router.get(
    "/todos",
    response_model=List[TodoResponse],
    summary="List todos",
    description="Retrieve todos with optional status filter",
    responses={
        200: {"description": "List of todos"},
        401: {"description": "Not authenticated"},
    }
)
async def list_todos(
    status: str | None = Query(None, description="Filter by status: pending, in_progress, completed"),
    current_user: User = Depends(get_current_user),
) -> List[TodoResponse]:
    """
    Get all todos for the authenticated user, optionally filtered by status.
    """
    # Implementation...
```

**2. Include Examples**
- Request examples (JSON payload)
- Response examples (success and error)
- Code examples (how to call the API)

**3. Document Errors**
```python
class HTTPException(Exception):
    """
    HTTP exception with status code and detail.

    Raises:
        400: Bad Request - Invalid input
        401: Unauthorized - Missing or invalid authentication
        403: Forbidden - Authenticated but not authorized
        404: Not Found - Resource does not exist
        422: Unprocessable Entity - Validation failed
        500: Internal Server Error - Server error
    """
```

## README Patterns

### Module/Service README Structure

**Template:**
```markdown
# [Module Name]

> Brief one-line description

## Overview

2-3 sentences explaining what this module does and why it exists.

## Installation

```bash
# Installation commands
npm install
# or
pip install -r requirements.txt
```

## Quick Start

```python
# Minimal example to get started
from module import Service

service = Service()
result = service.do_something()
```

## API Reference

### `ClassName`

#### `method_name(arg1, arg2)`

**Parameters:**
- `arg1` (type): Description
- `arg2` (type): Description

**Returns:**
- `ReturnType`: Description

**Example:**
```python
result = instance.method_name("value", 42)
```

## Configuration

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `option1` | string | `"default"` | What this option does |
| `option2` | number | `100` | What this option does |

## Architecture

```
┌─────────────┐
│   Client    │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│   Service   │
└──────┬──────┘
       │
       ▼
┌─────────────┐
│  Database   │
└─────────────┘
```

## Development

```bash
# Run tests
npm test

# Run linter
npm run lint

# Build
npm run build
```

## Troubleshooting

**Problem:** Common issue description
**Solution:** How to fix it

## Contributing

See [CONTRIBUTING.md](../CONTRIBUTING.md)

## License

MIT
```

### Root README.md (Project Overview)

**Structure:**
```markdown
# Todo Application

> Production-grade full-stack Todo application with React and FastAPI

[![CI](https://github.com/user/todo-app/workflows/CI/badge.svg)](https://github.com/user/todo-app/actions)
[![Coverage](https://codecov.io/gh/user/todo-app/branch/main/graph/badge.svg)](https://codecov.io/gh/user/todo-app)
[![License](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

## Features

- ✅ Task management with priorities and due dates
- ✅ Smart lists and custom collections
- ✅ Recurring tasks
- ✅ Real-time notifications
- ✅ Offline support
- ✅ Dark mode

## Tech Stack

**Frontend:**
- React 18 + TypeScript
- React Query for data fetching
- Tailwind CSS for styling

**Backend:**
- FastAPI (Python 3.11)
- PostgreSQL database
- Redis for caching

**DevOps:**
- Docker + Docker Compose
- GitHub Actions CI/CD
- Deployed on Render

## Quick Start

### Prerequisites
- Docker and Docker Compose
- Node.js 18+ (for local development)
- Python 3.11+ (for local development)

### Run with Docker

```bash
# Clone repository
git clone https://github.com/user/todo-app.git
cd todo-app

# Start all services
docker-compose up

# Access application
open http://localhost:3000
```

### Run Locally (Development)

**Backend:**
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Frontend:**
```bash
cd frontend
npm install
npm run dev
```

## Documentation

- [API Documentation](https://api.todoapp.com/docs) - Interactive API docs
- [Architecture Guide](docs/architecture.md) - System design and decisions
- [Developer Guide](docs/development.md) - Setup and workflows
- [Deployment Guide](docs/deployment.md) - Deploy to production

## Project Structure

```
todo-app/
├── frontend/          # React application
│   ├── src/
│   │   ├── components/  # React components
│   │   ├── hooks/       # Custom hooks
│   │   ├── api/         # API clients
│   │   └── pages/       # Page components
│   └── package.json
├── backend/           # FastAPI application
│   ├── app/
│   │   ├── api/         # API routes
│   │   ├── models/      # Database models
│   │   ├── services/    # Business logic
│   │   └── schemas/     # Pydantic schemas
│   └── requirements.txt
├── docs/              # Documentation
├── .github/           # GitHub Actions workflows
└── docker-compose.yml # Docker services
```

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## License

MIT License - see [LICENSE](LICENSE) for details.

## Support

- 📧 Email: support@todoapp.com
- 💬 Discord: [Join our community](https://discord.gg/todoapp)
- 🐛 Issues: [GitHub Issues](https://github.com/user/todo-app/issues)
```

### Auto-Generate README Sections

**Extract from package.json:**
```bash
# Auto-generate README badges and scripts
npx readme-md-generator

# Or manually:
cat > README.md <<EOF
# $(jq -r '.name' package.json)

$(jq -r '.description' package.json)

## Installation

\`\`\`bash
npm install
\`\`\`

## Scripts

$(jq -r '.scripts | to_entries | map("- \`npm run \(.key)\` - \(.value)") | .[]' package.json)
EOF
```

## Changelog Patterns

### Conventional Commits

**Commit Message Format:**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `style`: Formatting (no code change)
- `refactor`: Code change (no feature/fix)
- `perf`: Performance improvement
- `test`: Add/update tests
- `chore`: Build/tooling changes

**Examples:**
```bash
feat(tasks): add task priority field

Add priority enum (low, medium, high, urgent) to tasks table.
Update API to support priority filtering.

Closes #123

---

fix(auth): prevent token expiration edge case

Users were logged out 1 second before token actually expired
due to clock skew. Add 5-second buffer to token validation.

Fixes #456

---

docs(api): update authentication examples

Add code examples for login, register, and refresh token
endpoints. Include error handling patterns.
```

### Auto-Generate Changelog

**Using conventional-changelog:**
```bash
# Install
npm install --save-dev conventional-changelog-cli

# Generate CHANGELOG.md from commits
npx conventional-changelog -p angular -i CHANGELOG.md -s

# Outputs:
# CHANGELOG.md with:
# - Features (from feat: commits)
# - Bug Fixes (from fix: commits)
# - Breaking Changes (from BREAKING CHANGE: footer)
```

**Generated Changelog:**
```markdown
# Changelog

All notable changes to this project will be documented in this file.

## [1.2.0] - 2026-01-15

### Features

- **tasks**: add task priority field ([a1b2c3d](https://github.com/user/todo-app/commit/a1b2c3d))
- **lists**: implement smart lists with dynamic filters ([e4f5g6h](https://github.com/user/todo-app/commit/e4f5g6h))

### Bug Fixes

- **auth**: prevent token expiration edge case ([i7j8k9l](https://github.com/user/todo-app/commit/i7j8k9l))
- **ui**: fix mobile responsive layout on iPhone SE ([m0n1o2p](https://github.com/user/todo-app/commit/m0n1o2p))

### Documentation

- **api**: update authentication examples ([q3r4s5t](https://github.com/user/todo-app/commit/q3r4s5t))

## [1.1.0] - 2026-01-01

### Features

- **reminders**: add email and push notifications ([u6v7w8x](https://github.com/user/todo-app/commit/u6v7w8x))

### Bug Fixes

- **database**: fix N+1 query in todo list endpoint ([y9z0a1b](https://github.com/user/todo-app/commit/y9z0a1b))
```

### Semantic Versioning

**Version Format:** MAJOR.MINOR.PATCH

- **MAJOR**: Breaking changes (e.g., 1.0.0 → 2.0.0)
- **MINOR**: New features (backward compatible) (e.g., 1.0.0 → 1.1.0)
- **PATCH**: Bug fixes (e.g., 1.0.0 → 1.0.1)

**Auto-Bump Version:**
```bash
# Install semantic-release
npm install --save-dev semantic-release

# Automatically:
# 1. Analyze commits since last release
# 2. Determine version bump (major/minor/patch)
# 3. Generate changelog
# 4. Create git tag
# 5. Publish to npm/PyPI

# .releaserc.json
{
  "branches": ["main"],
  "plugins": [
    "@semantic-release/commit-analyzer",
    "@semantic-release/release-notes-generator",
    "@semantic-release/changelog",
    "@semantic-release/github"
  ]
}
```

## Code Documentation Patterns

### Python Docstrings (Google Style)

```python
def create_todo(
    user_id: UUID,
    title: str,
    description: str | None = None,
    priority: str = 'medium'
) -> Todo:
    """
    Create a new todo for a user.

    Creates a todo with the given title and optional description.
    The todo will be in 'pending' status by default.

    Args:
        user_id: UUID of the todo owner
        title: Todo title (1-500 characters)
        description: Optional description (max 5000 characters)
        priority: Task priority (low, medium, high, urgent)

    Returns:
        Todo: The created todo with generated ID and timestamps

    Raises:
        ValidationError: If title is empty or exceeds 500 characters
        DatabaseError: If database write fails

    Example:
        >>> todo = create_todo(
        ...     user_id=UUID('123e4567-e89b-12d3-a456-426614174000'),
        ...     title='Buy groceries',
        ...     priority='high'
        ... )
        >>> print(todo.id)
        550e8400-e29b-41d4-a716-446655440000

    Note:
        This function commits to the database immediately.
        For batch creation, use `bulk_create_todos()` instead.

    See Also:
        - :func:`update_todo`: Update existing todo
        - :func:`delete_todo`: Delete todo (soft delete)
    """
    # Implementation...
```

### TypeScript JSDoc

```typescript
/**
 * Custom React hook for managing todo list state.
 *
 * @param filters - Optional filters for todos (status, priority, tags)
 * @returns Object with todos, loading state, and CRUD operations
 *
 * @example
 * ```tsx
 * function TodoList() {
 *   const { todos, isLoading, createTodo } = useTodos({ status: 'pending' });
 *
 *   const handleCreate = async () => {
 *     await createTodo({ title: 'New task' });
 *   };
 *
 *   if (isLoading) return <Spinner />;
 *   return <div>{todos.map(todo => <TodoItem key={todo.id} todo={todo} />)}</div>;
 * }
 * ```
 *
 * @remarks
 * This hook uses React Query under the hood for caching and automatic refetching.
 * Data is cached for 5 minutes and refetched on window focus.
 *
 * @see {@link https://tanstack.com/query/latest | React Query Docs}
 */
export function useTodos(filters?: TodoFilters) {
  // Implementation...
}
```

### Inline Comments (When Necessary)

```python
# ✅ Good: Explain WHY, not WHAT
def calculate_task_score(task: Todo) -> float:
    """Calculate priority score for task ranking."""

    # Use exponential decay to prioritize tasks with approaching due dates
    # Formula: score = priority_weight * e^(-days_until_due / decay_rate)
    # This ensures tasks due soon are ranked higher than tasks due later,
    # even if they have the same priority level.
    days_until_due = (task.due_date - datetime.now()).days
    decay_rate = 7  # One week half-life
    time_factor = math.exp(-days_until_due / decay_rate)

    priority_weights = {'low': 1, 'medium': 2, 'high': 3, 'urgent': 4}
    priority_factor = priority_weights[task.priority]

    return priority_factor * time_factor

# ❌ Bad: Comment describes what code already says
def calculate_task_score(task: Todo) -> float:
    # Get days until due
    days = (task.due_date - datetime.now()).days
    # Calculate exponential of negative days divided by 7
    exp = math.exp(-days / 7)
    # Get priority weight from dictionary
    weight = {'low': 1, 'medium': 2, 'high': 3, 'urgent': 4}[task.priority]
    # Multiply weight by exponential
    return weight * exp
```

## Developer Onboarding Documentation

### Getting Started Guide

**Structure:**
```markdown
# Getting Started

Welcome! This guide will help you set up the Todo application for local development.

## Prerequisites

Before you begin, ensure you have:
- [ ] Docker Desktop installed
- [ ] Git configured with SSH keys
- [ ] Code editor (VS Code recommended)
- [ ] Node.js 18+ and Python 3.11+

## Setup (15 minutes)

### 1. Clone Repository
```bash
git clone git@github.com:user/todo-app.git
cd todo-app
```

### 2. Environment Configuration
```bash
# Copy environment template
cp .env.example .env

# Edit .env with your settings
# Required: DATABASE_URL, SECRET_KEY, REDIS_URL
```

### 3. Start Services
```bash
# Start all services with Docker
docker-compose up -d

# Verify services are running
docker-compose ps
```

### 4. Run Database Migrations
```bash
docker-compose exec backend alembic upgrade head
```

### 5. Create Admin User
```bash
docker-compose exec backend python scripts/create_admin.py
# Email: admin@example.com
# Password: admin123
```

### 6. Access Application
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Verify Setup

Run the test suite to ensure everything works:
```bash
# Backend tests
docker-compose exec backend pytest

# Frontend tests
docker-compose exec frontend npm test
```

## Next Steps

- [ ] Read [Architecture Overview](architecture.md)
- [ ] Review [Code Standards](code-standards.md)
- [ ] Complete [First Contribution Tutorial](first-contribution.md)
- [ ] Join [Discord](https://discord.gg/todoapp) for questions

## Troubleshooting

**Problem:** Docker services fail to start
**Solution:** Check port conflicts (3000, 8000, 5432, 6379). Stop conflicting services.

**Problem:** Database migrations fail
**Solution:** Ensure PostgreSQL is running and DATABASE_URL is correct in .env

## Support

- 💬 Discord: [#help channel](https://discord.gg/todoapp)
- 📧 Email: dev@todoapp.com
```

### Architecture Documentation

**Auto-Generate Diagrams:**
```python
# Using diagrams library (diagrams.mingrammer.com)
from diagrams import Diagram, Cluster
from diagrams.onprem.client import Client
from diagrams.programming.framework import React, FastAPI
from diagrams.onprem.database import PostgreSQL
from diagrams.onprem.inmemory import Redis

with Diagram("Todo App Architecture", show=False, direction="LR"):
    user = Client("User")

    with Cluster("Frontend"):
        react = React("React App")

    with Cluster("Backend"):
        api = FastAPI("FastAPI")

    with Cluster("Data Layer"):
        db = PostgreSQL("PostgreSQL")
        cache = Redis("Redis")

    user >> react >> api >> db
    api >> cache
```

**Generates:**
```
todo_app_architecture.png
```

## Documentation Testing

### Link Checking

```bash
# Install markdown-link-check
npm install -g markdown-link-check

# Check all documentation links
find docs -name '*.md' -exec markdown-link-check {} \;

# CI/CD integration
# .github/workflows/docs.yml
name: Documentation
on: [push, pull_request]
jobs:
  link-check:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Check links
        uses: gaurav-nelson/github-action-markdown-link-check@v1
        with:
          folder-path: 'docs'
```

### Code Example Validation

```python
# Extract and test code examples from docstrings
import doctest

def test_documentation_examples():
    """Run all doctest examples in the codebase"""
    import app.services.todo_service as todo_service

    # Test docstring examples
    results = doctest.testmod(todo_service, verbose=True)

    assert results.failed == 0, f"{results.failed} doctest examples failed"
```

### Documentation Coverage

```bash
# Install interrogate (Python docstring coverage)
pip install interrogate

# Check docstring coverage
interrogate -v --fail-under=80 app/

# Output:
# app/services/todo_service.py
#   create_todo    ✓
#   update_todo    ✓
#   delete_todo    ✗  (missing docstring)
#
# Coverage: 66.7% (2/3 functions documented)
# FAILED: Coverage 66.7% is below threshold 80%
```

## Documentation Versioning

### Version-Specific Documentation

**Structure:**
```
docs/
├── current/         # Latest version (symlink to v2/)
├── v1/             # Version 1.x docs
│   ├── api.md
│   └── migration-to-v2.md
└── v2/             # Version 2.x docs
    ├── api.md
    └── whats-new.md
```

**Version Selector (MkDocs):**
```yaml
# mkdocs.yml
site_name: Todo App Documentation
theme:
  name: material
  features:
    - navigation.tabs
extra:
  version:
    provider: mike  # Versioned docs
    default: stable

# Deploy versioned docs
mike deploy 2.0 latest --update-aliases
mike set-default latest
```

### Deprecation Notices

```python
import warnings

def old_create_todo(title: str) -> Todo:
    """
    Create a todo (DEPRECATED).

    .. deprecated:: 2.0.0
       Use :func:`create_todo_v2` instead. This function will be removed in v3.0.0.

    Args:
        title: Todo title

    Returns:
        Todo: Created todo

    See Also:
        :func:`create_todo_v2`: New version with additional parameters
    """
    warnings.warn(
        "old_create_todo is deprecated, use create_todo_v2 instead",
        DeprecationWarning,
        stacklevel=2
    )
    return create_todo_v2(title=title)
```

## Common Documentation Anti-Patterns

### 1. Stale Documentation

**Problem:**
Code changes, documentation doesn't.

**Bad Example:**
```markdown
# API.md (written 6 months ago, never updated)
POST /api/v1/tasks - Create a task
Parameters: title, description

# Current API (changed 3 months ago)
POST /api/todos - Create a todo
Parameters: title, description, priority, due_date, tags
```

**Solution:**
```python
# ✅ Auto-generate from code (always current)
# Pydantic schema = OpenAPI docs = frontend types
class TodoCreate(BaseModel):
    """Auto-generates API documentation"""
    title: str
    description: str | None
    priority: str
    due_date: datetime | None
    tags: List[str]
```

### 2. Documentation Without Examples

**Problem:**
Abstract descriptions without concrete examples.

**Bad Example:**
```
## Authentication

The API uses JWT tokens for authentication.
Tokens expire after a certain period.
```

**Good Example:**
```markdown
## Authentication

The API uses JWT tokens for authentication. Tokens expire after 24 hours.

**Example: Login and get token**
```bash
curl -X POST https://api.todoapp.com/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email": "user@example.com", "password": "secret"}'

# Response:
{
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "token_type": "bearer",
  "expires_in": 86400
}
```

**Example: Use token in requests**
```bash
curl https://api.todoapp.com/todos \
  -H "Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9..."
```
```

### 3. README Overload

**Problem:**
Trying to document everything in README.md.

**Bad Example:**
```
README.md (5000 lines)
- Installation
- API documentation (all 50 endpoints)
- Database schema
- Deployment instructions
- Architecture diagrams
- Code standards
- Git workflow
- ...
```

**Good Example:**
```
README.md (500 lines)
- Quick overview
- Quick start (5 min)
- Links to detailed docs

docs/
├── api.md           # API reference
├── architecture.md  # System design
├── deployment.md    # Deploy guide
└── development.md   # Dev workflow
```

### 4. No Visual Aids

**Problem:**
Text-only documentation for complex systems.

**Bad Example:**
```
The frontend sends a request to the backend API which queries
the database and returns the results. The backend also checks
the cache before querying the database.
```

**Good Example:**
```
┌─────────┐       ┌─────────┐       ┌───────┐       ┌──────────┐
│ Frontend│──────▶│ Backend │──────▶│ Cache │──────▶│ Database │
└─────────┘       └─────────┘       └───────┘       └──────────┘
                       │                                   ▲
                       │     Cache miss                    │
                       └───────────────────────────────────┘
```

### 5. Inconsistent Terminology

**Problem:**
Same concept called different names in different docs.

**Bad Example:**
```
API docs: "tasks"
Frontend: "todos"
Database: "items"
User guide: "action items"
```

**Good Example:**
```
Everywhere: "todos" (consistent terminology)
Glossary: Define "todo" once, use everywhere
```

### 6. No Troubleshooting Section

**Problem:**
Users encounter common issues with no documented solutions.

**Bad Example:**
```
README.md (ends with installation instructions)
(No troubleshooting section)
```

**Good Example:**
```markdown
## Troubleshooting

### Issue: Port 3000 already in use
**Error:** `Error: listen EADDRINUSE: address already in use :::3000`
**Solution:**
```bash
# Find process using port 3000
lsof -i :3000

# Kill process
kill -9 <PID>
```

### Issue: Database connection refused
**Error:** `psycopg2.OperationalError: could not connect to server`
**Solution:** Ensure PostgreSQL is running: `docker-compose ps postgres`
```

### 7. Missing Migration Guides

**Problem:**
Breaking changes without migration instructions.

**Bad Example:**
```
CHANGELOG.md:
## v2.0.0
- Breaking change: Renamed /tasks to /todos
(No migration guide)
```

**Good Example:**
```markdown
CHANGELOG.md:
## v2.0.0
- **BREAKING:** Renamed /tasks to /todos

See [Migration Guide v1 → v2](docs/migration-v1-to-v2.md)

---

docs/migration-v1-to-v2.md:
# Migration Guide: v1 → v2

## API Changes

### Endpoint Renames
| v1 Endpoint | v2 Endpoint | Migration |
|-------------|-------------|-----------|
| `POST /tasks` | `POST /todos` | Update all API calls |
| `GET /tasks/{id}` | `GET /todos/{id}` | Update all API calls |

**Frontend Migration:**
```diff
- const response = await fetch('/api/tasks');
+ const response = await fetch('/api/todos');
```

**Expected Time:** 15 minutes
```

### 8. Documentation Not in Version Control

**Problem:**
Docs in Google Docs, Confluence, wikis (separate from code).

**Bad Example:**
```
Code: GitHub
Docs: Confluence wiki (requires login, not version controlled)
```

**Good Example:**
```
Code: GitHub (main repo)
Docs: GitHub (docs/ folder in same repo)
- Docs reviewed in PRs
- Docs versioned with code
- Docs searchable on GitHub
```

### 9. Copy-Paste Documentation

**Problem:**
Duplicating information across multiple docs (single source of truth violated).

**Bad Example:**
```
README.md: "Run: npm install"
CONTRIBUTING.md: "Run: npm install"
docs/setup.md: "Run: npm install"
(3 places to update when installation changes)
```

**Good Example:**
```
docs/setup.md: Detailed installation instructions
README.md: "See [Setup Guide](docs/setup.md)"
CONTRIBUTING.md: "See [Setup Guide](docs/setup.md)"
(1 place to update)
```

### 10. No Documentation CI/CD

**Problem:**
Documentation not tested or deployed automatically.

**Bad Example:**
```
- Docs updated manually
- No link checking
- No spell checking
- No deployment automation
```

**Good Example:**
```yaml
# .github/workflows/docs.yml
name: Documentation
on: [push, pull_request]
jobs:
  validate:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Check links
        uses: gaurav-nelson/github-action-markdown-link-check@v1

      - name: Spell check
        uses: rojopolis/spellcheck-github-actions@v0

      - name: Build docs
        run: mkdocs build --strict

  deploy:
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    steps:
      - name: Deploy to GitHub Pages
        run: mkdocs gh-deploy
```

## Explicit Non-Goals

This skill does NOT cover:

1. **Content Writing**: Not about writing style, grammar, tone (focus on automation and structure)

2. **Design System Documentation**: Not about component libraries, Storybook (separate concern)

3. **User-Facing Help Content**: Not about end-user help docs, FAQs, tutorials (this is developer docs)

4. **Video Tutorials**: Not about creating screencasts or video walkthroughs

5. **Localization/Translation**: Not about multi-language documentation (i18n)

6. **Documentation Hosting**: Not about choosing hosting platforms (ReadTheDocs, GitHub Pages) - focus on generation

7. **Legal/Compliance Docs**: Not about privacy policies, terms of service, licenses

8. **Marketing Content**: Not about landing pages, feature announcements, blog posts

9. **API Client SDK Generation**: Not about auto-generating client libraries (focus on docs)

10. **Diagram Tool Selection**: Not about choosing Mermaid vs PlantUML vs Diagrams (focus on patterns)

## Skill Authority

**Version:** 1.0.0
**Created:** 2026-01-01
**Maintained By:** Senior Skill Creator
**Applies To:** Todo Application (Documentation)

## Related Skills

- **Backend-Enhancer-Skill**: Document backend services and APIs
- **Frontend-Enhancer-Skill**: Document frontend components and hooks
- **API-CRUD-Skill**: Document RESTful API conventions
- **CI-CD-Automation-Skill**: Automate documentation deployment
- **Testing-QA-Skill**: Test documentation code examples
- **Feature-Generator-Skill**: Document new feature specifications
- **Coding-Standards-Skill**: Document code style and conventions

---

**Summary:** Use this skill to automate documentation generation from code. Generate API docs from OpenAPI/Swagger, maintain READMEs with consistent structure, auto-generate changelogs from conventional commits, and create developer onboarding guides. Treat documentation as code (version controlled, reviewed, tested). Avoid anti-patterns like stale docs, missing examples, README overload, and lack of visual aids. Documentation should always be synchronized with code through automation.
