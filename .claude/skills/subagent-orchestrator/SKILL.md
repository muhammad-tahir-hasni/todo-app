---
name: Subagent-Orchestrator-Skill
description: |
  Coordinate multiple specialized subagents (frontend, backend, testing, deployment, security)
  for complex features requiring cross-layer collaboration. Use this skill when a task involves
  multiple domains (e.g., "Add user notifications" touches backend APIs, frontend components,
  real-time updates, analytics tracking, and testing). Ensures proper task delegation, dependency
  management, inter-agent communication, and error handling across the agent ecosystem.
---

# Subagent-Orchestrator-Skill

## Purpose

This skill defines patterns and best practices for orchestrating multiple specialized subagents when building complex features that span multiple layers of the Todo application stack. It ensures efficient task delegation, clear communication protocols, proper dependency management, and robust error handling across the agent ecosystem.

## When to Use This Skill

**Triggers:**
- Building a feature that requires collaboration across multiple layers (frontend + backend + testing + deployment)
- Coordinating tasks with explicit dependencies (e.g., API must exist before frontend integration)
- Automating repetitive cross-layer workflows (e.g., feature → spec → plan → implement → test → deploy)
- Scaling development with multiple specialized agents working in parallel
- Debugging issues that span multiple system components
- Refactoring that affects multiple layers simultaneously

**Examples:**
- "Add user notifications" → Backend API, Frontend UI, Real-time updates, Analytics tracking, Email service, Testing
- "Implement authentication" → Security layer, Backend endpoints, Frontend forms, Session management, Database schema, Testing
- "Optimize performance" → Frontend (React Query), Backend (caching), Database (indexes), Monitoring (metrics)

## Core Principles

### 1. Single Responsibility per Agent
Each subagent should have a clear, focused responsibility aligned with a specific domain.

**Good:**
- Frontend Agent: UI components, state management, user interactions
- Backend Agent: API endpoints, business logic, database operations
- Testing Agent: Unit/integration/E2E tests, coverage verification
- Deployment Agent: CI/CD pipelines, environment configuration, rollback

**Bad:**
- "General Agent": Does frontend, backend, testing, and deployment (too broad, no expertise)

### 2. Explicit Dependencies Over Implicit Assumptions
Always declare what each agent needs from others before starting work.

**Good:**
```
Task: Build user profile page
Dependencies:
  - Backend Agent: GET /api/users/:id endpoint (returns User schema)
  - Frontend Agent: Needs User schema from backend before building UI
  - Testing Agent: Needs both backend endpoint and frontend component completed
Execution Order: Backend → Frontend → Testing
```

**Bad:**
```
Task: Build user profile page
(Frontend starts building without knowing API shape, causing rework)
```

### 3. Fail Fast with Clear Handoffs
If a subagent cannot complete its task, it should immediately report blockers and hand off to the orchestrator.

**Pattern:**
```
1. Backend Agent attempts to create API endpoint
2. Discovers missing database migration
3. Reports blocker: "Cannot proceed - users table needs 'profile_image_url' column"
4. Orchestrator delegates to Database Agent: "Add profile_image_url column migration"
5. Database Agent completes → Backend Agent resumes
```

### 4. Parallel Execution When Possible
Run independent tasks concurrently to maximize throughput.

**Example:**
```
Feature: Add todo filtering
Parallel Tasks:
  - Backend Agent: Implement filter query parameters (status, priority, tags)
  - Frontend Agent: Design filter UI mockup
  - Testing Agent: Write test plan for filtering logic

Sequential After Parallel:
  - Frontend Agent: Integrate filter UI with backend API (depends on both above)
  - Testing Agent: Execute E2E filter tests (depends on integration)
```

## Task Delegation Patterns

### Pattern 1: Feature Decomposition

Break down a user-facing feature into domain-specific tasks.

**Example: "Add todo due date reminders"**

```yaml
Feature: Due Date Reminders
Description: Send email/push notifications 1 day before todo due date

Tasks:
  1. Backend Agent:
     - Add 'due_date' column to todos table (Database migration)
     - Create background job scheduler (Celery task)
     - Implement reminder email template
     - Add GET /api/todos/overdue endpoint
     Outputs: API schema, Celery task name, Email template

  2. Frontend Agent:
     - Add DatePicker component to CreateTodo form
     - Display due date in TodoItem component
     - Show overdue indicator (red badge)
     Inputs: API schema from Backend Agent
     Outputs: Updated UI components

  3. Notification Agent:
     - Configure email service (SendGrid/SMTP)
     - Set up push notification service (Firebase/OneSignal)
     - Implement notification preferences
     Inputs: Celery task name, user preferences API
     Outputs: Notification service config

  4. Testing Agent:
     - Unit tests: Celery task triggers correctly
     - Integration: Email sent when due date approaches
     - E2E: User receives notification and completes todo
     Inputs: All above outputs
     Outputs: Test coverage report

  5. Deployment Agent:
     - Add Celery worker to docker-compose.yml
     - Configure environment variables (email credentials)
     - Update CI/CD pipeline to run tests
     Inputs: All components completed
     Outputs: Deployed feature to staging

Execution Order:
  - Phase 1 (Parallel): Backend DB migration, Frontend UI design, Notification research
  - Phase 2 (Sequential): Backend API → Frontend integration
  - Phase 3 (Sequential): Notification setup (depends on Backend)
  - Phase 4 (Sequential): Testing (depends on all above)
  - Phase 5 (Sequential): Deployment (depends on tests passing)
```

### Pattern 2: Layered Architecture Delegation

Delegate tasks following the application's layered architecture.

**Layers:**
1. **Data Layer** (Database Agent): Schema, migrations, indexes
2. **Business Logic Layer** (Backend Agent): Services, domain logic, validation
3. **API Layer** (Backend Agent): Controllers, endpoints, serialization
4. **Presentation Layer** (Frontend Agent): Components, state, UI/UX
5. **Testing Layer** (Testing Agent): Tests at all levels
6. **Deployment Layer** (Deployment Agent): CI/CD, infrastructure, monitoring

**Execution Flow (Bottom-Up):**
```
Database Agent → Backend Service Agent → Backend API Agent → Frontend Agent → Testing Agent → Deployment Agent
```

### Pattern 3: Cross-Cutting Concerns Delegation

Some concerns affect all layers and require coordination.

**Example: "Add request logging"**

```yaml
Cross-Cutting Concern: Request Logging
Affected Agents:
  - Backend Agent: Add logging middleware, structured logging format
  - Frontend Agent: Add correlation ID to all API requests
  - Monitoring Agent: Configure log aggregation (ELK stack)
  - Security Agent: Ensure no PII in logs, mask sensitive fields
  - Testing Agent: Verify logs are generated correctly

Coordination Strategy:
  1. Define shared logging schema (JSON format, required fields)
  2. Backend Agent implements middleware first (establishes contract)
  3. Frontend Agent adds correlation_id header (follows contract)
  4. Monitoring Agent sets up log collection (consumes contract)
  5. Security Agent audits logs (validates contract compliance)
  6. Testing Agent verifies end-to-end (validates entire flow)
```

### Pattern 4: Agent Specialization by Stack

Delegate based on technology stack expertise.

**Agent Specialization:**
- **Python/FastAPI Agent**: Backend API, Celery tasks, Alembic migrations
- **React/TypeScript Agent**: Frontend components, React Query, state management
- **Database Agent**: PostgreSQL schema, indexes, query optimization
- **DevOps Agent**: Docker, GitHub Actions, AWS/Render deployment
- **Security Agent**: OWASP mitigations, authentication, encryption
- **Analytics Agent**: Event tracking, metrics, user behavior

**Delegation Example:**
```
Feature: "Optimize todo list loading"

Delegation:
  - Database Agent: Add index on (user_id, created_at)
  - Python/FastAPI Agent: Implement pagination with cursor-based paging
  - React/TypeScript Agent: Add React Query infinite scroll
  - DevOps Agent: Configure Redis caching layer
  - Analytics Agent: Track page load times
  - Testing Agent: Load test with 10,000 todos per user
```

## Inter-Agent Communication

### Communication Protocol

**1. Input/Output Contracts**

Each agent declares what it needs (inputs) and what it produces (outputs).

```yaml
Agent: Backend API Agent
Task: Create GET /api/todos endpoint

Inputs Required:
  - Database schema for 'todos' table (from Database Agent)
  - Authentication middleware (from Security Agent)
  - Pagination requirements (from Product/UX)

Outputs Produced:
  - API endpoint: GET /api/todos
  - Response schema: { data: Todo[], pagination: {...} }
  - Error responses: 401, 403, 500
  - OpenAPI documentation

Consumers of Outputs:
  - Frontend Agent (needs response schema)
  - Testing Agent (needs endpoint + error cases)
  - API Documentation (needs OpenAPI spec)
```

**2. Shared Context Format**

Use a standardized format for passing context between agents.

```json
{
  "feature": "todo-filtering",
  "phase": "implementation",
  "context": {
    "database_schema": {
      "table": "todos",
      "columns": ["id", "user_id", "title", "status", "priority", "tags"]
    },
    "api_endpoints": [
      {
        "method": "GET",
        "path": "/api/todos",
        "query_params": ["status", "priority", "tags"],
        "response_schema": "Todo[]"
      }
    ],
    "frontend_components": [
      {
        "name": "TodoFilter",
        "props": ["onFilterChange", "initialFilters"],
        "location": "src/components/TodoFilter.tsx"
      }
    ]
  },
  "dependencies": {
    "frontend_on_backend": "Frontend needs API endpoint before integration",
    "testing_on_all": "Testing needs both frontend and backend completed"
  }
}
```

**3. Handoff Protocol**

When one agent completes its task, it hands off to the next with clear outputs.

```
Backend Agent → Frontend Agent Handoff:

Backend Agent Output:
  ✅ Created: GET /api/todos?status=completed&priority=high
  ✅ Response Schema:
     {
       "data": [
         {
           "id": "uuid",
           "title": "string",
           "status": "pending" | "in_progress" | "completed",
           "priority": "low" | "medium" | "high",
           "tags": ["string"]
         }
       ],
       "pagination": { "page": 1, "total": 100 }
     }
  ✅ Error Handling: 401 (unauthorized), 500 (server error)
  ✅ Rate Limit: 100 requests/minute per user

Frontend Agent Input:
  📥 Received API schema
  📥 Confirmed authentication required
  📥 Rate limit noted for UX feedback
  ▶️  Starting integration: useTodos hook with React Query
```

### Communication Anti-Patterns

**❌ Anti-Pattern 1: No Clear Outputs**
```
Backend Agent: "I added the endpoint"
Frontend Agent: "What's the response format?" ← Rework required
```

**✅ Solution:**
```
Backend Agent: "Created GET /api/todos with response schema: {...}"
Frontend Agent: "Confirmed, integrating with schema"
```

**❌ Anti-Pattern 2: Assumptions Without Validation**
```
Frontend Agent: "Assuming API returns todos sorted by created_at DESC"
Backend Agent: "Actually returns unsorted" ← Integration breaks
```

**✅ Solution:**
```
Frontend Agent: "Question for Backend: How are todos sorted in response?"
Backend Agent: "Currently unsorted. Should I add ?sort=created_at query param?"
Frontend Agent: "Yes please, default to DESC"
```

**❌ Anti-Pattern 3: Over-Communication (Micromanaging)**
```
Orchestrator: "Backend, add user_id column"
Orchestrator: "Backend, make it a foreign key"
Orchestrator: "Backend, add an index on user_id"
Orchestrator: "Backend, set on_delete to CASCADE"
← Too granular, trust the agent's expertise
```

**✅ Solution:**
```
Orchestrator: "Backend, add user relationship to todos table with proper foreign key and indexing"
Backend Agent: "Understood - will use foreign key with CASCADE delete and index for query performance"
```

## Dependency and Execution Order Management

### Dependency Graph Representation

Use a Directed Acyclic Graph (DAG) to model task dependencies.

**Example: "Implement user authentication"**

```
      [Database Schema]
             ↓
      [Backend Auth API]
       ↙           ↘
[Frontend Login]  [Session Management]
       ↘           ↙
      [Integration Tests]
             ↓
      [E2E Tests]
             ↓
      [Deployment]
```

**Translation to Execution Order:**

```yaml
Phase 1 (Sequential):
  - Database Agent: Create users table with password_hash, email_verified, etc.

Phase 2 (Sequential, depends on Phase 1):
  - Backend Agent: Implement POST /auth/register, POST /auth/login, POST /auth/logout

Phase 3 (Parallel, depends on Phase 2):
  - Frontend Agent: Build Login/Register forms
  - Backend Agent: Implement session management (Redis)

Phase 4 (Sequential, depends on Phase 3):
  - Testing Agent: Integration tests (API endpoints work correctly)

Phase 5 (Sequential, depends on Phase 4):
  - Testing Agent: E2E tests (full user flow: register → login → access protected route)

Phase 6 (Sequential, depends on Phase 5):
  - Deployment Agent: Deploy to staging with environment variables
```

### Execution Strategies

**1. Sequential Execution (Waterfall)**

Use when tasks have strict dependencies.

```python
# Pseudocode for orchestrator
def sequential_execution(feature):
    # Phase 1: Database
    db_output = execute_agent("Database", feature.db_tasks)
    if not db_output.success:
        raise Exception("Database setup failed")

    # Phase 2: Backend (depends on DB)
    backend_output = execute_agent("Backend", feature.backend_tasks, inputs=db_output)
    if not backend_output.success:
        raise Exception("Backend implementation failed")

    # Phase 3: Frontend (depends on Backend)
    frontend_output = execute_agent("Frontend", feature.frontend_tasks, inputs=backend_output)
    if not frontend_output.success:
        raise Exception("Frontend integration failed")

    # Phase 4: Testing (depends on all)
    test_output = execute_agent("Testing", feature.test_tasks, inputs=[db_output, backend_output, frontend_output])
    if not test_output.success:
        raise Exception("Tests failed")

    return "Feature complete"
```

**2. Parallel Execution (Fan-Out/Fan-In)**

Use when tasks are independent.

```python
# Pseudocode for orchestrator
def parallel_execution(feature):
    # Fan-Out: Start independent tasks in parallel
    tasks = [
        ("Backend", feature.backend_tasks),
        ("Frontend", feature.frontend_tasks),
        ("Documentation", feature.doc_tasks),
    ]

    outputs = execute_agents_parallel(tasks)

    # Fan-In: Wait for all to complete
    if any(not output.success for output in outputs):
        raise Exception("One or more parallel tasks failed")

    # Sequential: Testing depends on all above
    test_output = execute_agent("Testing", feature.test_tasks, inputs=outputs)

    return "Feature complete"
```

**3. Pipeline Execution (Assembly Line)**

Use for repetitive workflows with clear stages.

```python
# Pseudocode for orchestrator
def pipeline_execution(feature):
    stages = [
        ("Spec", spec_agent),
        ("Plan", plan_agent),
        ("Backend", backend_agent),
        ("Frontend", frontend_agent),
        ("Testing", testing_agent),
        ("Deployment", deployment_agent),
    ]

    context = {"feature": feature}

    for stage_name, agent in stages:
        output = execute_agent(agent, context)
        if not output.success:
            raise Exception(f"Pipeline failed at stage: {stage_name}")
        context.update(output.data)  # Pass output to next stage

    return "Pipeline complete"
```

### Handling Circular Dependencies

**Problem:**
```
Frontend needs API schema → Backend needs UI mockup → (Circular dependency)
```

**Solution: Contract-First Design**
```
1. Define API contract first (OpenAPI spec) - Product/Architect role
2. Backend Agent implements contract
3. Frontend Agent builds against contract
4. Both work in parallel using the shared contract
```

## Error Handling and Fallback Strategies

### Error Classification

**1. Recoverable Errors (Retry)**
- Network timeouts when calling external APIs
- Flaky tests (run again to confirm)
- Temporary resource unavailability

**2. Blocker Errors (Escalate)**
- Missing dependencies (need another agent to provide input)
- Ambiguous requirements (need human clarification)
- Technical debt preventing progress (need refactoring first)

**3. Fatal Errors (Abort)**
- Invalid task (out of scope)
- Security vulnerabilities introduced
- Breaking changes without migration path

### Error Handling Patterns

**Pattern 1: Retry with Exponential Backoff**

```python
def execute_agent_with_retry(agent, task, max_retries=3):
    for attempt in range(max_retries):
        try:
            result = execute_agent(agent, task)
            if result.success:
                return result
            else:
                if result.error_type == "RECOVERABLE":
                    wait_time = 2 ** attempt  # 1s, 2s, 4s
                    time.sleep(wait_time)
                    continue
                else:
                    raise Exception(f"Non-recoverable error: {result.error}")
        except Exception as e:
            if attempt == max_retries - 1:
                raise

    raise Exception(f"Failed after {max_retries} retries")
```

**Pattern 2: Graceful Degradation**

```yaml
Feature: Add user profile pictures
Primary Plan:
  1. Backend Agent: Upload to S3, store URL in database
  2. Frontend Agent: Display avatar with <img src={s3_url} />

Blocker: S3 credentials not available in development

Fallback:
  1. Backend Agent: Store uploads locally in /uploads/, serve via /api/uploads/:filename
  2. Frontend Agent: Display avatar with <img src={local_url} />
  3. Document: "TODO: Migrate to S3 in production"
```

**Pattern 3: Checkpoint and Resume**

```python
class FeatureOrchestrator:
    def __init__(self, feature):
        self.feature = feature
        self.checkpoints = {}

    def execute(self):
        # Checkpoint 1: Database
        if "database" not in self.checkpoints:
            db_output = execute_agent("Database", self.feature.db_tasks)
            self.checkpoints["database"] = db_output

        # Checkpoint 2: Backend
        if "backend" not in self.checkpoints:
            backend_output = execute_agent("Backend", self.feature.backend_tasks,
                                          inputs=self.checkpoints["database"])
            self.checkpoints["backend"] = backend_output

        # If execution fails at Frontend, can resume from checkpoint
        # without re-running Database and Backend agents

        # Checkpoint 3: Frontend
        if "frontend" not in self.checkpoints:
            frontend_output = execute_agent("Frontend", self.feature.frontend_tasks,
                                           inputs=self.checkpoints["backend"])
            self.checkpoints["frontend"] = frontend_output
```

### Conflict Resolution

**Scenario: Two agents modify the same file**

```yaml
Conflict:
  - Backend Agent: Modifies src/models/user.py (adds profile_image_url field)
  - Security Agent: Modifies src/models/user.py (adds password_reset_token field)

Resolution Strategies:

1. Sequential (Preferred):
   - Backend Agent completes first
   - Security Agent reads updated file and applies changes on top

2. Merge (Manual):
   - Both agents complete
   - Orchestrator detects conflict
   - Human reviews and merges changes

3. Coordination (Proactive):
   - Orchestrator detects both agents need same file
   - Creates coordination task: "Both agents will modify user.py - coordinate changes"
   - Agents communicate before starting: Backend goes first, Security follows
```

## Monitoring and Validation

### Subagent Output Validation

**Validation Checklist:**

```python
def validate_agent_output(agent_name, output):
    """Validate subagent output before passing to next agent"""

    # 1. Completeness: All required outputs provided
    required_outputs = get_required_outputs(agent_name)
    for required in required_outputs:
        if required not in output:
            raise ValidationError(f"{agent_name} missing required output: {required}")

    # 2. Format: Outputs match expected schema
    if agent_name == "Backend" and "api_endpoints" in output:
        for endpoint in output["api_endpoints"]:
            assert "method" in endpoint
            assert "path" in endpoint
            assert "response_schema" in endpoint

    # 3. Quality: Outputs meet quality standards
    if agent_name == "Testing" and "coverage" in output:
        if output["coverage"] < 80:
            raise ValidationError(f"Test coverage {output['coverage']}% below 80% threshold")

    # 4. Security: No sensitive data exposed
    if contains_secrets(output):
        raise SecurityError(f"{agent_name} output contains hardcoded secrets")

    return True
```

### Agent Performance Metrics

**Track:**
- **Success Rate**: % of tasks completed successfully without errors
- **Average Duration**: Time taken per task type
- **Rework Rate**: % of tasks requiring changes after initial completion
- **Blocker Rate**: % of tasks blocked by missing dependencies

**Example Dashboard:**
```
Agent Performance (Last 30 Days)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Backend Agent:
  Success Rate: 95% (38/40 tasks)
  Avg Duration: 12 minutes
  Rework Rate: 10% (4 tasks required changes)
  Blocker Rate: 5% (2 tasks blocked by DB schema)

Frontend Agent:
  Success Rate: 90% (36/40 tasks)
  Avg Duration: 15 minutes
  Rework Rate: 15% (6 tasks required UI revisions)
  Blocker Rate: 10% (4 tasks blocked by missing API)

Testing Agent:
  Success Rate: 85% (34/40 tasks)
  Avg Duration: 20 minutes
  Rework Rate: 20% (8 tasks: flaky tests fixed)
  Blocker Rate: 5% (2 tasks: waiting for features)
```

### Health Checks

**Periodic Validation:**

```yaml
Daily Health Check:
  1. Agent Availability:
     - Can all agents be invoked?
     - Are there version mismatches?

  2. Dependency Integrity:
     - Are all expected outputs from previous tasks still valid?
     - Have any contracts changed without notification?

  3. Context Freshness:
     - Is shared context up to date?
     - Are there stale references to deleted code?

  4. Error Rate:
     - Are any agents failing repeatedly?
     - Is there a pattern in errors (e.g., all frontend tasks fail)?
```

## Common Orchestration Anti-Patterns

### 1. Too Many Agents (Over-Segmentation)

**Problem:**
Creating specialized agents for every tiny task, causing coordination overhead.

**Bad Example:**
```
- Database-Schema-Agent (only creates tables)
- Database-Migration-Agent (only runs migrations)
- Database-Index-Agent (only adds indexes)
- Database-Constraint-Agent (only adds constraints)
← 4 agents for related database tasks, excessive handoffs
```

**Good Example:**
```
- Database-Agent (handles schema, migrations, indexes, constraints as cohesive unit)
```

**Rule of Thumb:** If tasks always occur together, they belong to the same agent.

### 2. Unclear Agent Responsibilities (Overlap)

**Problem:**
Multiple agents believe they own the same task, causing conflicts.

**Bad Example:**
```
Feature: "Add input validation"
- Backend Agent: "I'll add Pydantic validators"
- Frontend Agent: "I'll add form validation"
- Security Agent: "I'll add XSS sanitization"
← All three overlap, no clear owner
```

**Good Example:**
```
Feature: "Add input validation"
- Frontend Agent: Client-side validation (UX, immediate feedback)
- Backend Agent: Server-side validation (Pydantic, business rules)
- Security Agent: Security validation (XSS/SQL injection prevention)
← Clear separation by layer and purpose
```

### 3. No Dependency Declaration (Implicit Ordering)

**Problem:**
Assuming agents know the correct order without explicit dependencies.

**Bad Example:**
```
Orchestrator: "Build authentication feature"
← Agents guess order, Frontend starts before Backend is ready
```

**Good Example:**
```
Orchestrator: "Build authentication feature"
Dependencies:
  - Database Agent (no dependencies) → START
  - Backend Agent (depends on Database) → AFTER Database
  - Frontend Agent (depends on Backend) → AFTER Backend
  - Testing Agent (depends on Frontend + Backend) → AFTER Frontend
```

### 4. Silent Failures (No Error Propagation)

**Problem:**
Agent fails but doesn't report error, subsequent agents proceed with invalid inputs.

**Bad Example:**
```
Backend Agent: API creation failed (500 error), but no notification
Frontend Agent: Assumes API exists, integrates, discovers it doesn't work
← Wasted effort, late discovery
```

**Good Example:**
```
Backend Agent: API creation failed → Immediately report blocker to orchestrator
Orchestrator: Pause frontend work, fix backend issue first
Frontend Agent: Waits for valid backend output before starting
```

### 5. God Orchestrator (Micromanaging)

**Problem:**
Orchestrator controls every detail instead of trusting agent expertise.

**Bad Example:**
```
Orchestrator → Backend Agent:
  "Use FastAPI"
  "Create a router"
  "Add a GET endpoint"
  "Use def not async def"
  "Return JSONResponse"
  "Add status_code=200"
← Too granular, defeats purpose of specialized agents
```

**Good Example:**
```
Orchestrator → Backend Agent:
  "Create a read-only API endpoint for fetching user todos with pagination"

Backend Agent decides:
  - FastAPI router (expertise in framework)
  - async def (best practice for I/O)
  - Pydantic response model (type safety)
  - Cursor-based pagination (scalability)
```

### 6. No Shared Context (Repeated Discovery)

**Problem:**
Each agent rediscovers the same information independently.

**Bad Example:**
```
Backend Agent: Reads database schema to understand todos table
Frontend Agent: Reads database schema to understand todos table
Testing Agent: Reads database schema to understand todos table
← Triple effort, inefficient
```

**Good Example:**
```
Orchestrator maintains shared context:
  context.database_schema = Database Agent output

Backend Agent: Reads context.database_schema
Frontend Agent: Reads context.database_schema
Testing Agent: Reads context.database_schema
← Single source of truth
```

### 7. Ignoring Parallel Opportunities (Serial Execution)

**Problem:**
Running independent tasks sequentially when they could run in parallel.

**Bad Example:**
```
Sequential:
  1. Backend Agent: Create API (10 min)
  2. Frontend Agent: Design UI mockup (15 min)
  3. Documentation Agent: Write API docs (5 min)
Total Time: 30 minutes
```

**Good Example:**
```
Parallel (all independent):
  1. Backend Agent: Create API (10 min)
  2. Frontend Agent: Design UI mockup (15 min)
  3. Documentation Agent: Write API docs (5 min)
Total Time: 15 minutes (longest task)
```

### 8. No Validation Between Stages

**Problem:**
Passing outputs without validation, causing cascading failures.

**Bad Example:**
```
Backend Agent → outputs incomplete API schema (missing error responses)
Frontend Agent → builds UI assuming no errors possible
Testing Agent → discovers missing error handling
← Late discovery, rework required
```

**Good Example:**
```
Backend Agent → outputs API schema
Orchestrator validates:
  ✅ Response schema present
  ✅ Error responses documented (400, 401, 500)
  ✅ Authentication requirements specified
Frontend Agent → receives validated schema
```

### 9. Hardcoded Agent Logic (No Flexibility)

**Problem:**
Orchestration logic tightly coupled to specific agents, difficult to add new agents.

**Bad Example:**
```python
def orchestrate_feature(feature):
    backend_output = run_backend_agent(feature)
    frontend_output = run_frontend_agent(backend_output)
    test_output = run_testing_agent(frontend_output)
    # Adding new agent requires modifying this function
```

**Good Example:**
```python
def orchestrate_feature(feature, agent_pipeline):
    context = {"feature": feature}
    for agent in agent_pipeline:
        output = agent.execute(context)
        context.update(output)
    # Adding new agent: just add to agent_pipeline list
```

### 10. No Rollback on Failure

**Problem:**
When a later agent fails, earlier changes remain, leaving system in inconsistent state.

**Bad Example:**
```
Database Agent: ✅ Creates users table
Backend Agent: ✅ Creates /auth/register endpoint
Frontend Agent: ❌ Fails to build login form
← Database and backend changes remain, but feature incomplete
```

**Good Example:**
```
Database Agent: ✅ Creates users table (checkpoint 1)
Backend Agent: ✅ Creates /auth/register endpoint (checkpoint 2)
Frontend Agent: ❌ Fails to build login form
Orchestrator: Rollback checkpoint 2 (remove endpoint), rollback checkpoint 1 (drop table)
← Clean state, can retry from scratch
```

## Orchestration Workflow Examples

### Example 1: Simple Feature (3 Agents)

**Feature:** "Add todo priority field"

```yaml
Task Breakdown:
  1. Database Agent:
     Task: Add 'priority' column (enum: low, medium, high)
     Duration: 5 minutes
     Dependencies: None
     Outputs: Migration file, updated schema

  2. Backend Agent:
     Task: Update TodoCreate/TodoUpdate schemas, add priority filter
     Duration: 10 minutes
     Dependencies: Database schema
     Inputs: Migration file from Database Agent
     Outputs: API endpoints with priority support

  3. Frontend Agent:
     Task: Add priority dropdown to CreateTodo form, add priority badge to TodoItem
     Duration: 15 minutes
     Dependencies: Backend API
     Inputs: API schema from Backend Agent
     Outputs: Updated UI components

Execution Order: Database → Backend → Frontend (Sequential, 30 min total)

Orchestrator Script:
  1. Execute Database Agent
  2. Validate migration file exists
  3. Execute Backend Agent with database schema
  4. Validate API endpoints updated
  5. Execute Frontend Agent with API schema
  6. Validate UI components render correctly
  7. Mark feature complete
```

### Example 2: Complex Feature (6 Agents)

**Feature:** "Add real-time collaborative editing"

```yaml
Task Breakdown:
  1. Architecture Agent:
     Task: Design WebSocket architecture, choose library (Socket.IO vs native)
     Duration: 30 minutes
     Dependencies: None
     Outputs: Architecture diagram, technology choice rationale

  2. Database Agent (Parallel with Backend Planning):
     Task: Add 'active_sessions' table, optimize todos table for concurrent updates
     Duration: 20 minutes
     Dependencies: Architecture decision
     Outputs: Database schema, indexes for performance

  3. Backend Agent:
     Task: Implement WebSocket server, conflict resolution (Operational Transform)
     Duration: 60 minutes
     Dependencies: Architecture, Database
     Outputs: WebSocket endpoints, message protocol

  4. Frontend Agent:
     Task: Integrate WebSocket client, real-time UI updates
     Duration: 45 minutes
     Dependencies: Backend WebSocket protocol
     Outputs: Real-time components, connection management

  5. Testing Agent:
     Task: Test conflict resolution, multiple concurrent users
     Duration: 40 minutes
     Dependencies: Backend + Frontend complete
     Outputs: Integration tests, E2E tests with multiple browsers

  6. Deployment Agent:
     Task: Configure WebSocket support (nginx, load balancer sticky sessions)
     Duration: 30 minutes
     Dependencies: All above
     Outputs: Updated infrastructure, deployment verified

Execution Order:
  Phase 1: Architecture Agent (30 min)
  Phase 2 (Parallel): Database Agent (20 min) + Backend planning (10 min)
  Phase 3: Backend Agent (60 min)
  Phase 4: Frontend Agent (45 min)
  Phase 5: Testing Agent (40 min)
  Phase 6: Deployment Agent (30 min)

Total Time: 30 + 20 + 60 + 45 + 40 + 30 = 225 min (~3.75 hours)
With parallelization: ~3.5 hours

Orchestrator Script:
  1. Execute Architecture Agent → get technology choice
  2. Execute Database + Backend in parallel (Database finishes first)
  3. Execute Backend with database schema
  4. Validate WebSocket protocol defined
  5. Execute Frontend with WebSocket protocol
  6. Execute Testing with full stack
  7. If tests pass → Execute Deployment
  8. If tests fail → Rollback Frontend/Backend changes, report issues
```

### Example 3: Debugging Workflow (Multi-Agent)

**Problem:** "Todos not loading for some users"

```yaml
Debugging Strategy:
  1. Monitoring Agent:
     Task: Check error logs, identify affected users, gather metrics
     Duration: 10 minutes
     Outputs: Error patterns (500 errors for users with >1000 todos)

  2. Database Agent:
     Task: Analyze query performance, check for N+1 queries
     Duration: 15 minutes
     Inputs: Affected user IDs from Monitoring Agent
     Outputs: Slow query identified (missing index on user_id + created_at)

  3. Backend Agent:
     Task: Add index, implement pagination to prevent loading all todos
     Duration: 20 minutes
     Inputs: Slow query from Database Agent
     Outputs: Migration file (index), updated API with pagination

  4. Testing Agent:
     Task: Reproduce issue, verify fix works for large datasets
     Duration: 15 minutes
     Inputs: Fix from Backend Agent
     Outputs: Load test results (1000+ todos load in <500ms)

  5. Deployment Agent:
     Task: Deploy fix to production, monitor metrics
     Duration: 10 minutes
     Inputs: Validated fix from Testing Agent
     Outputs: Deployed, metrics show 500 errors dropped to 0

Execution Order: Monitoring → Database → Backend → Testing → Deployment (70 min total)
```

## Explicit Non-Goals

This skill does NOT cover:

1. **AI Agent Frameworks**: Not about LangChain, AutoGPT, or multi-agent AI systems (focus on task orchestration, not AI architecture)

2. **Implementing Subagents**: Does not define how to build individual agents (see domain-specific skills: Frontend-Enhancer, Backend-Enhancer, etc.)

3. **Real-Time Orchestration Engines**: Not a tutorial on Airflow, Temporal, or Celery (focus on patterns, not tools)

4. **Human-Agent Collaboration**: Not about how humans interact with agents (focus on agent-to-agent coordination)

5. **Agent Training/Learning**: Not about improving agent performance over time (focus on deterministic orchestration)

6. **Multi-Tenant Agent Systems**: Not about isolating agents across different projects (focus on single-project coordination)

7. **Agent Monitoring Dashboards**: Not about building observability UIs (focus on validation patterns)

8. **Cross-Project Orchestration**: Not about coordinating agents across multiple codebases (focus on single Todo app)

## Skill Authority

**Version:** 1.0.0
**Created:** 2026-01-01
**Maintained By:** Senior Skill Creator
**Applies To:** Todo Application (Full-Stack)

## Related Skills

- **Frontend-Enhancer-Skill**: Implement frontend components (what Frontend Agent does)
- **Backend-Enhancer-Skill**: Implement backend services (what Backend Agent does)
- **Testing-QA-Skill**: Implement tests (what Testing Agent does)
- **Deployment-Strategy-Skill**: Deploy applications (what Deployment Agent does)
- **CI-CD-Automation-Skill**: Automate pipelines (complements orchestration)
- **Project-Context-Skill**: Understand project structure (context for all agents)

---

**Summary:** Use this skill to coordinate multiple specialized agents for complex features. Ensure clear task delegation, explicit dependencies, proper handoffs, and robust error handling. Avoid anti-patterns like unclear responsibilities, implicit ordering, and micromanaging. Validate outputs between stages and leverage parallel execution when possible.
