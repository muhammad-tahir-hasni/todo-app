#!/usr/bin/env python3
"""Demo script to showcase all Phase I features working together."""







from src.storage import (
    add_task,
    get_all_tasks,
    update_task,
    toggle_task_status,
    delete_task
)
from src.cli import display_tasks


def print_section(title: str) -> None:
    """Print section header."""
    print("\n" + "=" * 70)
    print(f"  {title}")
    print("=" * 70)


def main() -> None:
    """Run comprehensive demo of all features."""
    print("\n" + "=" * 70)
    print("TODO APP - PHASE I DEMO".center(70))
    print("=" * 70)

    # Feature 1: Add Task
    print_section("1. ADD TASK - Creating tasks")
    result1 = add_task("Buy groceries", "Milk, eggs, bread")
    print(f"✓ {result1['message']} (ID: {result1['task_id']})")

    result2 = add_task("Complete assignment")
    print(f"✓ {result2['message']} (ID: {result2['task_id']})")

    result3 = add_task("Call dentist", "Schedule checkup")
    print(f"✓ {result3['message']} (ID: {result3['task_id']})")

    # Feature 2: View Tasks
    print_section("2. VIEW TASKS - Displaying all tasks")
    result = get_all_tasks()
    display_tasks(result["tasks"])

    # Feature 3: Update Task
    print_section("3. UPDATE TASK - Modifying task details")
    result = update_task(1, new_title="Buy groceries and snacks")
    print(f"✓ {result['message']}")
    print(f"  New title: {result['task']['title']}")

    # Feature 4: Toggle Status
    print_section("4. TOGGLE STATUS - Marking tasks complete")
    result = toggle_task_status(2)
    print(f"✓ {result['message']}")

    result = toggle_task_status(3)
    print(f"✓ {result['message']}")

    # View updated tasks
    print_section("Updated Task List")
    result = get_all_tasks()
    display_tasks(result["tasks"])

    # Feature 5: Delete Task
    print_section("5. DELETE TASK - Removing task")
    result = delete_task(2)
    print(f"✓ {result['message']}")

    # View final task list
    print_section("Final Task List")
    result = get_all_tasks()
    display_tasks(result["tasks"])

    # Edge cases demo
    print_section("EDGE CASE DEMOS")

    # Try to add task with empty title
    print("\nTrying to add task with empty title:")
    result = add_task("")
    print(f"✗ Error (expected): {result['error']}")

    # Try to delete non-existent task
    print("\nTrying to delete non-existent task (ID 999):")
    result = delete_task(999)
    print(f"✗ Error (expected): {result['error']}")

    # Try to update with title too long
    print("\nTrying to update with title > 100 characters:")
    result = update_task(1, new_title="A" * 101)
    print(f"✗ Error (expected): {result['error']}")

    print("\n" + "=" * 70)
    print("DEMO COMPLETE - All features working!".center(70))
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()
