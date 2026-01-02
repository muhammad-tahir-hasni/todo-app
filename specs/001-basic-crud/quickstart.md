# Quickstart Guide: Basic CRUD Operations

**Feature**: Basic CRUD Operations - Phase I CLI Todo App
**Branch**: 001-basic-crud
**Date**: 2026-01-01

## Overview

This guide provides setup instructions, development workflows, and testing procedures for the Phase I CLI In-Memory Todo Application.

---

## Prerequisites

### Required

- **Python 3.11+** (required for type hints with `|` syntax)
- **pip** (Python package manager)
- **git** (version control)

### Optional

- **pyenv** or **virtualenv** (isolated Python environment)
- **make** (task automation, optional)

### Verify Installation

```bash
# Check Python version (must be 3.11+)
python --version
# Expected: Python 3.11.x or higher

# Check pip
pip --version

# Check git
git --version
```

---

## Setup Instructions

### 1. Clone Repository

```bash
cd /Users/apple/Desktop/todo-app
git checkout 001-basic-crud
```

### 2. Create Virtual Environment (Recommended)

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On macOS/Linux:
source venv/bin/activate

# On Windows:
# venv\Scripts\activate

# Verify activation (should show venv path)
which python
```

### 3. Install Dependencies

```bash
# Install development dependencies
pip install pytest pytest-cov flake8 mypy

# Verify installations
pytest --version
flake8 --version
mypy --version
```

**Expected Output**:
```
pytest 7.4.x
flake8 6.0.x
mypy 1.5.x
```

### 4. Verify Project Structure

```bash
# Check directory structure
tree -L 2 -I 'venv|__pycache__|*.pyc'
```

**Expected Structure**:
```
.
├── src/
│   ├── __init__.py
│   ├── models.py
│   ├── storage.py
│   ├── cli.py
│   └── main.py
├── tests/
│   ├── __init__.py
│   ├── conftest.py
│   ├── test_add_task.py
│   ├── test_delete_task.py
│   ├── test_update_task.py
│   ├── test_view_tasks.py
│   └── test_toggle_status.py
├── specs/
│   └── 001-basic-crud/
├── sp.specifications/
├── CONSTITUTION.md
├── README.md
└── pyproject.toml
```

---

## Development Workflow

### Running the CLI Application

```bash
# Run CLI (once implemented)
python src/main.py add "Buy groceries" --description "Milk, eggs, bread"
python src/main.py list
python src/main.py update 1 --title "Buy groceries and snacks"
python src/main.py toggle 1
python src/main.py delete 1
```

**Expected Output** (example):
```
$ python src/main.py add "Buy groceries"
✓ Task 1 added successfully

$ python src/main.py list
====================================
           TODO LIST
====================================
ID | Status | Title         | Description
-------------------------------------------
1  | [ ]    | Buy groceries |
-------------------------------------------
Total: 1 tasks (0 complete, 1 incomplete)
```

---

## Testing

### Run All Tests

```bash
# Run all tests with verbose output
pytest tests/ -v

# Run tests with coverage report
pytest tests/ --cov=src --cov-report=term-missing

# Run tests for specific module
pytest tests/test_add_task.py -v
```

**Expected Output** (coverage):
```
---------- coverage: platform darwin, python 3.11.x -----------
Name                 Stmts   Miss  Cover   Missing
--------------------------------------------------
src/__init__.py          0      0   100%
src/models.py           15      0   100%
src/storage.py          85      5    94%   42-45
--------------------------------------------------
TOTAL                  100      5    95%
```

**Quality Gate**: Coverage MUST be ≥80% (NON-NEGOTIABLE per CONSTITUTION.md)

### Run Tests by Category

```bash
# Run unit tests only (70% of test suite)
pytest tests/test_add_task.py tests/test_delete_task.py tests/test_update_task.py tests/test_toggle_status.py -v

# Run integration tests (if implemented)
pytest tests/ -k integration -v

# Run E2E tests (if implemented)
pytest tests/ -k e2e -v
```

### Run Tests in Watch Mode

```bash
# Install pytest-watch (optional)
pip install pytest-watch

# Run tests on file changes
ptw tests/ -- -v
```

---

## Code Quality Checks

### Linting (PEP 8 Compliance)

```bash
# Run flake8 on all source code
flake8 src/ tests/

# Run flake8 on specific file
flake8 src/storage.py
```

**Expected Output** (no errors):
```
# No output = success (0 errors)
```

**Quality Gate**: 0 flake8 errors (NON-NEGOTIABLE per CONSTITUTION.md)

### Type Checking

```bash
# Run mypy on all source code
mypy src/

# Run mypy on specific file
mypy src/storage.py
```

**Expected Output** (no errors):
```
Success: no issues found in X source files
```

### Run All Quality Checks

```bash
# Combined quality check (recommended before commits)
flake8 src/ tests/ && mypy src/ && pytest tests/ --cov=src --cov-report=term-missing
```

**Quality Gates** (ALL must pass):
- ✅ flake8: 0 errors
- ✅ mypy: 0 type errors
- ✅ pytest: All tests pass
- ✅ coverage: ≥80%

---

## Implementation Order

Follow this sequence to implement features (per user request):

### 1. Add Task (Foundation)

**Files to Create**:
- `src/models.py`: Task dataclass
- `src/storage.py`: add_task() function, global storage
- `tests/test_add_task.py`: 7 test cases

**Test Command**:
```bash
pytest tests/test_add_task.py -v --cov=src/models.py --cov=src/storage.py --cov-report=term-missing
```

**Acceptance Criteria**:
- All 7 tests pass
- Coverage ≥80%
- 0 flake8 errors
- 0 mypy errors

---

### 2. View Task (Display)

**Files to Create/Modify**:
- `src/storage.py`: get_all_tasks() function
- `src/cli.py`: display_tasks() function
- `tests/test_view_tasks.py`: 7 test cases

**Test Command**:
```bash
pytest tests/test_view_tasks.py -v --cov=src --cov-report=term-missing
```

**Acceptance Criteria**:
- All 7 tests pass
- Coverage ≥80% (cumulative)
- ASCII table formatting works
- Empty list displays "No tasks found"

---

### 3. Update Task (Modification)

**Files to Create/Modify**:
- `src/storage.py`: update_task() function
- `tests/test_update_task.py`: 11 test cases

**Test Command**:
```bash
pytest tests/test_update_task.py -v --cov=src --cov-report=term-missing
```

**Acceptance Criteria**:
- All 11 tests pass
- Coverage ≥80% (cumulative)
- Partial updates work (title only, description only)
- Validation enforced

---

### 4. Toggle Status (State Change)

**Files to Create/Modify**:
- `src/storage.py`: toggle_task_status() function
- `tests/test_toggle_status.py`: 9 test cases

**Test Command**:
```bash
pytest tests/test_toggle_status.py -v --cov=src --cov-report=term-missing
```

**Acceptance Criteria**:
- All 9 tests pass
- Coverage ≥80% (cumulative)
- Toggle works in both directions (incomplete ↔ complete)
- Multiple toggles work correctly

---

### 5. Delete Task (Removal)

**Files to Create/Modify**:
- `src/storage.py`: delete_task() function
- `tests/test_delete_task.py`: 7 test cases

**Test Command**:
```bash
pytest tests/test_delete_task.py -v --cov=src --cov-report=term-missing
```

**Acceptance Criteria**:
- All 7 tests pass
- Coverage ≥80% (cumulative)
- Other tasks unaffected by deletion
- Deleted tasks inaccessible

---

### 6. CLI Integration (Phase I Complete)

**Files to Create/Modify**:
- `src/main.py`: CLI entry point, argparse setup
- `src/cli.py`: Command routing

**Test Command**:
```bash
# Run full test suite
pytest tests/ -v --cov=src --cov-report=term-missing

# Test CLI manually
python src/main.py add "Test task"
python src/main.py list
```

**Acceptance Criteria**:
- All 41 tests pass (7+7+11+9+7)
- Coverage ≥80% (overall)
- All CLI commands work
- Error messages user-friendly

---

## Troubleshooting

### Import Errors

```bash
# Error: ModuleNotFoundError: No module named 'src'
# Solution: Run from project root, ensure __init__.py exists in src/

# Add project root to PYTHONPATH
export PYTHONPATH=/Users/apple/Desktop/todo-app:$PYTHONPATH
```

### Test Failures

```bash
# Error: AssertionError in tests
# Solution: Check test isolation (reset storage in conftest.py)

# Debug specific test
pytest tests/test_add_task.py::test_add_task_title_only -v -s
```

### Coverage Below 80%

```bash
# Identify missing coverage
pytest tests/ --cov=src --cov-report=html

# Open HTML report
open htmlcov/index.html

# Add tests for uncovered lines
```

### Type Errors

```bash
# Error: mypy type errors
# Solution: Add type hints, use | syntax for unions (Python 3.11+)

# Example fix:
# Before: def add_task(title: str, description=None)
# After:  def add_task(title: str, description: str | None = None)
```

---

## Performance Benchmarking (Optional)

```bash
# Install pytest-benchmark
pip install pytest-benchmark

# Add benchmark tests
def test_add_task_benchmark(benchmark):
    result = benchmark(add_task, "Task title")
    assert result["success"] is True

# Run benchmarks
pytest tests/ --benchmark-only
```

**Expected Performance** (Phase I targets):
- add_task(): <1ms
- delete_task(): <1ms
- update_task(): <1ms
- get_all_tasks(): <5ms (for 1000 tasks)
- toggle_task_status(): <1ms

---

## Git Workflow

### Commit Message Format

Follow Conventional Commits:

```bash
git add src/storage.py tests/test_add_task.py
git commit -m "feat(storage): implement add_task function

- Add task creation with title and description
- Generate unique sequential IDs
- Validate title and description lengths
- Return success/error response dict
- Tests: 7 test cases, 100% coverage

Refs: sp.specifications/add_task.md"
```

**Format**: `<type>(<scope>): <description>`

**Types**: feat, fix, test, docs, refactor, style, chore

### Create Pull Request

```bash
# Push branch
git push -u origin 001-basic-crud

# Create PR (if using GitHub CLI)
gh pr create --title "feat: Implement Phase I Basic CRUD Operations" --body "$(cat <<'EOF'
## Summary
Implements 5 basic CRUD operations for CLI In-Memory Todo App:
- Add Task
- View Task List
- Update Task
- Toggle Task Status
- Delete Task

## Test Plan
- [x] All 41 unit tests pass
- [x] Coverage ≥80% (achieved: 95%)
- [x] 0 flake8 errors
- [x] 0 mypy errors
- [x] Manual CLI testing complete

## Spec Adherence
- [x] add_task.md: All 5 acceptance criteria met
- [x] delete_task.md: All 4 acceptance criteria met
- [x] update_task.md: All 8 acceptance criteria met
- [x] view_tasks.md: All 5 acceptance criteria met
- [x] toggle_status.md: All 6 acceptance criteria met

🤖 Generated with [Claude Code](https://claude.com/claude-code)
EOF
)"
```

---

## Next Steps

After completing Phase I Basic CRUD:

1. **User Approval**: Get sign-off on Phase I implementation
2. **Phase II Planning**: Begin intermediate features (priorities, tags, search)
3. **Refactoring**: Optimize storage layer (switch to dict if needed)
4. **CI/CD Setup**: Add GitHub Actions for automated testing
5. **Documentation**: Write README.md, API docs

---

## References

- CONSTITUTION.md: Quality standards, workflow rules
- sp.specifications/*.md: Feature specifications
- specs/001-basic-crud/research.md: Technical decisions
- specs/001-basic-crud/data-model.md: Data structure design
- specs/001-basic-crud/contracts/storage_api.py: Function signatures
