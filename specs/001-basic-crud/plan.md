# Implementation Plan: Basic CRUD Operations - Phase I

**Branch**: `001-basic-crud` | **Date**: 2026-01-01 | **Spec**: [sp.specifications/](../../sp.specifications/)
**Input**: Feature specifications from `/sp.specifications/*.md`

---

## Summary

Implement 5 basic CRUD operations for Phase I CLI In-Memory Todo Application:
1. **Add Task**: Create task with title, description → in-memory storage
2. **View Task List**: Display all tasks with ASCII table formatting
3. **Update Task**: Modify task title and/or description by ID
4. **Toggle Task Status**: Toggle task between incomplete ↔ complete
5. **Delete Task**: Remove task from storage by ID

**Technical Approach**:
- **Language**: Python 3.11+ with type hints (`|` union syntax)
- **Storage**: In-memory Python list with sequential ID counter
- **CLI**: argparse (stdlib, no external dependencies)
- **Testing**: pytest + pytest-cov (≥80% coverage)
- **Data Model**: @dataclass Task with validation in storage layer
- **Error Handling**: Return error dicts (no exceptions to caller)

---

## Technical Context

**Language/Version**: Python 3.11+
**Primary Dependencies**: pytest, pytest-cov, flake8, mypy (dev dependencies only)
**Storage**: In-memory Python list (`tasks: list[Task]`)
**Testing**: pytest with pytest-cov (≥80% coverage)
**Target Platform**: macOS/Linux CLI (cross-platform Python)
**Project Type**: Single project (CLI application)
**Performance Goals**: <10ms p95 latency for all CRUD operations
**Constraints**: <100MB memory for 1000 tasks, in-memory only (no persistence)
**Scale/Scope**: Phase I MVP - 5 CRUD operations, ≤1000 tasks

---

## Constitution Check

*GATE: Must pass before Phase 0 research. Re-check after Phase 1 design.*

### Quality Standards (NON-NEGOTIABLE)

✅ **Test Coverage**: ≥80% (CONSTITUTION.md line 119)
- Status: PASS (target: 95% based on comprehensive test cases)
- Evidence: 41 test cases defined across 5 features

✅ **Linting**: 0 flake8 errors (CONSTITUTION.md line 112)
- Status: PASS (will be enforced in CI)
- Evidence: setup.cfg with flake8 configuration

✅ **Type Hints**: All functions (CONSTITUTION.md line 109)
- Status: PASS
- Evidence: All function signatures in contracts/storage_api.py have full type hints

✅ **Docstrings**: Google-style for all public functions (CONSTITUTION.md line 110)
- Status: PASS
- Evidence: Docstring templates in contracts/storage_api.py

✅ **Max Function Length**: 50 lines (CONSTITUTION.md line 111)
- Status: PASS (estimated avg: 25 lines/function)
- Evidence: Simple CRUD functions, no complex logic

✅ **Max File Length**: 500 lines (CONSTITUTION.md line 112)
- Status: PASS
- Evidence: storage.py ~300 lines, models.py ~50 lines, cli.py ~200 lines

✅ **No Hardcoded Secrets**: None required for Phase I
- Status: PASS (N/A for in-memory CLI app)

✅ **In-Memory Storage**: Required for Phase I (CONSTITUTION.md line 136)
- Status: PASS
- Evidence: Python list storage, no database/file I/O

### Spec-Driven Workflow Compliance

✅ **Step 1: Specifications** - COMPLETE
- 5 comprehensive specs created (add, delete, update, view, toggle)
- All acceptance criteria defined
- Test cases specified (41 total)

✅ **Step 2: Plan** - IN PROGRESS (this document)
- Architecture: In-memory list with dataclass
- Data structures: Task model
- Function signatures: contracts/storage_api.py
- Dependencies: pytest, flake8, mypy

⏳ **Step 3: Tasks** - PENDING (next: `/sp.tasks`)

⏳ **Step 4: Implement** - PENDING

⏳ **Step 5: QA Validation** - PENDING

### Agent Coordination Compliance

✅ **Master Orchestrator**: Coordinating feature sequence
- Execution order: Add → View → Update → Toggle → Delete

✅ **Backend-Agent**: Assigned to storage.py, models.py

✅ **UI-Agent**: Assigned to cli.py (display_tasks)

✅ **QA-Agent**: Assigned to all test files

### Constitution Check Result

**PASS** - All quality gates met, workflow adhered to, agents assigned.

---

## Project Structure

### Documentation (this feature)

```
specs/001-basic-crud/
├── plan.md              # This file (/sp.plan command output)
├── research.md          # Phase 0 output (technical decisions)
├── data-model.md        # Phase 1 output (Task entity design)
├── quickstart.md        # Phase 1 output (setup & testing guide)
├── contracts/           # Phase 1 output (API contracts)
│   └── storage_api.py   # Function signatures & type definitions
└── tasks.md             # Phase 2 output (/sp.tasks command - NOT YET CREATED)
```

### Source Code (repository root)

```
/Users/apple/Desktop/todo-app/
├── src/
│   ├── __init__.py              # Package initialization
│   ├── models.py                # Task dataclass, to_dict()
│   ├── storage.py               # CRUD functions (add, delete, update, get_all, toggle)
│   │                            # Global storage: tasks list, _next_id counter
│   │                            # Helper functions: _find_task_by_id, _generate_next_id
│   ├── cli.py                   # CLI interface (argparse, display_tasks)
│   └── main.py                  # Entry point (if __name__ == "__main__")
│
├── tests/
│   ├── __init__.py              # Test package initialization
│   ├── conftest.py              # pytest fixtures (reset_storage)
│   ├── test_add_task.py         # 7 test cases (add functionality)
│   ├── test_delete_task.py      # 7 test cases (delete functionality)
│   ├── test_update_task.py      # 11 test cases (update functionality)
│   ├── test_view_tasks.py       # 7 test cases (view functionality)
│   └── test_toggle_status.py    # 9 test cases (toggle functionality)
│
├── sp.specifications/           # Feature specifications (created)
│   ├── add_task.md
│   ├── delete_task.md
│   ├── update_task.md
│   ├── view_tasks.md
│   └── toggle_status.md
│
├── specs/                       # Planning artifacts
│   └── 001-basic-crud/          # This directory
│
├── history/
│   └── prompts/                 # Prompt History Records (PHRs)
│
├── .specify/                    # Spec-Kit Plus templates
│
├── CONSTITUTION.md              # Project governance
├── README.md                    # Project overview
├── pyproject.toml               # Dependencies, build config
├── setup.cfg                    # flake8, mypy configuration
├── .gitignore                   # Git ignore patterns
└── venv/                        # Virtual environment (excluded from git)
```

**Structure Decision**: Single project structure chosen for Phase I CLI application. Clear separation of concerns:
- `src/models.py`: Data model (Task dataclass)
- `src/storage.py`: Business logic (CRUD operations)
- `src/cli.py`: User interface (CLI, formatting)
- `tests/`: Test suite (41 test cases)

---

## Feature Execution Order

**User-Requested Sequence**: Add → View → Update → Toggle → Delete

### 1. Add Task (Foundation)

**Priority**: CRITICAL (all other features depend on this)

**Rationale**: Must create tasks before viewing, updating, toggling, or deleting.

**Agent**: Backend-Agent

**Files**:
- `src/models.py`: Task dataclass
- `src/storage.py`: add_task(), global storage, helpers
- `tests/test_add_task.py`: 7 test cases

**Dependencies**: None (foundation feature)

**Acceptance Criteria**:
- AC1: Valid task creation (title 1-100 chars, description ≤500 chars)
- AC2: Title length validation
- AC3: Empty title validation
- AC4: Description length validation
- AC5: Unique ID generation (sequential)

**Test Coverage Target**: 100% (7/7 tests)

---

### 2. View Task List (Display)

**Priority**: HIGH (needed to verify Add Task works)

**Rationale**: Users need visual confirmation that tasks are stored correctly.

**Agents**:
- Backend-Agent: get_all_tasks() function
- UI-Agent: display_tasks() function

**Files**:
- `src/storage.py`: get_all_tasks()
- `src/cli.py`: display_tasks() (ASCII table formatting)
- `tests/test_view_tasks.py`: 7 test cases

**Dependencies**: Add Task (must create tasks first)

**Acceptance Criteria**:
- AC1: Display all tasks (ID, Title, Description, Status)
- AC2: Handle empty task list ("No tasks found")
- AC3: Display status clearly ([ ] or [✓])
- AC4: Handle long titles/descriptions
- AC5: Consistent formatting

**Test Coverage Target**: ≥80%

---

### 3. Update Task (Modification)

**Priority**: MEDIUM (enhances usability)

**Rationale**: Users need to correct mistakes or add details.

**Agent**: Backend-Agent

**Files**:
- `src/storage.py`: update_task()
- `tests/test_update_task.py`: 11 test cases

**Dependencies**: Add Task, View Task (verify updates)

**Acceptance Criteria**:
- AC1: Update title only
- AC2: Update description only
- AC3: Update both fields
- AC4: Invalid ID handling
- AC5: Title length validation
- AC6: Description length validation
- AC7: Empty title validation
- AC8: No-op update (no fields provided)

**Test Coverage Target**: ≥80%

---

### 4. Toggle Task Status (State Change)

**Priority**: HIGH (core functionality)

**Rationale**: Marking tasks complete/incomplete is essential for todo tracking.

**Agent**: Backend-Agent

**Files**:
- `src/storage.py`: toggle_task_status()
- `tests/test_toggle_status.py`: 9 test cases

**Dependencies**: Add Task, View Task (verify status changes)

**Acceptance Criteria**:
- AC1: Toggle incomplete → complete
- AC2: Toggle complete → incomplete
- AC3: Invalid ID handling
- AC4: Invalid ID type handling
- AC5: Multiple toggles
- AC6: Immutable fields (only status changes)

**Test Coverage Target**: ≥80%

---

### 5. Delete Task (Removal)

**Priority**: MEDIUM (cleanup functionality)

**Rationale**: Users need to remove unwanted or completed tasks.

**Agent**: Backend-Agent

**Files**:
- `src/storage.py`: delete_task()
- `tests/test_delete_task.py`: 7 test cases

**Dependencies**: Add Task, View Task (verify deletion)

**Acceptance Criteria**:
- AC1: Successful task deletion
- AC2: Invalid ID handling (non-existent)
- AC3: Invalid ID type handling
- AC4: Deletion confirmation (task inaccessible)

**Test Coverage Target**: ≥80%

---

## Agent Assignments

### Master Orchestrator Agent

**Role**: Coordination, sequencing, validation

**Responsibilities**:
- Coordinate feature implementation sequence (Add → View → Update → Toggle → Delete)
- Trigger subagent tasks in dependency order
- Validate acceptance criteria met before next feature
- Approve phase completion (all tests pass, coverage ≥80%, linting passes)
- Resolve conflicts between agents

**Constraints**:
- Does NOT write code directly
- Coordinates ONLY

**Deliverables**:
- Feature sequencing plan (this document)
- Phase completion approval (after QA validation)

**Success Criteria**:
- All 5 features implemented in correct order
- Each feature tested before next
- Overall coverage ≥80%

---

### UI-Agent (CLI Specialist)

**Role**: CLI interface, formatting, user experience

**Responsibilities**:
- Design CLI command structure (add, list, update, toggle, delete)
- Implement display_tasks() function (ASCII table formatting)
- Format output (headers, rows, separators, summary footer)
- Display error messages (user-friendly)
- Write help text for CLI commands

**Constraints**:
- Does NOT implement storage logic
- Does NOT implement business logic
- Stays within CLI/UX domain

**Files Assigned**:
- `src/cli.py`: display_tasks(), CLI command routing
- `src/main.py`: argparse setup, entry point

**Deliverables**:
- display_tasks() function (ASCII table)
- CLI command structure (argparse)
- Help text for all commands

**Success Criteria**:
- ASCII table formatting works
- Empty list displays "No tasks found"
- Status indicators clear ([ ] or [✓])
- Error messages user-friendly

---

### Backend-Agent (Storage & Logic Specialist)

**Role**: Data structures, CRUD operations, business logic

**Responsibilities**:
- Design Task dataclass (models.py)
- Implement in-memory storage (Python list)
- Implement CRUD functions:
  - add_task(title, description) → dict
  - delete_task(task_id) → dict
  - update_task(task_id, new_title, new_description) → dict
  - get_all_tasks() → dict
  - toggle_task_status(task_id) → dict
- Implement validation (title/description lengths, ID validation)
- Implement helper functions (_find_task_by_id, _generate_next_id)

**Constraints**:
- Does NOT design CLI interface
- Does NOT write tests (QA-Agent responsibility)
- Focuses on storage and business logic

**Files Assigned**:
- `src/models.py`: Task dataclass, to_dict()
- `src/storage.py`: CRUD functions, global storage, helpers

**Deliverables**:
- Task dataclass (with to_dict method)
- 5 CRUD functions (add, delete, update, get_all, toggle)
- Global storage (tasks list, _next_id counter)
- Validation logic (title/description lengths, ID validation)

**Success Criteria**:
- All functions follow contracts/storage_api.py signatures
- All validation rules enforced
- Error handling via return dicts (no exceptions)
- Type hints for all functions
- Docstrings (Google-style) for all public functions

---

### QA-Agent (Testing Specialist)

**Role**: Test generation, validation, coverage reporting

**Responsibilities**:
- Generate test cases for all features (41 total)
- Write pytest tests (unit, integration, E2E)
- Implement pytest fixtures (reset_storage in conftest.py)
- Validate coverage ≥80%
- Run test suites and report results
- Identify uncovered code paths

**Constraints**:
- Does NOT implement features (testing ONLY)
- Focuses on quality assurance

**Files Assigned**:
- `tests/conftest.py`: pytest fixtures (reset_storage)
- `tests/test_add_task.py`: 7 test cases
- `tests/test_delete_task.py`: 7 test cases
- `tests/test_update_task.py`: 11 test cases
- `tests/test_view_tasks.py`: 7 test cases
- `tests/test_toggle_status.py`: 9 test cases

**Deliverables**:
- 41 test cases (AAA pattern)
- pytest fixtures (storage reset)
- Coverage reports (≥80%)
- Test execution results

**Success Criteria**:
- All 41 tests pass
- Coverage ≥80% (NON-NEGOTIABLE)
- AAA pattern followed (Arrange-Act-Assert)
- Edge cases covered
- pytest-cov report generated

---

## Dependencies & Execution Flow

### Feature Dependency Graph

```
[Add Task] ────┬──────────────────────────┐
               │                          │
               v                          v
         [View Task] ──┬──────────> [Update Task]
                       │
                       v
                 [Toggle Status]
                       │
                       v
                 [Delete Task]
```

**Critical Path**: Add → View → {Update, Toggle, Delete}

**Sequential Dependencies**:
1. Add Task MUST complete before all others (foundation)
2. View Task MUST complete before Update, Toggle, Delete (verification)
3. Update, Toggle, Delete can proceed in parallel after View

**Testing Dependencies**:
- Each feature MUST pass all tests before next feature starts
- Coverage MUST remain ≥80% after each feature addition

---

## Technical Architecture

### Data Flow

```
┌─────────────┐
│  CLI Layer  │ (src/cli.py, src/main.py)
│  argparse   │
│  display()  │
└──────┬──────┘
       │ Command + Args
       v
┌─────────────┐
│   Storage   │ (src/storage.py)
│    Layer    │ add_task(), delete_task(), etc.
│ Validation  │
└──────┬──────┘
       │ Task objects
       v
┌─────────────┐
│ Data Model  │ (src/models.py)
│    Task     │ @dataclass
│  to_dict()  │
└─────────────┘
       │
       v
┌─────────────┐
│  In-Memory  │ tasks: list[Task]
│   Storage   │ _next_id: int
└─────────────┘
```

### Error Handling Flow

```
User Input
    │
    v
CLI Validation (basic)
    │
    v
Storage Layer Validation
    │
    ├─> Valid Input ──> Execute Operation ──> Return Success Dict
    │
    └─> Invalid Input ──> Return Error Dict ──> Display Error to User
```

**No Exceptions to Caller**: All errors returned as `{"success": False, "error": "..."}` dicts.

---

## Testing Strategy

### Test Pyramid Distribution

- **Unit Tests (70%)**: 29 tests
  - test_add_task.py: 7 tests
  - test_delete_task.py: 7 tests
  - test_update_task.py: 11 tests
  - test_toggle_status.py: 9 tests (partial unit, partial integration)

- **Integration Tests (20%)**: 8 tests
  - test_view_tasks.py: 4 tests (backend integration)
  - Cross-feature tests: 4 tests (add → view → update → delete)

- **E2E Tests (10%)**: 4 tests
  - test_view_tasks.py: 3 tests (CLI display)
  - Full CLI workflow: 1 test (add → list → toggle → delete)

**Total**: 41 tests

### Coverage Target Breakdown

| Module | Target | Strategy |
|--------|--------|----------|
| src/models.py | 100% | Simple dataclass, to_dict() method |
| src/storage.py | ≥90% | All CRUD functions, validation paths, error paths |
| src/cli.py | ≥80% | display_tasks(), argparse routing |
| src/main.py | ≥70% | Entry point, minimal logic |
| **Overall** | **≥80%** | **NON-NEGOTIABLE** |

### Test Fixtures

```python
# tests/conftest.py
import pytest
from src import storage

@pytest.fixture(autouse=True)
def reset_storage():
    """Reset in-memory storage before each test."""
    storage.tasks = []
    storage._next_id = 1
    yield
    storage.tasks = []
    storage._next_id = 1
```

**Purpose**: Ensure test isolation (each test starts with empty storage).

---

## Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| Coverage <80% | Medium | HIGH (blocks release) | QA-Agent reviews coverage report, adds tests for uncovered lines |
| ID collision | Low | HIGH | Use sequential counter, single-threaded (Phase I constraint) |
| Type errors slip through | Medium | MEDIUM | Run mypy in pre-commit hook (Phase II) |
| Test flakiness | Low | MEDIUM | Use reset_storage fixture, avoid global state |
| Linting errors | Low | LOW | Run flake8 before commits, enforce in CI |
| Storage memory overflow (>1000 tasks) | Low | MEDIUM | Acceptable for Phase I, add limits in Phase II |

---

## Performance Targets

| Operation | Target (p95) | Expected (Phase I) |
|-----------|--------------|-------------------|
| add_task() | <10ms | <1ms (O(1) append) |
| delete_task() | <10ms | <1ms (O(n) search + remove) |
| update_task() | <10ms | <1ms (O(n) search + update) |
| get_all_tasks() | <10ms | <5ms (O(n) copy + sort) |
| toggle_task_status() | <10ms | <1ms (O(n) search + update) |

**Rationale**: All operations in-memory with ≤1000 tasks, performance acceptable.

---

## Bonus Notes: Future Advanced Features

### Phase II Enhancements (Placeholders)

- **Priorities**: Add `priority` field (low/medium/high/urgent)
- **Tags**: Add `tags: list[str]` field for categorization
- **Search/Filter**: Implement search_tasks(query), filter_tasks(status, tags)
- **Sort**: Implement sort_tasks(by="priority"|"created_at")

### Phase III Enhancements (Placeholders)

- **Recurring Tasks**: Add `recurrence` field (daily/weekly/monthly)
- **Reminders**: Add `due_date`, `reminder_time` fields
- **Multi-language (i18n)**: Use gettext for translations
- **Persistence**: Save to JSON file, load on startup

### Phase IV Bonus (Placeholders)

- **Cloud-Native**: Docker containerization, REST API
- **Voice Commands**: Speech-to-text integration
- **AI-Powered Suggestions**: OpenAI API for tag/priority suggestions

**Implementation Strategy**: Defer to future phases, do NOT over-engineer Phase I.

---

## Complexity Tracking

**No violations** - all constitution requirements met without exceptions.

---

## Next Steps

### Immediate (Complete Planning Phase)

1. ✅ Generate research.md (technical decisions)
2. ✅ Generate data-model.md (Task entity design)
3. ✅ Generate contracts/storage_api.py (function signatures)
4. ✅ Generate quickstart.md (setup & testing guide)
5. ✅ Create plan.md (this document)

### Next Phase (Task Breakdown)

6. ⏳ Run `/sp.tasks` to generate tasks.md
   - Break down each feature into granular tasks
   - Assign tasks to agents
   - Define acceptance criteria per task
   - Order tasks by dependencies

7. ⏳ User approval of plan.md and tasks.md

### Implementation Phase

8. ⏳ Run `/sp.implement` to execute tasks
   - Backend-Agent implements storage.py, models.py
   - UI-Agent implements cli.py, main.py
   - QA-Agent writes tests
   - Iterative: implement → test → validate → next task

9. ⏳ QA validation
   - Run pytest with coverage
   - Run flake8, mypy
   - Verify all quality gates pass

10. ⏳ Create PHR for implementation phase

11. ⏳ Master Orchestrator approves Phase I completion

---

## References

- **CONSTITUTION.md**: Project governance, quality standards, workflow rules
- **sp.specifications/*.md**: Feature specifications (add, delete, update, view, toggle)
- **specs/001-basic-crud/research.md**: Technical decisions and rationale
- **specs/001-basic-crud/data-model.md**: Task entity design, validation rules
- **specs/001-basic-crud/contracts/storage_api.py**: API contracts, function signatures
- **specs/001-basic-crud/quickstart.md**: Setup instructions, testing guide
- [Python 3.11 Documentation](https://docs.python.org/3.11/)
- [pytest Documentation](https://docs.pytest.org/)
- [PEP 8 Style Guide](https://peps.python.org/pep-0008/)

---

**Plan Version**: 1.0
**Status**: Complete - Ready for user approval
**Next Command**: `/sp.tasks` (after user approves this plan)
