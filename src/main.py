"""CLI entry point for todo application.

This module provides the main entry point with argparse-based command routing
for all CRUD operations: add, list, update, toggle, delete.
"""

import argparse
from src.storage import (
    add_task,
    delete_task,
    update_task,
    toggle_task_status,
    get_all_tasks
)
from src.cli import display_tasks


def main() -> None:
    """
    CLI entry point for todo application.

    Parses command-line arguments and routes to appropriate CRUD function.
    Supports 5 commands: add, list, update, toggle, delete.

    Returns:
        None (prints results to console)
    """
    # Create main parser with application description
    parser = argparse.ArgumentParser(
        description="Todo Application - Phase I CLI"
    )

    # Create subparsers for each command
    subparsers = parser.add_subparsers(
        dest="command",
        help="Available commands"
    )

    # Add command: create new task
    add_parser = subparsers.add_parser("add", help="Add a new task")
    add_parser.add_argument("title", help="Task title (required)")
    add_parser.add_argument(
        "--description",
        default="",
        help="Task description (optional)"
    )

    # List command: display all tasks
    subparsers.add_parser("list", help="List all tasks")

    # Update command: modify existing task
    update_parser = subparsers.add_parser("update", help="Update a task")
    update_parser.add_argument("id", type=int, help="Task ID")
    update_parser.add_argument("--title", help="New title (optional)")
    update_parser.add_argument(
        "--description",
        help="New description (optional)"
    )

    # Toggle command: switch task completion status
    toggle_parser = subparsers.add_parser(
        "toggle",
        help="Toggle task status"
    )
    toggle_parser.add_argument("id", type=int, help="Task ID")

    # Delete command: remove task
    delete_parser = subparsers.add_parser("delete", help="Delete a task")
    delete_parser.add_argument("id", type=int, help="Task ID")

    # Parse command-line arguments
    args = parser.parse_args()

    # Route to appropriate command handler
    if args.command == "add":
        # Add new task with title and optional description
        result = add_task(args.title, args.description)
        if result["success"]:
            print(f"✓ {result['message']} (ID: {result['task_id']})")
        else:
            print(f"✗ Error: {result['error']}")

    elif args.command == "list":
        # Display all tasks in formatted table
        result = get_all_tasks()
        display_tasks(result["tasks"])

    elif args.command == "update":
        # Update task title and/or description
        result = update_task(
            args.id,
            new_title=args.title,
            new_description=args.description
        )
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ Error: {result['error']}")

    elif args.command == "toggle":
        # Toggle task completion status
        result = toggle_task_status(args.id)
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ Error: {result['error']}")

    elif args.command == "delete":
        # Delete task by ID
        result = delete_task(args.id)
        if result["success"]:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ Error: {result['error']}")

    else:
        # No command provided: show help
        parser.print_help()


if __name__ == "__main__":
    main()
