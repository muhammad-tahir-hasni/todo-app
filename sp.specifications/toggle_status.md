---
id: spec-005
title: Toggle Task Status
feature: Basic CRUD Operations
phase: Phase I - Basic CLI Features
created: 2026-01-01
status: draft
dependencies:
  - Backend-Agent (storage implementation)
  - QA-Agent (test generation)
  - add_task.md (task creation required)
agents:
  - Backend-Agent
  - QA-Agent
output_files:
  - /src/storage.py
  - /tests/test_toggle_status.py
---

# Specification: Toggle Task Status

## Overview

Toggle a task's status between "incomplete" and "complete" by its unique ID.

## User Stories

**As a** CLI user
**I want to** mark tasks as complete or incomplete
**So that** I can track which tasks I've finished

## Acceptance Criteria

### AC1: Toggle Incomplete to Complete
- **Given** a task exists with ID=5 and status="incomplete"
- **When** I execute toggle status command with ID=5
- **Then** the system updates the task's status to "complete"
- **And** returns success message: "Task 5 marked as complete"

### AC2: Toggle Complete to Incomplete
- **Given** a task exists with ID=5 and status="complete"
- **When** I execute toggle status command with ID=5
- **Then** the system updates the task's status to "incomplete"
- **And** returns success message: "Task 5 marked as incomplete"

### AC3: Invalid Task ID Handling
- **Given** no task exists with ID=999
- **When** I execute toggle status command with ID=999
- **Then** the system does NOT modify storage
- **And** returns error message: "Task with ID 999 not found"

### AC4: Invalid ID Type Handling
- **Given** an invalid ID type (string, negative, zero)
- **When** I execute toggle status command
- **Then** the system rejects the request
- **And** returns error message: "Invalid task ID"

### AC5: Multiple Toggles
- **Given** a task exists with ID=3 and status="incomplete"
- **When** I toggle status twice (toggle → toggle)
- **Then** the status changes: incomplete → complete → incomplete
- **And** each toggle returns appropriate success message

### AC6: Immutable Fields
- **Given** a task exists with ID=3
- **When** I toggle the task's status
- **Then** only the status field changes
- **And** ID, title, description, created_at remain unchanged

## Input Specification

### Required Fields
- **task_id** (int):
  - Required: Yes
  - Type: Positive integer (> 0)
  - Constraints: Must reference an existing task

## Output Specification

### Success Response (Toggled to Complete)
```python
{
    "success": True,
    "task_id": 5,
    "new_status": "complete",
    "message": "Task 5 marked as complete",
    "task": {
        "id": 5,
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
        "status": "complete",
        "created_at": "2026-01-01T10:30:00Z"
    }
}
```

### Success Response (Toggled to Incomplete)
```python
{
    "success": True,
    "task_id": 5,
    "new_status": "incomplete",
    "message": "Task 5 marked as incomplete",
    "task": {
        "id": 5,
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
        "status": "incomplete",
        "created_at": "2026-01-01T10:30:00Z"
    }
}
```

### Error Responses
```python
# Task not found
{
    "success": False,
    "error": "Task with ID 999 not found"
}

# Invalid ID type
{
    "success": False,
    "error": "Invalid task ID"
}
```

## Constraints

1. **Storage**: In-memory only (Python list or dict)
2. **Task ID**: Must be positive integer
3. **Status Values**: Only "incomplete" or "complete" (no intermediate states)
4. **Toggle Logic**: If "incomplete" → "complete", if "complete" → "incomplete"
5. **Immutable Fields**: ID, title, description, created_at unchanged
6. **No Partial Updates**: Status change is atomic

## Non-Goals

- Set status to specific value (always toggle, not set)
- Bulk status updates (Phase II)
- Status history/audit log (Phase III)
- Completion timestamp (Phase III)
- Undo toggle (Phase III)
- Status validation beyond "incomplete"/"complete" (Phase I constraint)

## Dependencies

### Backend-Agent Responsibilities
- Implement `toggle_task_status(task_id: int) -> dict` function
- Validate task_id is positive integer
- Check task exists in storage
- Toggle status: "incomplete" ↔ "complete"
- Return success or error response

### QA-Agent Responsibilities
- Write unit tests for `toggle_task_status()` function
- Test cases:
  - Toggle incomplete to complete
  - Toggle complete to incomplete
  - Toggle non-existent task (error)
  - Toggle with invalid ID (error)
  - Toggle with negative ID (error)
  - Toggle with zero ID (error)
  - Multiple toggles (incomplete → complete → incomplete)
  - Verify immutable fields unchanged
- Achieve ≥80% code coverage

### Claude Code Responsibilities
- Generate Python function in `/src/storage.py`
- Follow PEP 8, type hints, docstrings (Google style)

## Validation & Testing

### Test Cases

**TC1: Toggle incomplete to complete**
```python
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
    assert result["task"]["status"] == "complete"
```

**TC2: Toggle complete to incomplete**
```python
def test_toggle_complete_to_incomplete():
    # Arrange
    task = add_task("Task 1")
    task_id = task["task"]["id"]
    toggle_task_status(task_id)  # incomplete → complete

    # Act
    result = toggle_task_status(task_id)  # complete → incomplete

    # Assert
    assert result["success"] is True
    assert result["new_status"] == "incomplete"
    assert result["message"] == f"Task {task_id} marked as incomplete"
    assert result["task"]["status"] == "incomplete"
```

**TC3: Toggle non-existent task**
```python
def test_toggle_nonexistent_task():
    # Arrange
    task_id = 999

    # Act
    result = toggle_task_status(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Task with ID 999 not found"
```

**TC4: Toggle with invalid ID type**
```python
def test_toggle_task_invalid_id_type():
    # Arrange
    task_id = "invalid"

    # Act
    result = toggle_task_status(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Invalid task ID"
```

**TC5: Toggle with negative ID**
```python
def test_toggle_task_negative_id():
    # Arrange
    task_id = -1

    # Act
    result = toggle_task_status(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Invalid task ID"
```

**TC6: Toggle with zero ID**
```python
def test_toggle_task_zero_id():
    # Arrange
    task_id = 0

    # Act
    result = toggle_task_status(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Invalid task ID"
```

**TC7: Multiple toggles**
```python
def test_toggle_task_multiple_times():
    # Arrange
    task = add_task("Task 1")
    task_id = task["task"]["id"]

    # Act & Assert
    # Toggle 1: incomplete → complete
    result1 = toggle_task_status(task_id)
    assert result1["new_status"] == "complete"

    # Toggle 2: complete → incomplete
    result2 = toggle_task_status(task_id)
    assert result2["new_status"] == "incomplete"

    # Toggle 3: incomplete → complete
    result3 = toggle_task_status(task_id)
    assert result3["new_status"] == "complete"
```

**TC8: Immutable fields remain unchanged**
```python
def test_toggle_task_immutable_fields():
    # Arrange
    task = add_task("Task 1", "Description")
    task_id = task["task"]["id"]
    original_title = task["task"]["title"]
    original_description = task["task"]["description"]
    original_created_at = task["task"]["created_at"]

    # Act
    result = toggle_task_status(task_id)

    # Assert
    assert result["task"]["id"] == task_id
    assert result["task"]["title"] == original_title
    assert result["task"]["description"] == original_description
    assert result["task"]["created_at"] == original_created_at
```

**TC9: Toggle updates in-memory storage**
```python
def test_toggle_task_updates_storage():
    # Arrange
    task = add_task("Task 1")
    task_id = task["task"]["id"]

    # Act
    toggle_task_status(task_id)

    # Assert - verify via get_all_tasks
    all_tasks = get_all_tasks()
    toggled_task = next(t for t in all_tasks["tasks"] if t["id"] == task_id)
    assert toggled_task["status"] == "complete"
```

## Implementation Notes

### Function Signature
```python
def toggle_task_status(task_id: int) -> dict:
    """
    Toggle a task's status between incomplete and complete.

    Args:
        task_id: Unique task identifier (positive integer)

    Returns:
        dict: Success response with new status or error response

    Raises:
        None (returns error dict instead of raising exceptions)
    """
    pass
```

### Implementation Logic
```python
def toggle_task_status(task_id: int) -> dict:
    # Validate ID type
    if not isinstance(task_id, int) or task_id <= 0:
        return {
            "success": False,
            "error": "Invalid task ID"
        }

    # Find task
    task = _find_task_by_id(task_id)
    if task is None:
        return {
            "success": False,
            "error": f"Task with ID {task_id} not found"
        }

    # Toggle status
    if task.status == "incomplete":
        task.status = "complete"
        new_status = "complete"
        message = f"Task {task_id} marked as complete"
    else:
        task.status = "incomplete"
        new_status = "incomplete"
        message = f"Task {task_id} marked as incomplete"

    return {
        "success": True,
        "task_id": task_id,
        "new_status": new_status,
        "message": message,
        "task": task.to_dict()
    }
```

### Alternative Implementation (More Concise)
```python
def toggle_task_status(task_id: int) -> dict:
    # ... validation code ...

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

## Definition of Done

- [ ] `toggle_task_status()` function implemented in `/src/storage.py`
- [ ] All 9 test cases pass
- [ ] Code coverage ≥80%
- [ ] PEP 8 compliance (flake8 passes)
- [ ] Type hints for all functions
- [ ] Docstrings (Google style) for all public functions
- [ ] User approves specification
- [ ] QA-Agent validates implementation
- [ ] Integration tests with add_task, view_tasks, update_task, delete_task

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Status corruption (invalid values) | Medium | Strict validation: only "incomplete" or "complete" allowed |
| Concurrent toggles (race condition) | Low | Phase I is single-threaded, defer to Phase III |
| Forgetting to save status change | Medium | Update in-place (no save step required for in-memory) |

## Edge Cases

1. **Toggle immediately after creation**: Works (incomplete → complete)
2. **Toggle deleted task**: Returns "not found" error
3. **Toggle task with status already complete**: Toggles to incomplete (no-op prevention not required)
4. **Toggle multiple tasks rapidly**: Each toggle independent, no side effects

## UI Integration Notes

**CLI Command Examples:**
```bash
# Toggle task 5
$ todo toggle 5
Task 5 marked as complete

# Toggle task 5 again
$ todo toggle 5
Task 5 marked as incomplete

# View tasks to see status change
$ todo list
ID | Status | Title         | Description
-------------------------------------------
5  | [ ]    | Buy groceries | Milk, eggs
```

**User Feedback:**
- Clear success messages indicating new status
- Consider adding visual feedback (e.g., "✓ Task 5 marked as complete")
- Display updated status in view_tasks output

## Next Steps

1. User approves this specification
2. Backend-Agent implements `toggle_task_status()` function
3. QA-Agent writes tests
4. Validate coverage ≥80%
5. Test integration with add_task, view_tasks, update_task, delete_task
6. Mark specification as complete
7. **All 5 basic CRUD specifications complete** → Proceed to `/sp.plan` (Step 2)
