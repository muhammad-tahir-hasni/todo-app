---
id: 007
title: Backend-Enhancer-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "backend", "python", "fastapi", "services", "middleware", "error-handling", "transactions"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/backend-enhancer/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Backend-Enhancer-Skill (19th skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Backend-Enhancer-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to ensure the backend codebase is modular, reusable, maintainable, and follows best practices.

Responsibilities:
- Define reusable service and function patterns
- Provide guidance on API endpoint structure and modular controllers
- Recommend middleware usage for logging, authentication, validation, and error handling
- Ensure proper error handling and standardized response formats
- Suggest patterns for database access and transaction management
- Identify backend anti-patterns affecting maintainability and scalability
- Guide integration with frontend, notifications, and analytics layers"

Requirements included:
- Service layer patterns (base service, domain service, repository)
- Controller patterns (thin controllers, dependency injection)
- Middleware patterns (logging, error handling, rate limiting, validation)
- Error handling (custom exceptions, standardized responses)
- Database transactions (context managers, explicit management, savepoints)
- Background jobs (Celery, FastAPI background tasks)
- Anti-patterns

## Response snapshot

Successfully created comprehensive Backend-Enhancer-Skill covering practical backend patterns for modular and maintainable APIs:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions
- 10 major sections with production-ready patterns
- Explicit non-goals defining boundaries and complementing existing skills
- Extensive code examples for Python/FastAPI

**Note on Relationship to Other Skills:**
This skill complements existing backend skills:
- Backend Architecture = High-level structure (layered architecture, directory organization)
- API CRUD = RESTful conventions (HTTP verbs, status codes, pagination)
- Backend-Enhancer = Practical implementation patterns (THIS skill)

**Key Sections:**

1. **Core Principles**
   - Thin Controllers, Fat Services: Controllers handle HTTP, services contain business logic, <50 lines per endpoint
   - Dependency Injection Over Globals: Inject db/cache/logger, no global state, explicit dependencies
   - Fail Fast with Clear Errors: Validate early, custom exceptions, provide context, log appropriately
   - Idempotent Operations: Use idempotency keys, safe to retry, track processing state

2. **Service Patterns (3 patterns)**

   a) **Base Service Pattern:**
      - Generic BaseService[T] with common CRUD operations
      - get_by_id, get_all (pagination), create, update, delete methods
      - Type-safe with generics

   b) **Domain Service Pattern:**
      - TodoService extends BaseService[Todo]
      - Business logic: get_user_todos (with filtering), create_todo, update_todo (with auth), complete_todo, delete_todo
      - Authorization checks (user owns todo)
      - Custom exceptions (NotFoundError, ForbiddenError)

   c) **Service Composition:**
      - NotificationService composes EmailService + PushService
      - Multiple services working together (TodoService + UserService + NotificationService)

   d) **Repository Pattern (Optional):**
      - When to use: Complex queries, abstract DB, testing with mocks
      - TodoRepository with find_by_id, find_by_user, find_overdue, save, delete
      - Service uses repository instead of direct DB access

3. **Controller Patterns**

   a) **Thin Controllers:**
      - Only HTTP concerns (request parsing, response formatting, status codes)
      - Delegate to services for all business logic
      - Example: 4 endpoints (create, get, update, delete) all <15 lines
      - **Bad example:** 50+ line controller with validation, business logic, DB ops, notifications, analytics

   b) **Dependency Injection:**
      - FastAPI dependencies: get_db, get_current_user, get_todo_service
      - Explicit dependency chain
      - Easy to test (mock dependencies)

4. **Middleware Patterns (4 patterns)**

   a) **Request Logging Middleware:**
      - Generate request_id (UUID)
      - Log request (method, URL, client) and response (status, duration)
      - Add X-Request-ID header to response

   b) **Error Handling Middleware:**
      - Catch custom exceptions (NotFoundError → 404, ForbiddenError → 403, etc.)
      - Log errors with request_id
      - Return standardized JSON error responses
      - Catch unhandled exceptions → 500 with generic message

   c) **Rate Limiting Middleware:**
      - In-memory rate limiter (requests per minute)
      - Track by client IP
      - Return 429 if limit exceeded
      - Add X-RateLimit-* headers

   d) **Request Validation Middleware:**
      - Validate Content-Type (POST/PUT must be application/json)
      - Validate body size (max 1MB)
      - Return 415 (unsupported media type) or 413 (entity too large)

5. **Error Handling**

   a) **Custom Exception Classes:**
      - Base AppException with message and details
      - Domain exceptions: NotFoundError, ForbiddenError, UnauthorizedError, ValidationError, ConflictError, ExternalServiceError
      - Usage in services with clear error messages

   b) **Standardized Response Format:**
      - SuccessResponse: {success, data, message}
      - PaginatedResponse: {success, data, pagination}
      - ErrorResponse: {success: false, error, message, details, request_id}

   c) **Input Validation:**
      - Pydantic schemas with Field validators
      - TodoCreate/TodoUpdate with min_length, max_length, custom validators
      - Example: title_not_empty, due_date_in_future validators

6. **Database Transaction Patterns (3 patterns)**

   a) **Context Manager Pattern:**
      - @contextmanager for get_db_session
      - Auto-commit on success, rollback on exception, always close
      - Usage: with get_db_session() as db: ...

   b) **Explicit Transaction Management:**
      - Try/except/commit/rollback pattern
      - BulkTodoService.bulk_complete_todos example
      - Manual transaction control

   c) **Nested Transactions (Savepoints):**
      - db.begin_nested() for risky operations
      - Rollback to savepoint on failure (main transaction continues)
      - Complex operations with partial failure handling

7. **Background Jobs and Async Tasks (2 patterns)**

   a) **Celery Task Pattern:**
      - @celery_app.task with max_retries
      - send_todo_reminder_email example
      - Exponential backoff retry logic
      - Usage: task.delay(todo_id) to queue

   b) **FastAPI Background Tasks:**
      - For lightweight tasks without Celery
      - log_todo_creation background task
      - background_tasks.add_task() in endpoint

8. **Common Anti-Patterns (10 total)**
   1. Fat Controllers (business logic in controllers) - Delegate to services
   2. Global State and Singletons (global DB connection) - Use dependency injection
   3. No Error Handling (let exceptions bubble) - Catch with meaningful errors
   4. Inconsistent Response Formats (different structures) - Standardize
   5. N+1 Query Problem (loop with queries) - Use eager loading (joinedload)
   6. No Input Validation (trust user input) - Pydantic schemas
   7. Leaking Database Sessions (not closing) - Context managers or dependencies
   8. Hardcoded Configuration (URLs, credentials) - Environment variables
   9. No Request Timeouts (external calls hang) - Set timeouts (5s)
   10. Not Logging Errors (silent failures) - Log with context

**Explicit Non-Goals:**
- Database Schema Design (Database-Design-Skill)
- High-Level Architecture (Backend-Architecture-Skill)
- RESTful API Conventions (API-CRUD-Skill)
- Authentication Implementation (Authentication-Authorization-Skill)
- Deployment and Infrastructure (Deployment-Strategy-Skill)
- Performance Optimization (consider separate skill)
- API Documentation (use FastAPI's built-in)

**Code Examples Provided:**
- Service Layer: BaseService[T] generic, TodoService with business logic, NotificationService composition, TodoRepository
- Controllers: Thin controller examples (create, get, update, delete), dependency injection
- Middleware: RequestLoggingMiddleware, ErrorHandlerMiddleware, RateLimiterMiddleware, RequestValidatorMiddleware
- Error Handling: Custom exception classes, standardized responses, Pydantic validation
- Transactions: Context manager, explicit management, nested transactions (savepoints)
- Background Jobs: Celery task with retry, FastAPI background task
- Anti-patterns: All 10 with BAD/GOOD examples

## Outcome

- ✅ Impact: Created comprehensive backend skill establishing practical patterns for modular, maintainable APIs with proper error handling and transactions
- 🧪 Tests: N/A (documentation artifact defining backend patterns)
- 📁 Files: 1 comprehensive skill file (37KB, 1050+ lines) covering complete backend implementation patterns
- 🔁 Next prompts: Implement service layer, set up middleware chain, standardize error responses, use dependency injection
- 🧠 Reflection: Critical complement to Backend Architecture and API CRUD skills. While Backend Architecture defines the "what" (layered structure), and API CRUD defines the "how" (RESTful conventions), this skill provides the "how exactly" (practical implementation patterns). The emphasis on thin controllers (<50 lines), dependency injection (no globals), and standardized error handling aligns with enterprise best practices. The middleware patterns (logging, rate limiting, validation) provide reusable cross-cutting concerns.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 18 skills)
- Next experiment (smallest change to try): Consider creating Performance-Optimization-Skill if caching and query optimization become critical, or GraphQL-Skill if API needs evolve beyond REST
