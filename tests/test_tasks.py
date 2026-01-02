"""Comprehensive unit tests for all Phase I features.

This test suite covers all CRUD operations with edge cases:
- Add Task: 7 test cases
- View Tasks: 7 test cases
- Update Task: 11 test cases
- Toggle Status: 9 test cases
- Delete Task: 7 test cases
- Integration: 4 test cases

Total: 45+ test cases
"""

import pytest
from src.storage import (
    add_task,
    get_all_tasks,
    update_task,
    toggle_task_status,
    delete_task
)
from src.cli import display_tasks


# ============================================================================
# ADD TASK TESTS (7 test cases)
# ============================================================================

def test_add_task_title_only():
    """TC1: Add task with title only."""
    # Arrange
    title = "Buy groceries"

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Buy groceries"
    assert result["task"]["description"] == ""
    assert result["task"]["status"] == "incomplete"
    assert result["task"]["id"] == 1
    print("✓ PASS: Add task with title only")


def test_add_task_with_description():
    """TC2: Add task with title and description."""
    # Arrange
    title = "Buy groceries"
    description = "Milk, eggs, bread"

    # Act
    result = add_task(title, description)

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Buy groceries"
    assert result["task"]["description"] == "Milk, eggs, bread"
    assert result["task"]["status"] == "incomplete"
    print("✓ PASS: Add task with title and description")


def test_add_task_reject_empty_title():
    """TC3: Reject empty title."""
    # Arrange
    title = ""

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is False
    assert "required" in result["error"].lower()
    print("✓ PASS: Reject empty title")


def test_add_task_reject_long_title():
    """TC4: Reject title > 100 characters."""
    # Arrange
    title = "A" * 101

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is False
    assert "100" in result["error"]
    print("✓ PASS: Reject title > 100 characters")


def test_add_task_reject_long_description():
    """TC5: Reject description > 500 characters."""
    # Arrange
    title = "Valid title"
    description = "D" * 501

    # Act
    result = add_task(title, description)

    # Assert
    assert result["success"] is False
    assert "500" in result["error"]
    print("✓ PASS: Reject description > 500 characters")


def test_add_task_unique_ids():
    """TC6: Unique ID generation (sequential)."""
    # Arrange & Act
    result1 = add_task("Task 1")
    result2 = add_task("Task 2")
    result3 = add_task("Task 3")

    # Assert
    assert result1["task"]["id"] == 1
    assert result2["task"]["id"] == 2
    assert result3["task"]["id"] == 3
    print("✓ PASS: Unique sequential ID generation")


def test_add_task_reject_whitespace_title():
    """TC7: Reject whitespace-only title."""
    # Arrange
    title = "   "

    # Act
    result = add_task(title)

    # Assert
    assert result["success"] is False
    assert "required" in result["error"].lower()
    print("✓ PASS: Reject whitespace-only title")


# ============================================================================
# VIEW TASKS TESTS (7 test cases)
# ============================================================================

def test_get_all_tasks_multiple():
    """TC1: Get all tasks (multiple tasks)."""
    # Arrange
    add_task("Task 1", "Description 1")
    add_task("Task 2", "Description 2")
    add_task("Task 3", "Description 3")

    # Act
    result = get_all_tasks()

    # Assert
    assert result["success"] is True
    assert result["count"] == 3
    assert len(result["tasks"]) == 3
    assert result["tasks"][0]["title"] == "Task 1"
    print("✓ PASS: Get all tasks (multiple)")


def test_get_all_tasks_empty():
    """TC2: Get all tasks (empty list)."""
    # Arrange (no tasks)

    # Act
    result = get_all_tasks()

    # Assert
    assert result["success"] is True
    assert result["count"] == 0
    assert len(result["tasks"]) == 0
    print("✓ PASS: Get all tasks (empty)")


def test_get_all_tasks_ordering():
    """TC3: Verify ordering by ID."""
    # Arrange
    add_task("Task 3")
    add_task("Task 1")
    add_task("Task 2")

    # Act
    result = get_all_tasks()

    # Assert - should be sorted by ID (1, 2, 3)
    assert result["tasks"][0]["id"] == 1
    assert result["tasks"][1]["id"] == 2
    assert result["tasks"][2]["id"] == 3
    print("✓ PASS: Verify ordering by ID")


def test_get_all_tasks_after_deletion():
    """TC4: Get all tasks after deletion."""
    # Arrange
    add_task("Task 1")
    add_task("Task 2")
    add_task("Task 3")
    delete_task(2)

    # Act
    result = get_all_tasks()

    # Assert
    assert result["count"] == 2
    assert result["tasks"][0]["id"] == 1
    assert result["tasks"][1]["id"] == 3
    print("✓ PASS: Get all tasks after deletion")


def test_display_tasks_multiple(capsys):
    """TC5: Display multiple tasks (check output)."""
    # Arrange
    tasks = [
        {"id": 1, "title": "Task 1", "description": "Desc 1", "status": "incomplete"},
        {"id": 2, "title": "Task 2", "description": "Desc 2", "status": "complete"},
    ]

    # Act
    display_tasks(tasks)
    captured = capsys.readouterr()

    # Assert
    assert "Task 1" in captured.out
    assert "Task 2" in captured.out
    assert "Total: 2 tasks" in captured.out
    print("✓ PASS: Display multiple tasks")


def test_display_tasks_empty(capsys):
    """TC6: Display empty list (check 'No tasks found')."""
    # Arrange
    tasks = []

    # Act
    display_tasks(tasks)
    captured = capsys.readouterr()

    # Assert
    assert "No tasks found" in captured.out
    print("✓ PASS: Display empty list")


def test_display_tasks_status_indicators(capsys):
    """TC7: Display task status indicators ([ ] and [✓])."""
    # Arrange
    tasks = [
        {"id": 1, "title": "Incomplete", "description": "", "status": "incomplete"},
        {"id": 2, "title": "Complete", "description": "", "status": "complete"},
    ]

    # Act
    display_tasks(tasks)
    captured = capsys.readouterr()

    # Assert
    assert "[ ]" in captured.out  # Incomplete indicator
    assert "[✓]" in captured.out  # Complete indicator
    print("✓ PASS: Display status indicators")


# ============================================================================
# UPDATE TASK TESTS (11 test cases)
# ============================================================================

def test_update_task_title_only():
    """TC1: Update title only."""
    # Arrange
    task = add_task("Original Title", "Original Description")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_title="Updated Title")

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Updated Title"
    assert result["task"]["description"] == "Original Description"
    print("✓ PASS: Update title only")


def test_update_task_description_only():
    """TC2: Update description only."""
    # Arrange
    task = add_task("Original Title", "Original Description")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_description="Updated Description")

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Original Title"
    assert result["task"]["description"] == "Updated Description"
    print("✓ PASS: Update description only")


def test_update_task_both_fields():
    """TC3: Update both fields."""
    # Arrange
    task = add_task("Original Title", "Original Description")
    task_id = task["task"]["id"]

    # Act
    result = update_task(
        task_id,
        new_title="Updated Title",
        new_description="Updated Description"
    )

    # Assert
    assert result["success"] is True
    assert result["task"]["title"] == "Updated Title"
    assert result["task"]["description"] == "Updated Description"
    print("✓ PASS: Update both fields")


def test_update_task_nonexistent():
    """TC4: Update non-existent task."""
    # Arrange (no tasks)

    # Act
    result = update_task(999, new_title="Title")

    # Assert
    assert result["success"] is False
    assert "not found" in result["error"]
    print("✓ PASS: Update non-existent task")


def test_update_task_empty_title():
    """TC5: Update with empty title."""
    # Arrange
    task = add_task("Original Title")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_title="   ")

    # Assert
    assert result["success"] is False
    assert "empty" in result["error"].lower()
    print("✓ PASS: Reject empty title update")


def test_update_task_long_title():
    """TC6: Update with title too long."""
    # Arrange
    task = add_task("Original Title")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_title="A" * 101)

    # Assert
    assert result["success"] is False
    assert "100" in result["error"]
    print("✓ PASS: Reject title > 100 characters")


def test_update_task_long_description():
    """TC7: Update with description too long."""
    # Arrange
    task = add_task("Original Title")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_description="D" * 501)

    # Assert
    assert result["success"] is False
    assert "500" in result["error"]
    print("✓ PASS: Reject description > 500 characters")


def test_update_task_no_fields():
    """TC8: Update with no fields."""
    # Arrange
    task = add_task("Original Title")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id)

    # Assert
    assert result["success"] is False
    assert "No fields" in result["error"]
    print("✓ PASS: Reject update with no fields")


def test_update_task_invalid_id():
    """TC9: Update with invalid ID."""
    # Act
    result = update_task(-1, new_title="Title")

    # Assert
    assert result["success"] is False
    assert "Invalid" in result["error"]
    print("✓ PASS: Reject invalid ID")


def test_update_task_immutable_fields():
    """TC10: Immutable fields remain unchanged."""
    # Arrange
    task = add_task("Original Title")
    task_id = task["task"]["id"]
    original_status = task["task"]["status"]
    original_created_at = task["task"]["created_at"]

    # Act
    result = update_task(task_id, new_title="Updated Title")

    # Assert
    assert result["task"]["id"] == task_id
    assert result["task"]["status"] == original_status
    assert result["task"]["created_at"] == original_created_at
    print("✓ PASS: Immutable fields unchanged")


def test_update_task_clear_description():
    """TC11: Clear description with empty string."""
    # Arrange
    task = add_task("Title", "Description")
    task_id = task["task"]["id"]

    # Act
    result = update_task(task_id, new_description="")

    # Assert
    assert result["success"] is True
    assert result["task"]["description"] == ""
    print("✓ PASS: Clear description with empty string")


# ============================================================================
# TOGGLE STATUS TESTS (9 test cases)
# ============================================================================

def test_toggle_incomplete_to_complete():
    """TC1: Toggle incomplete to complete."""
    # Arrange
    task = add_task("Task 1")
    task_id = task["task"]["id"]
    assert task["task"]["status"] == "incomplete"

    # Act
    result = toggle_task_status(task_id)

    # Assert
    assert result["success"] is True
    assert result["new_status"] == "complete"
    assert result["message"] == f"Task {task_id} marked as complete"
    print("✓ PASS: Toggle incomplete to complete")


def test_toggle_complete_to_incomplete():
    """TC2: Toggle complete to incomplete."""
    # Arrange
    task = add_task("Task 1")
    task_id = task["task"]["id"]
    toggle_task_status(task_id)  # Make it complete

    # Act
    result = toggle_task_status(task_id)  # Toggle back

    # Assert
    assert result["success"] is True
    assert result["new_status"] == "incomplete"
    print("✓ PASS: Toggle complete to incomplete")


def test_toggle_nonexistent_task():
    """TC3: Toggle non-existent task."""
    # Act
    result = toggle_task_status(999)

    # Assert
    assert result["success"] is False
    assert "not found" in result["error"]
    print("✓ PASS: Reject non-existent task toggle")


def test_toggle_invalid_id_string():
    """TC4: Toggle with invalid ID (string)."""
    # Act
    result = toggle_task_status("invalid")  # type: ignore

    # Assert
    assert result["success"] is False
    assert "Invalid" in result["error"]
    print("✓ PASS: Reject invalid ID (string)")


def test_toggle_negative_id():
    """TC5: Toggle with negative ID."""
    # Act
    result = toggle_task_status(-1)

    # Assert
    assert result["success"] is False
    assert "Invalid" in result["error"]
    print("✓ PASS: Reject negative ID")


def test_toggle_zero_id():
    """TC6: Toggle with zero ID."""
    # Act
    result = toggle_task_status(0)

    # Assert
    assert result["success"] is False
    assert "Invalid" in result["error"]
    print("✓ PASS: Reject zero ID")


def test_toggle_multiple_times():
    """TC7: Multiple toggles work correctly."""
    # Arrange
    task = add_task("Task 1")
    task_id = task["task"]["id"]

    # Act & Assert
    result1 = toggle_task_status(task_id)
    assert result1["new_status"] == "complete"

    result2 = toggle_task_status(task_id)
    assert result2["new_status"] == "incomplete"

    result3 = toggle_task_status(task_id)
    assert result3["new_status"] == "complete"

    print("✓ PASS: Multiple toggles work correctly")


def test_toggle_immutable_fields():
    """TC8: Immutable fields remain unchanged."""
    # Arrange
    task = add_task("Task 1", "Description")
    task_id = task["task"]["id"]
    original_title = task["task"]["title"]
    original_description = task["task"]["description"]

    # Act
    result = toggle_task_status(task_id)

    # Assert
    assert result["task"]["id"] == task_id
    assert result["task"]["title"] == original_title
    assert result["task"]["description"] == original_description
    print("✓ PASS: Toggle immutable fields unchanged")


def test_toggle_updates_storage():
    """TC9: Toggle updates in-memory storage."""
    # Arrange
    task = add_task("Task 1")
    task_id = task["task"]["id"]

    # Act
    toggle_task_status(task_id)
    result = get_all_tasks()

    # Assert
    assert result["tasks"][0]["status"] == "complete"
    print("✓ PASS: Toggle updates storage")


# ============================================================================
# DELETE TASK TESTS (7 test cases)
# ============================================================================

def test_delete_existing_task():
    """TC1: Delete existing task."""
    # Arrange
    task = add_task("Task to delete")
    task_id = task["task"]["id"]

    # Act
    result = delete_task(task_id)

    # Assert
    assert result["success"] is True
    assert result["message"] == f"Task {task_id} deleted successfully"

    # Verify task no longer exists
    all_tasks = get_all_tasks()
    assert all_tasks["count"] == 0
    print("✓ PASS: Delete existing task")


def test_delete_nonexistent_task():
    """TC2: Delete non-existent task."""
    # Act
    result = delete_task(999)

    # Assert
    assert result["success"] is False
    assert "not found" in result["error"]
    print("✓ PASS: Reject non-existent task deletion")


def test_delete_invalid_id_string():
    """TC3: Delete with invalid ID (string)."""
    # Act
    result = delete_task("invalid")  # type: ignore

    # Assert
    assert result["success"] is False
    assert "Invalid" in result["error"]
    print("✓ PASS: Reject invalid ID (string)")


def test_delete_negative_id():
    """TC4: Delete with negative ID."""
    # Act
    result = delete_task(-1)

    # Assert
    assert result["success"] is False
    assert "Invalid" in result["error"]
    print("✓ PASS: Reject negative ID")


def test_delete_zero_id():
    """TC5: Delete with zero ID."""
    # Act
    result = delete_task(0)

    # Assert
    assert result["success"] is False
    assert "Invalid" in result["error"]
    print("✓ PASS: Reject zero ID")


def test_delete_other_tasks_unaffected():
    """TC6: Other tasks unaffected by deletion."""
    # Arrange
    task1 = add_task("Task 1")
    task2 = add_task("Task 2")
    task3 = add_task("Task 3")

    # Act
    delete_task(task2["task"]["id"])

    # Assert
    result = get_all_tasks()
    assert result["count"] == 2
    assert result["tasks"][0]["id"] == task1["task"]["id"]
    assert result["tasks"][1]["id"] == task3["task"]["id"]
    print("✓ PASS: Other tasks unaffected")


def test_delete_task_inaccessible():
    """TC7: Deleted task inaccessible."""
    # Arrange
    task = add_task("Task to delete")
    task_id = task["task"]["id"]

    # Act
    delete_task(task_id)

    # Assert - trying to update deleted task should fail
    result = update_task(task_id, new_title="New Title")
    assert result["success"] is False
    assert "not found" in result["error"]
    print("✓ PASS: Deleted task inaccessible")


# ============================================================================
# INTEGRATION TESTS (4 test cases)
# ============================================================================

def test_integration_add_then_list():
    """Integration TC1: Add → List workflow."""
    # Arrange & Act
    add_result = add_task("Task 1", "Description 1")
    list_result = get_all_tasks()

    # Assert
    assert add_result["success"] is True
    assert list_result["count"] == 1
    assert list_result["tasks"][0]["title"] == "Task 1"
    print("✓ PASS: Add → List workflow")


def test_integration_add_update_list():
    """Integration TC2: Add → Update → List workflow."""
    # Arrange & Act
    add_result = add_task("Original Title")
    task_id = add_result["task"]["id"]
    update_result = update_task(task_id, new_title="Updated Title")
    list_result = get_all_tasks()

    # Assert
    assert update_result["success"] is True
    assert list_result["tasks"][0]["title"] == "Updated Title"
    print("✓ PASS: Add → Update → List workflow")


def test_integration_add_toggle_list():
    """Integration TC3: Add → Toggle → List workflow."""
    # Arrange & Act
    add_result = add_task("Task 1")
    task_id = add_result["task"]["id"]
    toggle_result = toggle_task_status(task_id)
    list_result = get_all_tasks()

    # Assert
    assert toggle_result["success"] is True
    assert list_result["tasks"][0]["status"] == "complete"
    print("✓ PASS: Add → Toggle → List workflow")


def test_integration_add_delete_list():
    """Integration TC4: Add → Delete → List workflow."""
    # Arrange & Act
    add_result = add_task("Task to delete")
    task_id = add_result["task"]["id"]
    delete_result = delete_task(task_id)
    list_result = get_all_tasks()

    # Assert
    assert delete_result["success"] is True
    assert list_result["count"] == 0
    print("✓ PASS: Add → Delete → List workflow")


# ============================================================================
# TEST RUNNER
# ============================================================================

if __name__ == "__main__":
    print("\n" + "=" * 70)
    print("RUNNING COMPREHENSIVE TEST SUITE - PHASE I".center(70))
    print("=" * 70 + "\n")

    # Run pytest with verbose output and coverage
    pytest.main([__file__, "-v", "--cov=src", "--cov-report=term-missing"])
