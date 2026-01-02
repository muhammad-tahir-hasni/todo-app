---
name: api-crud
description: Use this skill when implementing new backend resources, refactoring existing CRUD endpoints, or when multiple developers contribute backend code. Defines consistent, maintainable patterns for Create, Read, Update, Delete operations including validation, error handling, response formatting, and controller/service/repository patterns.
---

# API CRUD Skill

## Core CRUD Principles

### 1. Idempotency
- **GET, PUT, DELETE**: Idempotent (same result regardless of repetitions)
- **POST**: Non-idempotent (creates new resource each time)
- **PATCH**: Should be idempotent (same patch produces same result)

### 2. Consistency
- All resources follow same CRUD patterns
- Consistent HTTP methods for same operations
- Consistent response formats across endpoints
- Consistent error handling and status codes

### 3. Predictability
- Developers know what to expect from any CRUD endpoint
- Standard URL structure for all resources
- Standard request/response shapes
- Standard error responses

### 4. Atomicity
- Each operation succeeds completely or fails completely
- No partial updates that leave data in inconsistent state
- Use transactions for multi-step operations

### 5. Validation
- Validate early (at API layer before processing)
- Clear, actionable error messages
- Field-level validation errors
- Business rule validation in service layer

## CRUD Endpoint Patterns

### Standard Resource Endpoints

```
Base URL: /api/v1/todos

CREATE    POST   /api/v1/todos              # Create single resource
READ      GET    /api/v1/todos              # List all resources (with filtering)
READ      GET    /api/v1/todos/{id}         # Get single resource by ID
UPDATE    PUT    /api/v1/todos/{id}         # Replace entire resource
UPDATE    PATCH  /api/v1/todos/{id}         # Partial update resource
DELETE    DELETE /api/v1/todos/{id}         # Delete resource by ID
```

### Extended CRUD Patterns

```
BULK      POST   /api/v1/todos/bulk         # Create multiple resources
BULK      PATCH  /api/v1/todos/bulk         # Update multiple resources
BULK      DELETE /api/v1/todos/bulk         # Delete multiple resources

SEARCH    GET    /api/v1/todos/search       # Advanced search with complex filters
COUNT     GET    /api/v1/todos/count        # Count resources matching criteria

EXISTS    HEAD   /api/v1/todos/{id}         # Check if resource exists (returns 200 or 404)
```

### Nested Resource Patterns

```
# For strong relationships only (use sparingly)
GET    /api/v1/todos/{id}/comments         # List comments for todo
POST   /api/v1/todos/{id}/comments         # Create comment for todo
DELETE /api/v1/todos/{id}/comments/{cid}   # Delete specific comment
```

**Nesting Rules:**
- Maximum 2 levels of nesting
- Only nest when child cannot exist without parent
- Prefer flat endpoints with filters: `/api/v1/comments?todo_id={id}`

## CREATE Operations

### Single Resource Creation

**Endpoint:**
```
POST /api/v1/todos
```

**Request Body:**
```json
{
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "pending"
}
```

**Success Response (201 Created):**
```json
{
  "id": 123,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "pending",
  "created_at": "2025-12-31T10:00:00Z",
  "updated_at": "2025-12-31T10:00:00Z"
}
```

**Response Headers:**
```
Location: /api/v1/todos/123
```

**CREATE Rules:**
- Return 201 Created on success
- Include `Location` header with new resource URL
- Return full created resource in response body
- Include server-generated fields (id, created_at, updated_at)
- Validate all required fields
- Apply default values for optional fields

### Bulk Creation

**Endpoint:**
```
POST /api/v1/todos/bulk
```

**Request Body:**
```json
{
  "items": [
    { "title": "Todo 1", "description": "..." },
    { "title": "Todo 2", "description": "..." }
  ]
}
```

**Success Response (201 Created):**
```json
{
  "created": 2,
  "items": [
    { "id": 123, "title": "Todo 1", ... },
    { "id": 124, "title": "Todo 2", ... }
  ]
}
```

**Partial Success Response (207 Multi-Status):**
```json
{
  "created": 1,
  "failed": 1,
  "items": [
    {
      "index": 0,
      "status": "created",
      "resource": { "id": 123, ... }
    },
    {
      "index": 1,
      "status": "failed",
      "error": {
        "code": "VALIDATION_ERROR",
        "message": "Title is required"
      }
    }
  ]
}
```

**BULK CREATE Rules:**
- Use transactions (all succeed or all fail) for strong consistency
- OR allow partial success with 207 Multi-Status
- Document which approach is used
- Limit bulk size (e.g., max 100 items per request)
- Return details for each item (success or failure)

## READ Operations

### List Resources (Collection)

**Endpoint:**
```
GET /api/v1/todos
```

**Query Parameters:**
```
?limit=20              # Number of items to return (default: 20, max: 100)
?offset=0              # Number of items to skip (default: 0)
?sort=-created_at      # Sort field (- prefix for descending)
?status=pending        # Filter by status
?q=groceries           # Search query
```

**Success Response (200 OK):**
```json
{
  "items": [
    { "id": 123, "title": "Buy groceries", ... },
    { "id": 124, "title": "Call dentist", ... }
  ],
  "total": 150,
  "limit": 20,
  "offset": 0,
  "has_next": true,
  "has_prev": false
}
```

**LIST Rules:**
- Return 200 OK on success
- Always paginate (default limit: 20, max: 100)
- Include pagination metadata (total, limit, offset, has_next, has_prev)
- Support filtering via query parameters
- Support sorting via `sort` parameter
- Support search via `q` parameter
- Return empty array if no results (not 404)

### Get Single Resource

**Endpoint:**
```
GET /api/v1/todos/{id}
```

**Success Response (200 OK):**
```json
{
  "id": 123,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "pending",
  "created_at": "2025-12-31T10:00:00Z",
  "updated_at": "2025-12-31T10:00:00Z"
}
```

**Error Response (404 Not Found):**
```json
{
  "error": {
    "code": "TODO_NOT_FOUND",
    "message": "Todo with id 123 not found"
  }
}
```

**GET Rules:**
- Return 200 OK on success
- Return 404 Not Found if resource doesn't exist
- Include all resource fields in response
- Support `fields` parameter for partial responses (optional)

### Resource Existence Check

**Endpoint:**
```
HEAD /api/v1/todos/{id}
```

**Success Response:**
```
HTTP/1.1 200 OK
Content-Length: 0
```

**Error Response:**
```
HTTP/1.1 404 Not Found
Content-Length: 0
```

**HEAD Rules:**
- Return 200 if resource exists
- Return 404 if resource doesn't exist
- No response body (only headers)
- Use for existence checks without fetching data

## UPDATE Operations

### Full Resource Replacement (PUT)

**Endpoint:**
```
PUT /api/v1/todos/{id}
```

**Request Body (All fields required):**
```json
{
  "title": "Buy groceries and cook dinner",
  "description": "Updated description",
  "status": "in_progress"
}
```

**Success Response (200 OK):**
```json
{
  "id": 123,
  "title": "Buy groceries and cook dinner",
  "description": "Updated description",
  "status": "in_progress",
  "created_at": "2025-12-31T10:00:00Z",
  "updated_at": "2025-12-31T12:00:00Z"
}
```

**PUT Rules:**
- Return 200 OK on success
- Return 404 if resource doesn't exist
- Require all fields in request (full replacement)
- Update `updated_at` timestamp
- Return updated resource in response
- Idempotent (same PUT = same result)

### Partial Resource Update (PATCH)

**Endpoint:**
```
PATCH /api/v1/todos/{id}
```

**Request Body (Only fields to update):**
```json
{
  "status": "completed"
}
```

**Success Response (200 OK):**
```json
{
  "id": 123,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "completed",
  "created_at": "2025-12-31T10:00:00Z",
  "updated_at": "2025-12-31T13:00:00Z"
}
```

**PATCH Rules:**
- Return 200 OK on success
- Return 404 if resource doesn't exist
- Only include fields to update in request
- Null values should be explicit (distinguish from omitted fields)
- Update `updated_at` timestamp
- Return updated resource in response
- Validate partial data (only provided fields)
- Should be idempotent

### Bulk Update

**Endpoint:**
```
PATCH /api/v1/todos/bulk
```

**Request Body:**
```json
{
  "ids": [123, 124, 125],
  "updates": {
    "status": "completed"
  }
}
```

**Success Response (200 OK):**
```json
{
  "updated": 3,
  "items": [
    { "id": 123, "status": "completed", ... },
    { "id": 124, "status": "completed", ... },
    { "id": 125, "status": "completed", ... }
  ]
}
```

**BULK UPDATE Rules:**
- Use transactions for consistency
- Limit bulk size (max 100 items)
- Return count of updated items
- Return updated resources
- Return 404 if any ID not found (fail entire operation)

## DELETE Operations

### Single Resource Deletion

**Endpoint:**
```
DELETE /api/v1/todos/{id}
```

**Success Response (204 No Content):**
```
HTTP/1.1 204 No Content
```

**Success Response Alternative (200 OK with body):**
```json
{
  "message": "Todo deleted successfully",
  "id": 123
}
```

**Error Response (404 Not Found):**
```json
{
  "error": {
    "code": "TODO_NOT_FOUND",
    "message": "Todo with id 123 not found"
  }
}
```

**DELETE Rules:**
- Return 204 No Content on success (preferred)
- OR return 200 OK with confirmation message
- Return 404 if resource doesn't exist
- Idempotent (deleting twice = same result)
- Support soft delete vs hard delete (document which)
- Consider cascade behavior for related resources

### Bulk Deletion

**Endpoint:**
```
DELETE /api/v1/todos/bulk
```

**Request Body:**
```json
{
  "ids": [123, 124, 125]
}
```

**Success Response (200 OK):**
```json
{
  "deleted": 3,
  "ids": [123, 124, 125]
}
```

**BULK DELETE Rules:**
- Use transactions for consistency
- Limit bulk size (max 100 items)
- Return count of deleted items
- Return IDs of deleted resources
- Document cascade behavior

### Soft Delete vs Hard Delete

**Soft Delete:**
- Mark resource as deleted (set `deleted_at` timestamp)
- Exclude from normal queries (filter by `deleted_at IS NULL`)
- Keep data for recovery or audit trail
- Consider periodic cleanup of old soft-deleted records

**Hard Delete:**
- Permanently remove from database
- Irreversible operation
- Cascade to related resources (or prevent if dependencies exist)

**Recommendation:**
- Use soft delete for user-generated content
- Use hard delete for temporary or system-generated data
- Document which approach is used

## Request Validation Patterns

### Schema Validation (Structure)

**Validation at API Layer:**
- Required fields present
- Field types correct (string, integer, boolean, etc.)
- Field formats valid (email, URL, date, etc.)
- String length within bounds
- Numeric values within range
- Enum values from allowed set

**Example Validation Rules:**
```
title:
  - type: string
  - required: true
  - min_length: 1
  - max_length: 200

description:
  - type: string
  - required: false
  - max_length: 2000

status:
  - type: enum
  - required: false
  - allowed: ["pending", "in_progress", "completed"]
  - default: "pending"
```

### Business Validation (Logic)

**Validation in Service Layer:**
- Business rules enforced (e.g., status transitions)
- Resource existence checks
- Uniqueness constraints
- Cross-field validation
- Authorization checks

**Example Business Rules:**
```
Status Transition Rules:
  - pending → in_progress ✓
  - pending → completed ✓
  - in_progress → completed ✓
  - completed → pending ✗ (invalid transition)

Uniqueness:
  - Title must be unique per user
  - Email must be unique globally
```

### Validation Error Responses

**Schema Validation Error (422 Unprocessable Entity):**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      {
        "field": "title",
        "message": "Title must be between 1 and 200 characters",
        "value": ""
      },
      {
        "field": "status",
        "message": "Status must be one of: pending, in_progress, completed",
        "value": "invalid_status"
      }
    ]
  }
}
```

**Business Validation Error (400 Bad Request):**
```json
{
  "error": {
    "code": "INVALID_STATUS_TRANSITION",
    "message": "Cannot transition from completed to pending"
  }
}
```

## Response Formatting Guidelines

### Success Response Structure

**Single Resource:**
```json
{
  "id": 123,
  "field1": "value1",
  "field2": "value2",
  "created_at": "2025-12-31T10:00:00Z",
  "updated_at": "2025-12-31T10:00:00Z"
}
```

**Collection (List):**
```json
{
  "items": [ ... ],
  "total": 150,
  "limit": 20,
  "offset": 0,
  "has_next": true,
  "has_prev": false
}
```

**Action Result:**
```json
{
  "success": true,
  "message": "Operation completed successfully",
  "affected": 5
}
```

### Error Response Structure

**Standard Error:**
```json
{
  "error": {
    "code": "ERROR_CODE",
    "message": "Human-readable error message"
  }
}
```

**Validation Error:**
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Request validation failed",
    "details": [
      {
        "field": "field_name",
        "message": "Field-specific error",
        "value": "invalid_value"
      }
    ]
  }
}
```

### Field Formatting Rules

**Timestamps:**
- Always use ISO 8601 format
- Always include timezone (UTC recommended)
- Format: `2025-12-31T10:00:00Z`

**IDs:**
- Integers: `123`
- UUIDs: `"550e8400-e29b-41d4-a716-446655440000"`
- Consistent type across all endpoints

**Booleans:**
- JSON booleans: `true`, `false`
- Not strings: `"true"`, `"false"`

**Null Values:**
- Include null for optional fields when explicitly null
- Omit fields that are not applicable
- Document which approach is used

**Enums:**
- Lowercase strings: `"pending"`, `"in_progress"`
- Consistent casing across all endpoints

## HTTP Status Codes

### Success Codes

**200 OK:**
- Successful GET, PUT, PATCH
- Resource retrieved or updated successfully
- Body contains resource or result

**201 Created:**
- Successful POST (resource creation)
- Body contains created resource
- `Location` header with resource URL

**204 No Content:**
- Successful DELETE
- Successful operation with no content to return
- No response body

**207 Multi-Status:**
- Bulk operation with partial success
- Body contains status for each item

### Client Error Codes

**400 Bad Request:**
- Invalid request syntax
- Business rule violation
- General client error

**401 Unauthorized:**
- Missing authentication
- Invalid authentication credentials

**403 Forbidden:**
- Authentication valid but insufficient permissions
- Resource access denied

**404 Not Found:**
- Resource doesn't exist
- Endpoint doesn't exist

**409 Conflict:**
- Resource already exists (duplicate)
- Concurrent modification conflict
- State conflict

**422 Unprocessable Entity:**
- Request syntax valid but semantically invalid
- Validation errors
- Invalid field values

**429 Too Many Requests:**
- Rate limit exceeded
- Include `Retry-After` header

### Server Error Codes

**500 Internal Server Error:**
- Unhandled exception
- Server-side error
- Database error

**503 Service Unavailable:**
- Temporary service outage
- Maintenance mode
- Include `Retry-After` header

## Controller/Service/Repository Patterns

### Controller Layer (API Handler)

**Responsibilities:**
- Parse and validate request
- Call service layer method
- Format and return response
- Handle HTTP-specific concerns (status codes, headers)

**Example Flow:**
```
1. Receive HTTP request
2. Validate request schema (via framework)
3. Extract parameters (path, query, body)
4. Call service method
5. Handle service exceptions
6. Return HTTP response with status code
```

**Controller Rules:**
- NO business logic
- NO database access
- Thin layer (delegate to service)
- Return appropriate HTTP status codes
- Log request/response (structured logging)

### Service Layer (Business Logic)

**Responsibilities:**
- Implement business rules
- Validate business constraints
- Orchestrate repository calls
- Handle transactions
- Transform data between layers

**Example Flow:**
```
1. Receive request from controller
2. Validate business rules
3. Call repository for data access
4. Apply business logic
5. Return result or raise exception
```

**Service Rules:**
- NO HTTP concerns (status codes, headers)
- NO database queries (use repository)
- Focus on business logic
- Raise domain exceptions
- Transaction boundaries here

### Repository Layer (Data Access)

**Responsibilities:**
- Execute database queries
- Abstract database implementation
- Handle query optimization
- Return domain models

**Example Flow:**
```
1. Receive request from service
2. Build database query
3. Execute query
4. Map results to domain models
5. Return models
```

**Repository Rules:**
- NO business logic
- NO HTTP concerns
- Focus on data access
- Return domain models
- Handle database-specific concerns

## Common CRUD Anti-Patterns

### 1. Returning Different Shapes

**Problem:**
```
GET /api/v1/todos/123
→ { "id": 123, "title": "..." }

POST /api/v1/todos
→ { "success": true, "todo": { "id": 123, "title": "..." } }
```

**Solution:**
- Consistent response shape across all operations
- Single resource: return the resource directly
- Collection: return `{ "items": [...], "total": N }`

### 2. No Pagination on Lists

**Problem:**
```
GET /api/v1/todos
→ Returns 10,000 items!
```

**Solution:**
- Always paginate list endpoints
- Default limit (20 items)
- Maximum limit (100 items)
- Include pagination metadata

### 3. Partial Success Without Status

**Problem:**
```
POST /api/v1/todos/bulk
→ Creates 50 out of 100, returns 201
```

**Solution:**
- Use 207 Multi-Status for partial success
- Include status for each item
- OR use transactions (all or nothing)
- Document which approach is used

### 4. Validation Errors Without Details

**Problem:**
```
400 Bad Request
{ "error": "Validation failed" }
```

**Solution:**
- Include field-level validation details
- Return 422 for validation errors
- Specify which fields are invalid and why

### 5. PUT for Partial Updates

**Problem:**
```
PUT /api/v1/todos/123
{ "status": "completed" }
→ Other fields set to null!
```

**Solution:**
- Use PUT for full replacement (all fields required)
- Use PATCH for partial updates (only changed fields)
- Document which method to use

### 6. DELETE Returning 200 with No Body

**Problem:**
```
DELETE /api/v1/todos/123
→ 200 OK with empty body
```

**Solution:**
- Use 204 No Content for DELETE (preferred)
- OR use 200 OK with confirmation message
- Be consistent across all DELETE endpoints

### 7. Inconsistent Error Responses

**Problem:**
```
Endpoint A: { "error": "Not found" }
Endpoint B: { "message": "Resource not found" }
Endpoint C: { "errors": ["Todo not found"] }
```

**Solution:**
- Consistent error response structure
- Standard error codes
- Standard error format across all endpoints

### 8. Missing Idempotency

**Problem:**
```
DELETE /api/v1/todos/123
→ First call: 204 No Content
→ Second call: 404 Not Found (should be 204)
```

**Solution:**
- DELETE is idempotent (always 204 or 200, never 404)
- PUT is idempotent (same result every time)
- POST is not idempotent (creates new resource each time)

### 9. No Resource URL in Creation Response

**Problem:**
```
POST /api/v1/todos
→ 201 Created
{ "id": 123, "title": "..." }
(No Location header)
```

**Solution:**
- Include `Location` header with new resource URL
- Client knows where to find the resource
- RESTful best practice

### 10. Business Logic in Controller

**Problem:**
```python
# Controller doing business logic
@router.post("/todos")
def create_todo(data):
    if data.status == "completed":
        data.completed_at = now()  # Business logic!
    todo = repository.create(data)  # Direct repository access!
    return todo
```

**Solution:**
- Business logic in service layer
- Controller calls service, service calls repository
- Clean separation of concerns

## Filtering, Sorting, and Searching

### Filtering

**Query Parameter Format:**
```
?field=value                    # Exact match
?field=value1,value2            # Multiple values (OR)
?field_gt=100                   # Greater than
?field_gte=100                  # Greater than or equal
?field_lt=100                   # Less than
?field_lte=100                  # Less than or equal
?field_ne=value                 # Not equal
?field_like=%search%            # Pattern match
```

**Example:**
```
GET /api/v1/todos?status=pending,in_progress&created_at_gte=2025-01-01
```

### Sorting

**Query Parameter Format:**
```
?sort=field                     # Ascending
?sort=-field                    # Descending (prefix with -)
?sort=field1,-field2            # Multiple fields
```

**Example:**
```
GET /api/v1/todos?sort=-created_at,title
```

**Sorting Rules:**
- Default sort order (usually `-created_at` or `id`)
- Support multiple sort fields
- Use `-` prefix for descending
- Validate sort fields (prevent SQL injection)

### Searching

**Query Parameter Format:**
```
?q=search_term                  # Full-text search
?search=search_term             # Alternative parameter name
```

**Example:**
```
GET /api/v1/todos?q=groceries
```

**Searching Rules:**
- Search across relevant text fields (title, description)
- Case-insensitive search
- Partial matching (contains)
- Consider using dedicated search engine for advanced needs

### Field Selection (Sparse Fieldsets)

**Query Parameter Format:**
```
?fields=field1,field2,field3    # Return only specified fields
```

**Example:**
```
GET /api/v1/todos?fields=id,title,status
```

**Field Selection Rules:**
- Optional optimization for large resources
- Always include `id` even if not requested
- Document which fields are available

## Transaction Handling

### Single Resource Operations

**No explicit transaction needed:**
- CREATE: Single INSERT
- UPDATE: Single UPDATE
- DELETE: Single DELETE

**Database auto-commits each operation.**

### Multi-Step Operations

**Explicit transaction required:**
- Creating resource with related resources
- Updating multiple tables
- Bulk operations (create/update/delete multiple)

**Transaction Rules:**
- Start transaction in service layer
- Commit on success
- Rollback on error
- Keep transactions short
- Avoid long-running transactions

### Distributed Transactions

**Avoid when possible:**
- Complex to implement correctly
- Performance overhead
- Consider eventual consistency instead

**Alternatives:**
- Saga pattern (compensating transactions)
- Event-driven architecture
- Idempotent operations with retries

## CRUD Implementation Checklist

### Before Implementing New Resource

- [ ] Define resource model (fields, types, relationships)
- [ ] Define API schema (request/response validation)
- [ ] Plan CRUD endpoints needed (GET list/single, POST, PUT/PATCH, DELETE)
- [ ] Determine pagination strategy (offset or cursor)
- [ ] Determine filtering/sorting needs
- [ ] Define validation rules (schema + business)
- [ ] Define error responses
- [ ] Plan transaction requirements

### During Implementation

- [ ] Create repository methods (CRUD operations)
- [ ] Create service methods (business logic)
- [ ] Create API handlers (controllers)
- [ ] Implement request validation (schema)
- [ ] Implement business validation (service)
- [ ] Implement error handling (exceptions → HTTP)
- [ ] Add pagination to list endpoint
- [ ] Add filtering/sorting to list endpoint
- [ ] Write unit tests (service layer)
- [ ] Write integration tests (API layer)

### After Implementation

- [ ] Test all CRUD operations
- [ ] Test validation (valid and invalid inputs)
- [ ] Test error cases (not found, conflict, etc.)
- [ ] Test pagination (edge cases, limits)
- [ ] Test filtering and sorting
- [ ] Document API endpoints (OpenAPI/Swagger)
- [ ] Review for consistency with other endpoints
- [ ] Performance test (database queries, N+1 problems)

## Explicit Non-Goals

**This skill does NOT:**
- Define business logic for specific resources (belongs in domain layer)
- Cover authentication or authorization implementation (separate concern)
- Define specific ORM or database query syntax (implementation detail)
- Cover GraphQL or other non-REST API patterns (focus on REST)
- Define caching strategies (separate performance concern)
- Cover real-time updates (WebSocket, Server-Sent Events)
- Define API documentation generation tools (OpenAPI, Swagger)
- Cover API versioning strategies (separate architectural concern)

**Focus ONLY on:**
- CRUD operation patterns and structure
- Request validation and error handling
- Response formatting and status codes
- Controller/service/repository separation
- Consistency across all CRUD endpoints
- Common CRUD anti-patterns to avoid

## Skill Authority

This skill defines authoritative CRUD patterns for all resources in the Todo application. All CRUD implementations must comply with these patterns for consistency.

**Version**: 1.0.0
**Created**: 2025-12-31
**Target**: Consistent, predictable, maintainable CRUD operations across all backend resources
