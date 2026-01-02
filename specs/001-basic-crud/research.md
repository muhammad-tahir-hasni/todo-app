# Research: Basic CRUD Operations - Phase I CLI Todo App

**Feature**: Basic CRUD Operations (Add, Delete, Update, View, Toggle)
**Branch**: 001-basic-crud
**Date**: 2026-01-01
**Phase**: Phase 0 - Research & Technical Decisions

## Overview

This document resolves all technical clarifications for implementing the 5 basic CRUD operations for the Phase I CLI In-Memory Todo Application.

## Technical Decisions

### 1. Language & Version

**Decision**: Python 3.11+

**Rationale**:
- **Type Hints**: Python 3.11 provides enhanced type system with `|` union syntax (`str | None`) making code more readable and type-safe
- **Performance**: Python 3.11 offers 10-25% performance improvement over 3.10 (CPython optimizations)
- **Dataclasses**: Built-in `@dataclass` decorator simplifies Task model definition
- **Constitution Requirement**: CONSTITUTION.md line 109 explicitly requires "Python 3.11+" with type hints
- **CLI Support**: Excellent CLI libraries (argparse, Click, Typer) with mature ecosystem
- **Testing**: pytest is industry-standard with excellent tooling

**Alternatives Considered**:
- **Python 3.10**: Lacks `|` union syntax (must use `Union[str, None]`), slightly slower
- **Python 3.12**: Too new, may have compatibility issues with some libraries
- **Go**: Faster but steeper learning curve, less flexible for rapid prototyping
- **Rust**: Best performance but excessive complexity for Phase I in-memory app

**References**:
- CONSTITUTION.md lines 109-110: "Type hints for all functions (Python 3.11+)"
- [Python 3.11 Release Notes](https://docs.python.org/3/whatsnew/3.11.html)

---

### 2. In-Memory Storage Structure

**Decision**: Python `list` of `Task` dataclass instances with sequential ID counter

**Rationale**:
- **Simplicity**: List is simplest data structure, easy to iterate, filter, sort
- **Sequential IDs**: Maintain a global counter for ID generation (1, 2, 3...)
- **Dataclass**: `@dataclass` provides clean model definition, automatic `__init__`, `to_dict()` method
- **Memory Efficiency**: List of objects more memory-efficient than dict for Phase I scale (≤1000 tasks)
- **Order Preservation**: List maintains insertion order by default
- **Constitution Alignment**: CONSTITUTION.md line 136 specifies "in-memory storage (list/dict)"

**Alternatives Considered**:
- **Dict with ID keys** (`dict[int, Task]`):
  - Pros: O(1) lookup by ID
  - Cons: More complex, unnecessary for Phase I scale (≤1000 tasks), list iteration is O(n) but acceptable
- **SQLite in-memory** (`:memory:`):
  - Pros: SQL queries, persistence-ready
  - Cons: Over-engineering for Phase I, deferred to Phase III per CONSTITUTION.md
- **Pandas DataFrame**:
  - Pros: Rich filtering/sorting
  - Cons: Heavy dependency for simple CRUD, overkill for Phase I

**Storage Structure**:
```python
# Global storage
tasks: list[Task] = []
_next_id: int = 1

@dataclass
class Task:
    id: int
    title: str
    description: str
    status: str  # "incomplete" | "complete"
    created_at: datetime
```

**References**:
- CONSTITUTION.md line 136: "Python 3.11+, in-memory storage (list/dict)"
- add_task.md lines 43-44: "task is stored in in-memory storage (Python list/dict)"

---

### 3. CLI Framework

**Decision**: Python `argparse` (stdlib) for Phase I

**Rationale**:
- **No Dependencies**: Built into Python stdlib, zero external dependencies
- **Sufficient Features**: Supports subcommands, arguments, help text, validation
- **Constitution Compliance**: Avoids unnecessary dependencies (clean code principle)
- **Lightweight**: Minimal overhead, fast startup time
- **Well-Documented**: Extensive stdlib documentation, widely used

**Alternatives Considered**:
- **Click**:
  - Pros: More ergonomic API, decorators, better help formatting
  - Cons: External dependency, overkill for 5 simple commands
- **Typer**:
  - Pros: Type hints integration, modern API, automatic validation
  - Cons: External dependency, built on Click (adds complexity)
- **Raw sys.argv parsing**:
  - Pros: Zero overhead
  - Cons: Manual validation, poor UX, error-prone

**CLI Command Structure**:
```bash
todo add "Buy groceries" --description "Milk, eggs, bread"
todo list
todo update 3 --title "New Title" --description "New Desc"
todo toggle 5
todo delete 2
```

**Upgrade Path**: If Phase II requires rich CLI features (autocomplete, prompts), migrate to Click/Typer without changing core logic.

**References**:
- [Python argparse documentation](https://docs.python.org/3/library/argparse.html)
- CONSTITUTION.md line 136: "CLI (argparse/Click)"

---

### 4. Testing Framework

**Decision**: pytest with pytest-cov for coverage reporting

**Rationale**:
- **Industry Standard**: pytest is de facto standard for Python testing
- **Rich Features**: Fixtures, parametrize, markers, plugins
- **Coverage Integration**: pytest-cov provides clean coverage reports
- **Constitution Requirement**: CONSTITUTION.md line 119 specifies "pytest with pytest-cov"
- **AAA Pattern Support**: Natural fit for Arrange-Act-Assert test structure
- **Quality Gates**: Supports ≥80% coverage requirement

**Alternatives Considered**:
- **unittest** (stdlib):
  - Pros: No dependencies
  - Cons: Verbose, less feature-rich, harder to achieve ≥80% coverage requirement
- **nose2**:
  - Pros: Compatible with unittest, some pytest features
  - Cons: Less active development, smaller ecosystem

**Test Structure**:
```python
# tests/test_add_task.py
def test_add_task_title_only():
    # Arrange
    title = "Buy groceries"

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Buy groceries"
    assert result["task"]["status"] == "incomplete"
```

**Coverage Target**: ≥80% (NON-NEGOTIABLE per CONSTITUTION.md line 119)

**References**:
- CONSTITUTION.md line 119: "pytest with pytest-cov"
- CONSTITUTION.md line 239-240: "Coverage ≥80%"

---

### 5. Data Model Design

**Decision**: Python `@dataclass` with validation in storage layer

**Rationale**:
- **Clean Separation**: Model defines structure, storage layer enforces business rules
- **Type Safety**: Dataclass with type hints catches errors at development time
- **Immutability Option**: Can use `frozen=True` for immutable tasks (Phase II)
- **JSON Serialization**: Easy conversion to dict for API responses
- **Constitution Compliance**: CONSTITUTION.md lines 174-183 define Task model structure

**Data Model**:
```python
from dataclasses import dataclass, asdict
from datetime import datetime

@dataclass
class Task:
    """
    Represents a single todo task.

    Attributes:
        id: Unique task identifier (auto-generated, sequential)
        title: Task title (1-100 characters)
        description: Task description (max 500 characters)
        status: Task completion status ("incomplete" or "complete")
        created_at: Timestamp when task was created (UTC, ISO 8601)
    """
    id: int
    title: str
    description: str
    status: str  # Literal["incomplete", "complete"] in Python 3.11+
    created_at: datetime

    def to_dict(self) -> dict:
        """Convert task to dictionary for JSON serialization."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() + 'Z'
        }
```

**Validation Rules**:
- Title: Required, 1-100 characters (after strip), non-empty
- Description: Optional, max 500 characters
- Status: Only "incomplete" or "complete"
- ID: Auto-generated, sequential, positive integer
- Created_at: Auto-generated, UTC timestamp

**Alternatives Considered**:
- **Plain dict**:
  - Pros: No dependencies, flexible
  - Cons: No type safety, error-prone, violates clean code principle
- **Pydantic**:
  - Pros: Built-in validation, excellent type safety
  - Cons: External dependency, overkill for Phase I, deferred to Phase II (API validation)
- **attrs**:
  - Pros: Similar to dataclass, more features
  - Cons: External dependency, dataclass sufficient for Phase I

**References**:
- add_task.md lines 217-225: Task model definition
- CONSTITUTION.md line 174: "Defines data models (Todo class)"

---

### 6. Error Handling Strategy

**Decision**: Return error dicts, no exceptions raised to caller

**Rationale**:
- **Consistent API**: All functions return `dict` with `success` boolean
- **Graceful Degradation**: Errors handled gracefully, no crashes
- **CLI-Friendly**: Easy to display error messages to user
- **Testability**: Easy to assert on error responses in tests
- **Constitution Alignment**: Specs consistently use error dict pattern

**Error Response Format**:
```python
# Success
{
    "success": True,
    "task_id": 5,
    "message": "Task 5 deleted successfully",
    "task": {...}  # optional
}

# Error
{
    "success": False,
    "error": "Task with ID 999 not found"
}
```

**Error Categories**:
1. **Validation Errors**: Title too long, empty title, description too long
2. **Not Found Errors**: Task ID doesn't exist
3. **Invalid Input Errors**: Invalid ID type (string, negative, zero)

**Exception Handling**:
- Internal exceptions (programming errors) allowed to propagate
- Business logic errors return error dicts
- CLI layer catches all exceptions, displays user-friendly message

**Alternatives Considered**:
- **Raise exceptions**:
  - Pros: Pythonic, standard error handling
  - Cons: Requires try-catch everywhere, harder for CLI layer
- **Result types** (e.g., `Result[T, E]`):
  - Pros: Type-safe error handling
  - Cons: Not idiomatic Python, requires library (e.g., returns)

**References**:
- add_task.md lines 70-85: Error response examples
- delete_task.md lines 48-60: Error handling patterns

---

### 7. Code Quality & Linting

**Decision**: flake8 for PEP 8 compliance, mypy for type checking

**Rationale**:
- **Constitution Requirement**: CONSTITUTION.md line 112 specifies "PEP 8 (enforced via flake8)"
- **Type Safety**: mypy catches type errors before runtime
- **Quality Gate**: 0 linting errors required for acceptance
- **CI Integration**: Both tools integrate with pytest and GitHub Actions

**Configuration**:
```ini
# setup.cfg or pyproject.toml
[flake8]
max-line-length = 100
exclude = .git,__pycache__,venv
ignore = E203,W503  # Black compatibility

[mypy]
python_version = 3.11
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
```

**Quality Standards**:
- **PEP 8 Compliance**: 0 flake8 errors (NON-NEGOTIABLE)
- **Type Hints**: All functions have type annotations
- **Docstrings**: Google-style docstrings for all public functions
- **Max Line Length**: 100 characters (readable on small screens)
- **Max Function Length**: 50 lines (per CONSTITUTION.md line 111)
- **Max File Length**: 500 lines (per CONSTITUTION.md line 112)

**Alternatives Considered**:
- **Black** (formatter):
  - Pros: Opinionated, auto-fixes
  - Cons: Not required for Phase I, can add later
- **pylint**:
  - Pros: More comprehensive checks
  - Cons: Slower, more opinionated, flake8 sufficient
- **ruff**:
  - Pros: Fast, Rust-based
  - Cons: New tool, less mature than flake8

**References**:
- CONSTITUTION.md lines 108-115: Clean Code & Modularity Standards

---

### 8. Project Structure

**Decision**: Single project structure with clear separation of concerns

**Rationale**:
- **Simplicity**: Phase I is CLI-only, no frontend/backend split needed
- **Separation of Concerns**: Clear module boundaries (models, storage, CLI, tests)
- **Constitution Alignment**: CONSTITUTION.md line 113 specifies `/src/storage.py`, `/src/models.py`, `/src/cli.py`
- **Testability**: Each module independently testable
- **Upgrade Path**: Structure supports Phase II migration (backend/ and frontend/ split)

**Directory Structure**:
```
/Users/apple/Desktop/todo-app/
├── src/
│   ├── __init__.py
│   ├── models.py          # Task dataclass
│   ├── storage.py         # CRUD functions (add, delete, update, get_all, toggle)
│   ├── cli.py             # CLI interface (argparse + display_tasks)
│   └── main.py            # Entry point (if __name__ == "__main__")
├── tests/
│   ├── __init__.py
│   ├── conftest.py        # pytest fixtures (reset storage)
│   ├── test_add_task.py   # Add task tests
│   ├── test_delete_task.py
│   ├── test_update_task.py
│   ├── test_view_tasks.py
│   └── test_toggle_status.py
├── specs/
│   └── 001-basic-crud/    # This directory (plan, research, etc.)
├── sp.specifications/     # Feature specs (add_task.md, etc.)
├── history/
│   └── prompts/           # PHRs
├── .specify/              # Spec-Kit Plus templates
├── CONSTITUTION.md
├── README.md
├── pyproject.toml         # Dependencies, build config
├── setup.cfg              # flake8, mypy config
└── .gitignore
```

**Module Responsibilities**:
- **models.py**: Task dataclass, to_dict() method
- **storage.py**: In-memory storage, CRUD functions (add_task, delete_task, update_task, get_all_tasks, toggle_task_status)
- **cli.py**: CLI argument parsing, display_tasks() UI function, command routing
- **main.py**: Entry point, connects CLI to storage functions

**References**:
- CONSTITUTION.md lines 213-220: Deliverables structure
- Specification files: Consistent output_files references

---

### 9. Performance Goals

**Decision**: Target <10ms p95 latency for all CRUD operations (in-memory)

**Rationale**:
- **In-Memory Speed**: List iteration for ≤1000 tasks is negligible (<1ms)
- **No I/O**: No database, file system, or network calls in Phase I
- **User Experience**: CLI commands feel instantaneous (<10ms imperceptible)
- **Headroom**: 10ms target provides buffer for future enhancements

**Performance Considerations**:
- **ID Lookup**: Linear search O(n) acceptable for Phase I scale
- **List Operations**: Python list operations highly optimized in CPython
- **No Premature Optimization**: Defer indexing, caching to Phase II/III

**Benchmarks** (expected):
- add_task(): <1ms
- delete_task(): <1ms (linear search + list.remove)
- update_task(): <1ms (linear search + update)
- get_all_tasks(): <5ms (copy list, sort, serialize)
- toggle_task_status(): <1ms (linear search + update)

**Alternatives Considered**:
- **Hash table (dict) for O(1) lookup**:
  - Deferred to Phase II when performance profiling shows bottleneck
- **Binary search** (requires sorted list):
  - Unnecessary complexity for Phase I

**References**:
- CONSTITUTION.md line 250: Phase I success criteria (no explicit performance requirement)

---

### 10. Testing Strategy

**Decision**: Test Pyramid - 70% unit, 20% integration, 10% E2E

**Rationale**:
- **Constitution Requirement**: CONSTITUTION.md line 118 specifies "70% unit, 20% integration, 10% E2E"
- **Fast Feedback**: Unit tests run in milliseconds, catch bugs early
- **Isolation**: Each function tested independently with AAA pattern
- **Coverage**: ≥80% coverage NON-NEGOTIABLE

**Test Categories**:

1. **Unit Tests (70%)**:
   - Test individual functions (add_task, delete_task, etc.)
   - Mock/stub dependencies (none needed for Phase I)
   - Fast (<100ms total runtime)
   - Examples: test_add_task_title_only, test_delete_nonexistent_task

2. **Integration Tests (20%)**:
   - Test multiple functions together (add → get_all → delete)
   - Verify storage state consistency
   - Examples: test_add_then_view, test_update_then_toggle

3. **E2E Tests (10%)**:
   - Test CLI commands end-to-end (argparse → storage → display)
   - Capture stdout, verify output formatting
   - Examples: test_cli_add_command, test_cli_list_empty

**Fixtures**:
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

**References**:
- CONSTITUTION.md lines 117-123: Test-First Development principle
- All specification files: Comprehensive test case lists

---

## Technical Constraints

### Hard Constraints (NON-NEGOTIABLE)

1. **Test Coverage**: ≥80% (CONSTITUTION.md line 119)
2. **Linting**: 0 flake8 errors (CONSTITUTION.md line 112)
3. **Type Hints**: All functions (CONSTITUTION.md line 109)
4. **Docstrings**: Google-style for all public functions (CONSTITUTION.md line 110)
5. **Max Function Length**: 50 lines (CONSTITUTION.md line 111)
6. **Max File Length**: 500 lines (CONSTITUTION.md line 112)
7. **In-Memory Storage**: No persistence in Phase I (CONSTITUTION.md line 136)
8. **Python Version**: 3.11+ (CONSTITUTION.md line 109)

### Soft Constraints (Best Effort)

1. **Performance**: <10ms p95 for CRUD operations
2. **Memory**: <100MB for 1000 tasks
3. **Startup Time**: <100ms CLI initialization

---

## Dependencies

### Core Dependencies (stdlib only for Phase I)

```toml
# pyproject.toml
[project]
name = "todo-cli"
version = "0.1.0"
requires-python = ">=3.11"
dependencies = []  # No external deps for Phase I

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-cov>=4.1.0",
    "flake8>=6.0.0",
    "mypy>=1.5.0",
]
```

**Rationale**: Minimize dependencies for Phase I, add as needed in Phase II/III.

---

## Risks & Mitigations

| Risk | Probability | Impact | Mitigation |
|------|-------------|--------|------------|
| ID collision on rapid adds | Low | High | Use sequential counter with lock (Phase III concurrency) |
| Memory overflow (>1000 tasks) | Low | Medium | Acceptable for Phase I, add limits in Phase II |
| Type errors slip through | Medium | Low | Run mypy in CI, enforce strict mode |
| Test coverage <80% | Medium | High | Require pytest-cov in CI, block PR if <80% |
| Linting errors | Low | Low | Pre-commit hooks with flake8 (Phase II) |

---

## Next Steps (Phase 1)

1. Create `data-model.md` (Task dataclass specification)
2. Create `contracts/` (function signatures for storage.py)
3. Create `quickstart.md` (setup instructions, run tests)
4. Update agent context (technology stack)
5. Proceed to `/sp.tasks` (task breakdown)

---

## References

- CONSTITUTION.md: Project governance and quality standards
- sp.specifications/*.md: Feature specifications (add, delete, update, view, toggle)
- [Python 3.11 Docs](https://docs.python.org/3.11/)
- [pytest Documentation](https://docs.pytest.org/)
- [PEP 8 Style Guide](https://peps.python.org/pep-0008/)
