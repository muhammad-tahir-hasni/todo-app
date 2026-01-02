"""Update Task - Standalone Implementation for Phase I

This file contains the update_task function for modifying tasks.
Can be used independently or integrated into main application.

Function: update_task(task_id: int, title: str = None, description: str = None)
Validates ID and inputs, updates task in-place.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

# Global in-memory storage (shared with other modules if integrated)
tasks: List['Task'] = []


@dataclass
class Task:
    """Represents a single todo task."""
    id: int
    title: str
    description: str
    status: str
    created_at: datetime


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


def update_task(
    task_id: int,
    title: Optional[str] = None,
    description: Optional[str] = None
) -> dict:
    """
    Update an existing task's title and/or description.

    Immutable fields (id, status, created_at) are NOT modified.

    Args:
        task_id: Task ID (must be positive integer)
        title: New title (optional, 1-100 chars after strip)
        description: New description (optional, max 500 chars)

    Returns:
        dict: Success or error response
            Success: {"success": True, "task_id": int, "message": str, "task": dict}
            Error: {"success": False, "error": str}

    QA-Test Cases:
        1. Update title only
        2. Update description only
        3. Update both title and description
        4. Reject non-existent task ID
        5. Reject empty title (after strip)
        6. Reject title > 100 characters
        7. Reject description > 500 characters
        8. Reject update with no fields provided
        9. Reject invalid ID (negative, zero, string)
        10. Verify immutable fields (id, status, created_at) unchanged
        11. Clear description with empty string
    """
    # Validate ID is positive integer
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Ensure at least one field is provided
    if title is None and description is None:
        return {"success": False, "error": "No fields to update"}

    # Find task by ID
    task = _find_task_by_id(task_id)

    # Check if task exists
    if task is None:
        return {"success": False, "error": f"Task with ID {task_id} not found"}

    # Validate and update title if provided
    if title is not None:
        title = title.strip()  # Strip whitespace

        # Check title not empty
        if len(title) == 0:
            return {"success": False, "error": "Title cannot be empty"}

        # Check title length constraint
        if len(title) > 100:
            return {"success": False, "error": "Title must be 100 characters or less"}

        # Update title in-place
        task.title = title

    # Validate and update description if provided
    if description is not None:
        # Check description length constraint
        if len(description) > 500:
            return {"success": False, "error": "Description must be 500 characters or less"}

        # Update description in-place
        task.description = description

    # Return success response with updated task
    return {
        "success": True,
        "task_id": task_id,
        "message": f"Task {task_id} updated successfully",
        "task": {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "created_at": task.created_at.isoformat() + 'Z'
        }
    }


# CLI Example Usage
if __name__ == "__main__":
    import sys

    # Check command-line arguments
    if len(sys.argv) < 2:
        print("Usage: python update_task.py <task_id> [--title <title>] [--description <desc>]")
        sys.exit(1)

    # Get task ID from command line
    try:
        task_id = int(sys.argv[1])
    except ValueError:
        print("✗ Error: Task ID must be a number")
        sys.exit(1)

    # Parse optional title and description arguments
    new_title = None
    new_description = None

    i = 2
    while i < len(sys.argv):
        if sys.argv[i] == "--title" and i + 1 < len(sys.argv):
            new_title = sys.argv[i + 1]
            i += 2
        elif sys.argv[i] == "--description" and i + 1 < len(sys.argv):
            new_description = sys.argv[i + 1]
            i += 2
        else:
            i += 1

    # Update task
    result = update_task(task_id, title=new_title, description=new_description)

    # Display result
    if result["success"]:
        print(f"✓ {result['message']}")
        print(f"  Title: {result['task']['title']}")
        print(f"  Description: {result['task']['description']}")
    else:
        print(f"✗ Error: {result['error']}")
