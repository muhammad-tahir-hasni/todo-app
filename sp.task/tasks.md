# Phase I Feature Tasks - Subagent Breakdown

**Branch**: `001-basic-crud`
**Date**: 2026-01-01
**Phase**: Phase I - Basic CRUD Operations
**Organization**: Tasks grouped by feature and subagent

---

## Overview

This document breaks down Phase I features into specific subagent tasks following the structure:
- **UI-Agent**: User interface, prompts, input validation, output formatting
- **Backend-Agent**: Business logic, storage functions, data validation
- **QA-Agent**: Unit tests, integration tests, test coverage

Each feature follows the pattern: UI-Agent → Backend-Agent → QA-Agent

---

## Feature 1: Add Task

### UI-Agent: Add Task Input & Validation

**Task ID**: ADD-UI-001
**Agent**: UI-Agent
**Priority**: CRITICAL

**Description**:
Implement CLI input collection for adding tasks with argparse.

**Acceptance Criteria**:
- [ ] CLI command: `todo add <title> [--description <desc>]`
- [ ] Argparse configuration in `src/main.py`
- [ ] Title parameter (required, positional)
- [ ] Description parameter (optional, --description flag)
- [ ] User-friendly success message display
- [ ] User-friendly error message display
- [ ] Help text for add command

**Files**:
- `src/main.py` (CLI entry point)

**Example**:
```bash
python src/main.py add "Buy groceries" --description "Milk, eggs, bread"
# Output: ✓ Task added successfully (ID: 1)
```

---

### Backend-Agent: Add Task Function Implementation

**Task ID**: ADD-BACKEND-001
**Agent**: Backend-Agent
**Priority**: CRITICAL

**Description**:
Implement `add_task()` function with validation and in-memory storage.

**Acceptance Criteria**:
- [ ] Task dataclass created in `src/models.py` with fields: id, title, description, status, created_at
- [ ] `add_task(title: str, description: str = "") -> dict` function in `src/storage.py`
- [ ] Title validation: strip whitespace, not empty, ≤100 chars
- [ ] Description validation: ≤500 chars
- [ ] Unique sequential ID generation
- [ ] Task created with status="incomplete", created_at=UTC now
- [ ] Global storage: `tasks: list[Task] = []`, `_next_id: int = 1`
- [ ] Success response returns task dict
- [ ] Error responses for validation failures
- [ ] Type hints for all functions
- [ ] Docstrings (Google-style) for all public functions

**Files**:
- `src/models.py` (Task dataclass)
- `src/storage.py` (add_task function)

**Test Cases** (for QA-Agent):
- TC1: Add task with title only
- TC2: Add task with title and description
- TC3: Reject empty title
- TC4: Reject title > 100 characters
- TC5: Reject description > 500 characters
- TC6: Unique ID generation (add 3 tasks, verify IDs 1, 2, 3)
- TC7: Reject whitespace-only title

---

### QA-Agent: Add Task Unit Tests

**Task ID**: ADD-QA-001
**Agent**: QA-Agent
**Priority**: CRITICAL

**Description**:
Generate comprehensive unit tests for `add_task()` function.

**Acceptance Criteria**:
- [ ] Test file `tests/test_add_task.py` created
- [ ] pytest fixture `reset_storage` in `tests/conftest.py`
- [ ] 7 test cases implemented (AAA pattern):
  - TC1: Add task with title only
  - TC2: Add task with title and description
  - TC3: Reject empty title
  - TC4: Reject title > 100 characters
  - TC5: Reject description > 500 characters
  - TC6: Unique ID generation (add 3 tasks, verify IDs 1, 2, 3)
  - TC7: Reject whitespace-only title
- [ ] All tests pass
- [ ] Coverage for `add_task()` = 100%
- [ ] Coverage for `src/models.py` = 100%

**Files**:
- `tests/conftest.py` (fixtures)
- `tests/test_add_task.py` (test cases)

**Verification**:
```bash
pytest tests/test_add_task.py -v
pytest tests/test_add_task.py --cov=src/storage --cov=src/models --cov-report=term-missing
```

---

## Feature 2: View Task List

### UI-Agent: Display Task List Formatting

**Task ID**: VIEW-UI-001
**Agent**: UI-Agent
**Priority**: HIGH

**Description**:
Implement formatted display of task list in ASCII table format.

**Acceptance Criteria**:
- [ ] `display_tasks(tasks: list[dict]) -> None` function in `src/cli.py`
- [ ] ASCII table format with columns: ID, Status, Title, Description
- [ ] Status indicators: [ ] for incomplete, [✓] for complete
- [ ] Empty list displays "No tasks found"
- [ ] Summary footer: "Total: X tasks (Y complete, Z incomplete)"
- [ ] Long titles/descriptions truncated to fit columns
- [ ] Type hints and docstring (Google-style)
- [ ] CLI command: `todo list`

**Files**:
- `src/cli.py` (display_tasks function)
- `src/main.py` (CLI routing)

**Example Output**:
```
======================================================================
                         TODO LIST
======================================================================
ID   | Status | Title                     | Description
----------------------------------------------------------------------
1    | [ ]    | Buy groceries             | Milk, eggs, bread
2    | [✓]    | Complete assignment       | Submit by Friday
----------------------------------------------------------------------
Total: 2 tasks (1 complete, 1 incomplete)
```

---

### Backend-Agent: Get All Tasks Function

**Task ID**: VIEW-BACKEND-001
**Agent**: Backend-Agent
**Priority**: HIGH

**Description**:
Implement `get_all_tasks()` function to retrieve all tasks from storage.

**Acceptance Criteria**:
- [ ] `get_all_tasks() -> dict` function in `src/storage.py`
- [ ] Returns all tasks sorted by ID (ascending)
- [ ] Returns count and task list
- [ ] Handles empty storage (returns count=0, tasks=[])
- [ ] Type hints and docstring (Google-style)

**Files**:
- `src/storage.py` (get_all_tasks function)

**Test Cases** (for QA-Agent):
- TC1: Get all tasks (multiple tasks)
- TC2: Get all tasks (empty list)
- TC3: Verify ordering by ID
- TC4: Get all tasks after deletion

---

### QA-Agent: View Task List Tests

**Task ID**: VIEW-QA-001
**Agent**: QA-Agent
**Priority**: HIGH

**Description**:
Generate unit tests for `get_all_tasks()` and `display_tasks()`.

**Acceptance Criteria**:
- [ ] Test file `tests/test_view_tasks.py` created
- [ ] 7 test cases implemented:
  - TC1: Get all tasks (multiple tasks)
  - TC2: Get all tasks (empty list)
  - TC3: Verify ordering by ID
  - TC4: Get all tasks after deletion
  - TC5: Display multiple tasks (check output)
  - TC6: Display empty list (check "No tasks found")
  - TC7: Display task status indicators ([ ] and [✓])
- [ ] All tests pass
- [ ] Coverage ≥80% (cumulative)
- [ ] Uses `capsys` fixture for CLI output testing

**Files**:
- `tests/test_view_tasks.py`

**Verification**:
```bash
pytest tests/test_view_tasks.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

## Feature 3: Update Task

### UI-Agent: Update Task Input Prompt

**Task ID**: UPDATE-UI-001
**Agent**: UI-Agent
**Priority**: MEDIUM

**Description**:
Implement CLI input collection for updating tasks.

**Acceptance Criteria**:
- [ ] CLI command: `todo update <id> [--title <title>] [--description <desc>]`
- [ ] Task ID parameter (required, positional, integer)
- [ ] New title parameter (optional, --title flag)
- [ ] New description parameter (optional, --description flag)
- [ ] User-friendly success message
- [ ] User-friendly error messages (task not found, validation errors)
- [ ] Help text for update command

**Files**:
- `src/main.py` (CLI routing)

**Example**:
```bash
python src/main.py update 1 --title "Buy groceries and snacks"
# Output: ✓ Task 1 updated successfully
```

---

### Backend-Agent: Update Task Logic

**Task ID**: UPDATE-BACKEND-001
**Agent**: Backend-Agent
**Priority**: MEDIUM

**Description**:
Implement `update_task()` function with validation.

**Acceptance Criteria**:
- [ ] `update_task(task_id: int, new_title: str | None = None, new_description: str | None = None) -> dict` function
- [ ] Validates task_id is positive integer
- [ ] Validates at least one field provided
- [ ] Validates new_title (if provided): not empty after strip, ≤100 chars
- [ ] Validates new_description (if provided): ≤500 chars
- [ ] Finds task by ID (uses helper `_find_task_by_id()`)
- [ ] Updates task in-place
- [ ] Returns error if task not found
- [ ] Immutable fields (id, status, created_at) NOT modified
- [ ] Helper function `_find_task_by_id(task_id: int) -> Task | None` implemented

**Files**:
- `src/storage.py` (update_task, _find_task_by_id)

**Test Cases** (for QA-Agent):
- TC1: Update title only
- TC2: Update description only
- TC3: Update both fields
- TC4: Update non-existent task
- TC5: Update with empty title
- TC6: Update with title too long
- TC7: Update with description too long
- TC8: Update with no fields
- TC9: Update with invalid ID
- TC10: Immutable fields remain unchanged
- TC11: Clear description with empty string

---

### QA-Agent: Update Task Tests

**Task ID**: UPDATE-QA-001
**Agent**: QA-Agent
**Priority**: MEDIUM

**Description**:
Generate comprehensive tests for `update_task()`.

**Acceptance Criteria**:
- [ ] Test file `tests/test_update_task.py` created
- [ ] 11 test cases implemented (all test cases from UPDATE-BACKEND-001)
- [ ] All tests pass
- [ ] Coverage ≥80% (cumulative)

**Files**:
- `tests/test_update_task.py`

**Verification**:
```bash
pytest tests/test_update_task.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

## Feature 4: Toggle Task Status

### UI-Agent: Toggle Status Prompt

**Task ID**: TOGGLE-UI-001
**Agent**: UI-Agent
**Priority**: HIGH

**Description**:
Implement CLI input collection for toggling task status.

**Acceptance Criteria**:
- [ ] CLI command: `todo toggle <id>`
- [ ] Task ID parameter (required, positional, integer)
- [ ] User-friendly success message with new status
- [ ] User-friendly error messages (task not found, invalid ID)
- [ ] Help text for toggle command

**Files**:
- `src/main.py` (CLI routing)

**Example**:
```bash
python src/main.py toggle 1
# Output: ✓ Task 1 marked as complete
```

---

### Backend-Agent: Toggle Task Status Logic

**Task ID**: TOGGLE-BACKEND-001
**Agent**: Backend-Agent
**Priority**: HIGH

**Description**:
Implement `toggle_task_status()` function.

**Acceptance Criteria**:
- [ ] `toggle_task_status(task_id: int) -> dict` function
- [ ] Validates task_id is positive integer
- [ ] Finds task by ID (uses `_find_task_by_id()`)
- [ ] Toggles status: "incomplete" → "complete" OR "complete" → "incomplete"
- [ ] Returns error if task not found
- [ ] Returns new status in response
- [ ] Immutable fields (id, title, description, created_at) NOT modified

**Files**:
- `src/storage.py` (toggle_task_status)

**Test Cases** (for QA-Agent):
- TC1: Toggle incomplete to complete
- TC2: Toggle complete to incomplete
- TC3: Toggle non-existent task
- TC4: Toggle with invalid ID (string)
- TC5: Toggle with negative ID
- TC6: Toggle with zero ID
- TC7: Multiple toggles (incomplete → complete → incomplete)
- TC8: Immutable fields remain unchanged
- TC9: Toggle updates in-memory storage

---

### QA-Agent: Toggle Status Tests

**Task ID**: TOGGLE-QA-001
**Agent**: QA-Agent
**Priority**: HIGH

**Description**:
Generate comprehensive tests for `toggle_task_status()`.

**Acceptance Criteria**:
- [ ] Test file `tests/test_toggle_status.py` created
- [ ] 9 test cases implemented (all test cases from TOGGLE-BACKEND-001)
- [ ] All tests pass
- [ ] Coverage ≥80% (cumulative)

**Files**:
- `tests/test_toggle_status.py`

**Verification**:
```bash
pytest tests/test_toggle_status.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

## Feature 5: Delete Task

### UI-Agent: Delete Task Prompt

**Task ID**: DELETE-UI-001
**Agent**: UI-Agent
**Priority**: MEDIUM

**Description**:
Implement CLI input collection for deleting tasks.

**Acceptance Criteria**:
- [ ] CLI command: `todo delete <id>`
- [ ] Task ID parameter (required, positional, integer)
- [ ] User-friendly success message
- [ ] User-friendly error messages (task not found, invalid ID)
- [ ] Help text for delete command

**Files**:
- `src/main.py` (CLI routing)

**Example**:
```bash
python src/main.py delete 1
# Output: ✓ Task 1 deleted successfully
```

---

### Backend-Agent: Delete Task Logic

**Task ID**: DELETE-BACKEND-001
**Agent**: Backend-Agent
**Priority**: MEDIUM

**Description**:
Implement `delete_task()` function.

**Acceptance Criteria**:
- [ ] `delete_task(task_id: int) -> dict` function
- [ ] Validates task_id is positive integer
- [ ] Finds task by ID (uses `_find_task_by_id()`)
- [ ] Removes task from storage (list.remove())
- [ ] Returns error if task not found
- [ ] Other tasks unaffected by deletion

**Files**:
- `src/storage.py` (delete_task)

**Test Cases** (for QA-Agent):
- TC1: Delete existing task
- TC2: Delete non-existent task
- TC3: Delete with invalid ID (string)
- TC4: Delete with negative ID
- TC5: Delete with zero ID
- TC6: Other tasks unaffected
- TC7: Deleted task inaccessible

---

### QA-Agent: Delete Task Tests

**Task ID**: DELETE-QA-001
**Agent**: QA-Agent
**Priority**: MEDIUM

**Description**:
Generate comprehensive tests for `delete_task()`.

**Acceptance Criteria**:
- [ ] Test file `tests/test_delete_task.py` created
- [ ] 7 test cases implemented (all test cases from DELETE-BACKEND-001)
- [ ] All tests pass
- [ ] Coverage ≥80% (cumulative)

**Files**:
- `tests/test_delete_task.py`

**Verification**:
```bash
pytest tests/test_delete_task.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

## Integration & Final Validation

### QA-Agent: Integration Tests

**Task ID**: INTEGRATION-QA-001
**Agent**: QA-Agent
**Priority**: HIGH

**Description**:
Create end-to-end integration tests covering full CLI workflows.

**Acceptance Criteria**:
- [ ] Integration test file `tests/test_integration.py` created
- [ ] 4 integration test cases:
  - TC1: Add → List workflow
  - TC2: Add → Update → List workflow
  - TC3: Add → Toggle → List workflow
  - TC4: Add → Delete → List workflow (verify removed)
- [ ] All tests pass
- [ ] Coverage ≥80% (overall)

**Files**:
- `tests/test_integration.py`

**Verification**:
```bash
pytest tests/test_integration.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

### UI-Agent: Project Configuration

**Task ID**: CONFIG-UI-001
**Agent**: UI-Agent
**Priority**: MEDIUM

**Description**:
Create project configuration files (pyproject.toml, setup.cfg, .gitignore).

**Acceptance Criteria**:
- [ ] `pyproject.toml` created with project metadata and dev dependencies
- [ ] `setup.cfg` created with flake8 and mypy configuration
- [ ] `.gitignore` created (venv, __pycache__, .pytest_cache, htmlcov, .coverage)

**Files**:
- `pyproject.toml`
- `setup.cfg`
- `.gitignore`

**Verification**:
```bash
pip install -e ".[dev]"
flake8 --version
mypy --version
```

---

## Summary

### Task Count by Agent

- **UI-Agent**: 6 tasks (CLI interface, formatting, configuration)
- **Backend-Agent**: 5 tasks (data models, CRUD functions)
- **QA-Agent**: 6 tasks (unit tests, integration tests)

**Total**: 17 subagent tasks

### Task Count by Feature

- **Add Task**: 3 tasks (UI + Backend + QA)
- **View Task List**: 3 tasks (UI + Backend + QA)
- **Update Task**: 3 tasks (UI + Backend + QA)
- **Toggle Task Status**: 3 tasks (UI + Backend + QA)
- **Delete Task**: 3 tasks (UI + Backend + QA)
- **Integration**: 2 tasks (QA + Config)

**Total**: 17 tasks

### Execution Order

1. **Phase 1: Foundation (Add Task)**
   - ADD-BACKEND-001 (models + storage)
   - ADD-UI-001 (CLI)
   - ADD-QA-001 (tests)

2. **Phase 2: Display (View Task List)**
   - VIEW-BACKEND-001 (get_all_tasks)
   - VIEW-UI-001 (display_tasks)
   - VIEW-QA-001 (tests)

3. **Phase 3: Modification (Update & Toggle) - Can run in parallel**
   - UPDATE-BACKEND-001, UPDATE-UI-001, UPDATE-QA-001
   - TOGGLE-BACKEND-001, TOGGLE-UI-001, TOGGLE-QA-001

4. **Phase 4: Deletion (Delete Task)**
   - DELETE-BACKEND-001, DELETE-UI-001, DELETE-QA-001

5. **Phase 5: Integration**
   - INTEGRATION-QA-001 (integration tests)
   - CONFIG-UI-001 (project config)

---

## Quality Gates

**Per-Feature Quality Gates**:
- ✅ All unit tests pass
- ✅ Coverage ≥80% (cumulative)
- ✅ 0 flake8 errors
- ✅ 0 mypy errors

**Final Quality Gates**:
- ✅ All 41+ unit tests pass
- ✅ All 4 integration tests pass
- ✅ Overall coverage ≥80%
- ✅ 0 flake8 errors across all files
- ✅ 0 mypy errors across all files
- ✅ CLI commands work manually

---

## References

- **specs/001-basic-crud/plan.md**: Master plan, architecture
- **specs/001-basic-crud/tasks.md**: Detailed task breakdown
- **sp.specifications/*.md**: Feature specifications
- **CONSTITUTION.md**: Quality standards, workflow rules

---

**Status**: Ready for implementation
**Next Command**: `/sp.implement` (begin task execution)
