#!/usr/bin/env python3
"""
Interactive CLI Testing Script for Todo App
Run this to manually test all features with persistent state.
"""

from src.storage import (
    add_task,
    get_all_tasks,
    update_task,
    toggle_task_status,
    delete_task
)
from src.cli import display_tasks


def show_menu():
    """Display main menu."""
    print("\n" + "=" * 70)
    print("TODO APP - INTERACTIVE TESTING".center(70))
    print("=" * 70)
    print("\n[1] Add a task")
    print("[2] List all tasks")
    print("[3] Update a task")
    print("[4] Toggle task status (mark complete/incomplete)")
    print("[5] Delete a task")
    print("[0] Exit")
    print("\n" + "-" * 70)


def show_tasks():
    """Display all tasks."""
    result = get_all_tasks()
    print("\n" + "=" * 70)
    print("CURRENT TASK LIST".center(70))
    print("=" * 70)
    display_tasks(result["tasks"])


def add_task_interactive():
    """Add a task interactively."""
    print("\n--- ADD TASK ---")
    title = input("Enter task title: ").strip()
    description = input("Enter description (optional, press Enter to skip): ").strip()

    result = add_task(title, description)

    if result["success"]:
        print(f"\n✓ {result['message']} (ID: {result['task_id']})")
        print(f"  Title: {result['task']['title']}")
        print(f"  Description: {result['task']['description']}")
        print(f"  Status: {result['task']['status']}")
    else:
        print(f"\n✗ Error: {result['error']}")

    # Show updated list
    show_tasks()


def update_task_interactive():
    """Update a task interactively."""
    print("\n--- UPDATE TASK ---")

    # Show current tasks first
    result = get_all_tasks()
    if result["count"] == 0:
        print("\n✗ No tasks available to update.")
        return

    display_tasks(result["tasks"])

    try:
        task_id = int(input("\nEnter task ID to update: "))
    except ValueError:
        print("✗ Error: Please enter a valid number")
        return

    print("\nWhat would you like to update?")
    print("[1] Title only")
    print("[2] Description only")
    print("[3] Both title and description")

    choice = input("Enter choice (1-3): ").strip()

    new_title = None
    new_description = None

    if choice in ["1", "3"]:
        new_title = input("Enter new title: ").strip()

    if choice in ["2", "3"]:
        new_description = input("Enter new description: ").strip()

    result = update_task(task_id, new_title=new_title, new_description=new_description)

    if result["success"]:
        print(f"\n✓ {result['message']}")
        print(f"  Updated Title: {result['task']['title']}")
        print(f"  Updated Description: {result['task']['description']}")
    else:
        print(f"\n✗ Error: {result['error']}")

    # Show updated list
    show_tasks()


def toggle_status_interactive():
    """Toggle task status interactively."""
    print("\n--- TOGGLE TASK STATUS ---")

    # Show current tasks first
    result = get_all_tasks()
    if result["count"] == 0:
        print("\n✗ No tasks available to toggle.")
        return

    display_tasks(result["tasks"])

    try:
        task_id = int(input("\nEnter task ID to toggle: "))
    except ValueError:
        print("✗ Error: Please enter a valid number")
        return

    result = toggle_task_status(task_id)

    if result["success"]:
        print(f"\n✓ {result['message']}")
        print(f"  New Status: {result['new_status']}")
    else:
        print(f"\n✗ Error: {result['error']}")

    # Show updated list
    show_tasks()


def delete_task_interactive():
    """Delete a task interactively."""
    print("\n--- DELETE TASK ---")

    # Show current tasks first
    result = get_all_tasks()
    if result["count"] == 0:
        print("\n✗ No tasks available to delete.")
        return

    display_tasks(result["tasks"])

    try:
        task_id = int(input("\nEnter task ID to delete: "))
    except ValueError:
        print("✗ Error: Please enter a valid number")
        return

    # Confirm deletion
    confirm = input(f"Are you sure you want to delete task {task_id}? (y/n): ").lower()

    if confirm != 'y':
        print("✗ Deletion cancelled.")
        return

    result = delete_task(task_id)

    if result["success"]:
        print(f"\n✓ {result['message']}")
    else:
        print(f"\n✗ Error: {result['error']}")

    # Show updated list
    show_tasks()


def main():
    """Main interactive loop."""
    print("\n" + "=" * 70)
    print("WELCOME TO TODO APP TESTING".center(70))
    print("=" * 70)
    print("\nThis interactive script lets you test all features with persistent state.")
    print("State is maintained until you exit the program.")

    while True:
        show_menu()
        choice = input("Enter your choice (0-5): ").strip()

        if choice == "1":
            add_task_interactive()

        elif choice == "2":
            show_tasks()

        elif choice == "3":
            update_task_interactive()

        elif choice == "4":
            toggle_status_interactive()

        elif choice == "5":
            delete_task_interactive()

        elif choice == "0":
            print("\n" + "=" * 70)
            print("Thank you for testing!".center(70))
            print("=" * 70 + "\n")
            break

        else:
            print("\n✗ Invalid choice. Please enter a number between 0 and 5.")

        input("\nPress Enter to continue...")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\n\n" + "=" * 70)
        print("Testing interrupted. Goodbye!".center(70))
        print("=" * 70 + "\n")
    except Exception as e:
        print(f"\n✗ An error occurred: {e}")
        print("Please report this issue if it persists.\n")
