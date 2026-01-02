---
name: project-context
description: Use this skill when initializing the Todo project, before creating feature-specific skills (frontend, backend, DevOps, QA), or when clarifying project scope, architecture boundaries, or high-level decisions. This establishes the single source of truth for project-wide context.
---

# Project Context Skill

## Project Overview

**Name**: Todo Application
**Type**: Full-stack web application
**Target**: Production-ready task management system
**Users**: Individual users managing personal todo lists

**Purpose**: A production-grade Todo application demonstrating modern full-stack architecture with clear separation of concerns, RESTful API design, and professional deployment practices.

## Core Goals

1. **Production Quality**: Code must meet professional standards for security, performance, reliability, and maintainability
2. **CRUD Operations**: Complete Create, Read, Update, Delete functionality for todo items
3. **RESTful API**: Clean API contract between frontend and backend
4. **Data Persistence**: Reliable database storage with proper migrations
5. **User Experience**: Responsive, accessible frontend interface
6. **Deployability**: Container-ready application with CI/CD support

## Explicit Non-Goals

### Out of Scope (Current Phase)
- Multi-user authentication and authorization
- Real-time collaboration or WebSocket features
- Mobile native applications (iOS/Android)
- Advanced features: recurring tasks, reminders, notifications
- Third-party integrations (calendar sync, email, Slack, etc.)
- Offline-first architecture or PWA capabilities
- Internationalization (i18n) or localization
- Advanced analytics or reporting dashboards

### Intentionally Simple
- Single-user operation (no user accounts, sessions, or auth)
- Local deployment focus (cloud-native features deferred)
- Monolithic architecture (no microservices)

## High-Level Architecture

### Frontend
- **Technology**: Modern JavaScript framework (React, Vue, or Svelte)
- **Responsibilities**: UI rendering, user input, API consumption
- **Boundaries**: No direct database access; all data via backend API
- **Location**: `/frontend` or `/client` directory

### Backend
- **Technology**: Python-based REST API (FastAPI, Flask, or Django)
- **Responsibilities**: Business logic, API endpoints, data validation, database operations
- **Boundaries**: Stateless request handling; no frontend rendering
- **Location**: `/backend` or `/api` directory

### Database
- **Technology**: PostgreSQL or SQLite (production vs local)
- **Responsibilities**: Persistent storage for todo items
- **Schema**: Simple normalized design (todos table with id, title, description, status, timestamps)
- **Boundaries**: Only backend accesses database directly

### Deployment
- **Containerization**: Docker and Docker Compose
- **Environments**: Development (local), Staging (optional), Production
- **Infrastructure**: Cloud-agnostic design (AWS, GCP, Azure compatible)

## Architectural Assumptions (All Skills Must Respect)

### 1. API-First Design
- Backend exposes RESTful JSON API
- Frontend consumes API via HTTP/HTTPS
- API contract defined before implementation (OpenAPI/Swagger)

### 2. Separation of Concerns
- Frontend: presentation layer only
- Backend: business logic and data layer only
- Database: persistence layer only
- **No mixing**: Frontend cannot query DB; Backend cannot render UI

### 3. Data Flow
```
User Input → Frontend → HTTP Request → Backend → Database
                ↑                          ↓
                ← HTTP Response ← Backend ← Database Query Result
```

### 4. Environment Configuration
- Use `.env` files for configuration (never commit secrets)
- Support multiple environments (dev, test, prod)
- Backend API URL configurable in frontend

### 5. Error Handling
- Backend returns structured error responses (JSON with error codes)
- Frontend displays user-friendly error messages
- All errors logged appropriately

### 6. Testing Strategy
- Backend: Unit tests for business logic, integration tests for API endpoints
- Frontend: Component tests for UI, E2E tests for critical flows
- Database: Migration tests, schema validation
- Minimum 80% code coverage for backend

## Technology Constraints

### Must Use
- **Python 3.10+** for backend (already initialized with venv)
- **RESTful architecture** (no GraphQL, no RPC)
- **Relational database** (PostgreSQL or SQLite)
- **Docker** for containerization
- **Git** for version control

### Recommended
- **FastAPI** for backend (modern, fast, type-safe)
- **React** for frontend (industry standard, rich ecosystem)
- **SQLAlchemy** for ORM (if using Python)
- **pytest** for testing
- **GitHub Actions** for CI/CD

### Prohibited
- No serverless architecture (Lambda, Cloud Functions)
- No NoSQL databases (MongoDB, DynamoDB)
- No PHP, Ruby, or legacy frameworks
- No jQuery or outdated frontend libraries

## API Contract Principles

### Endpoints (Standard REST)
```
GET    /api/todos          - List all todos
POST   /api/todos          - Create new todo
GET    /api/todos/{id}     - Get single todo
PUT    /api/todos/{id}     - Update todo
DELETE /api/todos/{id}     - Delete todo
GET    /api/health         - Health check
```

### Request/Response Format
- **Content-Type**: `application/json`
- **Status Codes**: Follow HTTP standards (200, 201, 400, 404, 500)
- **Error Format**: `{"error": "message", "code": "ERROR_CODE"}`

### Todo Resource Schema
```json
{
  "id": "integer (auto-generated)",
  "title": "string (required, max 200 chars)",
  "description": "string (optional, max 2000 chars)",
  "status": "enum: pending|in_progress|completed",
  "created_at": "ISO 8601 timestamp",
  "updated_at": "ISO 8601 timestamp"
}
```

## Development Workflow Rules

### 1. Spec-Driven Development
- Always start with `/sp.specify` for new features
- Complete spec before writing code
- Validate spec with user before implementation

### 2. Plan Before Code
- Use `/sp.plan` for architectural decisions
- Document significant choices in ADRs via `/sp.adr`
- Break plans into testable tasks via `/sp.tasks`

### 3. TDD Enforcement
- Write tests first (Red phase)
- User must approve tests
- Then implement (Green phase)
- Then refactor (Refactor phase)

### 4. Smallest Viable Change
- No scope creep
- No unrelated refactoring
- No "improvements" beyond requirements
- Cite code with line references (file:line)

### 5. Documentation
- All PHRs recorded via automatic creation after requests
- ADRs for significant decisions
- API documentation in OpenAPI format
- README with setup instructions

## Quality Gates

### Before Any Code Merge
- [ ] All tests passing (unit + integration)
- [ ] Code coverage meets minimum (80%+)
- [ ] No security vulnerabilities (dependency scans)
- [ ] API contract validated
- [ ] Error handling implemented
- [ ] Logging added for debugging

### Before Production Deploy
- [ ] End-to-end tests passing
- [ ] Performance benchmarks met
- [ ] Database migrations tested
- [ ] Rollback plan documented
- [ ] Health checks operational
- [ ] Monitoring/alerting configured

## Security Requirements

1. **Input Validation**: All user input sanitized and validated
2. **SQL Injection**: Use parameterized queries only (via ORM)
3. **XSS Prevention**: Sanitize output in frontend
4. **CORS**: Configure properly for API access
5. **Secrets Management**: Never commit `.env`, use environment variables
6. **Dependencies**: Regular security audits (`pip audit`, `npm audit`)

## Performance Budgets

- **API Response Time**: < 200ms (p95) for CRUD operations
- **Frontend Load Time**: < 2s for initial page load
- **Database Queries**: < 50ms per query
- **Bundle Size**: Frontend < 500KB (gzipped)

## Invocation Context

### Use This Skill When:
1. Starting a new feature that needs project context
2. Another skill asks "What's the overall architecture?"
3. Clarifying what's in-scope vs out-of-scope
4. Resolving conflicts between skills (this skill wins)
5. Onboarding new AI agents or developers to the project

### Do NOT Use This Skill For:
- Implementation details (use feature-specific skills)
- Step-by-step coding instructions
- Framework-specific tutorials
- Troubleshooting specific bugs
- Writing tests or deployment scripts

## Cross-Skill Rules

1. **All skills inherit** these architectural constraints
2. **Frontend skill cannot** define backend API contracts (backend owns API)
3. **Backend skill cannot** make frontend UI decisions
4. **DevOps skill cannot** change application architecture
5. **QA skill cannot** relax quality gates

## Version & Governance

**Skill Version**: 1.0.0
**Created**: 2025-12-31
**Authority**: This skill supersedes conflicting guidance in other skills
**Amendment Process**: Changes require project lead approval + PHR documentation
