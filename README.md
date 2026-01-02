# Todo Application - Phase I

A simple CLI-based todo application built with Python, featuring in-memory storage and full CRUD operations.

## Features

- **Add Task**: Create tasks with title and optional description
- **View Tasks**: Display all tasks in a formatted ASCII table
- **Update Task**: Modify task title and/or description
- **Toggle Status**: Mark tasks as complete/incomplete
- **Delete Task**: Remove tasks from the list

## Installation

1. Clone the repository:
```bash
cd /Users/apple/Desktop/todo-app
```

2. Create and activate virtual environment:
```bash
python3 -m venv venv
source venv/bin/activate  # On macOS/Linux
# or
venv\Scripts\activate  # On Windows
```

3. Install development dependencies:
```bash
pip install -e ".[dev]"
```

## Usage

### Add a task
```bash
python src/main.py add "Buy groceries" --description "Milk, eggs, bread"
```

### List all tasks
```bash
python src/main.py list
```

### Update a task
```bash
python src/main.py update 1 --title "Buy groceries and snacks"
```

### Toggle task status
```bash
python src/main.py toggle 1
```

### Delete a task
```bash
python src/main.py delete 1
```

## Testing

Run all tests with coverage:
```bash
pytest tests/ -v --cov=src --cov-report=term-missing
```

Run specific test file:
```bash
pytest tests/test_tasks.py -v
```

Check code quality:
```bash
flake8 src/ tests/
mypy src/
```

## Project Structure

```
todo-app/
├── src/
│   ├── __init__.py
│   ├── models.py       # Task dataclass
│   ├── storage.py      # CRUD operations
│   ├── cli.py          # Display formatting
│   └── main.py         # CLI entry point
├── tests/
│   ├── __init__.py
│   ├── conftest.py     # pytest fixtures
│   └── test_tasks.py   # comprehensive test suite (45+ tests)
├── sp.implement/       # Standalone implementations
│   ├── add_task.py
│   ├── delete_task.py
│   ├── update_task.py
│   ├── view_tasks.py
│   └── toggle_status.py
├── pyproject.toml      # Project configuration
├── setup.cfg           # Tool configurations
└── README.md
```

## Quality Standards

- **Test Coverage**: ≥80% (target: 95%)
- **Linting**: 0 flake8 errors
- **Type Hints**: All functions
- **Docstrings**: Google-style for all public functions
- **Max Function Length**: 50 lines
- **Max File Length**: 500 lines

## Architecture

- **Storage**: In-memory Python list with sequential ID generation
- **Data Model**: Task dataclass with fields: id, title, description, status, created_at
- **Error Handling**: Functions return dicts with success/error status (no exceptions to caller)
- **CLI**: argparse-based command routing with user-friendly messages

## Phase I Scope

This is Phase I of a multi-phase development:
- ✅ Basic CRUD operations (Add, View, Update, Toggle, Delete)
- ✅ In-memory storage
- ✅ CLI interface
- ⏳ Phase II: Priorities, tags, search/filter, sort
- ⏳ Phase III: Persistence, recurring tasks, reminders
- ⏳ Phase IV: Cloud-native, REST API, advanced features

## License

MIT License
