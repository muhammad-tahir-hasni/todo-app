"""In-memory storage and CRUD operations for todo application.

This module implements all CRUD operations using in-memory Python list storage.
All functions return dictionaries with success/error status.
"""

from datetime import datetime
from typing import List, Optional
from src.models import Task


# Global in-memory storage
tasks: List[Task] = []
_next_id: int = 1


def _find_task_by_id(task_id: int) -> Optional[Task]:
    """
    Find task by ID in storage.

    Args:
        task_id: Task ID to search for

    Returns:
        Task object if found, None otherwise
    """
    for task in tasks:
        if task.id == task_id:
            return task
    return None


def add_task(title: str, description: str = "") -> dict:
    """
    Add a new task to in-memory storage.

    Validates input, creates task with unique ID, adds to storage.

    Args:
        title: Task title (required, 1-100 chars after strip)
        description: Task description (optional, max 500 chars)

    Returns:
        Success dict with task data or error dict with error message.

        Success: {"success": True, "task_id": int, "message": str, "task": dict}
        Error: {"success": False, "error": str}
    """
    global _next_id

    # Validate title: strip whitespace and check constraints
    title = title.strip()
    if not title:
        return {"success": False, "error": "Title is required"}
    if len(title) > 100:
        return {"success": False, "error": "Title must be 100 characters or less"}

    # Validate description: check length constraint
    if len(description) > 500:
        return {
            "success": False,
            "error": "Description must be 500 characters or less"
        }

    # Create task with sequential ID, default status, current UTC timestamp
    task = Task(
        id=_next_id,
        title=title,
        description=description,
        status="incomplete",
        created_at=datetime.utcnow()
    )

    # Add to storage and increment ID counter
    tasks.append(task)
    _next_id += 1

    return {
        "success": True,
        "task_id": task.id,
        "message": "Task added successfully",
        "task": task.to_dict()
    }


def get_all_tasks() -> dict:
    """
    Retrieve all tasks from in-memory storage.

    Returns:
        Success dict with count and sorted task list.

        Format: {"success": True, "count": int, "tasks": list[dict]}
    """
    # Sort tasks by ID (ascending order)
    sorted_tasks = sorted(tasks, key=lambda t: t.id)

    # Convert to dictionaries for JSON serialization
    task_list = [task.to_dict() for task in sorted_tasks]

    return {
        "success": True,
        "count": len(task_list),
        "tasks": task_list
    }


def update_task(
    task_id: int,
    new_title: Optional[str] = None,
    new_description: Optional[str] = None
) -> dict:
    """
    Update an existing task's title and/or description.

    Validates ID and inputs, updates task in-place. Immutable fields
    (id, status, created_at) are not modified.

    Args:
        task_id: Task ID (must be positive integer)
        new_title: New title (optional, 1-100 chars after strip)
        new_description: New description (optional, max 500 chars)

    Returns:
        Success dict with updated task or error dict.

        Success: {"success": True, "task_id": int, "message": str, "task": dict}
        Error: {"success": False, "error": str}
    """
    # Validate task ID type and value
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Ensure at least one field is provided for update
    if new_title is None and new_description is None:
        return {"success": False, "error": "No fields to update"}

    # Find task by ID
    task = _find_task_by_id(task_id)
    if task is None:
        return {
            "success": False,
            "error": f"Task with ID {task_id} not found"
        }

    # Validate and update new_title if provided
    if new_title is not None:
        new_title = new_title.strip()
        if len(new_title) == 0:
            return {"success": False, "error": "Title cannot be empty"}
        if len(new_title) > 100:
            return {
                "success": False,
                "error": "Title must be 100 characters or less"
            }
        task.title = new_title

    # Validate and update new_description if provided
    if new_description is not None:
        if len(new_description) > 500:
            return {
                "success": False,
                "error": "Description must be 500 characters or less"
            }
        task.description = new_description

    return {
        "success": True,
        "task_id": task_id,
        "message": f"Task {task_id} updated successfully",
        "task": task.to_dict()
    }


def toggle_task_status(task_id: int) -> dict:
    """
    Toggle a task's status between incomplete and complete.

    Immutable fields (id, title, description, created_at) are not modified.

    Args:
        task_id: Task ID (must be positive integer)

    Returns:
        Success dict with new status or error dict.

        Success: {"success": True, "task_id": int, "new_status": str,
                  "message": str, "task": dict}
        Error: {"success": False, "error": str}
    """
    # Validate task ID type and value
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Find task by ID
    task = _find_task_by_id(task_id)
    if task is None:
        return {
            "success": False,
            "error": f"Task with ID {task_id} not found"
        }

    # Toggle status: incomplete <-> complete
    new_status = "complete" if task.status == "incomplete" else "incomplete"
    task.status = new_status

    return {
        "success": True,
        "task_id": task_id,
        "new_status": new_status,
        "message": f"Task {task_id} marked as {new_status}",
        "task": task.to_dict()
    }


def delete_task(task_id: int) -> dict:
    """
    Delete a task from in-memory storage.

    Validates ID, finds and removes task from storage.

    Args:
        task_id: Task ID (must be positive integer)

    Returns:
        Success dict or error dict.

        Success: {"success": True, "task_id": int, "message": str}
        Error: {"success": False, "error": str}
    """
    # Validate task ID type and value
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Find task by ID
    task = _find_task_by_id(task_id)
    if task is None:
        return {
            "success": False,
            "error": f"Task with ID {task_id} not found"
        }

    # Remove from storage (in-place list modification)
    tasks.remove(task)

    return {
        "success": True,
        "task_id": task_id,
        "message": f"Task {task_id} deleted successfully"
    }
