"""Toggle Task Status - Standalone Implementation for Phase I

This file contains the toggle_task_status function for changing task status.
Can be used independently or integrated into main application.

Function: toggle_task_status(task_id: int)
Toggles status between "incomplete" and "complete".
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


def toggle_task_status(task_id: int) -> dict:
    """
    Toggle a task's status between incomplete and complete.

    Immutable fields (id, title, description, created_at) are NOT modified.

    Args:
        task_id: Task ID (must be positive integer)

    Returns:
        dict: Success or error response
            Success: {"success": True, "task_id": int, "new_status": str,
                      "message": str, "task": dict}
            Error: {"success": False, "error": str}

    QA-Test Cases:
        1. Toggle incomplete to complete
        2. Toggle complete to incomplete
        3. Reject non-existent task ID
        4. Reject invalid ID (string)
        5. Reject negative ID
        6. Reject zero ID
        7. Multiple toggles work correctly (incomplete → complete → incomplete)
        8. Verify immutable fields (id, title, description, created_at) unchanged
        9. Verify toggle updates in-memory storage
    """
    # Validate ID is positive integer
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Find task by ID
    task = _find_task_by_id(task_id)

    # Check if task exists
    if task is None:
        return {"success": False, "error": f"Task with ID {task_id} not found"}

    # Toggle status: incomplete <-> complete
    new_status = "complete" if task.status == "incomplete" else "incomplete"
    task.status = new_status

    # Return success response with new status
    return {
        "success": True,
        "task_id": task_id,
        "new_status": new_status,
        "message": f"Task {task_id} marked as {new_status}",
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
        print("Usage: python toggle_status.py <task_id>")
        sys.exit(1)

    # Get task ID from command line
    try:
        task_id = int(sys.argv[1])
    except ValueError:
        print("✗ Error: Task ID must be a number")
        sys.exit(1)

    # Toggle task status
    result = toggle_task_status(task_id)

    # Display result
    if result["success"]:
        print(f"✓ {result['message']}")
        print(f"  New status: {result['new_status']}")
    else:
        print(f"✗ Error: {result['error']}")
