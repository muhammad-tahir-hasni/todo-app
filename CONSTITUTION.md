<!--
Sync Impact Report:
- Version change: N/A → 1.0.0 (Initial constitution for Phase I - CLI In-Memory Version)
- Modified principles: N/A (new constitution)
- Added sections: Vision, Mission, Core Principles (5), Phases, Agents/Subagents, Workflow Rules, Deliverables, Evaluation Metrics, Governance
- Removed sections: N/A
- Templates requiring updates:
  ✅ Constitution created (aligns with existing hackathon constitution in .specify/memory/)
  ⚠ Pending: Verify spec-template.md alignment (when created)
  ⚠ Pending: Verify plan-template.md alignment (when created)
  ⚠ Pending: Verify tasks-template.md alignment (when created)
- Follow-up TODOs: None
-->

# Hackathon Todo-App Phase I Constitution
## CLI In-Memory Version

## Vision

**From CLI to Distributed Cloud-Native AI-Powered System**

Transform a simple command-line todo application into a sophisticated, distributed, cloud-native AI-powered system through iterative, spec-driven development. This constitution governs Phase I (CLI In-Memory Version), establishing the foundation for future evolution to web-based, database-backed, cloud-native, and AI-enhanced implementations.

**Evolution Path:**
- **Phase I**: CLI with in-memory storage → Simple, testable, modular foundation
- **Phase II**: Intermediate features → Priorities, tags, search, filtering, sorting
- **Phase III**: Advanced features → Recurring tasks, reminders, multi-language support
- **Bonus**: Cloud-native blueprints → Voice commands, distributed architecture, reusable intelligence

## Mission

**Build Todo-App Features with Automated Agents**

Leverage Claude Code and Spec-Kit Plus methodologies to build the Todo application through automated multi-agent coordination. Each agent specializes in a specific domain (UI, backend, QA), working under the Master Orchestrator's coordination to maintain clean code, modularity, and comprehensive testability throughout the development lifecycle.

**Core Values:**
- **Clean Code**: Readable, maintainable, following Python PEP 8 standards
- **Modularity**: Separation of concerns (UI, storage, business logic)
- **Testability**: Every feature has corresponding tests (≥80% coverage)
- **Spec-Driven**: All work begins with specifications and approval

## Core Principles

### I. Agentic AI Architecture

**Multi-Agent Coordination System**

This project operates through a coordinated multi-agent system where each agent has clear responsibilities and boundaries:

**Agents:**
- **Master Orchestrator Agent**: Coordinates all subagents, breaks down high-level objectives into tasks, assigns work, validates outputs, ensures architectural coherence, manages dependencies
- **UI-Agent**: Designs CLI prompts, output formatting, user interaction flows, input validation messages, help text, error displays
- **Backend-Agent**: Implements in-memory storage (Python data structures), CRUD functions, business logic, data validation, state management
- **QA-Agent**: Generates test cases, writes pytest tests, validates feature completeness, ensures test coverage ≥80%, runs test suites

**Coordination Rules:**
- Master Orchestrator MUST assign all tasks explicitly (no agent self-assigns)
- Each agent operates ONLY within its domain (UI-Agent does NOT write storage logic)
- Dependencies MUST be declared upfront (e.g., Backend storage exists before UI integrates)
- Conflicts escalated to Master Orchestrator for resolution
- All outputs validated against acceptance criteria before phase completion

### II. Spec-Driven Development Workflow (NON-NEGOTIABLE)

**Mandatory Five-Step Process**

Every feature MUST follow this workflow. No implementation without specification approval.

**Step 1: Define Constitution & Specs**
- Master Orchestrator or Product-Architect defines feature requirements in `/sp.specifications/<feature>.md`
- Includes: User stories, acceptance criteria, constraints, non-goals
- User MUST approve specification before proceeding to planning

**Step 2: Generate Master Plan**
- Master Orchestrator creates implementation plan in `/sp.plan/plan.md`
- Includes: Architecture decisions, module breakdown, data structures, function signatures
- Identifies risks, trade-offs, and complexity early
- User MUST approve plan before task breakdown

**Step 3: Task Breakdown to Subagents**
- Master Orchestrator generates actionable tasks in `/sp.task/tasks.md`
- Tasks dependency-ordered (storage → business logic → UI → tests)
- Each task assigned to appropriate agent (UI-Agent, Backend-Agent, QA-Agent)
- Each task has: Description, acceptance criteria, test cases, file references

**Step 4: Implement Features via Claude Code**
- Agents execute assigned tasks in dependency order
- Backend-Agent implements storage and business logic in `/src`
- UI-Agent implements CLI interface and formatting
- QA-Agent writes tests in `/tests`
- All code follows Python 3.11+ standards (type hints, docstrings, PEP 8)

**Step 5: Run QA / Test Scripts**
- QA-Agent validates all acceptance criteria met
- pytest suite runs (all tests MUST pass)
- Coverage validated (≥80% for business logic)
- Master Orchestrator approves task completion

**Workflow Violations:**
- Implementation without approved spec → REJECTED
- Skipping plan step → REJECTED
- Task execution out of dependency order → REJECTED
- Tests not written → Implementation INCOMPLETE
- Coverage <80% → REJECTED until remediated

### III. Clean Code & Modularity Standards (NON-NEGOTIABLE)

**Code Quality Requirements**

All code MUST adhere to these standards. Non-compliance results in rejection and rework.

**Python Standards:**
- Follow PEP 8 style guide (enforced via flake8)
- Use type hints for all functions (Python 3.11+ syntax)
- Write docstrings for all public functions (Google style)
- Maximum function length: 50 lines (complex functions MUST be decomposed)
- Maximum file length: 500 lines (split into modules if exceeded)
- No hardcoded values (use constants or configuration)

**Modularity Requirements:**
- Separation of concerns: UI, storage, business logic in separate modules
- Single Responsibility Principle: Each function does ONE thing
- Dependency Injection: Functions receive dependencies as parameters (no global state)
- Clear interfaces: Module boundaries explicit (e.g., `storage.py` exposes `add_todo()`, `get_todos()`)

**Example Module Structure (Phase I):**
```
/src
├── todo_cli.py        # Main entry point, CLI interface (UI-Agent)
├── storage.py         # In-memory storage (Backend-Agent)
├── models.py          # Data models (Todo class)
├── validators.py      # Input validation
└── utils.py           # Helper functions

/tests
├── test_storage.py    # Storage tests (QA-Agent)
├── test_models.py     # Model tests
└── test_cli.py        # CLI integration tests
```

**Anti-Patterns (FORBIDDEN):**
- God objects (classes doing everything) → Split into focused classes
- Global mutable state (global variables modified everywhere) → Use function parameters
- Magic numbers (hardcoded 42, 100) → Define as named constants
- Copy-paste code → Extract to reusable functions
- No error handling → All I/O and user input MUST have try/except

### IV. Test-First Development (NON-NEGOTIABLE)

**Mandatory Testing Discipline**

Tests are NOT optional. All code MUST have corresponding tests written BEFORE or DURING implementation.

**Testing Requirements:**
- **Coverage**: ≥80% line coverage for all modules in `/src` (excluding CLI entry point)
- **Test Pyramid**:
  - 70% unit tests (test individual functions in isolation)
  - 20% integration tests (test module interactions)
  - 10% end-to-end tests (test full user flows)
- **Test Framework**: pytest with pytest-cov for coverage reporting
- **Test Naming**: `test_<function_name>_<scenario>` (e.g., `test_add_todo_success`)

**Test Quality Standards:**
- Tests MUST be isolated (no dependencies between tests)
- Tests MUST be deterministic (same input → same output, always)
- Tests MUST use AAA pattern (Arrange, Act, Assert)
- Tests MUST cover edge cases (empty input, max length, invalid data)
- Tests MUST include both success and failure scenarios

**Example Test:**
```python
def test_add_todo_success():
    """Test adding a valid todo returns todo with ID"""
    # Arrange
    storage = TodoStorage()
    todo_data = {"title": "Buy groceries", "description": "Milk, eggs, bread"}

    # Act
    result = storage.add_todo(todo_data)

    # Assert
    assert result["id"] is not None
    assert result["title"] == "Buy groceries"
    assert result["completed"] is False
```

**CI/CD Integration (Phase II+):**
- All tests run automatically on git push (GitHub Actions)
- PR cannot merge if tests fail
- Coverage report posted to PR comments
- Linting enforced (flake8) in CI pipeline

### V. Incremental Feature Development

**Progressive Enhancement Strategy**

Features MUST be built incrementally, with each increment fully tested and validated before proceeding to the next.

**Incremental Approach:**
- Start with simplest working version (MVP)
- Validate with tests and user feedback
- Add enhancements in small, testable increments
- Each increment passes all quality gates before next begins

**Example: Add Todo Feature**
- **Increment 1**: Add todo with title only (minimal viable)
- **Increment 2**: Add description field (enhancement)
- **Increment 3**: Add validation (title max 200 chars, description max 1000 chars)
- **Increment 4**: Add error handling (duplicate detection, empty title rejection)

**Benefits:**
- Early validation (catch issues when code is small)
- Easy rollback (revert one increment, not entire feature)
- Continuous integration (main branch always works)
- Clear progress tracking (each increment = measurable progress)

## Phases

### Phase I: Basic CLI Features (Current Phase)

**Goal**: Functional CLI todo list with core CRUD operations and in-memory storage.

**Features:**
- **Add Todo**: Create new todo with title and optional description
- **View Todos**: List all todos with ID, title, status (completed/pending)
- **Update Todo**: Edit todo title and description
- **Delete Todo**: Remove todo by ID
- **Toggle Todo**: Mark todo as completed or pending

**Technical Constraints:**
- Language: Python 3.11+
- Storage: In-memory (Python list/dict, data lost on exit)
- Interface: CLI (argparse or Click)
- Testing: pytest with ≥80% coverage

**Success Criteria:**
- All 5 CRUD operations work via CLI commands
- Data persists during session (lost on exit is acceptable for Phase I)
- All tests pass (unit + integration)
- Code follows clean code standards (PEP 8, type hints, docstrings)

**Duration**: 1-2 days

**Deliverables:**
- `/src/todo_cli.py` - Main CLI entry point
- `/src/storage.py` - In-memory storage implementation
- `/src/models.py` - Todo data model
- `/tests/test_*.py` - Test suite (≥80% coverage)
- `README.md` - Installation and usage instructions
- `/sp.specifications/phase-1-basic.md` - Feature specification
- `/sp.plan/plan.md` - Implementation plan
- `/sp.task/tasks.md` - Task breakdown

### Phase II: Intermediate Features

**Goal**: Enhanced todo management with priorities, tags, search, and sorting.

**Features:**
- **Priorities**: Assign priority levels (low, medium, high, urgent)
- **Tags**: Add multiple tags to todos (e.g., #work, #personal, #urgent)
- **Search**: Find todos by keyword in title or description
- **Filter**: Filter by status, priority, or tags
- **Sort**: Sort by creation date, priority, or alphabetically

**Technical Enhancements:**
- Add `priority` field to Todo model (enum: low, medium, high, urgent)
- Add `tags` field (list of strings)
- Add `created_at` timestamp
- Implement search/filter/sort functions

**Success Criteria:**
- All intermediate features work via CLI
- Search returns relevant results
- Filters combine logically (AND/OR operations)
- Tests cover all new features (≥80% coverage maintained)

**Duration**: 2-3 days

### Phase III: Advanced Features

**Goal**: Production-ready features for real-world usage.

**Features:**
- **Recurring Tasks**: Define repeating todos (daily, weekly, monthly)
- **Reminders**: Set due dates and receive notifications
- **Multi-Language**: Support English, Spanish, French
- **Persistence**: Save todos to file (JSON) for persistence across sessions

**Technical Enhancements:**
- Add `recurrence` field (frequency, next_occurrence)
- Add `due_date` and `reminder_time` fields
- Implement i18n with gettext
- Add file-based persistence (load on start, save on exit)

**Success Criteria:**
- Recurring tasks auto-generate next occurrence
- Reminders trigger at specified time
- UI displays in selected language
- Data persists across application restarts

**Duration**: 3-5 days

### Bonus: Cloud-Native & AI Features (Optional)

**Goal**: Showcase advanced architecture and AI integration.

**Features:**
- **Cloud-Native Blueprints**: Containerize app (Docker), deploy to cloud
- **Voice Commands**: Add todos via voice input (speech-to-text)
- **Reusable Intelligence**: AI-powered task suggestions, auto-categorization

**Technical Enhancements:**
- Dockerfile for containerization
- REST API for remote access
- Integration with OpenAI API for intelligent features
- Cloud deployment (AWS Lambda, Google Cloud Functions)

**Success Criteria:**
- App runs in Docker container
- Voice commands transcribe and create todos
- AI suggests relevant tags based on todo content

**Duration**: 5-7 days (optional, if time permits)

## Agents/Subagents

### Master Orchestrator Agent

**Role**: Central coordinator and decision-maker for the entire system.

**Responsibilities:**
- Break high-level objectives into executable tasks
- Assign tasks to appropriate subagents (UI, Backend, QA)
- Define execution order and dependencies
- Validate all outputs against acceptance criteria
- Resolve conflicts between agents
- Maintain architectural coherence and scope control
- Approve phase completion and trigger next phase

**Constraints:**
- Does NOT write UI, backend, or test code directly
- Does NOT design low-level implementations
- Coordinates, validates, and decides ONLY

**Output Format:**
1. Current System Phase
2. Objective
3. Task Breakdown
4. Assigned Subagents
5. Execution Order
6. Validation Criteria
7. Next Phase Trigger

### UI-Agent (CLI Specialist)

**Role**: CLI prompt design, output formatting, and user interaction flows.

**Responsibilities:**
- Design CLI command structure (add, list, update, delete, toggle)
- Format output (tables, colored text, progress indicators)
- Write help text and usage examples
- Handle user input validation messages
- Design error displays (clear, actionable error messages)

**Constraints:**
- Does NOT implement storage or business logic
- Does NOT write tests (QA-Agent responsibility)
- Stays within CLI/UX domain

**Output Format:**
1. UI Goal
2. User Interaction Flow
3. CLI Command Design
4. Output Formatting Strategy
5. Error Handling UX
6. Dependencies on Backend-Agent

### Backend-Agent (Storage & Logic Specialist)

**Role**: In-memory storage implementation and business logic.

**Responsibilities:**
- Design data structures (Python list/dict for todos)
- Implement CRUD functions (add, get, update, delete)
- Write business logic (validation, uniqueness checks)
- Define data models (Todo class with attributes)
- Handle state management (in-memory during session)

**Constraints:**
- Does NOT design CLI interface
- Does NOT write tests (QA-Agent responsibility)
- Stays within storage and business logic domain

**Output Format:**
1. Storage Goal
2. Data Model Design
3. CRUD Function Signatures
4. Business Logic Rules
5. Validation Strategy
6. Dependencies on UI-Agent

### QA-Agent (Testing Specialist)

**Role**: Test generation, validation, and quality assurance.

**Responsibilities:**
- Generate test cases for all features
- Write pytest tests (unit, integration, E2E)
- Validate feature completeness against acceptance criteria
- Run test suites and report coverage (≥80% required)
- Identify edge cases and write tests for them

**Constraints:**
- Does NOT implement features (Backend-Agent/UI-Agent responsibility)
- Does NOT design UI or backend architecture
- Stays within testing and validation domain

**Output Format:**
1. Testing Goal
2. Test Case Design
3. Coverage Strategy
4. Edge Case Identification
5. Validation Results
6. Dependencies on Backend-Agent and UI-Agent

## Workflow Rules

### Step 1: Define Constitution & Specs

**Who**: Master Orchestrator or Product-Architect-Agent
**Output**: `/sp.specifications/<feature>.md`

**Process:**
1. Identify feature to implement (e.g., "Add Todo")
2. Write specification document:
   - **User Stories**: As a user, I want to add a todo so I can track my tasks
   - **Acceptance Criteria**: CLI command `todo add "Buy groceries"` creates todo and returns ID
   - **Constraints**: Title max 200 chars, description max 1000 chars
   - **Non-Goals**: No persistence (Phase I is in-memory only)
3. Present specification to user for approval
4. If approved, proceed to Step 2. If rejected, revise and re-submit.

**Validation:**
- User explicitly approves specification
- Specification includes all required sections (user stories, acceptance criteria, constraints, non-goals)

### Step 2: Generate Master Plan

**Who**: Master Orchestrator
**Output**: `/sp.plan/plan.md`

**Process:**
1. Read approved specification from Step 1
2. Design implementation approach:
   - **Architecture**: Module breakdown (storage.py, models.py, cli.py)
   - **Data Structures**: Todo class (id, title, description, completed, created_at)
   - **Function Signatures**: `add_todo(title, description) -> Todo`
   - **Dependencies**: storage.py must exist before cli.py can call it
3. Identify risks and trade-offs:
   - **Risk**: In-memory storage means data lost on exit
   - **Trade-off**: Simplicity vs persistence (choose simplicity for Phase I)
4. Present plan to user for approval
5. If approved, proceed to Step 3. If rejected, revise and re-submit.

**Validation:**
- User explicitly approves plan
- Plan includes architecture, data structures, function signatures, dependencies

### Step 3: Task Breakdown to Subagents

**Who**: Master Orchestrator
**Output**: `/sp.task/tasks.md`

**Process:**
1. Read approved plan from Step 2
2. Break plan into actionable tasks:
   - **Task 1 (Backend-Agent)**: Create Todo model class in `models.py`
   - **Task 2 (Backend-Agent)**: Implement in-memory storage in `storage.py`
   - **Task 3 (Backend-Agent)**: Implement `add_todo()` function
   - **Task 4 (UI-Agent)**: Implement CLI `add` command in `cli.py`
   - **Task 5 (QA-Agent)**: Write unit tests for `add_todo()`
   - **Task 6 (QA-Agent)**: Write integration test for CLI `add` command
3. Define dependencies:
   - Task 2 depends on Task 1 (storage needs Todo model)
   - Task 3 depends on Task 2 (add_todo uses storage)
   - Task 4 depends on Task 3 (CLI calls add_todo)
   - Task 5 depends on Task 3 (tests validate add_todo)
   - Task 6 depends on Task 4 (integration test validates CLI)
4. Assign each task to appropriate agent
5. Define acceptance criteria for each task

**Validation:**
- All tasks dependency-ordered (no circular dependencies)
- Each task assigned to one agent
- Each task has clear acceptance criteria

### Step 4: Implement Features via Claude Code

**Who**: Backend-Agent, UI-Agent (executing tasks assigned by Master Orchestrator)
**Output**: `/src/*.py` (source code)

**Process:**
1. Agent reads assigned task from `/sp.task/tasks.md`
2. Verifies dependencies completed (e.g., Backend-Agent checks Task 1 done before starting Task 2)
3. Implements task following clean code standards:
   - Type hints for all functions
   - Docstrings (Google style)
   - PEP 8 compliance
   - Maximum 50 lines per function
4. Commits code with conventional commit message:
   - `feat(storage): implement in-memory todo storage`
   - `feat(cli): add 'add todo' command`
5. Notifies Master Orchestrator of task completion

**Validation:**
- Code follows clean code standards (linting passes)
- Dependencies satisfied before implementation
- Conventional commit message used

### Step 5: Run QA / Test Scripts

**Who**: QA-Agent
**Output**: `/tests/test_*.py` (test files), test coverage report

**Process:**
1. QA-Agent reads completed tasks from Step 4
2. Writes tests for each feature:
   - Unit tests (test individual functions in isolation)
   - Integration tests (test CLI commands end-to-end)
3. Runs pytest suite:
   ```bash
   pytest tests/ -v --cov=src --cov-report=term-missing
   ```
4. Validates coverage ≥80%:
   - If coverage <80%, identify untested code and add tests
5. Validates all tests pass:
   - If tests fail, report to Backend-Agent/UI-Agent for fixes
6. Reports results to Master Orchestrator:
   - ✅ All tests pass, coverage 85% → Task approved
   - ❌ 2 tests fail, coverage 75% → Task rejected, needs fixes

**Validation:**
- All tests pass (0 failures, 0 errors)
- Coverage ≥80% for all modules in `/src`
- Test report documented in task completion

## Deliverables

### Source Code (`/src` folder)

**Required Python Modules:**
- `todo_cli.py` - Main CLI entry point (UI-Agent)
  - Argument parsing (argparse or Click)
  - Command routing (add, list, update, delete, toggle)
  - Output formatting (tables, colored text)
- `storage.py` - In-memory storage (Backend-Agent)
  - TodoStorage class with CRUD methods
  - In-memory data structure (list of dicts)
- `models.py` - Data models (Backend-Agent)
  - Todo class (id, title, description, completed, created_at)
  - Data validation
- `validators.py` - Input validation (Backend-Agent)
  - Title length validation (max 200 chars)
  - Description length validation (max 1000 chars)
- `utils.py` - Helper functions
  - ID generation (UUID)
  - Timestamp generation

**Code Quality Standards:**
- All modules have docstrings (Google style)
- All functions have type hints
- Linting passes (flake8)
- No hardcoded values (use constants)

### Specification Documents (`/sp.specifications/`)

**Required Files:**
- `phase-1-basic.md` - Phase I feature specification
  - User stories
  - Acceptance criteria
  - Constraints
  - Non-goals

**Format:**
- Markdown with clear headings
- User stories: "As a [user], I want [feature], so that [benefit]"
- Acceptance criteria: Testable, specific conditions

### Plan Document (`/sp.plan/plan.md`)

**Required Sections:**
- Architecture overview (module breakdown)
- Data model design (Todo class attributes)
- Function signatures (CRUD operations)
- Dependencies (module interaction diagram)
- Risks and trade-offs
- Implementation timeline

**Format:**
- Markdown with diagrams (ASCII art or Mermaid)
- Clear separation of concerns

### Task Document (`/sp.task/tasks.md`)

**Required Format:**
```markdown
# Phase I: Basic CLI Features - Task Breakdown

## Task 1: Create Todo Model
- **Agent**: Backend-Agent
- **Dependencies**: None
- **Acceptance Criteria**:
  - Todo class defined in models.py
  - Attributes: id, title, description, completed, created_at
  - Type hints for all attributes
- **Test Cases**:
  - test_todo_creation_with_valid_data
  - test_todo_creation_with_missing_fields

## Task 2: Implement Storage
- **Agent**: Backend-Agent
- **Dependencies**: Task 1 (Todo model)
- **Acceptance Criteria**:
  - TodoStorage class in storage.py
  - Methods: add_todo, get_todos, update_todo, delete_todo
  - In-memory storage (list of Todo objects)
- **Test Cases**:
  - test_add_todo_success
  - test_get_todos_empty
  - test_update_todo_success
  - test_delete_todo_by_id
```

### Test Suite (`/tests/`)

**Required Test Files:**
- `test_storage.py` - Storage unit tests (QA-Agent)
- `test_models.py` - Model unit tests (QA-Agent)
- `test_cli.py` - CLI integration tests (QA-Agent)
- `conftest.py` - pytest configuration and fixtures

**Coverage Target:**
- ≥80% line coverage for all `/src` modules
- All critical paths tested (success and failure scenarios)
- Edge cases covered (empty input, max length, invalid data)

### Documentation (`README.md`, `CLAUDE.md`)

**README.md:**
- Project overview
- Installation instructions (Python version, dependencies)
- Usage examples (CLI commands with output)
- Development setup (how to run tests)
- Contributing guidelines (workflow, code standards)

**CLAUDE.md:**
- Claude Code configuration
- Agent coordination rules
- PHR (Prompt History Record) policies
- Workflow enforcement

### Constitution (`/sp.constitutions/CONSTITUTION.md`)

**This File** - Defines:
- Vision and mission
- Core principles (5 principles)
- Phases (I, II, III, Bonus)
- Agents and responsibilities
- Workflow rules (5 steps)
- Deliverables
- Evaluation metrics
- Governance

## Evaluation Metrics

### 1. Feature Completeness (40%)

**Criteria:**
- All 5 CRUD operations implemented (Add, View, Update, Delete, Toggle)
- CLI commands work as specified (correct inputs → expected outputs)
- Acceptance criteria from specification met 100%
- No critical bugs (crashes, data corruption)

**Measurement:**
- Manual testing of each CLI command
- Verification against acceptance criteria checklist
- Bug count (0 critical, <3 minor acceptable)

**Scoring:**
- 100%: All features work, no critical bugs
- 80%: All features work, 1-2 minor bugs
- 60%: 1 feature missing or broken
- 40%: 2 features missing or broken
- 0%: >2 features missing or broken

### 2. Clean Code & Modularity (30%)

**Criteria:**
- Code follows PEP 8 (linting passes with 0 errors)
- Type hints for all functions
- Docstrings for all public functions (Google style)
- Separation of concerns (UI, storage, models in separate modules)
- No code duplication (DRY principle)
- No magic numbers (constants defined)
- Functions <50 lines, files <500 lines

**Measurement:**
- Run flake8: `flake8 src/ --count --statistics`
- Verify type hints with mypy: `mypy src/`
- Manual code review for modularity and duplication

**Scoring:**
- 100%: 0 linting errors, full type hints, excellent modularity
- 80%: 1-5 linting errors, 90% type hints, good modularity
- 60%: 6-10 linting errors, 70% type hints, some duplication
- 40%: >10 linting errors, <70% type hints, poor modularity
- 0%: No linting, no type hints, monolithic code

### 3. QA Test Pass Rate (20%)

**Criteria:**
- Test coverage ≥80% for all `/src` modules
- All tests pass (0 failures, 0 errors)
- Tests follow AAA pattern (Arrange, Act, Assert)
- Edge cases covered (empty input, max length, invalid data)
- Both success and failure scenarios tested

**Measurement:**
- Run pytest with coverage: `pytest tests/ -v --cov=src --cov-report=term-missing`
- Coverage percentage (target ≥80%)
- Test pass rate (target 100%)

**Scoring:**
- 100%: Coverage ≥80%, all tests pass, excellent test quality
- 80%: Coverage 70-79%, all tests pass, good test quality
- 60%: Coverage 60-69%, 1-2 tests fail, acceptable test quality
- 40%: Coverage 50-59%, >2 tests fail, poor test quality
- 0%: Coverage <50%, many tests fail, no edge cases

### 4. Spec Adherence (10%)

**Criteria:**
- Implementation matches approved specification
- No scope creep (only approved features implemented)
- Constraints respected (title max 200 chars, description max 1000 chars)
- Non-goals not implemented (e.g., no persistence if not in spec)

**Measurement:**
- Compare implementation against specification document
- Verify constraints enforced in code
- Check for unapproved features

**Scoring:**
- 100%: Perfect adherence to spec, no scope creep
- 80%: Minor deviations justified and documented
- 60%: Some unapproved features or missing constraints
- 40%: Significant deviations from spec
- 0%: Implementation doesn't match spec

### Overall Score Calculation

**Total Score = (Feature * 0.4) + (Code Quality * 0.3) + (QA Tests * 0.2) + (Spec Adherence * 0.1)**

**Grade Thresholds:**
- A (90-100%): Excellent - Production-ready quality
- B (80-89%): Good - Minor improvements needed
- C (70-79%): Acceptable - Moderate improvements needed
- D (60-69%): Poor - Significant rework required
- F (<60%): Fail - Does not meet minimum standards

## Governance

### Constitution Authority

**Hierarchy of Governance Documents:**
1. **CONSTITUTION.md** (this file) - Highest authority, defines principles and workflow
2. **Skills** (25 comprehensive skills in `.claude/skills/`) - Implementation patterns and best practices
3. **Specifications** (`/sp.specifications/*.md`) - Feature-specific requirements
4. **Plans** (`/sp.plan/plan.md`) - Implementation strategies
5. **Tasks** (`/sp.task/tasks.md`) - Executable work items

**Conflict Resolution:**
- Constitution supersedes all other documents
- If specification contradicts constitution principle → Constitution wins, specification MUST be revised
- If plan violates constitution workflow → Plan rejected, MUST follow 5-step workflow
- Master Orchestrator resolves ambiguities and escalates to user if needed

### Amendment Process

**When to Amend:**
- Vision or mission changes (e.g., pivot from CLI to web-first)
- New phase added (e.g., Phase IV: Mobile Native Apps)
- Quality standards updated (e.g., increase coverage to 90%)
- New agent added (e.g., Database-Agent for Phase II)
- Core principle modified or added

**Amendment Procedure:**
1. **Propose Amendment**: Document rationale (why change is needed)
2. **Impact Analysis**: Identify affected specifications, plans, tasks
3. **User Approval**: Get explicit approval before amending
4. **Version Bump**:
   - MAJOR: Backward incompatible (principle removed, workflow changed)
   - MINOR: Backward compatible (new principle added, section expanded)
   - PATCH: Clarifications, typos, formatting
5. **Update Document**: Modify CONSTITUTION.md with new version and amendment date
6. **Propagate Changes**: Update dependent documents (specs, plans, tasks)
7. **Document Decision**: Create Architecture Decision Record (ADR) if significant

**Amendment History:**
- Version 1.0.0 (2026-01-01): Initial constitution ratified

### Compliance Enforcement

**Agent Responsibilities:**
- MUST verify constitution compliance before starting any task
- MUST reject work violating principles (e.g., <80% test coverage, hardcoded values)
- MUST escalate conflicts to Master Orchestrator
- MUST document deviations with justification (rare exceptions only)

**Master Orchestrator Responsibilities:**
- MUST review all outputs against constitution criteria
- MUST reject work not meeting quality standards
- MUST ensure phased progression (cannot skip Phase I to Phase III)
- MUST maintain architectural consistency across features

**Quality Gates (NON-NEGOTIABLE):**
- [ ] Specification approved by user
- [ ] Plan approved by user
- [ ] All tasks dependency-ordered
- [ ] Code follows PEP 8 (linting passes)
- [ ] Type hints for all functions
- [ ] Docstrings for all public functions
- [ ] All tests pass
- [ ] Coverage ≥80%
- [ ] No hardcoded secrets or magic numbers
- [ ] Master Orchestrator approves phase completion

**Violation Consequences:**
- Work rejected and returned to agent for remediation
- Phase progression blocked until compliance achieved
- Repeated violations trigger constitution review (are standards appropriate?)

### Review and Updates

**Periodic Reviews:**
- After each phase completion (Phase I → Review before Phase II)
- When moving to new major version (v1.x.x → v2.0.0)
- When team composition changes (new agents added)

**Review Checklist:**
- Are principles still relevant? (Remove obsolete, add needed)
- Are quality standards achievable? (Too strict or too lenient?)
- Is workflow efficient? (Bottlenecks or unnecessary steps?)
- Are evaluation metrics fair? (Adjust weights if needed)

---

**Version**: 1.0.0
**Ratified**: 2026-01-01
**Last Amended**: 2026-01-01
**Next Review**: After Phase I completion
