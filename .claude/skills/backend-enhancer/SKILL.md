---
name: backend-enhancer
description: Use this skill when implementing backend services and API endpoints, setting up middleware layers, designing error handling strategies, or ensuring backend code maintainability. Apply during code reviews to validate service patterns, when refactoring for better modularity, and when establishing backend coding standards for teams.
---

# Backend Enhancer Skill

## Purpose

Establish practical, reusable backend patterns for service composition, middleware usage, error handling, and database transactions that enable scalable API development through clean code practices, proper separation of concerns, and maintainable architecture.

**Note:** This skill complements existing backend skills:
- **Backend Architecture Skill** → High-level structure (layered architecture)
- **API CRUD Skill** → RESTful conventions and patterns
- **Backend-Enhancer Skill** → Practical implementation patterns (THIS skill)

---

## Core Principles

### 1. Thin Controllers, Fat Services
- **Controllers handle HTTP** - Request parsing, response formatting, HTTP status codes
- **Services contain business logic** - All domain logic lives in services
- **Keep controllers under 50 lines** - If longer, extract to service methods
- **One responsibility per endpoint** - Create, read, update, or delete, not multiple

### 2. Dependency Injection Over Globals
- **Inject dependencies** - Pass db, cache, logger to services
- **No global state** - Avoid module-level singletons
- **Explicit dependencies** - Make dependencies visible in constructors
- **Easy to test** - Mock dependencies in unit tests

### 3. Fail Fast with Clear Errors
- **Validate early** - Check inputs at the boundary (controller/middleware)
- **Use custom exceptions** - Create domain-specific error classes
- **Provide context** - Error messages should help debugging
- **Log appropriately** - Errors at ERROR level, validation at WARNING

### 4. Idempotent Operations
- **Use idempotency keys** for mutations (create, update, delete)
- **Safe to retry** - Handle duplicate requests gracefully
- **Return same result** for same input
- **Track processing state** - Mark operations as started/completed

---

## Service Patterns

### 1. Service Layer Organization

**Base Service Pattern:**
```python
# services/base_service.py
from abc import ABC
from typing import Generic, TypeVar, Type, Optional
from sqlalchemy.orm import Session

T = TypeVar('T')

class BaseService(ABC, Generic[T]):
    """Base service with common CRUD operations"""

    def __init__(self, db: Session, model: Type[T]):
        self.db = db
        self.model = model

    def get_by_id(self, id: int) -> Optional[T]:
        """Get entity by ID"""
        return self.db.query(self.model).filter(self.model.id == id).first()

    def get_all(self, skip: int = 0, limit: int = 100) -> list[T]:
        """Get all entities with pagination"""
        return self.db.query(self.model).offset(skip).limit(limit).all()

    def create(self, data: dict) -> T:
        """Create new entity"""
        entity = self.model(**data)
        self.db.add(entity)
        self.db.commit()
        self.db.refresh(entity)
        return entity

    def update(self, id: int, data: dict) -> Optional[T]:
        """Update existing entity"""
        entity = self.get_by_id(id)
        if not entity:
            return None

        for key, value in data.items():
            setattr(entity, key, value)

        self.db.commit()
        self.db.refresh(entity)
        return entity

    def delete(self, id: int) -> bool:
        """Delete entity"""
        entity = self.get_by_id(id)
        if not entity:
            return False

        self.db.delete(entity)
        self.db.commit()
        return True
```

**Domain Service Pattern:**
```python
# services/todo_service.py
from typing import Optional, List
from sqlalchemy.orm import Session
from models.todo import Todo
from models.user import User
from services.base_service import BaseService
from exceptions import NotFoundError, ForbiddenError

class TodoService(BaseService[Todo]):
    """Business logic for todo operations"""

    def __init__(self, db: Session):
        super().__init__(db, Todo)

    def get_user_todos(
        self,
        user_id: int,
        filter_status: Optional[str] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Todo]:
        """Get todos for specific user with optional filtering"""
        query = self.db.query(Todo).filter(Todo.user_id == user_id)

        if filter_status:
            if filter_status == 'completed':
                query = query.filter(Todo.completed == True)
            elif filter_status == 'active':
                query = query.filter(Todo.completed == False)

        return query.offset(skip).limit(limit).all()

    def create_todo(self, user_id: int, data: dict) -> Todo:
        """Create todo for user"""
        todo_data = {
            **data,
            'user_id': user_id,
            'completed': False,
        }
        return self.create(todo_data)

    def update_todo(self, todo_id: int, user_id: int, data: dict) -> Todo:
        """Update todo with authorization check"""
        todo = self.get_by_id(todo_id)

        if not todo:
            raise NotFoundError(f"Todo {todo_id} not found")

        if todo.user_id != user_id:
            raise ForbiddenError("You don't have permission to update this todo")

        # Update only allowed fields
        allowed_fields = {'title', 'description', 'completed', 'due_date'}
        update_data = {k: v for k, v in data.items() if k in allowed_fields}

        return self.update(todo_id, update_data)

    def complete_todo(self, todo_id: int, user_id: int) -> Todo:
        """Mark todo as completed"""
        return self.update_todo(todo_id, user_id, {'completed': True})

    def delete_todo(self, todo_id: int, user_id: int) -> bool:
        """Delete todo with authorization check"""
        todo = self.get_by_id(todo_id)

        if not todo:
            raise NotFoundError(f"Todo {todo_id} not found")

        if todo.user_id != user_id:
            raise ForbiddenError("You don't have permission to delete this todo")

        return self.delete(todo_id)
```

### 2. Service Composition

**Composing Multiple Services:**
```python
# services/notification_service.py
class NotificationService:
    def __init__(self, db: Session, email_service, push_service):
        self.db = db
        self.email_service = email_service
        self.push_service = push_service

    def notify_todo_assigned(self, todo: Todo, assignee: User):
        """Send notifications when todo is assigned"""
        # Send email
        self.email_service.send(
            to=assignee.email,
            subject=f"Todo assigned: {todo.title}",
            template="todo_assigned",
            context={'todo': todo, 'assignee': assignee}
        )

        # Send push notification
        self.push_service.send(
            user_id=assignee.id,
            title="New Todo Assigned",
            body=f"You've been assigned: {todo.title}",
        )

# Usage in API
@app.post("/todos/{todo_id}/assign")
async def assign_todo(
    todo_id: int,
    assignee_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # Multiple services working together
    todo_service = TodoService(db)
    user_service = UserService(db)
    notification_service = NotificationService(
        db,
        email_service=EmailService(),
        push_service=PushService()
    )

    todo = todo_service.get_by_id(todo_id)
    assignee = user_service.get_by_id(assignee_id)

    # Update todo
    todo.assignee_id = assignee_id
    db.commit()

    # Send notifications
    notification_service.notify_todo_assigned(todo, assignee)

    return {"success": True, "todo": todo}
```

### 3. Repository Pattern (Optional Enhancement)

**When to Use:**
- Complex queries need to be reusable
- Want to abstract database implementation
- Testing with mock repositories

**Pattern:**
```python
# repositories/todo_repository.py
from typing import List, Optional
from sqlalchemy.orm import Session
from models.todo import Todo

class TodoRepository:
    """Data access layer for todos"""

    def __init__(self, db: Session):
        self.db = db

    def find_by_id(self, todo_id: int) -> Optional[Todo]:
        """Find todo by ID"""
        return self.db.query(Todo).filter(Todo.id == todo_id).first()

    def find_by_user(
        self,
        user_id: int,
        completed: Optional[bool] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Todo]:
        """Find todos by user with optional filters"""
        query = self.db.query(Todo).filter(Todo.user_id == user_id)

        if completed is not None:
            query = query.filter(Todo.completed == completed)

        return query.offset(skip).limit(limit).all()

    def find_overdue(self) -> List[Todo]:
        """Find all overdue todos"""
        from datetime import datetime
        return (
            self.db.query(Todo)
            .filter(Todo.completed == False)
            .filter(Todo.due_date < datetime.utcnow())
            .all()
        )

    def save(self, todo: Todo) -> Todo:
        """Save (create or update) todo"""
        self.db.add(todo)
        self.db.commit()
        self.db.refresh(todo)
        return todo

    def delete(self, todo: Todo) -> None:
        """Delete todo"""
        self.db.delete(todo)
        self.db.commit()

# Usage in service
class TodoService:
    def __init__(self, todo_repo: TodoRepository):
        self.repo = todo_repo

    def get_overdue_todos(self) -> List[Todo]:
        return self.repo.find_overdue()
```

---

## Controller Patterns

### 1. Thin Controllers

**Principle:** Controllers should only handle HTTP-specific concerns.

**Good Controller (Thin):**
```python
# api/todos.py
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from schemas.todo import TodoCreate, TodoUpdate, TodoResponse
from services.todo_service import TodoService
from api.dependencies import get_db, get_current_user
from models.user import User

router = APIRouter(prefix="/todos", tags=["todos"])

@router.post("/", response_model=TodoResponse, status_code=status.HTTP_201_CREATED)
async def create_todo(
    todo_data: TodoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Create a new todo"""
    service = TodoService(db)
    todo = service.create_todo(current_user.id, todo_data.dict())
    return todo

@router.get("/", response_model=list[TodoResponse])
async def get_todos(
    filter_status: Optional[str] = None,
    skip: int = 0,
    limit: int = 100,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Get user's todos with optional filtering"""
    service = TodoService(db)
    todos = service.get_user_todos(
        current_user.id,
        filter_status=filter_status,
        skip=skip,
        limit=limit
    )
    return todos

@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: int,
    todo_data: TodoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Update a todo"""
    service = TodoService(db)
    todo = service.update_todo(todo_id, current_user.id, todo_data.dict(exclude_unset=True))
    return todo

@router.delete("/{todo_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_todo(
    todo_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    """Delete a todo"""
    service = TodoService(db)
    service.delete_todo(todo_id, current_user.id)
    return None
```

**Bad Controller (Fat):**
```python
# DON'T DO THIS
@router.post("/")
async def create_todo(todo_data: TodoCreate, db: Session = Depends(get_db)):
    # Too much logic in controller!

    # Validation logic (should be in schema or middleware)
    if not todo_data.title or len(todo_data.title) < 3:
        raise HTTPException(status_code=400, detail="Title too short")

    # Business logic (should be in service)
    if len(db.query(Todo).filter(Todo.user_id == user_id).all()) > 100:
        raise HTTPException(status_code=400, detail="Too many todos")

    # Database operations (should be in service/repository)
    todo = Todo(**todo_data.dict())
    db.add(todo)
    db.commit()

    # Notification logic (should be in service)
    send_email(user.email, "Todo created", f"Created: {todo.title}")

    # Analytics logic (should be in service)
    track_event("todo_created", user_id, {"title_length": len(todo.title)})

    return todo
```

### 2. Dependency Injection

**FastAPI Dependencies:**
```python
# api/dependencies.py
from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
from sqlalchemy.orm import Session
from database import SessionLocal
from services.auth_service import AuthService
from models.user import User

# Database session
def get_db():
    """Dependency for database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Authentication
security = HTTPBearer()

def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db)
) -> User:
    """Dependency for authenticated user"""
    auth_service = AuthService(db)
    user = auth_service.verify_token(credentials.credentials)

    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )

    return user

# Service factory
def get_todo_service(db: Session = Depends(get_db)) -> TodoService:
    """Dependency for TodoService"""
    return TodoService(db)

# Usage
@router.get("/")
async def get_todos(
    service: TodoService = Depends(get_todo_service),
    current_user: User = Depends(get_current_user),
):
    return service.get_user_todos(current_user.id)
```

---

## Middleware Patterns

### 1. Request Logging Middleware

**Pattern:**
```python
# middleware/logging_middleware.py
import time
import logging
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

logger = logging.getLogger(__name__)

class RequestLoggingMiddleware(BaseHTTPMiddleware):
    """Log all incoming requests and responses"""

    async def dispatch(self, request: Request, call_next):
        # Generate request ID
        request_id = str(uuid.uuid4())
        request.state.request_id = request_id

        # Log request
        logger.info(
            f"Request started",
            extra={
                'request_id': request_id,
                'method': request.method,
                'url': str(request.url),
                'client_host': request.client.host,
            }
        )

        start_time = time.time()

        # Process request
        response = await call_next(request)

        # Calculate duration
        duration = time.time() - start_time

        # Log response
        logger.info(
            f"Request completed",
            extra={
                'request_id': request_id,
                'status_code': response.status_code,
                'duration_ms': int(duration * 1000),
            }
        )

        # Add request ID to response headers
        response.headers['X-Request-ID'] = request_id

        return response

# Register middleware
app.add_middleware(RequestLoggingMiddleware)
```

### 2. Error Handling Middleware

**Pattern:**
```python
# middleware/error_handler.py
from fastapi import Request, status
from fastapi.responses import JSONResponse
from exceptions import (
    NotFoundError,
    ForbiddenError,
    ValidationError,
    UnauthorizedError
)
import logging

logger = logging.getLogger(__name__)

async def error_handler_middleware(request: Request, call_next):
    """Global error handler"""
    try:
        response = await call_next(request)
        return response

    except NotFoundError as e:
        logger.warning(f"Not found: {e}", extra={'request_id': request.state.request_id})
        return JSONResponse(
            status_code=status.HTTP_404_NOT_FOUND,
            content={
                'error': 'not_found',
                'message': str(e),
                'request_id': request.state.request_id,
            }
        )

    except ForbiddenError as e:
        logger.warning(f"Forbidden: {e}", extra={'request_id': request.state.request_id})
        return JSONResponse(
            status_code=status.HTTP_403_FORBIDDEN,
            content={
                'error': 'forbidden',
                'message': str(e),
                'request_id': request.state.request_id,
            }
        )

    except UnauthorizedError as e:
        logger.warning(f"Unauthorized: {e}")
        return JSONResponse(
            status_code=status.HTTP_401_UNAUTHORIZED,
            content={
                'error': 'unauthorized',
                'message': str(e),
            }
        )

    except ValidationError as e:
        logger.warning(f"Validation error: {e}")
        return JSONResponse(
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            content={
                'error': 'validation_error',
                'message': str(e),
                'details': e.details if hasattr(e, 'details') else None,
            }
        )

    except Exception as e:
        logger.error(
            f"Unhandled exception: {e}",
            exc_info=True,
            extra={'request_id': request.state.request_id}
        )
        return JSONResponse(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            content={
                'error': 'internal_server_error',
                'message': 'An unexpected error occurred',
                'request_id': request.state.request_id,
            }
        )

app.middleware("http")(error_handler_middleware)
```

### 3. Rate Limiting Middleware

**Pattern:**
```python
# middleware/rate_limiter.py
from fastapi import Request, HTTPException, status
from starlette.middleware.base import BaseHTTPMiddleware
import time
from collections import defaultdict
from threading import Lock

class RateLimiterMiddleware(BaseHTTPMiddleware):
    """Simple in-memory rate limiter"""

    def __init__(self, app, requests_per_minute: int = 60):
        super().__init__(app)
        self.requests_per_minute = requests_per_minute
        self.requests = defaultdict(list)
        self.lock = Lock()

    async def dispatch(self, request: Request, call_next):
        # Get client IP
        client_ip = request.client.host

        # Get current time
        now = time.time()

        with self.lock:
            # Remove old requests (older than 1 minute)
            self.requests[client_ip] = [
                req_time for req_time in self.requests[client_ip]
                if now - req_time < 60
            ]

            # Check rate limit
            if len(self.requests[client_ip]) >= self.requests_per_minute:
                raise HTTPException(
                    status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                    detail=f"Rate limit exceeded. Max {self.requests_per_minute} requests per minute."
                )

            # Add current request
            self.requests[client_ip].append(now)

        # Process request
        response = await call_next(request)

        # Add rate limit headers
        response.headers['X-RateLimit-Limit'] = str(self.requests_per_minute)
        response.headers['X-RateLimit-Remaining'] = str(
            self.requests_per_minute - len(self.requests[client_ip])
        )

        return response

# Register middleware
app.add_middleware(RateLimiterMiddleware, requests_per_minute=100)
```

### 4. Request Validation Middleware

**Pattern:**
```python
# middleware/request_validator.py
from fastapi import Request, HTTPException, status
import re

async def request_validator_middleware(request: Request, call_next):
    """Validate request headers and body"""

    # Validate Content-Type for POST/PUT
    if request.method in ['POST', 'PUT', 'PATCH']:
        content_type = request.headers.get('content-type', '')
        if not content_type.startswith('application/json'):
            raise HTTPException(
                status_code=status.HTTP_415_UNSUPPORTED_MEDIA_TYPE,
                detail="Content-Type must be application/json"
            )

    # Validate request body size (max 1MB)
    content_length = request.headers.get('content-length')
    if content_length and int(content_length) > 1_000_000:
        raise HTTPException(
            status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
            detail="Request body too large (max 1MB)"
        )

    response = await call_next(request)
    return response

app.middleware("http")(request_validator_middleware)
```

---

## Error Handling

### 1. Custom Exception Classes

**Pattern:**
```python
# exceptions.py
class AppException(Exception):
    """Base exception for application errors"""

    def __init__(self, message: str, details: dict = None):
        self.message = message
        self.details = details or {}
        super().__init__(self.message)

class NotFoundError(AppException):
    """Resource not found"""
    pass

class ForbiddenError(AppException):
    """User doesn't have permission"""
    pass

class UnauthorizedError(AppException):
    """User is not authenticated"""
    pass

class ValidationError(AppException):
    """Input validation failed"""
    pass

class ConflictError(AppException):
    """Resource already exists"""
    pass

class ExternalServiceError(AppException):
    """External service call failed"""
    pass

# Usage in service
def get_todo(self, todo_id: int, user_id: int) -> Todo:
    todo = self.db.query(Todo).filter(Todo.id == todo_id).first()

    if not todo:
        raise NotFoundError(f"Todo {todo_id} not found")

    if todo.user_id != user_id:
        raise ForbiddenError("You don't have permission to access this todo")

    return todo
```

### 2. Standardized Response Format

**Success Response:**
```python
# utils/responses.py
from typing import Any, Optional
from pydantic import BaseModel

class SuccessResponse(BaseModel):
    """Standard success response"""
    success: bool = True
    data: Any
    message: Optional[str] = None

class PaginatedResponse(BaseModel):
    """Paginated response"""
    success: bool = True
    data: list
    pagination: dict  # {page, limit, total, pages}

class ErrorResponse(BaseModel):
    """Standard error response"""
    success: bool = False
    error: str
    message: str
    details: Optional[dict] = None
    request_id: Optional[str] = None

# Usage
@router.get("/todos")
async def get_todos(skip: int = 0, limit: int = 20):
    todos = todo_service.get_all(skip, limit)
    total = todo_service.count()

    return PaginatedResponse(
        data=todos,
        pagination={
            'skip': skip,
            'limit': limit,
            'total': total,
            'pages': (total + limit - 1) // limit,
        }
    )
```

### 3. Input Validation

**Pydantic Schemas:**
```python
# schemas/todo.py
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime

class TodoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    due_date: Optional[datetime] = None

    @validator('title')
    def title_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Title cannot be empty or whitespace')
        return v.strip()

    @validator('due_date')
    def due_date_in_future(cls, v):
        if v and v < datetime.utcnow():
            raise ValueError('Due date must be in the future')
        return v

class TodoCreate(TodoBase):
    pass

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=1000)
    completed: Optional[bool] = None
    due_date: Optional[datetime] = None

class TodoResponse(TodoBase):
    id: int
    user_id: int
    completed: bool
    created_at: datetime
    updated_at: datetime

    class Config:
        orm_mode = True
```

---

## Database Transaction Patterns

### 1. Context Manager Pattern

**Pattern:**
```python
# utils/db_session.py
from contextlib import contextmanager
from database import SessionLocal

@contextmanager
def get_db_session():
    """Database session context manager"""
    db = SessionLocal()
    try:
        yield db
        db.commit()
    except Exception:
        db.rollback()
        raise
    finally:
        db.close()

# Usage
def update_multiple_todos(todo_ids: list[int], data: dict):
    with get_db_session() as db:
        for todo_id in todo_ids:
            todo = db.query(Todo).filter(Todo.id == todo_id).first()
            if todo:
                for key, value in data.items():
                    setattr(todo, key, value)
        # Automatic commit on success, rollback on exception
```

### 2. Explicit Transaction Management

**Pattern:**
```python
# services/bulk_service.py
from sqlalchemy.orm import Session

class BulkTodoService:
    def __init__(self, db: Session):
        self.db = db

    def bulk_complete_todos(self, todo_ids: list[int], user_id: int) -> int:
        """Complete multiple todos in a transaction"""
        try:
            # Start transaction (implicit with session)
            completed_count = 0

            for todo_id in todo_ids:
                todo = self.db.query(Todo).filter(
                    Todo.id == todo_id,
                    Todo.user_id == user_id
                ).first()

                if todo and not todo.completed:
                    todo.completed = True
                    completed_count += 1

            # Commit transaction
            self.db.commit()

            return completed_count

        except Exception as e:
            # Rollback on error
            self.db.rollback()
            raise e
```

### 3. Nested Transactions (Savepoints)

**Pattern:**
```python
def complex_operation(db: Session):
    """Operation with nested transactions"""

    # Outer transaction (main operation)
    todo = Todo(title="Main Todo")
    db.add(todo)

    # Create savepoint for risky operation
    savepoint = db.begin_nested()

    try:
        # Risky operation
        risky_todo = Todo(title="Risky Todo")
        db.add(risky_todo)

        # Simulate potential failure
        if should_fail():
            raise ValueError("Risky operation failed")

        # Commit savepoint
        savepoint.commit()

    except Exception:
        # Rollback to savepoint (main todo still exists)
        savepoint.rollback()
        logger.warning("Risky operation failed, but continuing...")

    # Commit main transaction
    db.commit()
```

---

## Background Jobs and Async Tasks

### 1. Celery Task Pattern

**Pattern:**
```python
# tasks/email_tasks.py
from celery import Celery
from services.email_service import EmailService

celery_app = Celery('tasks', broker='redis://localhost:6379/0')

@celery_app.task(bind=True, max_retries=3)
def send_todo_reminder_email(self, todo_id: int):
    """Send reminder email for todo (async task)"""
    try:
        with get_db_session() as db:
            todo = db.query(Todo).filter(Todo.id == todo_id).first()

            if not todo or todo.completed:
                return  # Skip if todo doesn't exist or is completed

            user = db.query(User).filter(User.id == todo.user_id).first()

            email_service = EmailService()
            email_service.send(
                to=user.email,
                subject=f"Reminder: {todo.title}",
                template="todo_reminder",
                context={'todo': todo, 'user': user}
            )

    except Exception as exc:
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)

# Usage in API
@router.post("/todos/{todo_id}/remind")
async def send_reminder(todo_id: int):
    # Queue async task
    send_todo_reminder_email.delay(todo_id)
    return {"message": "Reminder scheduled"}
```

### 2. Background Task Pattern (FastAPI)

**Pattern:**
```python
# For lightweight tasks that don't need Celery
from fastapi import BackgroundTasks

def log_todo_creation(todo_id: int, user_id: int):
    """Background task to log todo creation"""
    logger.info(f"Todo {todo_id} created by user {user_id}")

    # Track analytics
    analytics.track('todo_created', user_id, {'todo_id': todo_id})

@router.post("/todos")
async def create_todo(
    todo_data: TodoCreate,
    background_tasks: BackgroundTasks,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    service = TodoService(db)
    todo = service.create_todo(current_user.id, todo_data.dict())

    # Add background task (non-blocking)
    background_tasks.add_task(log_todo_creation, todo.id, current_user.id)

    return todo
```

---

## Common Anti-Patterns

### 1. **Fat Controllers (Business Logic in Controllers)**
**Problem:** Controllers contain business logic instead of services
**Solution:** Move all business logic to service layer
```python
# BAD: Business logic in controller
@router.post("/todos")
async def create_todo(todo_data: TodoCreate, db: Session = Depends(get_db)):
    # Too much logic here!
    if len(todo_data.title) < 3:
        raise HTTPException(400, "Title too short")

    existing_count = db.query(Todo).filter(Todo.user_id == user_id).count()
    if existing_count > 100:
        raise HTTPException(400, "Too many todos")

    todo = Todo(**todo_data.dict())
    db.add(todo)
    db.commit()
    return todo

# GOOD: Delegate to service
@router.post("/todos")
async def create_todo(
    todo_data: TodoCreate,
    service: TodoService = Depends(get_todo_service),
    current_user: User = Depends(get_current_user),
):
    return service.create_todo(current_user.id, todo_data.dict())
```

### 2. **Global State and Singletons**
**Problem:** Using global database connections or service instances
**Solution:** Use dependency injection
```python
# BAD: Global state
db_connection = create_db_connection()  # Global!

@router.get("/todos")
async def get_todos():
    todos = db_connection.query(Todo).all()  # Tight coupling
    return todos

# GOOD: Dependency injection
@router.get("/todos")
async def get_todos(db: Session = Depends(get_db)):
    todos = db.query(Todo).all()
    return todos
```

### 3. **No Error Handling**
**Problem:** Let exceptions bubble up without context
**Solution:** Catch and handle with meaningful errors
```python
# BAD: No error handling
def get_todo(todo_id: int):
    return db.query(Todo).filter(Todo.id == todo_id).first()

# GOOD: Explicit error handling
def get_todo(todo_id: int):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()
    if not todo:
        raise NotFoundError(f"Todo {todo_id} not found")
    return todo
```

### 4. **Inconsistent Response Formats**
**Problem:** Different endpoints return different structures
**Solution:** Use standardized response models
```python
# BAD: Inconsistent formats
@router.get("/todos/{id}")
async def get_todo(id: int):
    return {"todo": todo}  # Wrapped in "todo"

@router.get("/todos")
async def get_todos():
    return todos  # Not wrapped!

# GOOD: Consistent format
@router.get("/todos/{id}")
async def get_todo(id: int):
    return SuccessResponse(data=todo)

@router.get("/todos")
async def get_todos():
    return SuccessResponse(data=todos)
```

### 5. **N+1 Query Problem**
**Problem:** Making separate queries in a loop
**Solution:** Use eager loading or batch queries
```python
# BAD: N+1 queries
todos = db.query(Todo).all()
for todo in todos:
    user = db.query(User).filter(User.id == todo.user_id).first()  # N queries!
    todo.user = user

# GOOD: Eager loading
from sqlalchemy.orm import joinedload

todos = db.query(Todo).options(joinedload(Todo.user)).all()  # 1 query
```

### 6. **No Input Validation**
**Problem:** Trusting user input without validation
**Solution:** Use Pydantic schemas for validation
```python
# BAD: No validation
@router.post("/todos")
async def create_todo(request: Request):
    data = await request.json()  # Raw dict, no validation!
    todo = Todo(**data)
    return todo

# GOOD: Pydantic validation
@router.post("/todos")
async def create_todo(todo_data: TodoCreate):  # Validated by Pydantic
    return service.create_todo(todo_data.dict())
```

### 7. **Leaking Database Sessions**
**Problem:** Not closing database connections
**Solution:** Use context managers or FastAPI dependencies
```python
# BAD: Session leak
def get_todos():
    db = SessionLocal()
    todos = db.query(Todo).all()
    return todos  # Session never closed!

# GOOD: Auto-close with dependency
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

@router.get("/todos")
async def get_todos(db: Session = Depends(get_db)):
    return db.query(Todo).all()
```

### 8. **Hardcoded Configuration**
**Problem:** Hardcoded URLs, credentials, settings
**Solution:** Use environment variables and config files
```python
# BAD: Hardcoded
DATABASE_URL = "postgresql://user:pass@localhost/db"  # Hardcoded!

# GOOD: Environment variables
from pydantic import BaseSettings

class Settings(BaseSettings):
    database_url: str
    secret_key: str
    environment: str

    class Config:
        env_file = ".env"

settings = Settings()
```

### 9. **No Request Timeouts**
**Problem:** External API calls hang forever
**Solution:** Set timeouts for all external calls
```python
# BAD: No timeout
response = requests.get("https://api.example.com/data")

# GOOD: With timeout
try:
    response = requests.get(
        "https://api.example.com/data",
        timeout=5  # 5 seconds
    )
except requests.Timeout:
    raise ExternalServiceError("API request timed out")
```

### 10. **Not Logging Errors**
**Problem:** Errors disappear without trace
**Solution:** Log all errors with context
```python
# BAD: Silent failure
try:
    risky_operation()
except Exception:
    pass  # Error disappears!

# GOOD: Log with context
try:
    risky_operation()
except Exception as e:
    logger.error(
        f"Risky operation failed: {e}",
        exc_info=True,
        extra={'user_id': user_id, 'operation': 'risky_operation'}
    )
    raise
```

---

## Explicit Non-Goals

This skill does NOT cover:

1. **Database Schema Design**
   - Table structures, relationships, migrations
   - Normalization, indexing strategies
   (Covered in Database-Design-Skill)

2. **High-Level Architecture**
   - Layered architecture, dependency flow
   - Directory structure, module organization
   (Covered in Backend-Architecture-Skill)

3. **RESTful API Conventions**
   - HTTP verbs, status codes, pagination
   - Resource naming, versioning
   (Covered in API-CRUD-Skill)

4. **Authentication Implementation**
   - JWT, password hashing, OAuth
   - Token management, refresh tokens
   (Covered in Authentication-Authorization-Skill)

5. **Deployment and Infrastructure**
   - Docker, Kubernetes, cloud platforms
   - CI/CD pipelines, blue-green deployment
   (Covered in Deployment-Strategy-Skill)

6. **Performance Optimization**
   - Caching strategies, query optimization
   - Connection pooling, load balancing
   (Consider creating Performance-Optimization-Skill if needed)

7. **API Documentation**
   - OpenAPI/Swagger generation
   - API documentation best practices
   (Use FastAPI's built-in docs)

---

## Skill Authority

- **Version:** 1.0.0
- **Created:** 2026-01-01
- **Target:** Full-stack Todo application (production-grade)
- **Scope:** Service patterns, controller design, middleware usage, error handling, database transactions, background jobs, anti-patterns
- **Audience:** Backend developers implementing APIs, Teams establishing backend standards, Code reviewers validating service patterns, Developers refactoring for maintainability
