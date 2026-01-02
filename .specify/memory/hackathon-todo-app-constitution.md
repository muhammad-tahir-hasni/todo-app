# Hackathon Todo-App Phase I Constitution

## Vision

**CLI to Cloud-Native Evolution**

Transform a basic CLI todo application into a production-grade, cloud-native full-stack system through iterative, spec-driven development. Each phase builds on the previous, demonstrating evolution from simple command-line tool to enterprise-ready SaaS application with authentication, real-time features, and scalable infrastructure.

## Mission

**Spec-Driven Development with Claude Code + Spec-Kit Plus**

Leverage the Claude Code agentic AI system and Spec-Kit Plus methodology to build the Todo application through rigorous specification, planning, and validation cycles. All features begin as specifications, are broken into actionable tasks, implemented with quality gates, and validated before progression.

## Core Principles

### I. Agentic AI Architecture

**Multi-Agent Coordination:**
- **Master Orchestrator Agent**: Central coordinator, task breakdown, execution order, validation
- **Product-Architect-Agent**: Product vision, feature priorities, MVP scope decisions
- **UI-Frontend-Agent**: Frontend UX/UI, component architecture, accessibility, performance
- **Backend-API-Agent**: API design, database schema, business logic, data integrity
- **DevOps-Deployment-Agent**: CI/CD pipelines, infrastructure, monitoring, rollbacks
- **QA-Testing-Agent**: Test strategy, quality gates, coverage validation

**Agent Collaboration Rules:**
- No agent works without explicit task assignment from Master Orchestrator
- Clear boundaries: UI-Agent doesn't design APIs, Backend-Agent doesn't design UX
- Dependencies declared upfront (e.g., Backend API must exist before Frontend integration)
- Conflicts resolved through Master Orchestrator architectural review
- All outputs validated against acceptance criteria before phase completion

### II. Spec-Driven Development Workflow

**Mandatory Workflow (Plan → Tasks → Implement → Validate):**

1. **Specification Phase** (`/sp.specify`):
   - Product-Architect-Agent defines feature requirements in `specs/<feature>/spec.md`
   - Clarify ambiguities with `/sp.clarify` (5 targeted questions max)
   - User approves specification before proceeding

2. **Planning Phase** (`/sp.plan`):
   - Product-Architect-Agent + Backend-API-Agent create implementation plan in `specs/<feature>/plan.md`
   - Identify architectural decisions (ADRs created via `/sp.adr` if significant)
   - Define API contracts, database schema, component hierarchy
   - User approves plan before task generation

3. **Task Generation** (`/sp.tasks`):
   - Master Orchestrator breaks plan into actionable tasks in `specs/<feature>/tasks.md`
   - Dependency-ordered tasks (database → backend → frontend → testing)
   - Each task has acceptance criteria, test cases, file references
   - Cross-artifact consistency validated with `/sp.analyze`

4. **Implementation Phase** (`/sp.implement`):
   - Agents execute tasks in dependency order
   - Backend-API-Agent implements API endpoints and business logic
   - UI-Frontend-Agent implements components and user interactions
   - QA-Testing-Agent writes and executes tests for each task
   - All code changes committed with conventional commits (feat/fix/docs)

5. **Validation Phase**:
   - QA-Testing-Agent validates acceptance criteria met
   - Unit tests pass (coverage ≥80%)
   - Integration tests pass (API contracts validated)
   - E2E tests pass (user flows verified)
   - Master Orchestrator approves phase completion

6. **Documentation Phase**:
   - Auto-generate API docs (OpenAPI/Swagger from FastAPI)
   - Update README.md with new features
   - Create migration guides if breaking changes
   - Document in Prompt History Records (PHRs) via `/sp.phr`

### III. Phased Development Strategy

**Phase I: Basic (MVP - Core CRUD)**
- **Goal**: Functional todo list with local persistence
- **Features**: Create, Read, Update, Delete todos; Basic CLI interface; Local JSON storage
- **Tech Stack**: Python (CLI), JSON file storage
- **Success Criteria**: Users can manage todos via command line
- **Duration**: 1-2 days
- **Deliverables**: `/src/todo_cli.py`, `README.md`, unit tests

**Phase II: Intermediate (Web + Database)**
- **Goal**: Web-based UI with persistent database
- **Features**: React frontend, FastAPI backend, PostgreSQL database, Basic authentication
- **Tech Stack**: React + TypeScript, FastAPI, PostgreSQL, Docker
- **Success Criteria**: Users can manage todos via web interface with authentication
- **Duration**: 3-4 days
- **Deliverables**: `/frontend`, `/backend`, `docker-compose.yml`, API docs

**Phase III: Advanced (Cloud-Native + Real-Time)**
- **Goal**: Production-ready SaaS with advanced features
- **Features**: Cloud deployment, Real-time updates (SSE/WebSocket), User management, Analytics, Notifications
- **Tech Stack**: AWS/Render, Redis, Celery, React Query, Monitoring (Prometheus/Grafana)
- **Success Criteria**: Multi-user SaaS deployed to cloud with 99.9% uptime
- **Duration**: 5-7 days
- **Deliverables**: CI/CD pipelines, monitoring dashboards, load testing results

**Phase IV: Bonus (Enterprise Features)**
- **Goal**: Enterprise-grade capabilities
- **Features**: Team collaboration, Role-based access, Audit logs, API rate limiting, White-label customization
- **Tech Stack**: Microservices, Kubernetes, OAuth2, GraphQL (optional)
- **Success Criteria**: Multi-tenant SaaS with enterprise security and scalability
- **Duration**: 7-10 days (optional)
- **Deliverables**: Microservices architecture, Kubernetes manifests, SOC 2 compliance docs

### IV. Quality Standards (NON-NEGOTIABLE)

**Code Quality:**
- All code follows Coding-Standards-Skill patterns
- Linting passes (flake8, black for Python; ESLint, Prettier for TypeScript)
- No hardcoded secrets (use environment variables)
- Type hints required (Python 3.11+, TypeScript strict mode)
- Code review by QA-Testing-Agent before merge

**Testing Requirements:**
- **Unit Tests**: 80% minimum coverage for all business logic
- **Integration Tests**: All API endpoints tested with success/failure cases
- **E2E Tests**: Critical user flows (create todo, complete todo, delete todo)
- **Test Pyramid**: 70% unit, 20% integration, 10% E2E
- **CI Pipeline**: All tests must pass before merge to main

**Performance Budgets:**
- Frontend bundle: <500 KB (gzipped)
- API response time (p95): <500ms
- Database query time (p95): <100ms
- Lighthouse score: >90 (Phase II+)
- Page load time (LCP): <2.5s (Phase II+)

**Security Requirements:**
- OWASP Top 10 mitigations implemented (Phase II+)
- Authentication: JWT tokens with httpOnly cookies
- Authorization: User ownership checks on all resources
- Input validation: Pydantic schemas (backend), Zod schemas (frontend)
- SQL injection prevention: ORM only (SQLAlchemy), no raw SQL
- XSS prevention: React automatic escaping, CSP headers
- Secrets management: Environment variables, never in git

### V. Documentation Standards

**Required Documentation:**
- **README.md**: Quick start, installation, tech stack, project structure
- **CLAUDE.md**: Claude Code rules, PHR policies, ADR guidelines, agent coordination
- **API Documentation**: Auto-generated from OpenAPI (FastAPI `/docs` endpoint)
- **Changelog**: Auto-generated from conventional commits
- **Architecture Diagrams**: System overview, data flow, deployment architecture

**Prompt History Records (PHRs):**
- Created automatically after every user prompt via `/sp.phr`
- Stored in `history/prompts/` (constitution, feature-specific, or general)
- Format: YAML frontmatter + prompt + response + outcome + evaluation
- Captures: ID, title, stage, date, model, feature, files, tests, labels, links

**Architecture Decision Records (ADRs):**
- Created for architecturally significant decisions via `/sp.adr`
- Stored in `history/adr/`
- Format: Title, Status, Context, Decision, Consequences, Alternatives
- Examples: "Use PostgreSQL over MongoDB", "Choose SSE over WebSocket for real-time updates"

### VI. Deliverables Structure

**Required Directory Structure:**
```
todo-app/
├── frontend/                 # React application (Phase II+)
│   ├── src/
│   │   ├── components/       # Reusable UI components
│   │   ├── pages/            # Page components (TodoList, Login, Settings)
│   │   ├── hooks/            # Custom React hooks (useTodos, useAuth)
│   │   ├── api/              # API client (todoApi, authApi)
│   │   └── types/            # TypeScript interfaces
│   ├── public/               # Static assets
│   └── package.json
├── backend/                  # FastAPI application (Phase II+)
│   ├── app/
│   │   ├── api/              # API routes (todos.py, auth.py)
│   │   ├── models/           # SQLAlchemy models (todo.py, user.py)
│   │   ├── schemas/          # Pydantic schemas (todo.py, user.py)
│   │   ├── services/         # Business logic (todo_service.py)
│   │   └── core/             # Configuration, database, auth
│   ├── tests/                # Backend tests
│   └── requirements.txt
├── src/                      # CLI application (Phase I)
│   └── todo_cli.py
├── specs/                    # Feature specifications
│   ├── basic-crud/
│   │   ├── spec.md
│   │   ├── plan.md
│   │   └── tasks.md
│   ├── web-interface/
│   └── real-time-updates/
├── history/
│   ├── prompts/              # Prompt History Records
│   │   ├── constitution/
│   │   ├── basic-crud/       # Feature-specific PHRs
│   │   └── general/
│   └── adr/                  # Architecture Decision Records
├── .specify/
│   ├── memory/
│   │   └── constitution.md   # This file
│   └── templates/            # Spec/Plan/Task templates
├── .claude/
│   ├── skills/               # 25 comprehensive skills
│   └── commands/             # Custom slash commands
├── .github/
│   └── workflows/            # CI/CD pipelines (Phase II+)
│       ├── ci.yml
│       └── cd.yml
├── docs/                     # Additional documentation
├── docker-compose.yml        # Local development (Phase II+)
├── README.md                 # Project overview
├── CLAUDE.md                 # Claude Code configuration
└── CHANGELOG.md              # Auto-generated from commits
```

**Phase-Specific Deliverables:**

**Phase I (Basic CLI):**
- `/src/todo_cli.py` - CLI application with CRUD operations
- `README.md` - Installation and usage instructions
- Unit tests with pytest
- `todos.json` - Local storage format example

**Phase II (Web + Database):**
- `/frontend` - Complete React application
- `/backend` - Complete FastAPI application
- `docker-compose.yml` - PostgreSQL, Redis, backend, frontend services
- API documentation at `/docs` (Swagger UI)
- `.env.example` - Environment variable template
- Migration scripts (Alembic)

**Phase III (Cloud-Native):**
- `.github/workflows/ci.yml` - Lint, test, build, security scan
- `.github/workflows/cd.yml` - Deploy to staging/production
- Monitoring dashboards (Grafana)
- Load testing results (Locust)
- Infrastructure as Code (if using AWS/GCP)

## Evaluation Metrics

### Functionality (40%)

**Feature Completeness:**
- All MVP features implemented per specification
- User can perform all CRUD operations (create, read, update, delete todos)
- Authentication works (Phase II+): Users can register, login, logout
- Authorization works (Phase II+): Users can only access their own todos
- Real-time updates work (Phase III+): Changes sync across clients

**User Experience:**
- UI is intuitive and responsive
- Error messages are clear and actionable
- Loading states prevent user confusion
- Optimistic updates provide instant feedback (Phase II+)
- Accessibility: Keyboard navigation, ARIA labels, color contrast WCAG AA

**API Contracts:**
- All endpoints follow RESTful conventions (GET, POST, PUT, DELETE)
- Response formats are consistent (success/error schemas)
- Status codes are semantically correct (200, 201, 400, 401, 404, 500)
- Pagination implemented for list endpoints (Phase II+)
- API documentation accurate and complete (Phase II+)

### Code Quality (30%)

**Architecture:**
- Follows skill patterns (Frontend-Enhancer, Backend-Enhancer, Feature-Generator)
- Clear separation of concerns (routes, services, models, components)
- No business logic in controllers (thin controllers, fat services)
- Dependency injection used (FastAPI `Depends`, React hooks)
- No hardcoded values (configuration via environment variables)

**Code Standards:**
- Linting passes: flake8, black (Python); ESLint, Prettier (TypeScript)
- Type annotations: Python 3.11+ type hints, TypeScript strict mode
- Naming conventions: snake_case (Python), camelCase (TypeScript), PascalCase (classes/components)
- Docstrings: Google style (Python), JSDoc (TypeScript) for public APIs
- Error handling: Try/except with specific exceptions, no bare `except`

**Security:**
- No secrets in git (`.env` in `.gitignore`)
- SQL injection prevented (ORM only, no raw SQL)
- XSS prevented (React escaping, CSP headers)
- Authentication secure (bcrypt password hashing, JWT tokens)
- Authorization enforced (user ownership checks on all resources)

**Performance:**
- No N+1 queries (eager loading with joinedload)
- Database indexes on foreign keys and frequently queried columns
- API responses paginated (prevent large payloads)
- Frontend bundle optimized (<500 KB gzipped)
- Images optimized (WebP, lazy loading)

### QA Tests (20%)

**Test Coverage:**
- Unit tests: ≥80% coverage for business logic
- Integration tests: All API endpoints with success/failure cases
- E2E tests: Critical user flows (create, complete, delete todo)
- Test pyramid maintained: 70% unit, 20% integration, 10% E2E

**Test Quality:**
- Tests are readable (AAA pattern: Arrange, Act, Assert)
- Tests are isolated (no shared state, independent execution)
- Tests are deterministic (no flaky tests)
- Test data is realistic (representative of production)
- Edge cases covered (empty input, max length, special characters)

**CI/CD Integration:**
- All tests run in CI pipeline (GitHub Actions)
- Pipeline fails if any test fails
- Coverage reports generated (Codecov)
- Quality gates enforced (coverage ≥80%, linting passes, security scan clean)

### Documentation (10%)

**Completeness:**
- README.md includes quick start, installation, tech stack, project structure
- API documentation auto-generated and accessible at `/docs`
- All public functions/classes have docstrings
- Architecture diagrams show system overview
- Changelog auto-generated from conventional commits

**Clarity:**
- README.md has clear headings and sections
- Code examples are concise and runnable
- Troubleshooting section addresses common issues
- Contributing guide explains PR workflow (if applicable)

**Accuracy:**
- Documentation matches implementation
- No outdated references (e.g., old API endpoints)
- Environment variables documented in `.env.example`
- Version compatibility specified (Python 3.11+, Node 18+)

## Workflow Rules

### Agent Coordination Protocol

**Task Assignment (Master Orchestrator → Subagents):**
1. Master Orchestrator receives high-level objective
2. Breaks objective into phases and tasks
3. Assigns tasks to appropriate subagents with clear acceptance criteria
4. Defines execution order and dependencies
5. Monitors progress and validates outputs

**Example Task Assignment:**
```yaml
Task: Implement Todo CRUD API
Assigned To: Backend-API-Agent
Dependencies: Database schema defined (Product-Architect-Agent)
Acceptance Criteria:
  - POST /api/todos creates todo (returns 201)
  - GET /api/todos lists todos (pagination, returns 200)
  - PUT /api/todos/{id} updates todo (returns 200)
  - DELETE /api/todos/{id} deletes todo (returns 204)
  - All endpoints require authentication (return 401 if not authenticated)
  - All endpoints have unit + integration tests (coverage ≥80%)
Validation: QA-Testing-Agent runs tests, Master Orchestrator approves
```

**Inter-Agent Communication:**
- Backend-API-Agent defines API contracts → UI-Frontend-Agent implements client
- Product-Architect-Agent defines features → UI-Frontend-Agent designs UX flows
- All agents output to Master Orchestrator for validation
- Conflicts escalated to Master Orchestrator for architectural review

**Phase Completion Checklist:**
- [ ] All tasks completed with acceptance criteria met
- [ ] QA tests pass (unit, integration, E2E)
- [ ] Code quality checks pass (linting, type checking)
- [ ] Security scan clean (no critical vulnerabilities)
- [ ] Documentation updated (README, API docs, changelog)
- [ ] Master Orchestrator approves phase completion

### Development Workflow (Per Feature)

**Step 1: Specification (`/sp.specify`)**
- Product-Architect-Agent writes `specs/<feature>/spec.md`
- Includes: User stories, acceptance criteria, constraints, non-goals
- Clarifications resolved with `/sp.clarify` (5 questions max)
- User approves before proceeding

**Step 2: Planning (`/sp.plan`)**
- Product-Architect-Agent + Backend-API-Agent write `specs/<feature>/plan.md`
- Includes: Architecture decisions, API contracts, database schema, component hierarchy
- ADRs created for significant decisions via `/sp.adr`
- User approves before task generation

**Step 3: Task Breakdown (`/sp.tasks`)**
- Master Orchestrator generates `specs/<feature>/tasks.md`
- Tasks are dependency-ordered (database → backend → frontend → testing)
- Each task has: Description, acceptance criteria, test cases, file references
- Cross-artifact consistency validated with `/sp.analyze`

**Step 4: Implementation (`/sp.implement`)**
- Master Orchestrator executes tasks in order
- Backend-API-Agent: Implements API endpoints, business logic, database models
- UI-Frontend-Agent: Implements components, pages, API integration
- QA-Testing-Agent: Writes and runs tests for each task
- Conventional commits: `feat(todos): add create todo endpoint`

**Step 5: Validation**
- QA-Testing-Agent runs all tests (unit, integration, E2E)
- Coverage validated (≥80%)
- Security scan clean (Bandit for Python, npm audit for TypeScript)
- Master Orchestrator reviews outputs against acceptance criteria

**Step 6: Documentation**
- API docs auto-generated (OpenAPI from FastAPI)
- README.md updated with new features
- PHR created via `/sp.phr`
- Changelog updated (conventional-changelog)

### Git Workflow

**Branch Strategy:**
- `main` - Production-ready code (protected)
- `develop` - Integration branch (optional for larger teams)
- `feature/<feature-name>` - Feature branches (e.g., `feature/basic-crud`)

**Commit Convention:**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Types:**
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation only
- `test`: Add/update tests
- `refactor`: Code change (no feature/fix)
- `chore`: Build/tooling changes

**Example:**
```
feat(todos): add create todo API endpoint

Implement POST /api/todos endpoint with Pydantic validation.
Includes unit tests and integration tests.

Closes #123
```

**PR Workflow:**
1. Create feature branch from `main`
2. Implement feature with conventional commits
3. Run tests locally (`pytest`, `npm test`)
4. Push to GitHub
5. CI pipeline runs (lint, test, build, security scan)
6. Code review by QA-Testing-Agent (if multi-person team)
7. Merge to `main` after approval
8. CD pipeline deploys to staging (Phase II+)

## Technology Stack

### Phase I: Basic CLI

**Language:** Python 3.11+
**Storage:** JSON file (`todos.json`)
**CLI Framework:** argparse or Click
**Testing:** pytest
**Linting:** flake8, black

### Phase II: Intermediate (Web + Database)

**Frontend:**
- React 18 + TypeScript
- React Query (data fetching)
- React Hook Form + Zod (forms)
- Tailwind CSS (styling)
- Vite (build tool)

**Backend:**
- Python 3.11 + FastAPI
- SQLAlchemy (ORM)
- Alembic (migrations)
- Pydantic (validation)
- bcrypt (password hashing)
- python-jose (JWT tokens)

**Database:**
- PostgreSQL 15

**DevOps:**
- Docker + Docker Compose
- pytest (backend tests)
- Vitest + React Testing Library (frontend tests)

### Phase III: Advanced (Cloud-Native)

**Additional Stack:**
- Redis (caching)
- Celery (background jobs)
- Server-Sent Events (real-time updates)
- Prometheus + Grafana (monitoring)
- GitHub Actions (CI/CD)
- Render or AWS (cloud hosting)

**Testing:**
- Playwright (E2E tests)
- Locust (load testing)
- Coverage.py + Codecov (coverage tracking)

### Phase IV: Bonus (Enterprise)

**Optional Stack:**
- Kubernetes (orchestration)
- OAuth2 (SSO)
- GraphQL (alternative to REST)
- Microservices architecture
- Event streaming (Kafka)

## Governance

### Constitution Authority

**Hierarchy of Rules:**
1. **Constitution** (this file) - Highest authority, defines vision, mission, principles, workflow
2. **Skills** (25 comprehensive skills) - Implementation patterns, best practices, anti-patterns
3. **Specifications** (`specs/<feature>/spec.md`) - Feature-specific requirements
4. **Plans** (`specs/<feature>/plan.md`) - Implementation strategies
5. **Tasks** (`specs/<feature>/tasks.md`) - Executable work items

**Conflict Resolution:**
- Constitution supersedes all other documents
- Skills provide guidance, not absolute rules (can deviate with justification)
- Specifications must align with Constitution principles (scope, quality, workflow)
- Master Orchestrator resolves conflicts between agents or documents

### Amendment Process

**When to Amend:**
- Vision or mission changes (e.g., pivot from CLI to mobile-first)
- New phase added (e.g., Phase V: Mobile Native Apps)
- Quality standards updated (e.g., increase coverage to 90%)
- Technology stack changes (e.g., switch from PostgreSQL to MongoDB)

**Amendment Procedure:**
1. Propose amendment with rationale (why change is needed)
2. Document impact on existing work (what breaks, what needs migration)
3. Get user approval
4. Update Constitution with version bump and amendment date
5. Create migration plan if needed (e.g., refactor tests for new coverage target)
6. Create ADR documenting decision via `/sp.adr`

### Compliance Enforcement

**All agents must:**
- Verify Constitution compliance before starting any task
- Reject features that violate principles (e.g., hardcoded secrets, <80% test coverage)
- Escalate conflicts to Master Orchestrator
- Document deviations with justification (captured in PHRs)

**Master Orchestrator must:**
- Review all phase completions against Constitution criteria
- Reject work that doesn't meet quality standards
- Ensure phased progression (can't skip Phase I to jump to Phase III)
- Maintain architectural consistency across features

**Quality Gates (NON-NEGOTIABLE):**
- [ ] Linting passes (flake8, ESLint)
- [ ] Type checking passes (mypy, TypeScript strict)
- [ ] Tests pass (unit, integration, E2E)
- [ ] Coverage ≥80%
- [ ] Security scan clean (no critical vulnerabilities)
- [ ] No secrets in git
- [ ] Documentation updated (README, API docs, PHRs)

**Violation Consequences:**
- Work rejected and returned to agent for fixes
- Phase progression blocked until compliance achieved
- Repeated violations trigger Constitution review (are standards too strict?)

---

**Version**: 1.0.0
**Ratified**: 2026-01-01
**Last Amended**: 2026-01-01
**Next Review**: After Phase I completion
