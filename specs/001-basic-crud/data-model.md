# Data Model: Basic CRUD Operations

**Feature**: Basic CRUD Operations
**Branch**: 001-basic-crud
**Date**: 2026-01-01
**Phase**: Phase 1 - Data Model Design

## Overview

This document defines the data model for the Phase I CLI In-Memory Todo Application, including the Task entity, validation rules, and state transitions.

---

## Entities

### Task

**Purpose**: Represents a single todo item with title, description, completion status, and metadata.

**Attributes**:

| Field | Type | Required | Constraints | Default | Description |
|-------|------|----------|-------------|---------|-------------|
| `id` | `int` | Yes | Positive integer, unique, sequential | Auto-generated | Unique task identifier |
| `title` | `str` | Yes | 1-100 characters (after strip), non-empty | None | Task title |
| `description` | `str` | No | Max 500 characters | `""` (empty string) | Task description |
| `status` | `str` | Yes | `"incomplete"` or `"complete"` | `"incomplete"` | Completion status |
| `created_at` | `datetime` | Yes | UTC timestamp, ISO 8601 | Auto-generated | Creation timestamp |

**Python Implementation**:

```python
from dataclasses import dataclass
from datetime import datetime

@dataclass
class Task:
    """
    Represents a single todo task.

    Attributes:
        id: Unique task identifier (auto-generated, sequential starting from 1)
        title: Task title (1-100 characters after stripping whitespace)
        description: Task description (max 500 characters, empty string if not provided)
        status: Completion status ("incomplete" or "complete")
        created_at: UTC timestamp when task was created (ISO 8601 format)

    Examples:
        >>> task = Task(
        ...     id=1,
        ...     title="Buy groceries",
        ...     description="Milk, eggs, bread",
        ...     status="incomplete",
        ...     created_at=datetime.utcnow()
        ... )
        >>> task.to_dict()
        {
            'id': 1,
            'title': 'Buy groceries',
            'description': 'Milk, eggs, bread',
            'status': 'incomplete',
            'created_at': '2026-01-01T10:30:00Z'
        }
    """
    id: int
    title: str
    description: str
    status: str  # Literal["incomplete", "complete"] for type safety
    created_at: datetime

    def to_dict(self) -> dict:
        """
        Convert task to dictionary for JSON serialization.

        Returns:
            dict: Task attributes as dictionary with ISO 8601 timestamp

        Examples:
            >>> task.to_dict()
            {'id': 1, 'title': 'Buy groceries', ...}
        """
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() + 'Z'
        }
```

**Validation Rules**:

1. **Title Validation**:
   - MUST NOT be empty after stripping whitespace
   - MUST be ≤100 characters
   - Whitespace-only titles are invalid
   - Empty string (`""`) is invalid

2. **Description Validation**:
   - MUST be ≤500 characters
   - Can be empty string (`""`)
   - Optional field

3. **Status Validation**:
   - MUST be exactly `"incomplete"` or `"complete"`
   - Case-sensitive
   - No other values allowed

4. **ID Validation**:
   - MUST be positive integer (> 0)
   - Auto-generated, sequential (1, 2, 3, ...)
   - Immutable after creation

5. **Created_at Validation**:
   - Auto-generated on creation
   - UTC timezone
   - Immutable after creation

**Immutable Fields**:
- `id`: Cannot be changed after creation
- `created_at`: Cannot be changed after creation
- `status`: Can only be changed via `toggle_task_status()`, not via `update_task()`

**Mutable Fields**:
- `title`: Can be updated via `update_task()`
- `description`: Can be updated via `update_task()`

---

## Storage Structure

**Type**: In-memory Python list

**Global Variables**:

```python
# src/storage.py
from typing import List

# Task storage (in-memory list)
tasks: List[Task] = []

# Sequential ID counter
_next_id: int = 1
```

**Storage Operations**:

| Operation | Complexity | Description |
|-----------|------------|-------------|
| Add | O(1) | Append to list |
| Get by ID | O(n) | Linear search |
| Get all | O(n) | Iterate and copy |
| Update | O(n) | Linear search + update |
| Delete | O(n) | Linear search + remove |
| Toggle | O(n) | Linear search + update |

**Rationale**:
- **Simplicity**: List is simplest data structure for Phase I
- **Acceptable Performance**: O(n) operations acceptable for ≤1000 tasks
- **Upgrade Path**: Can migrate to dict (O(1) lookup) in Phase II if needed

---

## State Transitions

### Task Status State Machine

```
           [Create Task]
                 |
                 v
          ┌─────────────┐
          │ incomplete  │ <──┐
          └─────────────┘    │
                 │           │
         [toggle_task_status]│
                 │           │
                 v           │
          ┌─────────────┐    │
          │  complete   │ ───┘
          └─────────────┘
         [toggle_task_status]
```

**States**:
1. **incomplete**: Task not yet completed (default state on creation)
2. **complete**: Task finished

**Transitions**:
- `incomplete` → `complete`: Via `toggle_task_status(task_id)`
- `complete` → `incomplete`: Via `toggle_task_status(task_id)`

**Constraints**:
- Task ALWAYS starts in `incomplete` state (no way to create task as `complete`)
- Status can ONLY change via `toggle_task_status()` function
- `update_task()` does NOT allow status changes (immutable via update)

---

## Validation Examples

### Valid Task Examples

```python
# Valid: Title only
Task(
    id=1,
    title="Buy groceries",
    description="",
    status="incomplete",
    created_at=datetime.utcnow()
)

# Valid: Title + description
Task(
    id=2,
    title="Finish project",
    description="Complete Phase I implementation and testing",
    status="incomplete",
    created_at=datetime.utcnow()
)

# Valid: Max length title (100 chars)
Task(
    id=3,
    title="x" * 100,
    description="",
    status="incomplete",
    created_at=datetime.utcnow()
)

# Valid: Max length description (500 chars)
Task(
    id=4,
    title="Task with long description",
    description="x" * 500,
    status="incomplete",
    created_at=datetime.utcnow()
)

# Valid: Complete status
Task(
    id=5,
    title="Completed task",
    description="",
    status="complete",
    created_at=datetime.utcnow()
)
```

### Invalid Task Examples

```python
# Invalid: Empty title
Task(id=1, title="", description="", status="incomplete", created_at=datetime.utcnow())
# Error: "Title is required"

# Invalid: Whitespace-only title
Task(id=1, title="   ", description="", status="incomplete", created_at=datetime.utcnow())
# Error: "Title is required"

# Invalid: Title too long (101 chars)
Task(id=1, title="x" * 101, description="", status="incomplete", created_at=datetime.utcnow())
# Error: "Title must be 100 characters or less"

# Invalid: Description too long (501 chars)
Task(id=1, title="Task", description="x" * 501, status="incomplete", created_at=datetime.utcnow())
# Error: "Description must be 500 characters or less"

# Invalid: Wrong status value
Task(id=1, title="Task", description="", status="pending", created_at=datetime.utcnow())
# Error: Status must be "incomplete" or "complete"

# Invalid: Negative ID
Task(id=-1, title="Task", description="", status="incomplete", created_at=datetime.utcnow())
# Error: "Invalid task ID"

# Invalid: Zero ID
Task(id=0, title="Task", description="", status="incomplete", created_at=datetime.utcnow())
# Error: "Invalid task ID"
```

---

## Relationships

**Phase I**: No relationships (single entity model)

**Future Phases**:
- **Phase II**: Task → Tags (many-to-many)
- **Phase II**: Task → Priority (one-to-one via enum)
- **Phase III**: Task → Recurrence (one-to-one)
- **Phase III**: Task → User (many-to-one, multi-user support)

---

## Serialization

### JSON Output Format

```json
{
  "id": 1,
  "title": "Buy groceries",
  "description": "Milk, eggs, bread",
  "status": "incomplete",
  "created_at": "2026-01-01T10:30:00Z"
}
```

**Timestamp Format**: ISO 8601 with UTC timezone (`YYYY-MM-DDTHH:MM:SSZ`)

**Field Order**: Consistent order (id, title, description, status, created_at)

---

## Storage Helpers

### Helper Functions

```python
def _find_task_by_id(task_id: int) -> Task | None:
    """
    Find task by ID in storage.

    Args:
        task_id: Task ID to search for

    Returns:
        Task if found, None otherwise

    Complexity: O(n) linear search
    """
    for task in tasks:
        if task.id == task_id:
            return task
    return None


def _generate_next_id() -> int:
    """
    Generate next sequential task ID.

    Returns:
        Next available ID (increments global counter)

    Thread-safety: NOT thread-safe (Phase I is single-threaded)
    """
    global _next_id
    current_id = _next_id
    _next_id += 1
    return current_id
```

---

## Data Model Evolution (Future Phases)

### Phase II Enhancements

Add fields to Task:
- `priority: str` - "low" | "medium" | "high" | "urgent"
- `tags: List[str]` - List of tag strings (e.g., ["work", "urgent"])
- `updated_at: datetime` - Last modification timestamp

### Phase III Enhancements

Add fields to Task:
- `due_date: datetime | None` - Optional due date
- `reminder_time: datetime | None` - Optional reminder time
- `recurrence: str | None` - "daily" | "weekly" | "monthly" | None

### Phase IV Enhancements

Add fields to Task:
- `user_id: int` - Owner user ID
- `assignee_id: int | None` - Assigned user ID
- `project_id: int | None` - Parent project ID

**Migration Strategy**: Add new fields with default values, maintain backward compatibility.

---

## Summary

**Single Entity**: Task
**Storage**: In-memory list
**ID Strategy**: Sequential counter (1, 2, 3, ...)
**Validation**: Title (1-100 chars), Description (≤500 chars), Status ("incomplete"|"complete")
**Immutable Fields**: id, created_at, status (via update_task)
**Mutable Fields**: title, description
**State Machine**: incomplete ↔ complete (toggle only)

---

## References

- add_task.md: Task creation validation rules
- update_task.md: Field mutability constraints
- toggle_status.md: Status state transitions
- research.md: Data model design decisions
- CONSTITUTION.md: Clean code standards (type hints, docstrings)
