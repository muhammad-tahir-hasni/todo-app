# Manual Testing Guide - Todo App

This guide shows you how to manually test your todo-app entirely from the terminal.

---

## Quick Start

### Option 1: Interactive Testing Script (Recommended)

Run the interactive testing script that keeps state persistent:

```bash
# Make sure you're in the project directory
cd /Users/apple/Desktop/todo-app

# Activate virtual environment
source venv/bin/activate

# Run the interactive testing script
python3 test_cli.py
```

This will give you a menu-driven interface where you can:
- Add tasks
- List tasks
- Update tasks
- Toggle task status
- Delete tasks
- **State persists** throughout your testing session

---

## Interactive Testing Walkthrough

When you run `python3 test_cli.py`, you'll see:

```
======================================================================
                   TODO APP - INTERACTIVE TESTING
======================================================================

[1] Add a task
[2] List all tasks
[3] Update a task
[4] Toggle task status (mark complete/incomplete)
[5] Delete a task
[0] Exit
```

### Step-by-Step Test Scenario

#### 1. Add Your First Task
- Select: `1`
- Enter title: `Buy groceries`
- Enter description: `Milk, eggs, bread`
- ✓ Task added successfully (ID: 1)
- You'll see the updated task list automatically

#### 2. Add More Tasks
- Select: `1`
- Enter title: `Complete assignment`
- Enter description: _(press Enter to skip)_
- ✓ Task added successfully (ID: 2)

- Select: `1`
- Enter title: `Call dentist`
- Enter description: `Schedule checkup`
- ✓ Task added successfully (ID: 3)

#### 3. List All Tasks
- Select: `2`
- You'll see a formatted table:
```
======================================================================
                              TODO LIST
======================================================================
ID   | Status | Title                     | Description
----------------------------------------------------------------------
1    | [ ]    | Buy groceries             | Milk, eggs, bread
2    | [ ]    | Complete assignment       |
3    | [ ]    | Call dentist              | Schedule checkup
----------------------------------------------------------------------
Total: 3 tasks (0 complete, 3 incomplete)
```

#### 4. Update a Task
- Select: `3`
- Enter task ID: `1`
- Choose what to update: `1` (Title only)
- Enter new title: `Buy groceries and snacks`
- ✓ Task updated successfully
- You'll see the updated list

#### 5. Mark Task as Complete
- Select: `4`
- Enter task ID: `2`
- ✓ Task marked as complete
- You'll see `[✓]` next to task 2

#### 6. Toggle Back to Incomplete
- Select: `4`
- Enter task ID: `2`
- ✓ Task marked as incomplete
- You'll see `[ ]` next to task 2 again

#### 7. Delete a Task
- Select: `5`
- Enter task ID: `2`
- Confirm: `y`
- ✓ Task deleted successfully
- Task 2 is removed from the list

#### 8. Exit
- Select: `0`
- Testing complete!

---

## Option 2: Individual Commands (One-Shot Testing)

If you want to test individual commands separately:

### 1. Activate Virtual Environment
```bash
cd /Users/apple/Desktop/todo-app
source venv/bin/activate
```

### 2. Test Each Command

**Add a task:**
```bash
python3 -m src.main add "Buy groceries" --description "Milk, eggs, bread"
# Output: ✓ Task added successfully (ID: 1)
```

**List tasks:**
```bash
python3 -m src.main list
# Note: Will show "No tasks found" because each command runs independently
```

**Update a task:**
```bash
python3 -m src.main update 1 --title "New title"
# Output: ✓ Task 1 updated successfully
```

**Toggle task status:**
```bash
python3 -m src.main toggle 1
# Output: ✓ Task 1 marked as complete
```

**Delete a task:**
```bash
python3 -m src.main delete 1
# Output: ✓ Task 1 deleted successfully
```

⚠️ **Important:** These commands run independently, so state doesn't persist between commands.

---

## Option 3: Python Interactive Session

For quick testing with persistent state:

```bash
# Activate virtual environment
source venv/bin/activate

# Start Python
python3
```

Then copy and paste this test script:

```python
from src.storage import add_task, get_all_tasks, update_task, toggle_task_status, delete_task
from src.cli import display_tasks

print("=== Testing Todo App ===\n")

# 1. Add tasks
print("1. Adding tasks...")
add_task("Buy groceries", "Milk, eggs, bread")
add_task("Complete assignment")
add_task("Call dentist", "Schedule checkup")

# 2. List tasks
print("\n2. Current task list:")
result = get_all_tasks()
display_tasks(result["tasks"])

# 3. Update a task
print("\n3. Updating task 1...")
update_task(1, new_title="Buy groceries and snacks")

# 4. Toggle task status
print("\n4. Marking task 2 as complete...")
toggle_task_status(2)

# 5. List updated tasks
print("\n5. Updated task list:")
result = get_all_tasks()
display_tasks(result["tasks"])

# 6. Delete a task
print("\n6. Deleting task 2...")
delete_task(2)

# 7. Final task list
print("\n7. Final task list:")
result = get_all_tasks()
display_tasks(result["tasks"])

print("\n=== Testing Complete ===")
```

---

## Option 4: Automated Demo

Run the pre-built demo script:

```bash
source venv/bin/activate
python3 demo.py
```

This runs a comprehensive demo showing all features with edge cases.

---

## Testing Edge Cases

Test validation and error handling:

### Using Interactive Script (test_cli.py):
1. Run `python3 test_cli.py`
2. Try adding task with empty title (should fail)
3. Try adding task with 101-character title (should fail)
4. Try updating non-existent task ID (should fail)
5. Try deleting non-existent task ID (should fail)

### Using Python Session:
```python
from src.storage import add_task, delete_task, update_task

# Test empty title
result = add_task("")
print(result)  # Should show: {'success': False, 'error': 'Title is required'}

# Test title too long
result = add_task("A" * 101)
print(result)  # Should show: {'success': False, 'error': 'Title must be 100 characters or less'}

# Test invalid ID
result = delete_task(999)
print(result)  # Should show: {'success': False, 'error': 'Task with ID 999 not found'}
```

---

## Expected Output Examples

### Successful Add:
```
✓ Task added successfully (ID: 1)
  Title: Buy groceries
  Description: Milk, eggs, bread
  Status: incomplete
```

### Task List Display:
```
======================================================================
                              TODO LIST
======================================================================
ID   | Status | Title                     | Description
----------------------------------------------------------------------
1    | [ ]    | Buy groceries             | Milk, eggs, bread
2    | [✓]    | Complete assignment       |
----------------------------------------------------------------------
Total: 2 tasks (1 complete, 1 incomplete)
```

### Successful Update:
```
✓ Task 1 updated successfully
  Updated Title: Buy groceries and snacks
  Updated Description: Milk, eggs, bread
```

### Successful Toggle:
```
✓ Task 1 marked as complete
  New Status: complete
```

### Successful Delete:
```
✓ Task 1 deleted successfully
```

### Error Example:
```
✗ Error: Title is required
✗ Error: Task with ID 999 not found
✗ Error: Title must be 100 characters or less
```

---

## Troubleshooting

### "ModuleNotFoundError: No module named 'src'"
**Solution:** Make sure you're running from the project root directory and virtual environment is activated:
```bash
cd /Users/apple/Desktop/todo-app
source venv/bin/activate
```

### Virtual environment not found
**Solution:** Create it again:
```bash
python3 -m venv venv
source venv/bin/activate
pip install -e ".[dev]"
```

### Permission denied for test_cli.py
**Solution:** Make it executable:
```bash
chmod +x test_cli.py
```

---

## Quick Reference

| Task | Command |
|------|---------|
| **Interactive Testing** | `python3 test_cli.py` |
| **Full Demo** | `python3 demo.py` |
| **Run Tests** | `pytest tests/ -v` |
| **Coverage Report** | `pytest tests/ --cov=src --cov-report=term-missing` |
| **Check Code Quality** | `flake8 src/ tests/` |

---

## Summary

**Best for Manual Testing:** `python3 test_cli.py`
- ✅ Interactive menu
- ✅ Persistent state
- ✅ Shows results after each action
- ✅ Beginner-friendly
- ✅ Perfect for verifying all features

**Best for Quick Demo:** `python3 demo.py`
- ✅ Automated walkthrough
- ✅ Shows all features at once

**Best for Automated Testing:** `pytest tests/`
- ✅ Comprehensive test coverage
- ✅ Fast validation
- ✅ CI/CD ready

---

## What to Verify

When testing manually, check that:

- ✅ **Add Task**
  - Tasks are created with unique IDs
  - Title and description are stored correctly
  - Validation prevents empty titles and overly long inputs
  - Status defaults to "incomplete"

- ✅ **List Tasks**
  - All tasks are displayed
  - Formatting is clean and readable
  - Status indicators are correct ([ ] vs [✓])
  - Empty list shows appropriate message

- ✅ **Update Task**
  - Title can be updated independently
  - Description can be updated independently
  - Both can be updated together
  - Validation prevents invalid inputs
  - Immutable fields (ID, status, created_at) remain unchanged

- ✅ **Toggle Status**
  - Status toggles between incomplete and complete
  - Display updates correctly
  - Multiple toggles work correctly
  - Invalid IDs are rejected

- ✅ **Delete Task**
  - Tasks are completely removed
  - Other tasks remain unaffected
  - Invalid IDs are rejected
  - Deleted tasks can't be accessed

---

Ready to test! Start with: `python3 test_cli.py`
