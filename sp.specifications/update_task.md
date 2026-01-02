---
id: spec-003
title: Update Task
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
  - /tests/test_update_task.py
---

# Specification: Update Task

## Overview

Modify an existing task's title and/or description by its unique ID.

## User Stories

**As a** CLI user
**I want to** update a task's title and/or description
**So that** I can correct mistakes or add more details to existing tasks

## Acceptance Criteria

### AC1: Update Task Title Only
- **Given** a task exists with ID=3, title="Old Title", description="Old Description"
- **When** I execute update task command with ID=3 and new_title="New Title"
- **Then** the system updates the task's title to "New Title"
- **And** the description remains "Old Description"
- **And** returns success message: "Task 3 updated successfully"

### AC2: Update Task Description Only
- **Given** a task exists with ID=3, title="Title", description="Old Desc"
- **When** I execute update task command with ID=3 and new_description="New Desc"
- **Then** the system updates the task's description to "New Desc"
- **And** the title remains "Title"
- **And** returns success message: "Task 3 updated successfully"

### AC3: Update Both Title and Description
- **Given** a task exists with ID=3
- **When** I execute update task command with ID=3, new_title="Title 2", new_description="Desc 2"
- **Then** the system updates both title and description
- **And** returns success message: "Task 3 updated successfully"

### AC4: Invalid Task ID Handling
- **Given** no task exists with ID=999
- **When** I execute update task command with ID=999
- **Then** the system does NOT modify storage
- **And** returns error message: "Task with ID 999 not found"

### AC5: Title Length Validation
- **Given** a task exists with ID=3
- **When** I execute update task command with new_title exceeding 100 characters
- **Then** the system rejects the update
- **And** returns error message: "Title must be 100 characters or less"
- **And** the task remains unchanged

### AC6: Description Length Validation
- **Given** a task exists with ID=3
- **When** I execute update task command with new_description exceeding 500 characters
- **Then** the system rejects the update
- **And** returns error message: "Description must be 500 characters or less"
- **And** the task remains unchanged

### AC7: Empty Title Validation
- **Given** a task exists with ID=3
- **When** I execute update task command with empty or whitespace-only new_title
- **Then** the system rejects the update
- **And** returns error message: "Title cannot be empty"
- **And** the task remains unchanged

### AC8: No-Op Update (No Fields Provided)
- **Given** a task exists with ID=3
- **When** I execute update task command with ID=3 but no new_title or new_description
- **Then** the system returns error message: "No fields to update"
- **And** the task remains unchanged

## Input Specification

### Required Fields
- **task_id** (int):
  - Required: Yes
  - Type: Positive integer (> 0)
  - Constraints: Must reference an existing task

### Optional Fields
- **new_title** (str | None):
  - Required: No (but at least one of new_title or new_description required)
  - Min length: 1 character (after stripping whitespace)
  - Max length: 100 characters
  - Constraints: Cannot be empty or whitespace-only if provided

- **new_description** (str | None):
  - Required: No (but at least one of new_title or new_description required)
  - Max length: 500 characters
  - Constraints: Can be empty string (clears description)

## Output Specification

### Success Response
```python
{
    "success": True,
    "task_id": 3,
    "message": "Task 3 updated successfully",
    "task": {
        "id": 3,
        "title": "Updated Title",
        "description": "Updated Description",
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

# Empty title
{
    "success": False,
    "error": "Title cannot be empty"
}

# Title too long
{
    "success": False,
    "error": "Title must be 100 characters or less"
}

# Description too long
{
    "success": False,
    "error": "Description must be 500 characters or less"
}

# No fields provided
{
    "success": False,
    "error": "No fields to update"
}

# Invalid ID
{
    "success": False,
    "error": "Invalid task ID"
}
```

## Constraints

1. **Storage**: In-memory only (Python list or dict)
2. **Task ID**: Must be positive integer referencing existing task
3. **Title**: 1-100 characters (if provided)
4. **Description**: Max 500 characters (can be empty)
5. **At Least One Field**: Must provide new_title and/or new_description
6. **Immutable Fields**: ID, status, created_at cannot be changed via this function
7. **Partial Updates**: Can update title without description and vice versa

## Non-Goals

- Update task status (separate toggle_status function)
- Update priority (Phase II)
- Update tags (Phase II)
- Update due date (Phase III)
- Batch updates (Phase II)
- Update history/versioning (Phase III)
- Optimistic locking/concurrency control (Phase I is single-threaded)

## Dependencies

### Backend-Agent Responsibilities
- Implement `update_task(task_id: int, new_title: str | None = None, new_description: str | None = None) -> dict` function
- Validate task_id is positive integer
- Check task exists in storage
- Validate new_title length (if provided)
- Validate new_description length (if provided)
- Ensure at least one field provided
- Update task in-memory
- Return success or error response

### QA-Agent Responsibilities
- Write unit tests for `update_task()` function
- Test cases:
  - Update title only
  - Update description only
  - Update both title and description
  - Update non-existent task (error)
  - Update with empty title (error)
  - Update with title > 100 chars (error)
  - Update with description > 500 chars (error)
  - Update with no fields (error)
  - Update with invalid ID (error)
  - Verify other fields unchanged (status, created_at, ID)
  - Update description to empty string (clear description)
- Achieve ≥80% code coverage

### Claude Code Responsibilities
- Generate Python function in `/src/storage.py`
- Follow PEP 8, type hints, docstrings (Google style)

## Validation & Testing

### Test Cases

**TC1: Update title only**
```python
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
```

**TC2: Update description only**
```python
def test_update_task_description_only():
    # Arrange
    task = add_task("Title", "Original Description")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_description="Updated Description")

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Title"
    assert result["task"]["description"] == "Updated Description"
```

**TC3: Update both title and description**
```python
def test_update_task_both_fields():
    # Arrange
    task = add_task("Original Title", "Original Description")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_title="New Title", new_description="New Description")

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "New Title"
    assert result["task"]["description"] == "New Description"
```

**TC4: Update non-existent task**
```python
def test_update_nonexistent_task():
    # Arrange
    task_id = 999

    # Act
    result = update_task(task_id, new_title="Title")

    # Assert
    assert result["success"] is False
    assert result["error"] == "Task with ID 999 not found"
```

**TC5: Update with empty title**
```python
def test_update_task_empty_title():
    # Arrange
    task = add_task("Original Title")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_title="")

    # Assert
    assert result["success"] is False
    assert result["error"] == "Title cannot be empty"
```

**TC6: Update with title too long**
```python
def test_update_task_title_too_long():
    # Arrange
    task = add_task("Original Title")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_title="x" * 101)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Title must be 100 characters or less"
```

**TC7: Update with description too long**
```python
def test_update_task_description_too_long():
    # Arrange
    task = add_task("Title")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_description="x" * 501)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Description must be 500 characters or less"
```

**TC8: Update with no fields**
```python
def test_update_task_no_fields():
    # Arrange
    task = add_task("Title")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id)

    # Assert
    assert result["success"] is False
    assert result["error"] == "No fields to update"
```

**TC9: Update with invalid ID**
```python
def test_update_task_invalid_id():
    # Arrange
    task_id = -1

    # Act
    result = update_task(task_id, new_title="Title")

    # Assert
    assert result["success"] is False
    assert result["error"] == "Invalid task ID"
```

**TC10: Immutable fields remain unchanged**
```python
def test_update_task_immutable_fields():
    # Arrange
    task = add_task("Original Title")
    task_id = task["task"]["id"]
    original_created_at = task["task"]["created_at"]
    original_status = task["task"]["status"]

    # Act
    result = update_task(task_id, new_title="New Title")

    # Assert
    assert result["task"]["id"] == task_id
    assert result["task"]["created_at"] == original_created_at
    assert result["task"]["status"] == original_status
```

**TC11: Clear description with empty string**
```python
def test_update_task_clear_description():
    # Arrange
    task = add_task("Title", "Description")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_description="")

    # Assert
    assert result["success"] is True
    assert result["task"]["description"] == ""
```

## Implementation Notes

### Function Signature
```python
def update_task(
    task_id: int,
    new_title: str | None = None,
    new_description: str | None = None
) -> dict:
    """
    Update an existing task's title and/or description.

    Args:
        task_id: Unique task identifier (positive integer)
        new_title: New task title (optional, 1-100 chars if provided)
        new_description: New task description (optional, max 500 chars)

    Returns:
        dict: Success response with updated task or error response

    Raises:
        None (returns error dict instead of raising exceptions)
    """
    pass
```

### Implementation Logic
```python
def update_task(
    task_id: int,
    new_title: str | None = None,
    new_description: str | None = None
) -> dict:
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

    # Validate new_title if provided
    if new_title is not None:
        new_title = new_title.strip()
        if len(new_title) == 0:
            return {"success": False, "error": "Title cannot be empty"}
        if len(new_title) > 100:
            return {"success": False, "error": "Title must be 100 characters or less"}
        task.title = new_title

    # Validate new_description if provided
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

## Definition of Done

- [ ] `update_task()` function implemented in `/src/storage.py`
- [ ] All 11 test cases pass
- [ ] Code coverage ≥80%
- [ ] PEP 8 compliance (flake8 passes)
- [ ] Type hints for all functions
- [ ] Docstrings (Google style) for all public functions
- [ ] User approves specification
- [ ] QA-Agent validates implementation
- [ ] Integration tests with add_task, view_task, delete_task

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Partial update failure leaves task corrupted | High | Validate all inputs before modifying task (fail-fast) |
| Concurrent updates (race condition) | Low | Phase I is single-threaded, defer to Phase III |
| Accidentally clearing description | Medium | Require explicit empty string (not None) to clear |

## Edge Cases

1. **Update title to same value**: Allowed, returns success
2. **Update with whitespace-only title**: Rejected (empty after strip)
3. **Update description to empty**: Allowed (clears description)
4. **Update immediately after creation**: Allowed
5. **Update deleted task**: Returns "not found" error

## Next Steps

1. User approves this specification
2. Backend-Agent implements `update_task()` function
3. QA-Agent writes tests
4. Validate coverage ≥80%
5. Test integration with add_task, view_task, delete_task
6. Mark specification as complete
