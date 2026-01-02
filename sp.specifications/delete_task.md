---
id: spec-002
title: Delete Task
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
  - /tests/test_delete_task.py
---

# Specification: Delete Task

## Overview

Remove a task from the in-memory todo list by its unique ID.

## User Stories

**As a** CLI user
**I want to** delete a task by its ID
**So that** I can remove completed or unwanted tasks from my todo list

## Acceptance Criteria

### AC1: Successful Task Deletion
- **Given** a task exists with ID=5
- **When** I execute delete task command with ID=5
- **Then** the system removes the task from in-memory storage
- **And** returns success message: "Task 5 deleted successfully"
- **And** the task is no longer retrievable

### AC2: Invalid ID Handling (Non-Existent)
- **Given** no task exists with ID=999
- **When** I execute delete task command with ID=999
- **Then** the system does NOT modify storage
- **And** returns error message: "Task with ID 999 not found"
- **And** the operation fails gracefully (no crash)

### AC3: Invalid ID Type Handling
- **Given** an invalid ID type (e.g., string, negative, zero)
- **When** I execute delete task command
- **Then** the system rejects the request
- **And** returns error message: "Invalid task ID"
- **And** the operation fails gracefully

### AC4: Deletion Confirmation
- **Given** a task exists with ID=3
- **When** I delete task ID=3
- **Then** subsequent attempts to view/update/delete ID=3 fail with "not found"
- **And** other tasks remain unaffected

## Input Specification

### Required Fields
- **task_id** (int):
  - Required: Yes
  - Type: Positive integer (> 0)
  - Constraints: Must reference an existing task

## Output Specification

### Success Response
```python
{
    "success": True,
    "task_id": 5,
    "message": "Task 5 deleted successfully"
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
3. **Validation**: Check task exists before deletion
4. **Error Handling**: Fail gracefully (no exceptions raised to caller)
5. **Side Effects**: Only target task removed, others unaffected
6. **Idempotency**: Deleting non-existent task returns error (not idempotent by design for clarity)

## Non-Goals

- Soft delete / trash functionality (Phase III)
- Deletion confirmation prompt (UI concern)
- Bulk deletion (Phase II)
- Undo delete (Phase III)
- Deletion audit log (Phase III)
- Cascade delete dependencies (Phase III)

## Dependencies

### Backend-Agent Responsibilities
- Implement `delete_task(task_id: int) -> dict` function
- Validate task_id is positive integer
- Check task exists in storage
- Remove task from in-memory storage
- Return success or error response

### QA-Agent Responsibilities
- Write unit tests for `delete_task()` function
- Test cases:
  - Delete existing task (success)
  - Delete non-existent task (error)
  - Delete with invalid ID type (error)
  - Delete with negative ID (error)
  - Delete with zero ID (error)
  - Verify other tasks unaffected after deletion
  - Verify deleted task no longer accessible
- Achieve ≥80% code coverage

### Claude Code Responsibilities
- Generate Python function in `/src/storage.py`
- Follow PEP 8, type hints, docstrings (Google style)

## Validation & Testing

### Test Cases

**TC1: Delete existing task**
```python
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
    view_result = view_task(task_id)
    assert view_result["success"] is False
```

**TC2: Delete non-existent task**
```python
def test_delete_nonexistent_task():
    # Arrange
    task_id = 999

    # Act
    result = delete_task(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Task with ID 999 not found"
```

**TC3: Delete with invalid ID (string)**
```python
def test_delete_task_invalid_id_string():
    # Arrange
    task_id = "invalid"

    # Act
    result = delete_task(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Invalid task ID"
```

**TC4: Delete with negative ID**
```python
def test_delete_task_negative_id():
    # Arrange
    task_id = -1

    # Act
    result = delete_task(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Invalid task ID"
```

**TC5: Delete with zero ID**
```python
def test_delete_task_zero_id():
    # Arrange
    task_id = 0

    # Act
    result = delete_task(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Invalid task ID"
```

**TC6: Other tasks unaffected**
```python
def test_delete_task_others_unaffected():
    # Arrange
    task1 = add_task("Task 1")
    task2 = add_task("Task 2")
    task3 = add_task("Task 3")

    # Act
    delete_task(task2["task"]["id"])

    # Assert
    view1 = view_task(task1["task"]["id"])
    view3 = view_task(task3["task"]["id"])

    assert view1["success"] is True
    assert view3["success"] is True
    assert view1["task"]["title"] == "Task 1"
    assert view3["task"]["title"] == "Task 3"
```

**TC7: Verify deleted task inaccessible**
```python
def test_deleted_task_inaccessible():
    # Arrange
    task = add_task("Task to delete")
    task_id = task["task"]["id"]

    # Act
    delete_task(task_id)

    # Assert - all operations on deleted task fail
    view_result = view_task(task_id)
    update_result = update_task(task_id, title="New title")
    delete_again = delete_task(task_id)

    assert view_result["success"] is False
    assert update_result["success"] is False
    assert delete_again["success"] is False
```

## Implementation Notes

### Function Signature
```python
def delete_task(task_id: int) -> dict:
    """
    Delete a task from in-memory storage.

    Args:
        task_id: Unique task identifier (positive integer)

    Returns:
        dict: Success response or error response

    Raises:
        None (returns error dict instead of raising exceptions)
    """
    pass
```

### Implementation Logic
```python
def delete_task(task_id: int) -> dict:
    # Validate ID type
    if not isinstance(task_id, int) or task_id <= 0:
        return {
            "success": False,
            "error": "Invalid task ID"
        }

    # Check task exists
    task = _find_task_by_id(task_id)
    if task is None:
        return {
            "success": False,
            "error": f"Task with ID {task_id} not found"
        }

    # Remove from storage
    tasks.remove(task)  # or: del tasks[task_id]

    return {
        "success": True,
        "task_id": task_id,
        "message": f"Task {task_id} deleted successfully"
    }
```

## Definition of Done

- [ ] `delete_task()` function implemented in `/src/storage.py`
- [ ] All 7 test cases pass
- [ ] Code coverage ≥80%
- [ ] PEP 8 compliance (flake8 passes)
- [ ] Type hints for all functions
- [ ] Docstrings (Google style) for all public functions
- [ ] User approves specification
- [ ] QA-Agent validates implementation
- [ ] Integration tests with add_task, view_task, update_task

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Deleting wrong task due to ID confusion | High | Require explicit ID, consider confirmation in CLI layer |
| Storage corruption on delete | Medium | Use built-in list.remove() or dict.pop() (atomic operations) |
| Memory leak if task references persist | Low | Python garbage collection handles this automatically |

## Edge Cases

1. **Delete same task twice**: Second delete returns "not found" error
2. **Delete while iterating**: Not applicable (single-threaded, Phase I)
3. **Delete task ID 1, then add new task**: New task gets next sequential ID (not 1)
4. **Delete all tasks**: Storage becomes empty list/dict (valid state)

## Next Steps

1. User approves this specification
2. Backend-Agent implements `delete_task()` function
3. QA-Agent writes tests
4. Validate coverage ≥80%
5. Test integration with add_task, view_task, update_task
6. Mark specification as complete
