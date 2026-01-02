---
id: 0002
title: Basic CRUD Specifications Creation
stage: spec
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: basic-crud
branch: main
user: muhammad-tahir-hasni
command: /sp.specify
labels: ["spec", "crud", "phase-1", "add-task", "delete-task", "update-task", "view-tasks", "toggle-status"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - /sp.specifications/add_task.md
  - /sp.specifications/delete_task.md
  - /sp.specifications/update_task.md
  - /sp.specifications/view_tasks.md
  - /sp.specifications/toggle_status.md
tests:
  - N/A (specification phase)
---

## Prompt

User requested creation of 5 Spec-Kit Plus specifications for basic CRUD operations via `/sp.specify`:

"/sp.specify
Add Task
Create a Spec-Kit Plus specification for 'Add Task':
- Input: title (required, max 100), description (optional, max 500)
- Output: store task in-memory with unique ID, status=incomplete
- Constraints: handle empty title, maintain max lengths
- Dependencies: Backend-Agent, QA-Agent
- Execution: Claude Code generates Python function
- Validation: test empty title, valid storage, unique ID generation
- Output file: /sp.specifications/add_task.md

Delete Task
Create a Spec-Kit Plus specification for 'Delete Task':
- Input: task ID (required)
- Output: remove task from in-memory storage
- Constraints: validate ID, handle non-existent task gracefully
- Dependencies: Backend-Agent, QA-Agent
- Execution: Claude Code generates Python function
- Validation: test invalid ID, deletion success
- Output file: /sp.specifications/delete_task.md

Update Task
Create a Spec-Kit Plus specification for 'Update Task':
- Input: task ID (required), new title (optional), new description (optional)
- Output: update task in-memory
- Constraints: validate ID, max length title=100, description=500
- Dependencies: Backend-Agent, QA-Agent
- Execution: Claude Code generates Python function
- Validation: test invalid ID, empty update, correct modification
- Output file: /sp.specifications/update_task.md

View Task List
Create a Spec-Kit Plus specification for 'View Task List':
- Input: None
- Output: display all tasks with ID, Title, Description, Status
- Constraints: clear formatting, handle empty task list
- Dependencies: Backend-Agent, UI-Agent, QA-Agent
- Execution: Claude Code generates Python function
- Validation: empty list handling, proper display
- Output file: /sp.specifications/view_tasks.md

Toggle Task Status
Create a Spec-Kit Plus specification for 'Toggle Task Status':
- Input: task ID (required)
- Output: toggle task status (complete ↔ incomplete)
- Constraints: validate ID
- Dependencies: Backend-Agent, QA-Agent
- Execution: Claude Code generates Python function
- Validation: invalid ID handling, status toggling
- Output file: /sp.specifications/toggle_status.md"

## Response snapshot

Successfully created 5 comprehensive Spec-Kit Plus specifications for basic CRUD operations:

**1. Add Task (spec-001, add_task.md):**
- User stories: Add task with title and optional description
- 5 Acceptance Criteria:
  - AC1: Valid task creation (title 1-100 chars, description ≤500 chars, unique ID, status=incomplete)
  - AC2: Title length validation (reject >100 chars)
  - AC3: Empty title validation (reject empty/whitespace)
  - AC4: Description length validation (reject >500 chars)
  - AC5: Unique ID generation (sequential: 1, 2, 3...)
- Input: title (str, required, 1-100 chars), description (str, optional, ≤500 chars)
- Output: Success response with task object or error response
- Constraints: In-memory storage, sequential IDs, no persistence
- 7 Test cases: valid creation, empty title, title too long, description too long, whitespace title, unique IDs
- Implementation: `add_task(title: str, description: str = "") -> dict` in `/src/storage.py`
- Definition of Done: Function implemented, tests pass, coverage ≥80%, PEP 8, type hints, docstrings

**2. Delete Task (spec-002, delete_task.md):**
- User stories: Delete task by ID
- 4 Acceptance Criteria:
  - AC1: Successful deletion (remove from storage, return success)
  - AC2: Invalid ID handling (non-existent task, return error)
  - AC3: Invalid ID type handling (string/negative/zero, return error)
  - AC4: Deletion confirmation (task no longer retrievable, others unaffected)
- Input: task_id (int, required, positive)
- Output: Success response or error response
- Constraints: In-memory storage, fail gracefully, not idempotent
- 7 Test cases: delete existing, delete non-existent, invalid ID types, verify others unaffected, verify inaccessibility
- Implementation: `delete_task(task_id: int) -> dict` in `/src/storage.py`
- Edge cases: Delete same task twice, delete while iterating, delete all tasks

**3. Update Task (spec-003, update_task.md):**
- User stories: Update task title and/or description
- 8 Acceptance Criteria:
  - AC1: Update title only
  - AC2: Update description only
  - AC3: Update both title and description
  - AC4: Invalid task ID handling
  - AC5: Title length validation (≤100 chars)
  - AC6: Description length validation (≤500 chars)
  - AC7: Empty title validation (reject empty/whitespace)
  - AC8: No-op update (no fields provided, return error)
- Input: task_id (int, required), new_title (str | None), new_description (str | None)
- Output: Success response with updated task or error response
- Constraints: At least one field required, immutable fields (ID, status, created_at)
- 11 Test cases: update title, description, both, non-existent, empty title, too long, no fields, invalid ID, immutable fields, clear description
- Implementation: `update_task(task_id: int, new_title: str | None = None, new_description: str | None = None) -> dict` in `/src/storage.py`

**4. View Task List (spec-004, view_tasks.md):**
- User stories: View all tasks in formatted list
- 5 Acceptance Criteria:
  - AC1: Display all tasks (ID, Title, Description, Status, ordered by ID)
  - AC2: Handle empty task list ("No tasks found")
  - AC3: Display status clearly ([ ] for incomplete, [✓] for complete)
  - AC4: Handle long titles/descriptions (wrap/truncate)
  - AC5: Consistent formatting (aligned columns, separators)
- Input: None
- Output: Success response with count and task list
- Constraints: In-memory storage, ordered by ID, no pagination
- Backend: `get_all_tasks() -> dict` in `/src/storage.py`
- UI: `display_tasks(tasks: list[dict]) -> None` in `/src/cli.py`
- 7 Test cases: multiple tasks, empty list, ordering, after deletion, display formatting, status indicators
- CLI output format: ASCII table with headers, rows, footer (total count, complete/incomplete count)

**5. Toggle Task Status (spec-005, toggle_status.md):**
- User stories: Mark tasks as complete or incomplete
- 6 Acceptance Criteria:
  - AC1: Toggle incomplete to complete
  - AC2: Toggle complete to incomplete
  - AC3: Invalid task ID handling
  - AC4: Invalid ID type handling
  - AC5: Multiple toggles (incomplete → complete → incomplete)
  - AC6: Immutable fields (only status changes)
- Input: task_id (int, required, positive)
- Output: Success response with new status or error response
- Constraints: Only "incomplete" or "complete" values, atomic toggle
- 9 Test cases: toggle incomplete→complete, complete→incomplete, non-existent, invalid types, multiple toggles, immutable fields, storage update
- Implementation: `toggle_task_status(task_id: int) -> dict` in `/src/storage.py`

**Common Patterns Across All Specs:**
- Comprehensive acceptance criteria (4-8 ACs per spec)
- Input/output specifications with success and error responses
- Explicit constraints and non-goals
- Agent responsibilities (Backend-Agent, QA-Agent, UI-Agent)
- Detailed test cases (7-11 TCs per spec) with AAA pattern
- Implementation notes with function signatures and logic
- Definition of Done checklist (≥80% coverage, PEP 8, type hints, docstrings)
- Risk analysis with mitigations
- Edge cases identified
- Next steps (approval → implementation → testing → validation)

**Quality Standards Applied:**
- All specs follow Spec-Kit Plus format
- Clear user stories ("As a... I want to... So that...")
- Testable acceptance criteria (Given-When-Then)
- Explicit constraints (title max 100, description max 500, in-memory storage)
- Type hints in function signatures (Python 3.11+ syntax)
- Error handling (no exceptions, return error dicts)
- Separation of concerns (Backend vs UI responsibilities)
- Non-goals clearly stated (defer to Phase II/III features)

## Outcome

- ✅ Impact: Created 5 comprehensive Spec-Kit Plus specifications defining all basic CRUD operations (Add, Delete, Update, View, Toggle) for Phase I CLI In-Memory Todo App
- 🧪 Tests: N/A (specification phase, tests defined in specs)
- 📁 Files: 5 specification files created in `/sp.specifications/` (add_task.md, delete_task.md, update_task.md, view_tasks.md, toggle_status.md)
- 🔁 Next prompts: User approval of specifications, then generate master plan (`/sp.plan`), break down into tasks (`/sp.tasks`), implement features (`/sp.implement`)
- 🧠 Reflection: This specification phase establishes clear, testable requirements for all 5 basic CRUD operations. Each spec follows Spec-Kit Plus format with comprehensive acceptance criteria, input/output specifications, constraints, test cases, and implementation notes. The specs enforce quality standards (≥80% coverage, PEP 8, type hints, docstrings) and establish clear agent responsibilities (Backend-Agent for storage/logic, UI-Agent for CLI formatting, QA-Agent for testing). The specs defer advanced features to Phase II/III (pagination, filtering, persistence, undo, audit logs) maintaining focus on MVP. The separation of `get_all_tasks()` (backend) and `display_tasks()` (UI) demonstrates clean architecture. All specs include error handling without exceptions, validation of inputs, and edge cases. This comprehensive specification set provides clear guidance for implementation and testing.

## Evaluation notes (flywheel)

- Failure modes observed: None - all 5 specifications created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (specification work)
- Prompt variant (if applicable): N/A (first basic CRUD specification set)
- Next experiment (smallest change to try): User review and approval of specifications, then proceed to `/sp.plan` to create master plan (Step 2 of 5-step workflow), define architecture (data structures, function signatures, dependencies, file organization), generate tasks (`/sp.tasks`), and begin implementation (`/sp.implement`)
