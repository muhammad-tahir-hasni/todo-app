"""Delete Task - Standalone Implementation for Phase I

This file contains the delete_task function for removing tasks.
Can be used independently or integrated into main application.

Function: delete_task(task_id: int)
Validates ID, finds and removes task from in-memory storage.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List, Optional

# Global in-memory storage (shared with add_task if integrated)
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


def delete_task(task_id: int) -> dict:
    """
    Delete a task from in-memory storage by ID.

    Args:
        task_id: Task ID to delete (must be positive integer)

    Returns:
        dict: Success or error response
            Success: {"success": True, "task_id": int, "message": str}
            Error: {"success": False, "error": str}

    QA-Test Cases:
        1. Delete existing task successfully
        2. Reject non-existent task ID
        3. Reject invalid ID (string, negative, zero)
        4. Verify other tasks unaffected by deletion
        5. Verify deleted task is inaccessible
    """
    # Validate ID is positive integer
    if not isinstance(task_id, int) or task_id <= 0:
        return {"success": False, "error": "Invalid task ID"}

    # Find task by ID
    task = _find_task_by_id(task_id)

    # Check if task exists
    if task is None:
        return {"success": False, "error": f"Task with ID {task_id} not found"}

    # Remove task from storage
    tasks.remove(task)

    # Return success response
    return {
        "success": True,
        "task_id": task_id,
        "message": f"Task {task_id} deleted successfully"
    }


# CLI Example Usage
if __name__ == "__main__":
    import sys

    # Check command-line arguments
    if len(sys.argv) < 2:
        print("Usage: python delete_task.py <task_id>")
        sys.exit(1)

    # Get task ID from command line
    try:
        task_id = int(sys.argv[1])
    except ValueError:
        print("✗ Error: Task ID must be a number")
        sys.exit(1)

    # Delete task
    result = delete_task(task_id)

    # Display result
    if result["success"]:
        print(f"✓ {result['message']}")
    else:
        print(f"✗ Error: {result['error']}")
