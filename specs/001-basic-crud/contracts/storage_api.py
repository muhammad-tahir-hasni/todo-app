"""
API Contracts for Todo Application Storage Layer

This file defines the function signatures and return types for all CRUD operations
in the storage layer. These contracts MUST be implemented in src/storage.py.

Phase: Phase I - Basic CRUD Operations
Date: 2026-01-01
Branch: 001-basic-crud
"""

from datetime import datetime
from typing import TypedDict, Literal


# ============================================================================
# Type Definitions
# ============================================================================

class TaskDict(TypedDict):
    """Type definition for task dictionary representation."""
    id: int
    title: str
    description: str
    status: Literal["incomplete", "complete"]
    created_at: str  # ISO 8601 timestamp string


class SuccessResponse(TypedDict):
    """Type definition for successful operation response."""
    success: Literal[True]
    task_id: int
    message: str
    task: TaskDict


class ErrorResponse(TypedDict):
    """Type definition for error response."""
    success: Literal[False]
    error: str


class GetAllSuccessResponse(TypedDict):
    """Type definition for get_all_tasks success response."""
    success: Literal[True]
    count: int
    tasks: list[TaskDict]


# Union types for responses
AddTaskResponse = SuccessResponse | ErrorResponse
DeleteTaskResponse = SuccessResponse | ErrorResponse
UpdateTaskResponse = SuccessResponse | ErrorResponse
ToggleTaskResponse = SuccessResponse | ErrorResponse
GetAllTasksResponse = GetAllSuccessResponse


# ============================================================================
# Storage API Contracts
# ============================================================================

def add_task(title: str, description: str = "") -> AddTaskResponse:
    """
    Add a new task to in-memory storage.

    Behavior:
        1. Validates title is not empty (after stripping whitespace)
        2. Validates title length ≤100 characters
        3. Validates description length ≤500 characters
        4. Generates unique sequential ID (starting from 1)
        5. Sets status to "incomplete" (default)
        6. Sets created_at to current UTC timestamp
        7. Appends task to global tasks list

    Args:
        title: Task title (required, will be stripped of whitespace)
               MUST be 1-100 characters after stripping
        description: Task description (optional, default="")
                     MUST be ≤500 characters if provided

    Returns:
        Success response with task data if validation passes:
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

        Error response if validation fails:
            {"success": False, "error": "Title is required"}
            {"success": False, "error": "Title must be 100 characters or less"}
            {"success": False, "error": "Description must be 500 characters or less"}

    Side Effects:
        - Appends new Task to global tasks list
        - Increments global _next_id counter

    Raises:
        None (returns error dict instead of raising exceptions)

    Examples:
        >>> add_task("Buy groceries")
        {'success': True, 'task_id': 1, 'message': 'Task added successfully', ...}

        >>> add_task("", "Description")
        {'success': False, 'error': 'Title is required'}

        >>> add_task("x" * 101)
        {'success': False, 'error': 'Title must be 100 characters or less'}

    References:
        - sp.specifications/add_task.md
        - specs/001-basic-crud/data-model.md
    """
    ...


def delete_task(task_id: int) -> DeleteTaskResponse:
    """
    Delete a task from in-memory storage by ID.

    Behavior:
        1. Validates task_id is a positive integer
        2. Searches for task with matching ID
        3. Removes task from global tasks list if found
        4. Returns error if task not found

    Args:
        task_id: Unique task identifier (positive integer > 0)

    Returns:
        Success response if task found and deleted:
            {
                "success": True,
                "task_id": 5,
                "message": "Task 5 deleted successfully"
            }

        Error response if validation fails or task not found:
            {"success": False, "error": "Invalid task ID"}
            {"success": False, "error": "Task with ID 999 not found"}

    Side Effects:
        - Removes Task from global tasks list (if found)

    Raises:
        None (returns error dict instead of raising exceptions)

    Examples:
        >>> delete_task(1)
        {'success': True, 'task_id': 1, 'message': 'Task 1 deleted successfully'}

        >>> delete_task(999)
        {'success': False, 'error': 'Task with ID 999 not found'}

        >>> delete_task(-1)
        {'success': False, 'error': 'Invalid task ID'}

    References:
        - sp.specifications/delete_task.md
    """
    ...


def update_task(
    task_id: int,
    new_title: str | None = None,
    new_description: str | None = None
) -> UpdateTaskResponse:
    """
    Update an existing task's title and/or description.

    Behavior:
        1. Validates task_id is a positive integer
        2. Validates at least one of new_title or new_description is provided
        3. Searches for task with matching ID
        4. Validates new_title (if provided): not empty after strip, ≤100 chars
        5. Validates new_description (if provided): ≤500 chars
        6. Updates task fields in-place
        7. Returns error if task not found or validation fails

    Args:
        task_id: Unique task identifier (positive integer > 0)
        new_title: New task title (optional)
                   If provided: MUST be 1-100 characters after stripping
        new_description: New task description (optional)
                         If provided: MUST be ≤500 characters
                         Can be empty string to clear description

    Returns:
        Success response if task found and updated:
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

        Error response if validation fails or task not found:
            {"success": False, "error": "Invalid task ID"}
            {"success": False, "error": "No fields to update"}
            {"success": False, "error": "Task with ID 999 not found"}
            {"success": False, "error": "Title cannot be empty"}
            {"success": False, "error": "Title must be 100 characters or less"}
            {"success": False, "error": "Description must be 500 characters or less"}

    Side Effects:
        - Modifies task title and/or description in global tasks list
        - Does NOT modify: id, status, created_at (immutable via this function)

    Raises:
        None (returns error dict instead of raising exceptions)

    Examples:
        >>> update_task(1, new_title="New Title")
        {'success': True, 'task_id': 1, 'message': 'Task 1 updated successfully', ...}

        >>> update_task(1, new_description="")
        {'success': True, ...}  # Clears description

        >>> update_task(1)
        {'success': False, 'error': 'No fields to update'}

    References:
        - sp.specifications/update_task.md
    """
    ...


def toggle_task_status(task_id: int) -> ToggleTaskResponse:
    """
    Toggle a task's status between "incomplete" and "complete".

    Behavior:
        1. Validates task_id is a positive integer
        2. Searches for task with matching ID
        3. Toggles status: "incomplete" → "complete" OR "complete" → "incomplete"
        4. Returns error if task not found

    Args:
        task_id: Unique task identifier (positive integer > 0)

    Returns:
        Success response if task found and status toggled:
            {
                "success": True,
                "task_id": 5,
                "new_status": "complete",
                "message": "Task 5 marked as complete",
                "task": {
                    "id": 5,
                    "title": "Buy groceries",
                    "description": "Milk, eggs",
                    "status": "complete",
                    "created_at": "2026-01-01T10:30:00Z"
                }
            }

        Error response if validation fails or task not found:
            {"success": False, "error": "Invalid task ID"}
            {"success": False, "error": "Task with ID 999 not found"}

    Side Effects:
        - Modifies task status in global tasks list
        - Does NOT modify: id, title, description, created_at (immutable)

    Raises:
        None (returns error dict instead of raising exceptions)

    Examples:
        >>> toggle_task_status(1)  # incomplete → complete
        {'success': True, 'new_status': 'complete', ...}

        >>> toggle_task_status(1)  # complete → incomplete
        {'success': True, 'new_status': 'incomplete', ...}

    References:
        - sp.specifications/toggle_status.md
    """
    ...


def get_all_tasks() -> GetAllTasksResponse:
    """
    Retrieve all tasks from in-memory storage.

    Behavior:
        1. Copies all tasks from global tasks list
        2. Sorts tasks by ID (ascending)
        3. Converts each Task to dictionary format
        4. Returns count and task list

    Args:
        None

    Returns:
        Success response with count and task list:
            {
                "success": True,
                "count": 2,
                "tasks": [
                    {
                        "id": 1,
                        "title": "Buy groceries",
                        "description": "Milk, eggs",
                        "status": "incomplete",
                        "created_at": "2026-01-01T10:30:00Z"
                    },
                    {
                        "id": 2,
                        "title": "Finish project",
                        "description": "",
                        "status": "complete",
                        "created_at": "2026-01-01T11:00:00Z"
                    }
                ]
            }

        Empty list response:
            {
                "success": True,
                "count": 0,
                "tasks": []
            }

    Side Effects:
        None (read-only operation)

    Raises:
        None

    Examples:
        >>> get_all_tasks()
        {'success': True, 'count': 2, 'tasks': [...]}

        >>> get_all_tasks()  # Empty storage
        {'success': True, 'count': 0, 'tasks': []}

    References:
        - sp.specifications/view_tasks.md
    """
    ...


# ============================================================================
# Helper Functions (Private API)
# ============================================================================

def _find_task_by_id(task_id: int):  # -> Task | None
    """
    Find task by ID in storage (internal helper).

    Args:
        task_id: Task ID to search for

    Returns:
        Task instance if found, None otherwise

    Complexity: O(n) linear search
    """
    ...


def _generate_next_id() -> int:
    """
    Generate next sequential task ID (internal helper).

    Returns:
        Next available ID (increments global counter)

    Thread-safety: NOT thread-safe (Phase I is single-threaded)
    """
    ...


# ============================================================================
# Storage State (Global Variables)
# ============================================================================

# tasks: list[Task] = []  # In-memory task storage
# _next_id: int = 1       # Sequential ID counter
