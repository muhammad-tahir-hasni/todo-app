---
id: spec-004
title: View Task List
feature: Basic CRUD Operations
phase: Phase I - Basic CLI Features
created: 2026-01-01
status: draft
dependencies:
  - Backend-Agent (storage implementation)
  - QA-Agent (test generation)
  - UI-Agent (CLI formatting)
  - add_task.md (task creation required)
agents:
  - Backend-Agent
  - UI-Agent
  - QA-Agent
output_files:
  - /src/storage.py
  - /src/cli.py
  - /tests/test_view_tasks.py
---

# Specification: View Task List

## Overview

Display all tasks from the in-memory todo list with clear formatting, including ID, title, description, and status.

## User Stories

**As a** CLI user
**I want to** view all my tasks in a formatted list
**So that** I can see my current todos at a glance

## Acceptance Criteria

### AC1: Display All Tasks
- **Given** 3 tasks exist in storage
- **When** I execute view tasks command
- **Then** the system displays all 3 tasks
- **And** each task shows: ID, Title, Description, Status
- **And** tasks are ordered by ID (ascending)

### AC2: Handle Empty Task List
- **Given** no tasks exist in storage
- **When** I execute view tasks command
- **Then** the system displays message: "No tasks found"
- **And** does NOT display an empty table

### AC3: Display Task Status Clearly
- **Given** tasks with different statuses (incomplete, complete)
- **When** I execute view tasks command
- **Then** incomplete tasks show status: "[ ]" or "Incomplete"
- **And** complete tasks show status: "[✓]" or "Complete"

### AC4: Handle Long Titles/Descriptions
- **Given** a task with title=100 chars and description=500 chars
- **When** I execute view tasks command
- **Then** the system displays full title and description
- **And** text wraps or truncates gracefully (UI concern)

### AC5: Consistent Formatting
- **Given** any number of tasks
- **When** I execute view tasks command
- **Then** the output uses consistent column widths, alignment, and separators
- **And** the format is easy to scan visually

## Input Specification

### Required Fields
- None (no input parameters)

### Optional Fields
- **filter** (str | None): Reserved for Phase II (filter by status, tags, etc.)
- **sort** (str | None): Reserved for Phase II (sort by priority, due_date, etc.)

## Output Specification

### Success Response (Multiple Tasks)
```python
{
    "success": True,
    "count": 3,
    "tasks": [
        {
            "id": 1,
            "title": "Buy groceries",
            "description": "Milk, eggs, bread",
            "status": "incomplete",
            "created_at": "2026-01-01T10:30:00Z"
        },
        {
            "id": 2,
            "title": "Finish project",
            "description": "Complete Phase I implementation",
            "status": "complete",
            "created_at": "2026-01-01T11:00:00Z"
        },
        {
            "id": 3,
            "title": "Call dentist",
            "description": "",
            "status": "incomplete",
            "created_at": "2026-01-01T12:00:00Z"
        }
    ]
}
```

### Success Response (Empty List)
```python
{
    "success": True,
    "count": 0,
    "tasks": []
}
```

### CLI Output Format (UI-Agent Responsibility)

**Example with tasks:**
```
====================================
           TODO LIST
====================================
ID | Status | Title                 | Description
-----------------------------------------------------------
1  | [ ]    | Buy groceries         | Milk, eggs, bread
2  | [✓]    | Finish project        | Complete Phase I implementation
3  | [ ]    | Call dentist          |
-----------------------------------------------------------
Total: 3 tasks (1 complete, 2 incomplete)
```

**Example with empty list:**
```
====================================
           TODO LIST
====================================
No tasks found.

Use 'add' command to create your first task.
```

## Constraints

1. **Storage**: In-memory only (Python list or dict)
2. **Ordering**: Tasks ordered by ID (ascending) by default
3. **All Tasks**: Display all tasks (no pagination in Phase I)
4. **Read-Only**: This operation does NOT modify storage
5. **Formatting**: UI-Agent handles CLI formatting, Backend-Agent returns raw data
6. **Performance**: Acceptable for up to 1000 tasks in-memory (Phase I limit)

## Non-Goals

- Pagination (Phase II)
- Filtering by status/tags/priority (Phase II)
- Sorting by custom fields (Phase II)
- Export to file (Phase III)
- Colorized output (UI enhancement, optional)
- Search functionality (Phase II)

## Dependencies

### Backend-Agent Responsibilities
- Implement `get_all_tasks() -> dict` function
- Return all tasks from in-memory storage
- Order tasks by ID (ascending)
- Return count and task list

### UI-Agent Responsibilities
- Implement `display_tasks(tasks: list) -> None` function in `/src/cli.py`
- Format task list as ASCII table
- Handle empty list gracefully (display "No tasks found")
- Display status with visual indicator ([ ] or [✓])
- Align columns consistently
- Display summary footer (total count, complete/incomplete count)

### QA-Agent Responsibilities
- Write unit tests for `get_all_tasks()` function
- Test cases:
  - Get all tasks (multiple tasks)
  - Get all tasks (empty list)
  - Verify ordering by ID
  - Verify count matches task list length
- Write integration tests for CLI display
- Test cases:
  - Display multiple tasks (verify formatting)
  - Display empty list (verify message)
  - Display tasks with long title/description
- Achieve ≥80% code coverage

### Claude Code Responsibilities
- Generate `get_all_tasks()` in `/src/storage.py`
- Generate `display_tasks()` in `/src/cli.py`
- Follow PEP 8, type hints, docstrings (Google style)

## Validation & Testing

### Test Cases (Backend)

**TC1: Get all tasks (multiple tasks)**
```python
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
    assert result["tasks"][0]["title"] == "Task 1"
    assert result["tasks"][1]["title"] == "Task 2"
    assert result["tasks"][2]["title"] == "Task 3"
```

**TC2: Get all tasks (empty list)**
```python
def test_get_all_tasks_empty():
    # Arrange
    # No tasks added

    # Act
    result = get_all_tasks()

    # Assert
    assert result["success"] is True
    assert result["count"] == 0
    assert result["tasks"] == []
```

**TC3: Verify ordering by ID**
```python
def test_get_all_tasks_ordered_by_id():
    # Arrange
    task3 = add_task("Task 3")
    task1 = add_task("Task 1")
    task2 = add_task("Task 2")

    # Act
    result = get_all_tasks()

    # Assert
    assert result["tasks"][0]["id"] < result["tasks"][1]["id"] < result["tasks"][2]["id"]
```

**TC4: Get all tasks after deletion**
```python
def test_get_all_tasks_after_deletion():
    # Arrange
    task1 = add_task("Task 1")
    task2 = add_task("Task 2")
    task3 = add_task("Task 3")
    delete_task(task2["task"]["id"])

    # Act
    result = get_all_tasks()

    # Assert
    assert result["count"] == 2
    assert len(result["tasks"]) == 2
    assert result["tasks"][0]["title"] == "Task 1"
    assert result["tasks"][1]["title"] == "Task 3"
```

### Test Cases (UI/CLI)

**TC5: Display multiple tasks**
```python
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
    assert "Desc 1" in captured.out
    assert "Desc 2" in captured.out
    assert "Total: 2 tasks" in captured.out
```

**TC6: Display empty list**
```python
def test_display_tasks_empty(capsys):
    # Arrange
    tasks = []

    # Act
    display_tasks(tasks)
    captured = capsys.readouterr()

    # Assert
    assert "No tasks found" in captured.out
    assert "Total:" not in captured.out
```

**TC7: Display task status indicators**
```python
def test_display_tasks_status_indicators(capsys):
    # Arrange
    tasks = [
        {"id": 1, "title": "Incomplete Task", "description": "", "status": "incomplete"},
        {"id": 2, "title": "Complete Task", "description": "", "status": "complete"},
    ]

    # Act
    display_tasks(tasks)
    captured = capsys.readouterr()

    # Assert
    assert "[ ]" in captured.out or "Incomplete" in captured.out
    assert "[✓]" in captured.out or "Complete" in captured.out
```

## Implementation Notes

### Backend Function Signature
```python
def get_all_tasks() -> dict:
    """
    Retrieve all tasks from in-memory storage.

    Returns:
        dict: Success response with count and task list

    Raises:
        None
    """
    pass
```

### Backend Implementation Logic
```python
def get_all_tasks() -> dict:
    # Get all tasks and sort by ID
    sorted_tasks = sorted(tasks, key=lambda t: t.id)

    # Convert to dict format
    task_list = [task.to_dict() for task in sorted_tasks]

    return {
        "success": True,
        "count": len(task_list),
        "tasks": task_list
    }
```

### UI Function Signature
```python
def display_tasks(tasks: list[dict]) -> None:
    """
    Display tasks in formatted ASCII table.

    Args:
        tasks: List of task dictionaries

    Returns:
        None (prints to stdout)
    """
    pass
```

### UI Implementation Logic (ASCII Table)
```python
def display_tasks(tasks: list[dict]) -> None:
    print("=" * 60)
    print("           TODO LIST".center(60))
    print("=" * 60)

    if not tasks:
        print("No tasks found.\n")
        print("Use 'add' command to create your first task.")
        return

    # Header
    print(f"{'ID':<4} | {'Status':<6} | {'Title':<20} | {'Description':<30}")
    print("-" * 60)

    # Rows
    complete_count = 0
    for task in tasks:
        status_icon = "[✓]" if task["status"] == "complete" else "[ ]"
        if task["status"] == "complete":
            complete_count += 1

        title = task["title"][:20]  # Truncate if too long
        description = task["description"][:30]  # Truncate if too long

        print(f"{task['id']:<4} | {status_icon:<6} | {title:<20} | {description:<30}")

    # Footer
    print("-" * 60)
    incomplete_count = len(tasks) - complete_count
    print(f"Total: {len(tasks)} tasks ({complete_count} complete, {incomplete_count} incomplete)")
```

## Definition of Done

- [ ] `get_all_tasks()` function implemented in `/src/storage.py`
- [ ] `display_tasks()` function implemented in `/src/cli.py`
- [ ] All 7 test cases pass (4 backend, 3 UI)
- [ ] Code coverage ≥80%
- [ ] PEP 8 compliance (flake8 passes)
- [ ] Type hints for all functions
- [ ] Docstrings (Google style) for all public functions
- [ ] User approves specification
- [ ] QA-Agent validates implementation
- [ ] Integration tests with add_task, delete_task, update_task, toggle_status

## Risks & Mitigations

| Risk | Impact | Mitigation |
|------|--------|------------|
| Large task list performance | Medium | Acceptable for Phase I (≤1000 tasks), defer pagination to Phase II |
| Long titles/descriptions break formatting | Low | Truncate or wrap text in UI layer |
| Empty list UX confusion | Low | Display helpful message with next action ("Use 'add' command...") |

## Edge Cases

1. **Display immediately after creation**: Shows 0 tasks with "No tasks found"
2. **Display after adding 1 task**: Shows table with 1 row
3. **Display after deleting all tasks**: Shows "No tasks found"
4. **Display with special characters in title/description**: Display as-is (UTF-8 support)
5. **Display with empty description**: Show empty cell or "-"

## UI Formatting Options

### Option 1: ASCII Table (Recommended for Phase I)
```
ID | Status | Title         | Description
-------------------------------------------
1  | [ ]    | Buy groceries | Milk, eggs
2  | [✓]    | Finish task   | Complete
```

### Option 2: Simple List
```
[1] [ ] Buy groceries
    Milk, eggs, bread

[2] [✓] Finish task
    Complete Phase I implementation
```

### Option 3: Compact Format
```
1. [ ] Buy groceries - Milk, eggs, bread
2. [✓] Finish task - Complete Phase I implementation
```

**Decision**: Use Option 1 (ASCII Table) for consistency and scannability.

## Next Steps

1. User approves this specification
2. Backend-Agent implements `get_all_tasks()` function
3. UI-Agent implements `display_tasks()` function
4. QA-Agent writes tests
5. Validate coverage ≥80%
6. Test integration with add_task, delete_task, update_task, toggle_status
7. Mark specification as complete
