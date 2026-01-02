"""View Task List - Standalone Implementation for Phase I

This file contains the view_tasks function for displaying all tasks.
Can be used independently or integrated into main application.

Function: view_tasks()
Format: ASCII table with ID, Title, Description, Status
Handles empty list gracefully.
"""

from dataclasses import dataclass
from datetime import datetime
from typing import List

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


def get_all_tasks() -> dict:
    """
    Retrieve all tasks from in-memory storage.

    Returns:
        dict: Success response with task count and list
            Format: {"success": True, "count": int, "tasks": list[dict]}
    """
    # Sort tasks by ID (ascending order)
    sorted_tasks = sorted(tasks, key=lambda t: t.id)

    # Convert to dictionaries
    task_list = [
        {
            "id": task.id,
            "title": task.title,
            "description": task.description,
            "status": task.status,
            "created_at": task.created_at.isoformat() + 'Z'
        }
        for task in sorted_tasks
    ]

    return {
        "success": True,
        "count": len(task_list),
        "tasks": task_list
    }


def view_tasks() -> None:
    """
    Display all tasks in formatted ASCII table.

    Format:
        - Header with centered title
        - Column headers: ID, Status, Title, Description
        - Status indicators: [ ] incomplete, [✓] complete
        - Summary footer with statistics
        - Empty list message if no tasks

    QA-Test Cases:
        1. Display multiple tasks with correct formatting
        2. Display empty list with "No tasks found" message
        3. Display status indicators correctly ([ ] and [✓])
        4. Handle long titles/descriptions (truncation)
        5. Verify task ordering by ID
        6. Display correct statistics (total, complete, incomplete)
    """
    # Get all tasks
    result = get_all_tasks()
    task_list = result["tasks"]

    # Print header with centered title
    print("=" * 70)
    print("TODO LIST".center(70))
    print("=" * 70)

    # Handle empty task list
    if not task_list:
        print("No tasks found.\n")
        print("Use 'add' command to create your first task.")
        return

    # Print table header
    print(f"{'ID':<4} | {'Status':<6} | {'Title':<25} | {'Description':<30}")
    print("-" * 70)

    # Track completion statistics
    complete_count = 0

    # Print each task as a row
    for task in task_list:
        # Determine status icon
        status_icon = "[✓]" if task["status"] == "complete" else "[ ]"
        if task["status"] == "complete":
            complete_count += 1

        # Truncate long titles and descriptions to fit columns
        title = task["title"][:25]
        description = task["description"][:30]

        # Print formatted row
        print(f"{task['id']:<4} | {status_icon:<6} | {title:<25} | {description:<30}")

    # Print summary footer
    print("-" * 70)
    incomplete_count = len(task_list) - complete_count
    print(f"Total: {len(task_list)} tasks ({complete_count} complete, {incomplete_count} incomplete)")


# CLI Example Usage
if __name__ == "__main__":
    # Display all tasks
    view_tasks()
