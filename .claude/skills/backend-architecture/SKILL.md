---
name: backend-architecture
description: Use this skill before implementing backend functionality, when refactoring backend code, when multiple contributors work on backend services, or when designing features requiring backend logic. Defines service boundaries, API conventions, data access patterns, error handling, and scalability guidelines for maintainable backend architecture.
---

# Backend Architecture Skill

## Core Architectural Principles

### 1. Layered Architecture
```
┌─────────────────────────────────────┐
│   API Layer (Controllers/Routes)    │  ← HTTP interface
├─────────────────────────────────────┤
│   Service Layer (Business Logic)    │  ← Domain logic
├─────────────────────────────────────┤
│   Repository Layer (Data Access)    │  ← Database operations
├─────────────────────────────────────┤
│   Model Layer (Domain Models)       │  ← Data structures
└─────────────────────────────────────┘
```

**Dependency Rules:**
- API layer depends on Service layer
- Service layer depends on Repository layer
- Repository layer depends on Model layer
- Lower layers never depend on higher layers
- Each layer has single, well-defined responsibility

### 2. Separation of Concerns
- **API Layer**: Request/response handling, validation, serialization
- **Service Layer**: Business logic, orchestration, domain rules
- **Repository Layer**: Database queries, transactions, data persistence
- **Model Layer**: Data structures, domain entities, relationships

### 3. Dependency Injection
- Loose coupling through dependency injection
- Dependencies passed to constructors/functions
- Easy to test with mocks/stubs
- Configuration over hard-coding

### 4. Stateless Design
- Each request independent of previous requests
- No session state stored on server
- Scalable across multiple instances
- Session data in database or cache if needed

### 5. Single Responsibility Principle
- Each module, class, function has one reason to change
- Focused, cohesive units of code
- Easy to understand, test, and modify

## Module and Service Boundaries

### Directory Structure

```
backend/
├── app/
│   ├── api/                    # API layer (routes/controllers)
│   │   ├── __init__.py
│   │   ├── dependencies.py     # Shared dependencies
│   │   ├── todos.py            # Todo endpoints
│   │   └── health.py           # Health check endpoints
│   │
│   ├── services/               # Service layer (business logic)
│   │   ├── __init__.py
│   │   ├── todo_service.py     # Todo business logic
│   │   └── validation_service.py
│   │
│   ├── repositories/           # Repository layer (data access)
│   │   ├── __init__.py
│   │   ├── todo_repository.py  # Todo database operations
│   │   └── base_repository.py  # Shared repository logic
│   │
│   ├── models/                 # Domain models
│   │   ├── __init__.py
│   │   ├── todo.py             # Todo SQLAlchemy model
│   │   └── enums.py            # Shared enums (TodoStatus)
│   │
│   ├── schemas/                # API schemas (validation/serialization)
│   │   ├── __init__.py
│   │   ├── todo_schema.py      # Pydantic schemas
│   │   └── common_schema.py    # Shared schemas (pagination, errors)
│   │
│   ├── core/                   # Core utilities
│   │   ├── __init__.py
│   │   ├── config.py           # Configuration
│   │   ├── database.py         # Database connection
│   │   ├── logging.py          # Logging setup
│   │   ├── exceptions.py       # Custom exceptions
│   │   └── security.py         # Security utilities (future)
│   │
│   ├── middleware/             # Custom middleware
│   │   ├── __init__.py
│   │   ├── error_handler.py    # Global error handling
│   │   ├── logging_middleware.py
│   │   └── cors_middleware.py
│   │
│   └── main.py                 # Application entry point
│
├── alembic/                    # Database migrations
│   ├── versions/
│   └── env.py
│
├── tests/                      # Test suite
│   ├── unit/                   # Unit tests (services, repositories)
│   ├── integration/            # Integration tests (API endpoints)
│   ├── fixtures/               # Test fixtures and factories
│   └── conftest.py             # Pytest configuration
│
├── .env.example
├── requirements.txt
└── README.md
```

### Layer Responsibilities

**API Layer (api/):**
- Handle HTTP requests and responses
- Validate request data (via schemas)
- Serialize response data
- Call service layer methods
- Return appropriate HTTP status codes
- NO business logic

**Service Layer (services/):**
- Implement business rules
- Orchestrate multiple repository calls
- Handle transactions spanning multiple entities
- Validate business constraints
- Transform data between layers
- NO HTTP or database concerns

**Repository Layer (repositories/):**
- Execute database queries
- Abstract database implementation details
- Handle query optimization
- Manage database transactions
- Return domain models
- NO business logic

**Model Layer (models/):**
- Define database schema
- Define relationships between entities
- Contain simple domain logic (methods on models)
- NO external dependencies

## API Endpoint Conventions

### RESTful Design Principles

**Resource Naming:**
```
GET    /api/todos              # List all todos
POST   /api/todos              # Create new todo
GET    /api/todos/{id}         # Get single todo
PUT    /api/todos/{id}         # Update todo (full replacement)
PATCH  /api/todos/{id}         # Partial update todo
DELETE /api/todos/{id}         # Delete todo

GET    /api/health             # Health check
GET    /api/version            # API version info
```

**URL Conventions:**
- Use plural nouns for resources (`/todos` not `/todo`)
- Use lowercase with hyphens (`/todo-items` not `/todoItems`)
- Use nested resources sparingly (`/todos/{id}/comments` acceptable)
- Avoid deep nesting (max 2 levels)
- Use query parameters for filtering, sorting, pagination

**HTTP Methods:**
- `GET`: Read, idempotent, cacheable
- `POST`: Create, non-idempotent
- `PUT`: Replace entire resource, idempotent
- `PATCH`: Update partial resource, idempotent
- `DELETE`: Remove resource, idempotent

**HTTP Status Codes:**
```
200 OK                    # Successful GET, PUT, PATCH
201 Created               # Successful POST
204 No Content            # Successful DELETE
400 Bad Request           # Invalid request data
401 Unauthorized          # Missing/invalid authentication
403 Forbidden             # Insufficient permissions
404 Not Found             # Resource doesn't exist
409 Conflict              # State conflict (duplicate, version)
422 Unprocessable Entity  # Validation failed
500 Internal Server Error # Server error
503 Service Unavailable   # Temporary outage
```

### API Versioning

**URL-based versioning (recommended for simplicity):**
```
/api/v1/todos
/api/v2/todos
```

**Rules:**
- Version in URL path
- Maintain backward compatibility when possible
- Deprecate old versions gradually
- Document breaking changes
- Support N-1 versions (current + previous)

### Pagination

**Offset-based pagination:**
```
GET /api/todos?limit=20&offset=0

Response:
{
  "items": [...],
  "total": 150,
  "limit": 20,
  "offset": 0,
  "has_next": true
}
```

**Cursor-based pagination (for large datasets):**
```
GET /api/todos?limit=20&cursor=abc123

Response:
{
  "items": [...],
  "next_cursor": "xyz789",
  "has_more": true
}
```

**Default limits:**
- Default: 20 items
- Maximum: 100 items
- Enforce maximum to prevent performance issues

### Filtering and Sorting

**Filtering:**
```
GET /api/todos?status=pending
GET /api/todos?status=pending,in_progress  # Multiple values
GET /api/todos?created_after=2025-01-01
```

**Sorting:**
```
GET /api/todos?sort=created_at            # Ascending (default)
GET /api/todos?sort=-created_at           # Descending (prefix with -)
GET /api/todos?sort=status,-created_at    # Multiple fields
```

**Search:**
```
GET /api/todos?q=groceries                # Full-text search
```

## Request and Response Patterns

### Request Validation

**Schema-based validation:**
- Define schemas for all request bodies
- Validate at API layer (before calling service)
- Return 422 with detailed errors for validation failures
- Use type hints for automatic validation (Pydantic)

**Validation Rules:**
```python
# Example schema structure (not implementation)
TodoCreateSchema:
  - title: required, string, 1-200 chars
  - description: optional, string, max 2000 chars
  - status: optional, enum(pending|in_progress|completed), default=pending

TodoUpdateSchema:
  - title: optional, string, 1-200 chars
  - description: optional, string, max 2000 chars
  - status: optional, enum(pending|in_progress|completed)
```

### Response Serialization

**Consistent response structure:**

**Success responses:**
```json
// Single resource
{
  "id": 1,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "pending",
  "created_at": "2025-12-31T10:00:00Z",
  "updated_at": "2025-12-31T10:00:00Z"
}

// Collection
{
  "items": [...],
  "total": 150,
  "limit": 20,
  "offset": 0
}
```

**Error responses:**
```json
// Validation error (422)
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      {
        "field": "title",
        "message": "Title must be between 1 and 200 characters"
      }
    ]
  }
}

// General error (400, 404, 500)
{
  "error": {
    "code": "TODO_NOT_FOUND",
    "message": "Todo with id 123 not found"
  }
}
```

### Field Naming

**Response field conventions:**
- Use `snake_case` for JSON fields (consistent with Python)
- Use ISO 8601 for dates/times (`2025-12-31T10:00:00Z`)
- Include timezone in timestamps (always UTC)
- Use consistent field names across endpoints

**Alternative (JavaScript convention):**
- Use `camelCase` for JSON fields (consistent with frontend)
- Configure serialization to convert `snake_case` ↔ `camelCase`

**Choose one convention and apply consistently across all endpoints.**

## Error Handling Strategy

### Exception Hierarchy

**Custom exception structure:**
```
ApplicationException (base)
├── ValidationException         # 422
├── NotFoundException           # 404
├── ConflictException           # 409
├── UnauthorizedException       # 401
├── ForbiddenException          # 403
└── ServiceException            # 500
```

**Usage:**
- Define custom exceptions for domain errors
- Raise specific exceptions in service layer
- Catch and convert to HTTP responses in API layer
- Log all exceptions with appropriate severity

### Error Codes

**Define enum of error codes:**
```
VALIDATION_ERROR
TODO_NOT_FOUND
TODO_ALREADY_EXISTS
INVALID_STATUS_TRANSITION
DATABASE_ERROR
EXTERNAL_SERVICE_ERROR
```

**Benefits:**
- Frontend can handle errors programmatically
- Easier to track and monitor specific error types
- Can translate error codes to localized messages

### Logging Strategy

**Log Levels:**
```
DEBUG    # Detailed diagnostic info (development only)
INFO     # General informational messages
WARNING  # Warning messages (recoverable issues)
ERROR    # Error messages (handled exceptions)
CRITICAL # Critical errors (system failures)
```

**What to log:**

**INFO:**
- Request start/completion (with duration)
- Successful operations (created todo, updated todo)
- External service calls

**WARNING:**
- Validation failures (after multiple attempts)
- Deprecated API usage
- Rate limit approached

**ERROR:**
- Unhandled exceptions
- Database errors
- External service failures
- Business rule violations

**CRITICAL:**
- Database connection failures
- Configuration errors
- Security violations

**Structured logging:**
```python
# Log with context (structured format)
logger.info(
    "Todo created",
    extra={
        "todo_id": todo.id,
        "user_id": user_id,
        "duration_ms": duration,
        "request_id": request_id
    }
)
```

**Do NOT log:**
- Sensitive data (passwords, tokens, PII)
- Full request/response bodies (unless debugging)
- Personal information without consent

## Data Access Patterns

### Repository Pattern

**Responsibilities:**
- Encapsulate all database operations
- Provide clean interface for data access
- Abstract database implementation details
- Handle query construction and optimization

**Example repository interface:**
```python
# Interface structure (not implementation)
class TodoRepository:
    def get_all(filters, limit, offset) -> List[Todo]
    def get_by_id(id) -> Optional[Todo]
    def create(todo_data) -> Todo
    def update(id, todo_data) -> Todo
    def delete(id) -> None
    def count(filters) -> int
```

**Benefits:**
- Easy to test services (mock repository)
- Can swap database implementations
- Centralized query logic
- Consistent data access patterns

### Query Optimization

**Select only needed fields:**
```python
# BAD: Select all fields
query.all()

# GOOD: Select specific fields
query.options(load_only(Todo.id, Todo.title, Todo.status))
```

**Eager loading for relationships:**
```python
# BAD: N+1 queries
todos = query.all()
for todo in todos:
    todo.comments  # Separate query for each todo

# GOOD: Eager load
todos = query.options(joinedload(Todo.comments)).all()
```

**Indexing:**
- Index frequently queried fields (status, created_at)
- Index foreign keys
- Composite indexes for multi-field queries
- Monitor slow queries and add indexes as needed

### Transactions

**Transaction boundaries:**
- Start transaction in service layer
- Commit on success, rollback on error
- Keep transactions short
- Avoid long-running transactions

**Transaction rules:**
- Single database operation: No explicit transaction needed (auto-commit)
- Multiple operations: Wrap in transaction
- Read-only operations: No transaction needed
- Cross-service calls: Consider distributed transactions or eventual consistency

### Database Migrations

**Migration strategy:**
- All schema changes through migrations
- Version controlled (Alembic, Flyway, etc.)
- Tested in development before production
- Reversible migrations (up and down)
- Never modify applied migrations

**Migration checklist:**
- [ ] Test migration locally
- [ ] Test rollback locally
- [ ] Review migration SQL
- [ ] Estimate migration duration
- [ ] Plan for data migration if needed
- [ ] Schedule maintenance window if required

## Authentication and Authorization

### Authentication Middleware

**Responsibilities:**
- Verify request credentials (token, session)
- Extract user identity
- Attach user to request context
- Return 401 if authentication fails

**Implementation location:**
- Middleware for global authentication
- Dependency injection for endpoint-level requirements

### Authorization Patterns

**Resource-based authorization:**
```python
# Check if user can access/modify resource
def can_modify_todo(user, todo):
    # For single-user app: No check needed
    # For multi-user: return todo.user_id == user.id
    return True
```

**Role-based authorization (future):**
```python
# Check if user has required role
def require_role(role):
    # Decorator or dependency for role checking
    pass
```

**Current requirement (single-user app):**
- No authentication/authorization needed
- Design with future auth in mind (pass user context through layers)
- Add auth when multi-user support required

## Testing Boundaries

### Unit Tests

**What to test:**
- Service layer business logic
- Repository layer data access
- Validation logic
- Utility functions

**Characteristics:**
- Fast (< 1ms per test)
- Isolated (mock dependencies)
- No database, no network
- Test single unit in isolation

**Example test structure:**
```python
# Service layer test
def test_create_todo_with_valid_data():
    # Arrange
    mock_repository = Mock()
    service = TodoService(repository=mock_repository)
    todo_data = {"title": "Test", "description": "Test todo"}

    # Act
    result = service.create_todo(todo_data)

    # Assert
    mock_repository.create.assert_called_once()
    assert result.title == "Test"
```

### Integration Tests

**What to test:**
- API endpoints (full request/response cycle)
- Database operations (with test database)
- Multiple layers working together

**Characteristics:**
- Slower (10-100ms per test)
- Use test database
- Test real integrations
- Clean up between tests

**Example test structure:**
```python
# API endpoint test
def test_create_todo_endpoint(client, db_session):
    # Arrange
    payload = {"title": "Test Todo", "description": "Test"}

    # Act
    response = client.post("/api/todos", json=payload)

    # Assert
    assert response.status_code == 201
    assert response.json()["title"] == "Test Todo"

    # Verify database
    todo = db_session.query(Todo).filter_by(title="Test Todo").first()
    assert todo is not None
```

### Test Database

**Setup:**
- Separate test database
- Reset between test runs
- Seed with fixtures as needed
- Use transactions for isolation (rollback after each test)

**Fixtures:**
- Reusable test data
- Factory pattern for generating test objects
- Maintain fixtures in `tests/fixtures/`

## Scalability and Maintainability

### Stateless Design

**Requirements:**
- No in-memory session state
- No server-specific data
- Can scale horizontally (add more instances)
- Load balancer can route to any instance

**State storage:**
- Database for persistent state
- Cache (Redis) for temporary state
- Client for UI state

### Caching Strategy

**What to cache:**
- Expensive database queries
- External API responses
- Computed values (statistics)

**Cache invalidation:**
- Time-based expiration (TTL)
- Event-based invalidation (on update/delete)
- Cache-aside pattern (read-through)

**Cache layers:**
- Application cache (in-memory, for single instance)
- Distributed cache (Redis, for multiple instances)
- Database query cache (built-in)

### Database Connection Pooling

**Configuration:**
- Pool size based on expected load
- Minimum pool size for baseline connections
- Maximum pool size to prevent resource exhaustion
- Connection timeout for slow queries
- Pool timeout for waiting clients

**Recommended settings (development):**
```
pool_size: 5
max_overflow: 10
pool_timeout: 30
pool_recycle: 3600
```

**Recommended settings (production):**
```
pool_size: 20
max_overflow: 40
pool_timeout: 30
pool_recycle: 3600
```

### Graceful Degradation

**Handle failures gracefully:**
- Return cached data if database unavailable
- Queue write operations if service down
- Return partial results if some data unavailable
- Log errors and alert monitoring

### API Rate Limiting

**Protection against abuse:**
- Limit requests per IP/user
- Different limits for different endpoints
- Return 429 (Too Many Requests) when exceeded
- Include rate limit headers in response

**Example headers:**
```
X-RateLimit-Limit: 100
X-RateLimit-Remaining: 95
X-RateLimit-Reset: 1735654800
```

## Common Backend Anti-Patterns

### 1. God Service

**Problem:**
```python
# BAD: Service handles everything
class TodoService:
    def create_todo(...)
    def update_todo(...)
    def delete_todo(...)
    def send_email_notification(...)
    def generate_report(...)
    def export_to_csv(...)
    def import_from_csv(...)
    # 50+ methods...
```

**Solution:**
```python
# GOOD: Separate concerns
class TodoService:
    def create_todo(...)
    def update_todo(...)
    def delete_todo(...)

class NotificationService:
    def send_email(...)

class ReportService:
    def generate_report(...)

class ImportExportService:
    def export_to_csv(...)
    def import_from_csv(...)
```

### 2. Business Logic in API Layer

**Problem:**
```python
# BAD: Business logic in route handler
@router.post("/todos")
def create_todo(todo_data):
    # Validation
    if not todo_data.title or len(todo_data.title) > 200:
        raise HTTPException(400, "Invalid title")

    # Business logic in API layer!
    if todo_data.status == "completed" and not todo_data.completed_at:
        todo_data.completed_at = datetime.now()

    # Database operation
    todo = Todo(**todo_data.dict())
    db.add(todo)
    db.commit()
    return todo
```

**Solution:**
```python
# GOOD: Business logic in service layer
@router.post("/todos")
def create_todo(todo_data: TodoCreate, service: TodoService = Depends()):
    return service.create_todo(todo_data)

# Service layer
class TodoService:
    def create_todo(self, todo_data):
        # Business logic here
        if todo_data.status == "completed":
            todo_data.completed_at = datetime.now()

        return self.repository.create(todo_data)
```

### 3. Direct Database Access in Service Layer

**Problem:**
```python
# BAD: Service directly queries database
class TodoService:
    def __init__(self, db_session):
        self.db = db_session

    def get_todos(self, status):
        # Direct database query in service
        return self.db.query(Todo).filter_by(status=status).all()
```

**Solution:**
```python
# GOOD: Service uses repository
class TodoService:
    def __init__(self, repository: TodoRepository):
        self.repository = repository

    def get_todos(self, status):
        return self.repository.find_by_status(status)

class TodoRepository:
    def find_by_status(self, status):
        return self.db.query(Todo).filter_by(status=status).all()
```

### 4. Exposing Database Models Directly

**Problem:**
```python
# BAD: Return SQLAlchemy model in API response
@router.get("/todos/{id}")
def get_todo(id: int):
    todo = db.query(Todo).get(id)  # Database model
    return todo  # Exposes database structure!
```

**Solution:**
```python
# GOOD: Use response schema
@router.get("/todos/{id}", response_model=TodoResponse)
def get_todo(id: int, service: TodoService = Depends()):
    todo = service.get_todo_by_id(id)
    return TodoResponse.from_orm(todo)  # Serialize via schema
```

### 5. No Error Handling

**Problem:**
```python
# BAD: Let exceptions bubble up
@router.get("/todos/{id}")
def get_todo(id: int):
    todo = db.query(Todo).get(id)
    return todo.title  # NoneType error if not found!
```

**Solution:**
```python
# GOOD: Handle errors explicitly
@router.get("/todos/{id}")
def get_todo(id: int, service: TodoService = Depends()):
    todo = service.get_todo_by_id(id)
    if not todo:
        raise HTTPException(404, "Todo not found")
    return todo
```

### 6. Missing Input Validation

**Problem:**
```python
# BAD: No validation
@router.post("/todos")
def create_todo(title: str, description: str):
    todo = Todo(title=title, description=description)
    db.add(todo)
    db.commit()
    return todo
```

**Solution:**
```python
# GOOD: Schema validation
@router.post("/todos")
def create_todo(todo_data: TodoCreate):
    # Pydantic validates automatically
    return service.create_todo(todo_data)

# Schema
class TodoCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=2000)
    status: TodoStatus = TodoStatus.PENDING
```

### 7. N+1 Query Problem

**Problem:**
```python
# BAD: N+1 queries
def get_todos_with_counts():
    todos = db.query(Todo).all()  # 1 query
    for todo in todos:
        todo.comment_count = db.query(Comment).filter_by(todo_id=todo.id).count()  # N queries
    return todos
```

**Solution:**
```python
# GOOD: Single query with join
def get_todos_with_counts():
    return (
        db.query(Todo, func.count(Comment.id).label('comment_count'))
        .outerjoin(Comment)
        .group_by(Todo.id)
        .all()
    )
```

### 8. Hardcoded Configuration

**Problem:**
```python
# BAD: Hardcoded values
DATABASE_URL = "postgresql://user:pass@localhost:5432/todos"
SECRET_KEY = "my-secret-key"
API_URL = "http://localhost:8000"
```

**Solution:**
```python
# GOOD: Environment-based configuration
from app.core.config import settings

DATABASE_URL = settings.database_url
SECRET_KEY = settings.secret_key
API_URL = settings.api_url
```

### 9. Fat Models

**Problem:**
```python
# BAD: Model with business logic
class Todo(Base):
    # ... fields ...

    def send_notification(self):
        # Sending emails from model!
        pass

    def generate_pdf(self):
        # PDF generation in model!
        pass

    def sync_to_external_service(self):
        # External API calls from model!
        pass
```

**Solution:**
```python
# GOOD: Thin models, business logic in services
class Todo(Base):
    # ... fields only ...
    pass

class TodoService:
    def create_todo(self, todo_data):
        todo = self.repository.create(todo_data)
        self.notification_service.send_todo_created(todo)
        return todo
```

### 10. Mixing Sync and Async

**Problem:**
```python
# BAD: Blocking I/O in async function
async def create_todo(todo_data):
    todo = await service.create_todo(todo_data)  # Async
    send_email(todo)  # Blocking I/O! Blocks event loop
    return todo
```

**Solution:**
```python
# GOOD: All async or all sync
async def create_todo(todo_data):
    todo = await service.create_todo(todo_data)
    await send_email_async(todo)  # Non-blocking
    return todo

# OR: Use background tasks for side effects
async def create_todo(todo_data, background_tasks: BackgroundTasks):
    todo = await service.create_todo(todo_data)
    background_tasks.add_task(send_email, todo)
    return todo
```

## Explicit Non-Goals

**This skill does NOT:**
- Define specific frameworks or libraries (FastAPI, Flask, Django)
- Cover infrastructure setup (Docker, Kubernetes, CI/CD)
- Define database schema or migrations in detail
- Cover frontend-backend communication protocols (GraphQL, gRPC, WebSocket)
- Define deployment strategies or DevOps practices
- Cover security implementation details (encryption, hashing, tokens)
- Define monitoring or observability tools (Prometheus, Grafana, Sentry)
- Cover advanced patterns (CQRS, Event Sourcing, Microservices)

**Focus ONLY on:**
- Backend architecture and module organization
- API design conventions
- Layer responsibilities and separation
- Data access patterns
- Error handling and logging strategies
- Scalability and maintainability guidelines
- Common anti-patterns to avoid

## Architecture Decision Checklist

### Before Adding New Endpoint
- [ ] RESTful endpoint design (correct HTTP method, URL)
- [ ] Request validation schema defined
- [ ] Response schema defined
- [ ] Error responses documented
- [ ] Service layer method exists
- [ ] Repository method exists (if database access needed)
- [ ] Integration test written

### Before Adding Business Logic
- [ ] Belongs in service layer (not API or repository)
- [ ] Single responsibility (focused function)
- [ ] Dependencies injected (not hardcoded)
- [ ] Error handling implemented
- [ ] Unit test written
- [ ] Logging added for important operations

### Before Database Changes
- [ ] Migration created
- [ ] Migration tested locally
- [ ] Rollback tested
- [ ] Indexes added for queried fields
- [ ] Foreign keys defined for relationships
- [ ] Repository methods updated

### Before Production Deployment
- [ ] All tests passing
- [ ] Error handling comprehensive
- [ ] Logging configured correctly
- [ ] Configuration externalized (no hardcoded values)
- [ ] Database migrations applied
- [ ] API documentation updated
- [ ] Performance tested (no N+1 queries)
- [ ] Security reviewed (input validation, no SQL injection)

## Skill Authority

This skill defines the authoritative backend architecture for the Todo application. All backend code must comply with these architectural principles.

**Version**: 1.0.0
**Created**: 2025-12-31
**Target**: Clean, scalable, maintainable backend following layered architecture principles
