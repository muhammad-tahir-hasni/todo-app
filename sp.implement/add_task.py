"""Add Task - Standalone Implementation for Phase I

This file contains the add_task function with in-memory storage.
Can be used independently for testing or integrated into main application.

Function: add_task(title: str, description: str = "")
Storage: In-memory list with global tasks and _next_id counter
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List

# Global in-memory storage
tasks: List['Task'] = []
_next_id: int = 1


@dataclass
class Task:
    """Represents a single todo task."""
    id: int
    title: str
    description: str
    status: str  # "incomplete" or "complete"
    created_at: datetime

    def to_dict(self) -> dict:
        """Convert task to dictionary."""
        return {
            "id": self.id,
            "title": self.title,
            "description": self.description,
            "status": self.status,
            "created_at": self.created_at.isoformat() + 'Z'
        }


def add_task(title: str, description: str = "") -> dict:
    """
    Add a new task to in-memory storage.

    Args:
        title: Task title (1-100 chars after stripping whitespace)
        description: Task description (max 500 chars, default empty)

    Returns:
        dict: Success response with task data or error response
            Success: {"success": True, "task_id": int, "message": str, "task": dict}
            Error: {"success": False, "error": str}

    QA-Test Cases:
        1. Valid task with title only
        2. Valid task with title and description
        3. Reject empty title (after strip)
        4. Reject title > 100 characters
        5. Reject description > 500 characters
        6. Sequential ID generation (1, 2, 3...)
        7. Reject whitespace-only title
    """
    global _next_id

    # Validate title: strip whitespace
    title = title.strip()

    # Check title is not empty
    if not title:
        return {"success": False, "error": "Title is required"}

    # Check title length constraint (max 100 chars)
    if len(title) > 100:
        return {"success": False, "error": "Title must be 100 characters or less"}

    # Check description length constraint (max 500 chars)
    if len(description) > 500:
        return {"success": False, "error": "Description must be 500 characters or less"}

    # Create new task with sequential ID
    task = Task(
        id=_next_id,  # Auto-generated sequential ID
        title=title,
        description=description,
        status="incomplete",  # Default status for new tasks
        created_at=datetime.utcnow()  # UTC timestamp
    )

    # Add task to in-memory storage
    tasks.append(task)

    # Increment ID counter for next task
    _next_id += 1

    # Return success response with task data
    return {
        "success": True,
        "task_id": task.id,
        "message": "Task added successfully",
        "task": task.to_dict()
    }


# CLI Example Usage
if __name__ == "__main__":
    import sys

    # Check command-line arguments
    if len(sys.argv) < 2:
        print("Usage: python add_task.py <title> [description]")
        sys.exit(1)

    # Get title and optional description from command line
    title = sys.argv[1]
    description = sys.argv[2] if len(sys.argv) > 2 else ""

    # Add task
    result = add_task(title, description)

    # Display result
    if result["success"]:
        print(f"✓ {result['message']} (ID: {result['task_id']})")
        print(f"  Title: {result['task']['title']}")
        print(f"  Description: {result['task']['description']}")
        print(f"  Status: {result['task']['status']}")
    else:
        print(f"✗ Error: {result['error']}")
