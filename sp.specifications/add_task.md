---
id: spec-001
title: Add Task
feature: Basic CRUD Operations
phase: Phase I - Basic CLI Features
created: 2026-01-01
status: draft
dependencies:
  - Backend-Agent (storage implementation)
  - QA-Agent (test generation)
agents:
  - Backend-Agent
  - QA-Agent
output_files:
  - /src/storage.py
  - /src/models.py
  - /tests/test_add_task.py
---

# Specification: Add Task

## Overview

Add a new task to the in-memory todo list with a title, optional description, and auto-generated unique ID.

## User Stories

**As a** CLI user
**I want to** add a new task with a title and optional description
**So that** I can track my todos in memory

## Acceptance Criteria

### AC1: Valid Task Creation
- **Given** a valid title (1-100 characters)
- **When** I execute the add task command
- **Then** the system creates a new task with:
  - Unique ID (auto-generated, integer)
  - Title (user-provided)
  - Description (user-provided or empty string)
  - Status: incomplete (default)
  - Created timestamp (auto-generated)
- **And** the task is stored in in-memory storage (Python list/dict)
- **And** the system returns success message with task ID

### AC2: Title Length Validation
- **Given** a title exceeding 100 characters
- **When** I attempt to add the task
- **Then** the system rejects the task
- **And** returns error message: "Title must be 100 characters or less"
- **And** the task is NOT stored

### AC3: Empty Title Validation
- **Given** an empty or whitespace-only title
- **When** I attempt to add the task
- **Then** the system rejects the task
- **And** returns error message: "Title is required"
- **And** the task is NOT stored

### AC4: Description Length Validation
- **Given** a valid title and description exceeding 500 characters
- **When** I attempt to add the task
- **Then** the system rejects the task
- **And** returns error message: "Description must be 500 characters or less"
- **And** the task is NOT stored

### AC5: Unique ID Generation
- **Given** multiple tasks added sequentially
- **When** each task is created
- **Then** each task has a unique integer ID
- **And** IDs are sequential (1, 2, 3, ...)
- **And** no ID collisions occur

## Input Specification

### Required Fields
- **title** (str):
  - Required: Yes
  - Min length: 1 character (after stripping whitespace)
  - Max length: 100 characters
  - Constraints: Cannot be empty or whitespace-only

### Optional Fields
- **description** (str):
  - Required: No
  - Default: "" (empty string)
  - Max length: 500 characters
  - Constraints: None (can be empty)

## Output Specification

### Success Response
```python
{
    "success": True,
    "task_id": 1,
    "message": "Task added successfully",
    "task": {
        "id": 1,
        "title": "Buy groceries",
        "description": "Milk, eggs, bread",
        "status": "incomplete",
        "created_at": "2026-01-01T10:30:00Z"
    }
}
```

### Error Responses
```python
# Empty title
{
    "success": False,
    "error": "Title is required"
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
```

## Constraints

1. **Storage**: In-memory only (Python list or dict)
2. **Title**: Required, 1-100 characters (stripped)
3. **Description**: Optional, max 500 characters
4. **ID Generation**: Sequential integers starting from 1
5. **Status**: Always "incomplete" on creation
6. **Timestamp**: ISO 8601 format (UTC)
7. **No Persistence**: Data lost on program exit (Phase I constraint)

## Non-Goals

- Persistence to file/database (Phase III)
- Priority levels (Phase II)
- Tags (Phase II)
- Due dates (Phase III)
- Recurring tasks (Phase III)
- Validation beyond length constraints
- Duplicate title detection

## Dependencies

### Backend-Agent Responsibilities
- Implement `add_task(title: str, description: str = "") -> dict` function
- Implement in-memory storage (Python list/dict)
- Define `Task` data model (dataclass or dict)
- Implement input validation (title/description length)
- Generate unique sequential IDs
- Handle error cases

### QA-Agent Responsibilities
- Write unit tests for `add_task()` function
- Test cases:
  - Valid task creation (title only)
  - Valid task creation (title + description)
  - Empty title rejection
  - Title > 100 chars rejection
  - Description > 500 chars rejection
  - Whitespace-only title rejection
  - Unique ID generation (add 3 tasks, verify IDs 1, 2, 3)
  - Status defaults to "incomplete"
  - Timestamp auto-generation
- Achieve ≥80% code coverage

### Claude Code Responsibilities
- Generate Python function in `/src/storage.py`
- Generate `Task` model in `/src/models.py`
- Follow PEP 8, type hints, docstrings (Google style)

## Validation & Testing

### Test Cases

**TC1: Add task with title only**
```python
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
```

**TC2: Add task with title and description**
```python
def test_add_task_with_description():
    # Arrange
    title = "Buy groceries"
    description = "Milk, eggs, bread, butter"

    # Act
    result = add_task(title, description)

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Buy groceries"
    assert result["task"]["description"] == "Milk, eggs, bread, butter"
```

**TC3: Reject empty title**
```python
def test_add_task_empty_title():
    # Arrange
    title = ""

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Title is required"
```

**TC4: Reject title > 100 characters**
```python
def test_add_task_title_too_long():
    # Arrange
    title = "x" * 101

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Title must be 100 characters or less"
```

**TC5: Reject description > 500 characters**
```python
def test_add_task_description_too_long():
    # Arrange
    title = "Valid title"
    description = "x" * 501

    # Act
    result = add_task(title, description)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Description must be 500 characters or less"
```

**TC6: Unique ID generation**
```python
def test_unique_id_generation():
    # Arrange & Act
    task1 = add_task("Task 1")
    task2 = add_task("Task 2")
    task3 = add_task("Task 3")

    # Assert
    assert task1["task"]["id"] == 1
    assert task2["task"]["id"] == 2
    assert task3["task"]["id"] == 3
```

**TC7: Reject whitespace-only title**
```python
def test_add_task_whitespace_title():
    # Arrange
    title = "   "

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is False
    assert result["error"] == "Title is required"
```

## Implementation Notes

### Data Model (Task)
```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Task:
    id: int
    title: str
    description: str
    status: str  # "incomplete" | "complete"
    created_at: datetime
```

### Storage Structure
```python
# Option 1: List of Task objects
tasks: list[Task] = []

# Option 2: Dict with ID as key
tasks: dict[int, Task] = {}
```

### Function Signature
```python
def add_task(title: str, description: str = "") -> dict:
    """
    Add a new task to in-memory storage.

    Args:
        title: Task title (required, max 100 chars)
        description: Task description (optional, max 500 chars)

    Returns:
        dict: Success response with task data or error response

    Raises:
        None (returns error dict instead of raising exceptions)
    """
    pass
```

## Definition of Done

- [ ] `add_task()` function implemented in `/src/storage.py`
- [ ] `Task` model defined in `/src/models.py`
- [ ] All 7 test cases pass
- [ ] Code coverage ≥80%
- [ ] PEP 8 compliance (flake8 passes)
- [ ] Type hints for all functions
- [ ] Docstrings (Google style) for all public functions
- [ ] User approves specification
- [ ] QA-Agent validates implementation

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| ID collision on concurrent adds | High | Use sequential counter (Phase I single-threaded, no concurrency) |
| Memory overflow with many tasks | Medium | Acceptable for Phase I (in-memory constraint), address in Phase III with persistence |
| Title/description encoding issues | Low | Use UTF-8, test with special characters |

## Next Steps

1. User approves this specification
2. Master Orchestrator creates plan (`/sp.plan`)
3. Backend-Agent implements `add_task()` and `Task` model
4. QA-Agent writes tests
5. Validate coverage ≥80%
6. Mark specification as complete
