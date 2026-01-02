# Task Breakdown: Basic CRUD Operations - Phase I

**Branch**: `001-basic-crud` | **Date**: 2026-01-01 | **Phase**: Implementation
**Plan**: [plan.md](./plan.md) | **Specs**: [sp.specifications/](../../sp.specifications/)

---

## Overview

This document breaks down Phase I Basic CRUD Operations into granular, dependency-ordered tasks assigned to specialized agents. Each task includes acceptance criteria, dependencies, and references to specifications.

**Execution Order**: Tasks ordered by dependencies (Add → View → Update → Toggle → Delete)

**Agents**: Backend-Agent, UI-Agent, QA-Agent, Master Orchestrator

**Total Tasks**: 21 tasks (5 features × ~4 tasks per feature + 1 integration task)

---

## Task Execution Strategy

### Dependency-Ordered Phases

**Phase 1: Foundation (Add Task)**
- Tasks 1-4: Must complete before all others
- Establishes Task model, storage, and foundational testing

**Phase 2: Display (View Task)**
- Tasks 5-8: Depends on Add Task (need tasks to view)
- Establishes CLI formatting and display layer

**Phase 3: Modification (Update Task, Toggle Status)**
- Tasks 9-16: Depends on Add + View (need to create and verify)
- Can execute Update and Toggle in parallel

**Phase 4: Deletion (Delete Task)**
- Tasks 17-20: Depends on Add + View (need to create and verify deletion)

**Phase 5: Integration**
- Task 21: Depends on all features (end-to-end validation)

---

## Quality Gates

**Per-Task Quality Gates**:
- ✅ Code follows PEP 8 (flake8 passes)
- ✅ Type hints for all functions
- ✅ Docstrings (Google-style) for public functions
- ✅ Max 50 lines per function
- ✅ All tests pass

**Per-Feature Quality Gates**:
- ✅ All tasks for feature complete
- ✅ Coverage ≥80% (cumulative)
- ✅ 0 flake8 errors
- ✅ 0 mypy errors
- ✅ Master Orchestrator approval

---

## Task List

### PHASE 1: Foundation - Add Task Feature

---

#### Task 1: Create Task Data Model

**ID**: TASK-001
**Feature**: Add Task
**Agent**: Backend-Agent
**Priority**: CRITICAL
**Dependencies**: None
**Estimated Effort**: 30 minutes

**Description**:
Create the Task dataclass in `src/models.py` with all required fields, validation, and serialization method.

**Acceptance Criteria**:
- [ ] Task dataclass created with fields: id (int), title (str), description (str), status (str), created_at (datetime)
- [ ] Type hints for all fields
- [ ] `to_dict()` method returns dictionary with ISO 8601 timestamp
- [ ] Docstring (Google-style) documenting all fields
- [ ] File ≤50 lines
- [ ] 0 flake8 errors
- [ ] 0 mypy errors

**Implementation Details**:
```python
# src/models.py
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Task:
    """
    Represents a single todo task.

    Attributes:
        id: Unique task identifier (auto-generated, sequential)
        title: Task title (1-100 characters)
        description: Task description (max 500 characters)
        status: Completion status ("incomplete" or "complete")
        created_at: UTC timestamp when task was created
    """
    id: int
    title: str
    description: str
    status: str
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

**References**:
- specs/001-basic-crud/data-model.md
- specs/001-basic-crud/contracts/storage_api.py

**Files Modified**:
- `src/models.py` (create)
- `src/__init__.py` (create if needed)

**Verification**:
```bash
flake8 src/models.py
mypy src/models.py
python -c "from src.models import Task; print(Task.__doc__)"
```

---

#### Task 2: Implement In-Memory Storage and add_task() Function

**ID**: TASK-002
**Feature**: Add Task
**Agent**: Backend-Agent
**Priority**: CRITICAL
**Dependencies**: TASK-001 (Task model)
**Estimated Effort**: 1 hour

**Description**:
Implement in-memory storage (Python list) with global variables and the `add_task()` function including all validation logic.

**Acceptance Criteria**:
- [ ] Global variables `tasks: list[Task] = []` and `_next_id: int = 1` defined
- [ ] `add_task(title: str, description: str = "") -> dict` function implemented
- [ ] Title validation: strip whitespace, check not empty, check ≤100 chars
- [ ] Description validation: check ≤500 chars
- [ ] Unique sequential ID generation
- [ ] Task created with status="incomplete", created_at=UTC now
- [ ] Success response returns task dict
- [ ] Error responses for: empty title, title too long, description too long
- [ ] Helper function `_generate_next_id() -> int` implemented
- [ ] Type hints for all functions
- [ ] Docstrings (Google-style) for all public functions
- [ ] Function ≤50 lines
- [ ] 0 flake8 errors
- [ ] 0 mypy errors

**Implementation Details**:
```python
# src/storage.py
from datetime import datetime
from typing import List
from src.models import Task

# Global storage
tasks: List[Task] = []
_next_id: int = 1

def add_task(title: str, description: str = "") -> dict:
    """
    Add a new task to in-memory storage.

    Args:
        title: Task title (required, 1-100 chars after strip)
        description: Task description (optional, max 500 chars)

    Returns:
        Success dict with task or error dict
    """
    global _next_id

    # Validate title
    title = title.strip()
    if not title:
        return {"success": False, "error": "Title is required"}
    if len(title) > 100:
        return {"success": False, "error": "Title must be 100 characters or less"}

    # Validate description
    if len(description) > 500:
        return {"success": False, "error": "Description must be 500 characters or less"}

    # Create task
    task = Task(
        id=_next_id,
        title=title,
        description=description,
        status="incomplete",
        created_at=datetime.utcnow()
    )

    tasks.append(task)
    _next_id += 1

    return {
        "success": True,
        "task_id": task.id,
        "message": "Task added successfully",
        "task": task.to_dict()
    }

def _generate_next_id() -> int:
    """Generate next sequential task ID."""
    global _next_id
    current_id = _next_id
    _next_id += 1
    return current_id
```

**References**:
- sp.specifications/add_task.md
- specs/001-basic-crud/contracts/storage_api.py

**Files Modified**:
- `src/storage.py` (create)

**Verification**:
```bash
flake8 src/storage.py
mypy src/storage.py
python -c "from src.storage import add_task; print(add_task('Test'))"
```

---

#### Task 3: Write Unit Tests for add_task()

**ID**: TASK-003
**Feature**: Add Task
**Agent**: QA-Agent
**Priority**: CRITICAL
**Dependencies**: TASK-002 (add_task implemented)
**Estimated Effort**: 1 hour

**Description**:
Create comprehensive unit tests for `add_task()` covering all validation paths and edge cases.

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
- [ ] 0 flake8 errors in test files

**Implementation Details**:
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

# tests/test_add_task.py
import pytest
from src.storage import add_task

def test_add_task_title_only():
    # Arrange
    title = "Buy groceries"

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Buy groceries"
    assert result["task"]["description"] == ""
    assert result["task"]["status"] == "incomplete"
    assert result["task"]["id"] == 1

# ... (6 more test cases)
```

**References**:
- sp.specifications/add_task.md (Test Cases section)

**Files Modified**:
- `tests/conftest.py` (create)
- `tests/test_add_task.py` (create)
- `tests/__init__.py` (create)

**Verification**:
```bash
pytest tests/test_add_task.py -v
pytest tests/test_add_task.py --cov=src/storage --cov=src/models --cov-report=term-missing
```

---

#### Task 4: Master Orchestrator - Validate Add Task Feature

**ID**: TASK-004
**Feature**: Add Task
**Agent**: Master Orchestrator
**Priority**: CRITICAL
**Dependencies**: TASK-001, TASK-002, TASK-003
**Estimated Effort**: 15 minutes

**Description**:
Validate that Add Task feature meets all acceptance criteria and quality gates before proceeding to next feature.

**Acceptance Criteria**:
- [ ] All 7 unit tests pass
- [ ] Coverage ≥80% for src/storage.py and src/models.py
- [ ] 0 flake8 errors across all files
- [ ] 0 mypy errors across all files
- [ ] All 5 acceptance criteria from add_task.md met:
  - AC1: Valid task creation ✓
  - AC2: Title length validation ✓
  - AC3: Empty title validation ✓
  - AC4: Description length validation ✓
  - AC5: Unique ID generation ✓
- [ ] Approval logged (comment in tasks.md)

**Verification**:
```bash
pytest tests/test_add_task.py -v
pytest tests/ --cov=src --cov-report=term-missing
flake8 src/ tests/
mypy src/
```

**Approval Checkpoint**: ✅ Add Task feature COMPLETE

---

### PHASE 2: Display - View Task List Feature

---

#### Task 5: Implement get_all_tasks() Function

**ID**: TASK-005
**Feature**: View Task List
**Agent**: Backend-Agent
**Priority**: HIGH
**Dependencies**: TASK-004 (Add Task complete)
**Estimated Effort**: 30 minutes

**Description**:
Implement `get_all_tasks()` function to retrieve all tasks from storage, sorted by ID.

**Acceptance Criteria**:
- [ ] `get_all_tasks() -> dict` function implemented in src/storage.py
- [ ] Returns all tasks sorted by ID (ascending)
- [ ] Returns count and task list
- [ ] Handles empty storage (returns count=0, tasks=[])
- [ ] Type hints and docstring (Google-style)
- [ ] Function ≤50 lines
- [ ] 0 flake8 errors
- [ ] 0 mypy errors

**Implementation Details**:
```python
# src/storage.py (add to existing file)
def get_all_tasks() -> dict:
    """
    Retrieve all tasks from in-memory storage.

    Returns:
        Success dict with count and task list
    """
    sorted_tasks = sorted(tasks, key=lambda t: t.id)
    task_list = [task.to_dict() for task in sorted_tasks]

    return {
        "success": True,
        "count": len(task_list),
        "tasks": task_list
    }
```

**References**:
- sp.specifications/view_tasks.md
- specs/001-basic-crud/contracts/storage_api.py

**Files Modified**:
- `src/storage.py` (modify)

**Verification**:
```bash
flake8 src/storage.py
mypy src/storage.py
python -c "from src.storage import add_task, get_all_tasks; add_task('Test'); print(get_all_tasks())"
```

---

#### Task 6: Implement display_tasks() CLI Function

**ID**: TASK-006
**Feature**: View Task List
**Agent**: UI-Agent
**Priority**: HIGH
**Dependencies**: TASK-005 (get_all_tasks implemented)
**Estimated Effort**: 45 minutes

**Description**:
Create CLI display function that formats task list as ASCII table with headers, rows, and summary footer.

**Acceptance Criteria**:
- [ ] `display_tasks(tasks: list[dict]) -> None` function implemented in src/cli.py
- [ ] ASCII table format with columns: ID, Status, Title, Description
- [ ] Status indicators: [ ] for incomplete, [✓] for complete
- [ ] Empty list displays "No tasks found"
- [ ] Summary footer: "Total: X tasks (Y complete, Z incomplete)"
- [ ] Long titles/descriptions truncated to fit columns
- [ ] Type hints and docstring (Google-style)
- [ ] Function ≤50 lines
- [ ] 0 flake8 errors
- [ ] 0 mypy errors

**Implementation Details**:
```python
# src/cli.py
def display_tasks(tasks: list[dict]) -> None:
    """
    Display tasks in formatted ASCII table.

    Args:
        tasks: List of task dictionaries
    """
    print("=" * 70)
    print("           TODO LIST".center(70))
    print("=" * 70)

    if not tasks:
        print("No tasks found.\n")
        print("Use 'add' command to create your first task.")
        return

    # Header
    print(f"{'ID':<4} | {'Status':<6} | {'Title':<25} | {'Description':<30}")
    print("-" * 70)

    # Rows
    complete_count = 0
    for task in tasks:
        status_icon = "[✓]" if task["status"] == "complete" else "[ ]"
        if task["status"] == "complete":
            complete_count += 1

        title = task["title"][:25]
        description = task["description"][:30]

        print(f"{task['id']:<4} | {status_icon:<6} | {title:<25} | {description:<30}")

    # Footer
    print("-" * 70)
    incomplete_count = len(tasks) - complete_count
    print(f"Total: {len(tasks)} tasks ({complete_count} complete, {incomplete_count} incomplete)")
```

**References**:
- sp.specifications/view_tasks.md

**Files Modified**:
- `src/cli.py` (create)

**Verification**:
```bash
flake8 src/cli.py
mypy src/cli.py
python -c "from src.cli import display_tasks; display_tasks([{'id':1,'title':'Test','description':'','status':'incomplete'}])"
```

---

#### Task 7: Write Unit Tests for get_all_tasks() and display_tasks()

**ID**: TASK-007
**Feature**: View Task List
**Agent**: QA-Agent
**Priority**: HIGH
**Dependencies**: TASK-005, TASK-006
**Estimated Effort**: 1 hour

**Description**:
Create comprehensive tests for `get_all_tasks()` (backend) and `display_tasks()` (UI).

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
- [ ] 0 flake8 errors

**Implementation Details**:
```python
# tests/test_view_tasks.py
import pytest
from src.storage import add_task, get_all_tasks, delete_task
from src.cli import display_tasks

def test_get_all_tasks_multiple():
    # Arrange
    add_task("Task 1", "Description 1")
    add_task("Task 2", "Description 2")
    add_task("Task 3", "Description 3")

    # Act
    result = get_all_tasks()

    # Assert
    assert result["success"] is True
    assert result["count"] == 3
    assert len(result["tasks"]) == 3

def test_display_tasks_multiple(capsys):
    # Arrange
    tasks = [
        {"id": 1, "title": "Task 1", "description": "Desc 1", "status": "incomplete"},
        {"id": 2, "title": "Task 2", "description": "Desc 2", "status": "complete"},
    ]

    # Act
    display_tasks(tasks)
    captured = capsys.readouterr()

    # Assert
    assert "Task 1" in captured.out
    assert "Task 2" in captured.out
    assert "Total: 2 tasks" in captured.out

# ... (5 more test cases)
```

**References**:
- sp.specifications/view_tasks.md

**Files Modified**:
- `tests/test_view_tasks.py` (create)

**Verification**:
```bash
pytest tests/test_view_tasks.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

#### Task 8: Master Orchestrator - Validate View Task List Feature

**ID**: TASK-008
**Feature**: View Task List
**Agent**: Master Orchestrator
**Priority**: HIGH
**Dependencies**: TASK-005, TASK-006, TASK-007
**Estimated Effort**: 15 minutes

**Description**:
Validate View Task List feature completion and approve next phase.

**Acceptance Criteria**:
- [ ] All 7 unit tests pass
- [ ] Coverage ≥80% (cumulative across all modules)
- [ ] 0 flake8 errors
- [ ] 0 mypy errors
- [ ] All 5 acceptance criteria from view_tasks.md met
- [ ] Approval logged

**Verification**:
```bash
pytest tests/test_view_tasks.py -v
pytest tests/ --cov=src --cov-report=term-missing
flake8 src/ tests/
mypy src/
```

**Approval Checkpoint**: ✅ View Task List feature COMPLETE

---

### PHASE 3A: Modification - Update Task Feature

---

#### Task 9: Implement update_task() Function

**ID**: TASK-009
**Feature**: Update Task
**Agent**: Backend-Agent
**Priority**: MEDIUM
**Dependencies**: TASK-008 (View Task complete)
**Estimated Effort**: 1 hour

**Description**:
Implement `update_task()` function to modify task title and/or description with validation.

**Acceptance Criteria**:
- [ ] `update_task(task_id: int, new_title: str | None = None, new_description: str | None = None) -> dict` implemented
- [ ] Validates task_id is positive integer
- [ ] Validates at least one field provided (new_title or new_description)
- [ ] Validates new_title (if provided): not empty after strip, ≤100 chars
- [ ] Validates new_description (if provided): ≤500 chars
- [ ] Finds task by ID (uses helper `_find_task_by_id()`)
- [ ] Updates task in-place
- [ ] Returns error if task not found
- [ ] Immutable fields (id, status, created_at) NOT modified
- [ ] Helper function `_find_task_by_id(task_id: int) -> Task | None` implemented
- [ ] Type hints and docstrings (Google-style)
- [ ] Function ≤50 lines
- [ ] 0 flake8 errors
- [ ] 0 mypy errors

**Implementation Details**:
```python
# src/storage.py (add to existing file)
def _find_task_by_id(task_id: int) -> Task | None:
    """Find task by ID in storage."""
    for task in tasks:
        if task.id == task_id:
            return task
    return None

def update_task(
    task_id: int,
    new_title: str | None = None,
    new_description: str | None = None
) -> dict:
    """
    Update an existing task's title and/or description.

    Args:
        task_id: Task ID
        new_title: New title (optional)
        new_description: New description (optional)

    Returns:
        Success dict with updated task or error dict
    """
    # Validate ID
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Ensure at least one field provided
    if new_title is None and new_description is None:
        return {"success": False, "error": "No fields to update"}

    # Find task
    task = _find_task_by_id(task_id)
    if task is None:
        return {"success": False, "error": f"Task with ID {task_id} not found"}

    # Validate and update new_title if provided
    if new_title is not None:
        new_title = new_title.strip()
        if len(new_title) == 0:
            return {"success": False, "error": "Title cannot be empty"}
        if len(new_title) > 100:
            return {"success": False, "error": "Title must be 100 characters or less"}
        task.title = new_title

    # Validate and update new_description if provided
    if new_description is not None:
        if len(new_description) > 500:
            return {"success": False, "error": "Description must be 500 characters or less"}
        task.description = new_description

    return {
        "success": True,
        "task_id": task_id,
        "message": f"Task {task_id} updated successfully",
        "task": task.to_dict()
    }
```

**References**:
- sp.specifications/update_task.md
- specs/001-basic-crud/contracts/storage_api.py

**Files Modified**:
- `src/storage.py` (modify)

**Verification**:
```bash
flake8 src/storage.py
mypy src/storage.py
python -c "from src.storage import add_task, update_task; task = add_task('Old'); print(update_task(1, new_title='New'))"
```

---

#### Task 10: Write Unit Tests for update_task()

**ID**: TASK-010
**Feature**: Update Task
**Agent**: QA-Agent
**Priority**: MEDIUM
**Dependencies**: TASK-009
**Estimated Effort**: 1.5 hours

**Description**:
Create comprehensive tests for `update_task()` covering all validation paths.

**Acceptance Criteria**:
- [ ] Test file `tests/test_update_task.py` created
- [ ] 11 test cases implemented:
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
- [ ] All tests pass
- [ ] Coverage ≥80% (cumulative)
- [ ] 0 flake8 errors

**Implementation Details**:
```python
# tests/test_update_task.py
import pytest
from src.storage import add_task, update_task

def test_update_task_title_only():
    # Arrange
    task = add_task("Original Title", "Original Description")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_title="Updated Title")

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Updated Title"
    assert result["task"]["description"] == "Original Description"

# ... (10 more test cases)
```

**References**:
- sp.specifications/update_task.md

**Files Modified**:
- `tests/test_update_task.py` (create)

**Verification**:
```bash
pytest tests/test_update_task.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

#### Task 11: Master Orchestrator - Validate Update Task Feature

**ID**: TASK-011
**Feature**: Update Task
**Agent**: Master Orchestrator
**Priority**: MEDIUM
**Dependencies**: TASK-009, TASK-010
**Estimated Effort**: 15 minutes

**Description**:
Validate Update Task feature completion.

**Acceptance Criteria**:
- [ ] All 11 unit tests pass
- [ ] Coverage ≥80% (cumulative)
- [ ] 0 flake8 errors
- [ ] 0 mypy errors
- [ ] All 8 acceptance criteria from update_task.md met
- [ ] Approval logged

**Verification**:
```bash
pytest tests/test_update_task.py -v
pytest tests/ --cov=src --cov-report=term-missing
flake8 src/ tests/
mypy src/
```

**Approval Checkpoint**: ✅ Update Task feature COMPLETE

---

### PHASE 3B: Modification - Toggle Task Status Feature

---

#### Task 12: Implement toggle_task_status() Function

**ID**: TASK-012
**Feature**: Toggle Task Status
**Agent**: Backend-Agent
**Priority**: HIGH
**Dependencies**: TASK-008 (View Task complete)
**Estimated Effort**: 45 minutes

**Description**:
Implement `toggle_task_status()` function to toggle task status between incomplete ↔ complete.

**Acceptance Criteria**:
- [ ] `toggle_task_status(task_id: int) -> dict` function implemented
- [ ] Validates task_id is positive integer
- [ ] Finds task by ID (uses `_find_task_by_id()`)
- [ ] Toggles status: "incomplete" → "complete" OR "complete" → "incomplete"
- [ ] Returns error if task not found
- [ ] Returns new status in response
- [ ] Immutable fields (id, title, description, created_at) NOT modified
- [ ] Type hints and docstring (Google-style)
- [ ] Function ≤50 lines
- [ ] 0 flake8 errors
- [ ] 0 mypy errors

**Implementation Details**:
```python
# src/storage.py (add to existing file)
def toggle_task_status(task_id: int) -> dict:
    """
    Toggle a task's status between incomplete and complete.

    Args:
        task_id: Task ID

    Returns:
        Success dict with new status or error dict
    """
    # Validate ID
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Find task
    task = _find_task_by_id(task_id)
    if task is None:
        return {"success": False, "error": f"Task with ID {task_id} not found"}

    # Toggle status
    new_status = "complete" if task.status == "incomplete" else "incomplete"
    task.status = new_status

    return {
        "success": True,
        "task_id": task_id,
        "new_status": new_status,
        "message": f"Task {task_id} marked as {new_status}",
        "task": task.to_dict()
    }
```

**References**:
- sp.specifications/toggle_status.md
- specs/001-basic-crud/contracts/storage_api.py

**Files Modified**:
- `src/storage.py` (modify)

**Verification**:
```bash
flake8 src/storage.py
mypy src/storage.py
python -c "from src.storage import add_task, toggle_task_status; task = add_task('Test'); print(toggle_task_status(1))"
```

---

#### Task 13: Write Unit Tests for toggle_task_status()

**ID**: TASK-013
**Feature**: Toggle Task Status
**Agent**: QA-Agent
**Priority**: HIGH
**Dependencies**: TASK-012
**Estimated Effort**: 1 hour

**Description**:
Create comprehensive tests for `toggle_task_status()`.

**Acceptance Criteria**:
- [ ] Test file `tests/test_toggle_status.py` created
- [ ] 9 test cases implemented:
  - TC1: Toggle incomplete to complete
  - TC2: Toggle complete to incomplete
  - TC3: Toggle non-existent task
  - TC4: Toggle with invalid ID (string)
  - TC5: Toggle with negative ID
  - TC6: Toggle with zero ID
  - TC7: Multiple toggles (incomplete → complete → incomplete)
  - TC8: Immutable fields remain unchanged
  - TC9: Toggle updates in-memory storage
- [ ] All tests pass
- [ ] Coverage ≥80% (cumulative)
- [ ] 0 flake8 errors

**Implementation Details**:
```python
# tests/test_toggle_status.py
import pytest
from src.storage import add_task, toggle_task_status

def test_toggle_incomplete_to_complete():
    # Arrange
    task = add_task("Task 1")
    task_id = task["task"]["id"]
    assert task["task"]["status"] == "incomplete"

    # Act
    result = toggle_task_status(task_id)

    # Assert
    assert result["success"] is True
    assert result["new_status"] == "complete"
    assert result["message"] == f"Task {task_id} marked as complete"

# ... (8 more test cases)
```

**References**:
- sp.specifications/toggle_status.md

**Files Modified**:
- `tests/test_toggle_status.py` (create)

**Verification**:
```bash
pytest tests/test_toggle_status.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

#### Task 14: Master Orchestrator - Validate Toggle Status Feature

**ID**: TASK-014
**Feature**: Toggle Task Status
**Agent**: Master Orchestrator
**Priority**: HIGH
**Dependencies**: TASK-012, TASK-013
**Estimated Effort**: 15 minutes

**Description**:
Validate Toggle Status feature completion.

**Acceptance Criteria**:
- [ ] All 9 unit tests pass
- [ ] Coverage ≥80% (cumulative)
- [ ] 0 flake8 errors
- [ ] 0 mypy errors
- [ ] All 6 acceptance criteria from toggle_status.md met
- [ ] Approval logged

**Verification**:
```bash
pytest tests/test_toggle_status.py -v
pytest tests/ --cov=src --cov-report=term-missing
flake8 src/ tests/
mypy src/
```

**Approval Checkpoint**: ✅ Toggle Task Status feature COMPLETE

---

### PHASE 4: Deletion - Delete Task Feature

---

#### Task 15: Implement delete_task() Function

**ID**: TASK-015
**Feature**: Delete Task
**Agent**: Backend-Agent
**Priority**: MEDIUM
**Dependencies**: TASK-008 (View Task complete)
**Estimated Effort**: 45 minutes

**Description**:
Implement `delete_task()` function to remove task from storage by ID.

**Acceptance Criteria**:
- [ ] `delete_task(task_id: int) -> dict` function implemented
- [ ] Validates task_id is positive integer
- [ ] Finds task by ID (uses `_find_task_by_id()`)
- [ ] Removes task from storage (list.remove())
- [ ] Returns error if task not found
- [ ] Other tasks unaffected by deletion
- [ ] Type hints and docstring (Google-style)
- [ ] Function ≤50 lines
- [ ] 0 flake8 errors
- [ ] 0 mypy errors

**Implementation Details**:
```python
# src/storage.py (add to existing file)
def delete_task(task_id: int) -> dict:
    """
    Delete a task from in-memory storage.

    Args:
        task_id: Task ID

    Returns:
        Success dict or error dict
    """
    # Validate ID
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Find task
    task = _find_task_by_id(task_id)
    if task is None:
        return {"success": False, "error": f"Task with ID {task_id} not found"}

    # Remove from storage
    tasks.remove(task)

    return {
        "success": True,
        "task_id": task_id,
        "message": f"Task {task_id} deleted successfully"
    }
```

**References**:
- sp.specifications/delete_task.md
- specs/001-basic-crud/contracts/storage_api.py

**Files Modified**:
- `src/storage.py` (modify)

**Verification**:
```bash
flake8 src/storage.py
mypy src/storage.py
python -c "from src.storage import add_task, delete_task; task = add_task('Test'); print(delete_task(1))"
```

---

#### Task 16: Write Unit Tests for delete_task()

**ID**: TASK-016
**Feature**: Delete Task
**Agent**: QA-Agent
**Priority**: MEDIUM
**Dependencies**: TASK-015
**Estimated Effort**: 1 hour

**Description**:
Create comprehensive tests for `delete_task()`.

**Acceptance Criteria**:
- [ ] Test file `tests/test_delete_task.py` created
- [ ] 7 test cases implemented:
  - TC1: Delete existing task
  - TC2: Delete non-existent task
  - TC3: Delete with invalid ID (string)
  - TC4: Delete with negative ID
  - TC5: Delete with zero ID
  - TC6: Other tasks unaffected
  - TC7: Deleted task inaccessible
- [ ] All tests pass
- [ ] Coverage ≥80% (cumulative)
- [ ] 0 flake8 errors

**Implementation Details**:
```python
# tests/test_delete_task.py
import pytest
from src.storage import add_task, delete_task, get_all_tasks

def test_delete_existing_task():
    # Arrange
    task = add_task("Task to delete")
    task_id = task["task"]["id"]

    # Act
    result = delete_task(task_id)

    # Assert
    assert result["success"] is True
    assert result["message"] == f"Task {task_id} deleted successfully"

    # Verify task no longer exists
    all_tasks = get_all_tasks()
    assert all_tasks["count"] == 0

# ... (6 more test cases)
```

**References**:
- sp.specifications/delete_task.md

**Files Modified**:
- `tests/test_delete_task.py` (create)

**Verification**:
```bash
pytest tests/test_delete_task.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

#### Task 17: Master Orchestrator - Validate Delete Task Feature

**ID**: TASK-017
**Feature**: Delete Task
**Agent**: Master Orchestrator
**Priority**: MEDIUM
**Dependencies**: TASK-015, TASK-016
**Estimated Effort**: 15 minutes

**Description**:
Validate Delete Task feature completion.

**Acceptance Criteria**:
- [ ] All 7 unit tests pass
- [ ] Coverage ≥80% (cumulative)
- [ ] 0 flake8 errors
- [ ] 0 mypy errors
- [ ] All 4 acceptance criteria from delete_task.md met
- [ ] Approval logged

**Verification**:
```bash
pytest tests/test_delete_task.py -v
pytest tests/ --cov=src --cov-report=term-missing
flake8 src/ tests/
mypy src/
```

**Approval Checkpoint**: ✅ Delete Task feature COMPLETE

---

### PHASE 5: Integration - CLI Integration & End-to-End Testing

---

#### Task 18: Implement CLI Entry Point (main.py)

**ID**: TASK-018
**Feature**: CLI Integration
**Agent**: UI-Agent
**Priority**: HIGH
**Dependencies**: TASK-004, TASK-008, TASK-011, TASK-014, TASK-017 (all features complete)
**Estimated Effort**: 2 hours

**Description**:
Create CLI entry point with argparse for all 5 commands (add, list, update, toggle, delete).

**Acceptance Criteria**:
- [ ] File `src/main.py` created with argparse setup
- [ ] 5 subcommands implemented:
  - `todo add <title> [--description <desc>]`
  - `todo list`
  - `todo update <id> [--title <title>] [--description <desc>]`
  - `todo toggle <id>`
  - `todo delete <id>`
- [ ] Each command calls corresponding storage function
- [ ] Success messages displayed to user
- [ ] Error messages displayed to user (user-friendly)
- [ ] Help text for all commands
- [ ] Entry point: `if __name__ == "__main__":`
- [ ] Type hints and docstrings
- [ ] File ≤200 lines
- [ ] 0 flake8 errors
- [ ] 0 mypy errors

**Implementation Details**:
```python
# src/main.py
import argparse
from src.storage import add_task, delete_task, update_task, toggle_task_status, get_all_tasks
from src.cli import display_tasks

def main():
    """CLI entry point for todo application."""
    parser = argparse.ArgumentParser(description="Todo Application - Phase I CLI")
    subparsers = parser.add_subparsers(dest="command", help="Available commands")

    # Add command
    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Task title (required)")
    add_parser.add_argument("--description", default="", help="Task description (optional)")

    # List command
    list_parser = subparsers.add_parser("list", help="List all tasks")

    # Update command
    update_parser = subparsers.add_parser("update", help="Update a task")
    update_parser.add_argument("id", type=int, help="Task ID")
    update_parser.add_argument("--title", help="New title (optional)")
    update_parser.add_argument("--description", help="New description (optional)")

    # Toggle command
    toggle_parser = subparsers.add_parser("toggle", help="Toggle task status")
    toggle_parser.add_argument("id", type=int, help="Task ID")

    # Delete command
    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("id", type=int, help="Task ID")

    args = parser.parse_args()

    # Route commands
    if args.command == "add":
        result = add_task(args.title, args.description)
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ Error: {result['error']}")

    elif args.command == "list":
        result = get_all_tasks()
        display_tasks(result["tasks"])

    elif args.command == "update":
        result = update_task(args.id, new_title=args.title, new_description=args.description)
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ Error: {result['error']}")

    elif args.command == "toggle":
        result = toggle_task_status(args.id)
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ Error: {result['error']}")

    elif args.command == "delete":
        result = delete_task(args.id)
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ Error: {result['error']}")

    else:
        parser.print_help()

if __name__ == "__main__":
    main()
```

**References**:
- specs/001-basic-crud/quickstart.md

**Files Modified**:
- `src/main.py` (create)

**Verification**:
```bash
flake8 src/main.py
mypy src/main.py
python src/main.py add "Test task"
python src/main.py list
python src/main.py --help
```

---

#### Task 19: Write Integration Tests (E2E Workflow)

**ID**: TASK-019
**Feature**: CLI Integration
**Agent**: QA-Agent
**Priority**: HIGH
**Dependencies**: TASK-018
**Estimated Effort**: 1 hour

**Description**:
Create end-to-end integration tests covering full CLI workflow.

**Acceptance Criteria**:
- [ ] Integration test file `tests/test_integration.py` created
- [ ] 4 integration test cases:
  - TC1: Add → List workflow
  - TC2: Add → Update → List workflow
  - TC3: Add → Toggle → List workflow
  - TC4: Add → Delete → List workflow (verify removed)
- [ ] All tests pass
- [ ] Coverage ≥80% (overall)
- [ ] 0 flake8 errors

**Implementation Details**:
```python
# tests/test_integration.py
import pytest
from src.storage import add_task, get_all_tasks, update_task, toggle_task_status, delete_task

def test_add_then_list_workflow():
    # Arrange & Act
    add_result = add_task("Task 1", "Description 1")
    list_result = get_all_tasks()

    # Assert
    assert add_result["success"] is True
    assert list_result["count"] == 1
    assert list_result["tasks"][0]["title"] == "Task 1"

def test_add_update_list_workflow():
    # Arrange & Act
    add_result = add_task("Original Title")
    task_id = add_result["task"]["id"]
    update_result = update_task(task_id, new_title="Updated Title")
    list_result = get_all_tasks()

    # Assert
    assert update_result["success"] is True
    assert list_result["tasks"][0]["title"] == "Updated Title"

# ... (2 more test cases)
```

**References**:
- specs/001-basic-crud/plan.md (Testing Strategy)

**Files Modified**:
- `tests/test_integration.py` (create)

**Verification**:
```bash
pytest tests/test_integration.py -v
pytest tests/ --cov=src --cov-report=term-missing
```

---

#### Task 20: Create Project Configuration Files

**ID**: TASK-020
**Feature**: CLI Integration
**Agent**: UI-Agent
**Priority**: MEDIUM
**Dependencies**: TASK-019
**Estimated Effort**: 30 minutes

**Description**:
Create project configuration files (pyproject.toml, setup.cfg, .gitignore).

**Acceptance Criteria**:
- [ ] `pyproject.toml` created with project metadata and dev dependencies
- [ ] `setup.cfg` created with flake8 and mypy configuration
- [ ] `.gitignore` created (venv, __pycache__, .pytest_cache, htmlcov, .coverage)
- [ ] All files follow best practices
- [ ] 0 validation errors

**Implementation Details**:
```toml
# pyproject.toml
[project]
name = "todo-cli"
version = "0.1.0"
description = "Phase I CLI In-Memory Todo Application"
requires-python = ">=3.11"
dependencies = []

[project.optional-dependencies]
dev = [
    "pytest>=7.4.0",
    "pytest-cov>=4.1.0",
    "flake8>=6.0.0",
    "mypy>=1.5.0",
]

[build-system]
requires = ["setuptools>=68.0.0"]
build-backend = "setuptools.build_meta"
```

```ini
# setup.cfg
[flake8]
max-line-length = 100
exclude = .git,__pycache__,venv,.pytest_cache

[mypy]
python_version = 3.11
warn_return_any = True
warn_unused_configs = True
disallow_untyped_defs = True
```

**References**:
- specs/001-basic-crud/research.md (Code Quality section)

**Files Modified**:
- `pyproject.toml` (create)
- `setup.cfg` (create)
- `.gitignore` (create)

**Verification**:
```bash
pip install -e ".[dev]"
flake8 --version
mypy --version
```

---

#### Task 21: Master Orchestrator - Final Validation & Phase I Approval

**ID**: TASK-021
**Feature**: Phase I Complete
**Agent**: Master Orchestrator
**Priority**: CRITICAL
**Dependencies**: All tasks (TASK-001 through TASK-020)
**Estimated Effort**: 30 minutes

**Description**:
Final validation of Phase I Basic CRUD Operations - all features, all quality gates, all acceptance criteria.

**Acceptance Criteria**:
- [ ] All 41 unit tests pass (7+7+11+9+7)
- [ ] All 4 integration tests pass
- [ ] **Total: 45 tests pass**
- [ ] Coverage ≥80% (target: 95%)
- [ ] 0 flake8 errors across all files
- [ ] 0 mypy errors across all files
- [ ] All 5 features complete:
  - ✅ Add Task (5 ACs met)
  - ✅ View Task List (5 ACs met)
  - ✅ Update Task (8 ACs met)
  - ✅ Toggle Task Status (6 ACs met)
  - ✅ Delete Task (4 ACs met)
- [ ] CLI commands work manually:
  - `python src/main.py add "Test"`
  - `python src/main.py list`
  - `python src/main.py update 1 --title "Updated"`
  - `python src/main.py toggle 1`
  - `python src/main.py delete 1`
- [ ] All project files created (12 files total)
- [ ] Constitution compliance verified
- [ ] **FINAL APPROVAL LOGGED**

**Verification Commands**:
```bash
# Run all tests
pytest tests/ -v

# Check coverage
pytest tests/ --cov=src --cov-report=term-missing --cov-report=html

# Verify coverage ≥80%
pytest tests/ --cov=src --cov-fail-under=80

# Check linting
flake8 src/ tests/

# Check type hints
mypy src/

# Manual CLI testing
python src/main.py add "Buy groceries" --description "Milk, eggs, bread"
python src/main.py list
python src/main.py update 1 --title "Buy groceries and snacks"
python src/main.py toggle 1
python src/main.py delete 1
python src/main.py list
```

**Files Created (12 total)**:
```
src/
  __init__.py
  models.py
  storage.py
  cli.py
  main.py
tests/
  __init__.py
  conftest.py
  test_add_task.py
  test_delete_task.py
  test_update_task.py
  test_view_tasks.py
  test_toggle_status.py
  test_integration.py
pyproject.toml
setup.cfg
.gitignore
```

**Approval Checkpoint**: ✅ **PHASE I BASIC CRUD OPERATIONS COMPLETE**

---

## Summary Statistics

**Total Tasks**: 21
- Backend-Agent: 6 tasks (models, storage functions, helpers)
- UI-Agent: 3 tasks (display_tasks, main.py, config files)
- QA-Agent: 7 tasks (test files, 45 total tests)
- Master Orchestrator: 5 tasks (feature validations + final approval)

**Total Tests**: 45 tests
- Add Task: 7 tests
- View Task List: 7 tests
- Update Task: 11 tests
- Toggle Task Status: 9 tests
- Delete Task: 7 tests
- Integration: 4 tests

**Total Files Created**: 12 files
- Source: 5 files (models, storage, cli, main, __init__)
- Tests: 7 files (conftest, 5 test modules, integration, __init__)
- Config: 3 files (pyproject.toml, setup.cfg, .gitignore)

**Estimated Total Effort**: ~15 hours
- Backend development: ~6 hours
- UI development: ~4 hours
- Testing: ~6 hours
- Validation: ~2 hours

**Quality Gates Met**:
- ✅ Coverage ≥80%
- ✅ 0 flake8 errors
- ✅ 0 mypy errors
- ✅ All type hints
- ✅ All docstrings (Google-style)
- ✅ Max 50 lines/function
- ✅ Max 500 lines/file

---

## Next Steps

After Phase I completion:

1. **User Approval**: Get sign-off on Phase I implementation
2. **Git Commit**: Create commit with conventional format
3. **Pull Request**: Create PR for code review
4. **Phase II Planning**: Begin intermediate features (priorities, tags, search/filter, sort)
5. **Refactoring**: Optimize storage layer if needed (switch to dict for O(1) lookup)
6. **CI/CD Setup**: Add GitHub Actions for automated testing

---

## References

- **CONSTITUTION.md**: Quality standards, workflow rules
- **specs/001-basic-crud/plan.md**: Master plan, architecture
- **specs/001-basic-crud/research.md**: Technical decisions
- **specs/001-basic-crud/data-model.md**: Task entity design
- **specs/001-basic-crud/contracts/storage_api.py**: Function signatures
- **specs/001-basic-crud/quickstart.md**: Setup & testing guide
- **sp.specifications/*.md**: Feature specifications (add, delete, update, view, toggle)

---

**Tasks Version**: 1.0
**Status**: Ready for implementation
**Next Command**: `/sp.implement` (begin task execution)
