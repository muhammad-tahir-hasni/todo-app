---
name: Feature-Generator-Skill
description: |
  Define reusable patterns for generating Todo app features (tasks, lists, reminders, subtasks,
  labels, tags, recurring tasks). Use this skill when building new Todo features or enhancing
  existing ones to ensure consistency across frontend UI, backend APIs, database schema, analytics
  tracking, and notifications. Provides complete feature blueprints from data model to user
  experience, ensuring all features integrate seamlessly with the Todo app ecosystem.
---

# Feature-Generator-Skill

## Purpose

This skill defines comprehensive patterns and best practices for generating Todo application features. It ensures that every feature (tasks, lists, reminders, subtasks, labels, recurring tasks) follows consistent patterns across all layers: database schema, backend APIs, frontend UI, analytics tracking, and notifications.

## When to Use This Skill

**Triggers:**
- Creating new Todo app features (e.g., "Add subtasks", "Add recurring tasks", "Add labels")
- Enhancing existing features (e.g., "Add due dates to tasks", "Add priorities to lists")
- Refactoring features for consistency (e.g., "Standardize task completion across all views")
- Ensuring feature integration (e.g., "Tasks should trigger analytics and notifications")
- Maintaining feature quality (e.g., "All features must support undo/redo")

**Examples:**
- "Add task dependencies" → Database schema, Backend API, Frontend UI, Analytics events, Tests
- "Implement smart lists" → Dynamic filtering, Real-time updates, Performance optimization
- "Add location-based reminders" → Geolocation API, Background workers, Push notifications

## Core Principles

### 1. Feature Completeness
Every feature must address all layers of the stack.

**Complete Feature Checklist:**
```yaml
Feature: [Feature Name]
Layers:
  ✅ Database Schema: Tables, columns, indexes, constraints
  ✅ Backend API: Endpoints, validation, business logic, error handling
  ✅ Frontend UI: Components, state management, user interactions
  ✅ Analytics: Event tracking, metrics, user behavior
  ✅ Notifications: Email, push, in-app notifications
  ✅ Testing: Unit, integration, E2E tests
  ✅ Documentation: API docs, user guides
```

**Example: "Add task priority"**
```yaml
Database:
  - Add 'priority' column to todos table (enum: low, medium, high, urgent)
  - Add index on (user_id, priority) for filtering

Backend:
  - Update TodoCreate/TodoUpdate schemas (priority field)
  - Add GET /api/todos?priority=high endpoint
  - Add priority validation (only allowed values)

Frontend:
  - PriorityPicker component (dropdown with colors)
  - Priority badge in TodoItem (red=urgent, orange=high, yellow=medium, gray=low)
  - Priority filter in TodoList sidebar

Analytics:
  - Event: task_created (property: priority)
  - Event: task_priority_changed (properties: old_priority, new_priority)
  - Metric: Tasks by priority distribution

Notifications:
  - Email: Daily digest includes urgent tasks at top
  - Push: Reminder for urgent tasks 1 hour before due date

Testing:
  - Unit: Priority validation works
  - Integration: Filtering by priority returns correct tasks
  - E2E: User can create task with priority, filter by priority
```

### 2. Consistency Over Customization
Features should follow established patterns unless there's a strong reason to deviate.

**Consistent Patterns:**
- All entities have: `id`, `user_id`, `created_at`, `updated_at`
- All create endpoints: `POST /api/{resource}` with `{resource}Create` schema
- All update endpoints: `PUT /api/{resource}/{id}` with `{resource}Update` schema
- All list endpoints: `GET /api/{resource}` with pagination (`?page=1&limit=20`)
- All delete endpoints: `DELETE /api/{resource}/{id}` with soft delete (archive)
- All frontend forms: React Hook Form + Zod validation
- All analytics events: `{object}_{action}` naming (e.g., `task_created`, `list_updated`)

### 3. Progressive Enhancement
Start with core functionality, then add enhancements.

**Enhancement Layers:**
1. **MVP (Minimum Viable Product)**: Core feature works end-to-end
2. **Refinement**: UX improvements, error handling, edge cases
3. **Optimization**: Performance, caching, lazy loading
4. **Advanced**: Real-time updates, offline support, AI features

**Example: Task creation progression**
```
MVP:
  - User can create task with title only
  - Task appears in list immediately

Refinement:
  - Add validation (title required, max 500 chars)
  - Add error messages (network failure, validation errors)
  - Add loading states during creation

Optimization:
  - Optimistic updates (show task before server confirms)
  - Debounced autosave for draft tasks
  - Batch create multiple tasks

Advanced:
  - Real-time sync across devices
  - Offline queue (create tasks without internet)
  - AI-powered task suggestions
```

### 4. Data Integrity First
Ensure data consistency at all times.

**Integrity Principles:**
- **Ownership**: Every entity belongs to a user (enforce with foreign keys)
- **Validation**: Validate at database, backend, and frontend layers
- **Atomicity**: Use transactions for multi-step operations
- **Soft Deletes**: Archive instead of hard delete (add `deleted_at` column)
- **Audit Trail**: Track who changed what when (created_by, updated_by, version)

## Task Patterns

### Core Task Model

**Database Schema:**
```sql
CREATE TABLE todos (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(500) NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
        -- Values: 'pending', 'in_progress', 'completed', 'archived'
    priority VARCHAR(10) DEFAULT 'medium',
        -- Values: 'low', 'medium', 'high', 'urgent'
    due_date TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    archived_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    -- Indexes for performance
    INDEX idx_todos_user_id (user_id),
    INDEX idx_todos_user_status (user_id, status),
    INDEX idx_todos_user_due_date (user_id, due_date),
    INDEX idx_todos_user_priority (user_id, priority),

    -- Constraints
    CHECK (status IN ('pending', 'in_progress', 'completed', 'archived')),
    CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    CHECK (title IS NOT NULL AND LENGTH(TRIM(title)) > 0)
);
```

**Backend API:**
```python
# Pydantic Schemas
class TodoBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=500)
    description: Optional[str] = None
    priority: Literal['low', 'medium', 'high', 'urgent'] = 'medium'
    due_date: Optional[datetime] = None

class TodoCreate(TodoBase):
    pass

class TodoUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=500)
    description: Optional[str] = None
    status: Optional[Literal['pending', 'in_progress', 'completed', 'archived']] = None
    priority: Optional[Literal['low', 'medium', 'high', 'urgent']] = None
    due_date: Optional[datetime] = None

class TodoResponse(TodoBase):
    id: UUID
    user_id: UUID
    status: str
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

# Endpoints
@router.post("/", response_model=TodoResponse, status_code=201)
async def create_todo(
    todo_data: TodoCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    analytics: AnalyticsService = Depends(get_analytics),
):
    """Create a new todo"""
    todo = Todo(**todo_data.dict(), user_id=current_user.id)
    db.add(todo)
    db.commit()
    db.refresh(todo)

    # Analytics
    analytics.track('task_created', {
        'task_id': str(todo.id),
        'priority': todo.priority,
        'has_due_date': todo.due_date is not None,
    })

    return todo

@router.get("/", response_model=List[TodoResponse])
async def list_todos(
    status: Optional[str] = None,
    priority: Optional[str] = None,
    due_before: Optional[datetime] = None,
    page: int = 1,
    limit: int = 20,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List todos with optional filters"""
    query = db.query(Todo).filter(Todo.user_id == current_user.id)

    if status:
        query = query.filter(Todo.status == status)
    if priority:
        query = query.filter(Todo.priority == priority)
    if due_before:
        query = query.filter(Todo.due_date <= due_before)

    query = query.order_by(Todo.created_at.desc())
    offset = (page - 1) * limit
    todos = query.offset(offset).limit(limit).all()

    return todos

@router.put("/{todo_id}", response_model=TodoResponse)
async def update_todo(
    todo_id: UUID,
    todo_data: TodoUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Update a todo"""
    todo = db.query(Todo).filter(
        Todo.id == todo_id,
        Todo.user_id == current_user.id
    ).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    update_data = todo_data.dict(exclude_unset=True)

    # Automatic completion timestamp
    if update_data.get('status') == 'completed' and not todo.completed_at:
        update_data['completed_at'] = datetime.utcnow()

    for field, value in update_data.items():
        setattr(todo, field, value)

    todo.updated_at = datetime.utcnow()
    db.commit()
    db.refresh(todo)

    return todo

@router.delete("/{todo_id}", status_code=204)
async def delete_todo(
    todo_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Soft delete (archive) a todo"""
    todo = db.query(Todo).filter(
        Todo.id == todo_id,
        Todo.user_id == current_user.id
    ).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # Soft delete
    todo.archived_at = datetime.utcnow()
    todo.status = 'archived'
    db.commit()
```

**Frontend Components:**
```typescript
// src/types/todo.ts
export interface Todo {
  id: string;
  user_id: string;
  title: string;
  description?: string;
  status: 'pending' | 'in_progress' | 'completed' | 'archived';
  priority: 'low' | 'medium' | 'high' | 'urgent';
  due_date?: string;
  completed_at?: string;
  created_at: string;
  updated_at: string;
}

// src/components/TodoItem.tsx
export function TodoItem({ todo, onUpdate, onDelete }: TodoItemProps) {
  const handleToggleComplete = () => {
    const newStatus = todo.status === 'completed' ? 'pending' : 'completed';
    onUpdate({ ...todo, status: newStatus });
  };

  return (
    <div className="todo-item">
      <Checkbox
        checked={todo.status === 'completed'}
        onChange={handleToggleComplete}
      />
      <div className="todo-content">
        <h3 className={todo.status === 'completed' ? 'line-through' : ''}>
          {todo.title}
        </h3>
        {todo.description && <p>{todo.description}</p>}
        <div className="todo-meta">
          <PriorityBadge priority={todo.priority} />
          {todo.due_date && <DueDateBadge date={todo.due_date} />}
        </div>
      </div>
      <TodoActions todo={todo} onDelete={onDelete} />
    </div>
  );
}

// src/hooks/useTodos.ts
export function useTodos(filters?: TodoFilters) {
  return useQuery({
    queryKey: ['todos', filters],
    queryFn: () => todoApi.list(filters),
  });
}

export function useCreateTodo() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: todoApi.create,
    onSuccess: (newTodo) => {
      // Optimistic update
      queryClient.invalidateQueries({ queryKey: ['todos'] });

      // Analytics
      analytics.track('task_created', {
        task_id: newTodo.id,
        priority: newTodo.priority,
      });

      // Toast notification
      toast.success('Task created successfully');
    },
  });
}
```

### Task State Transitions

**Valid Transitions:**
```
pending → in_progress → completed
pending → completed (skip in_progress)
completed → pending (uncomplete)
any → archived (soft delete)
```

**Business Rules:**
```python
class TodoService:
    def transition_status(self, todo: Todo, new_status: str):
        """Validate and execute status transitions"""

        # Archive from any status
        if new_status == 'archived':
            todo.archived_at = datetime.utcnow()
            todo.status = 'archived'
            return

        # Completing a task
        if new_status == 'completed':
            if todo.status == 'archived':
                raise ValidationError("Cannot complete archived task")
            todo.completed_at = datetime.utcnow()
            todo.status = 'completed'

            # Trigger completion events
            self.send_completion_notification(todo)
            self.update_streak(todo.user_id)
            return

        # Uncompleting a task
        if new_status in ('pending', 'in_progress'):
            if todo.status == 'completed':
                todo.completed_at = None  # Clear completion timestamp
            todo.status = new_status
            return
```

## List/Collection Patterns

### List Types

**1. Default List (Inbox)**
```yaml
Type: System-generated
Description: Default list for all tasks without explicit list assignment
Properties:
  - Cannot be deleted
  - Cannot be renamed
  - Always visible
  - All tasks appear here unless assigned to custom list
```

**2. Custom Lists (User-Created)**
```yaml
Type: User-created
Description: User-defined lists for organizing tasks
Properties:
  - User can create unlimited lists
  - User can rename, delete, archive
  - Tasks can belong to one list at a time
  - Lists have colors/icons for visual distinction
```

**3. Smart Lists (Dynamic Filters)**
```yaml
Type: System-generated with filters
Description: Automatically filtered views based on task properties
Examples:
  - Today: due_date = today
  - Upcoming: due_date between today and 7 days from now
  - Overdue: due_date < today AND status != completed
  - High Priority: priority IN (high, urgent)
  - Completed: status = completed
  - All: no filter

Properties:
  - Read-only (cannot add tasks directly)
  - Auto-update when tasks match criteria
  - Cannot be deleted (system-defined)
```

### List Data Model

**Database Schema:**
```sql
CREATE TABLE lists (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    color VARCHAR(7) DEFAULT '#3B82F6',  -- Hex color
    icon VARCHAR(50) DEFAULT 'list',     -- Icon identifier
    is_default BOOLEAN DEFAULT FALSE,
    is_smart BOOLEAN DEFAULT FALSE,
    smart_filter JSONB,  -- For smart lists: {"status": "completed"}
    sort_order INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    INDEX idx_lists_user_id (user_id),
    UNIQUE (user_id, name)  -- Prevent duplicate list names per user
);

-- Link tasks to lists (many-to-one: task belongs to one list)
ALTER TABLE todos ADD COLUMN list_id UUID REFERENCES lists(id) ON DELETE SET NULL;
CREATE INDEX idx_todos_list_id ON todos(list_id);
```

**Smart List Implementation:**
```python
class SmartList:
    """Smart lists with dynamic filtering"""

    SMART_LISTS = {
        'today': {
            'name': 'Today',
            'icon': 'calendar-day',
            'filter': lambda: {'due_date': date.today(), 'status__ne': 'completed'}
        },
        'upcoming': {
            'name': 'Upcoming',
            'icon': 'calendar-week',
            'filter': lambda: {
                'due_date__gte': date.today(),
                'due_date__lte': date.today() + timedelta(days=7),
                'status__ne': 'completed'
            }
        },
        'overdue': {
            'name': 'Overdue',
            'icon': 'exclamation-triangle',
            'filter': lambda: {'due_date__lt': date.today(), 'status__ne': 'completed'}
        },
        'high_priority': {
            'name': 'High Priority',
            'icon': 'flag',
            'filter': lambda: {'priority__in': ['high', 'urgent'], 'status__ne': 'completed'}
        },
    }

    @classmethod
    def get_tasks(cls, smart_list_key: str, user_id: UUID, db: Session):
        """Get tasks for a smart list"""
        if smart_list_key not in cls.SMART_LISTS:
            raise ValueError(f"Unknown smart list: {smart_list_key}")

        filter_func = cls.SMART_LISTS[smart_list_key]['filter']
        filters = filter_func()

        query = db.query(Todo).filter(Todo.user_id == user_id)

        # Apply filters dynamically
        for field, value in filters.items():
            if '__ne' in field:
                field_name = field.replace('__ne', '')
                query = query.filter(getattr(Todo, field_name) != value)
            elif '__gte' in field:
                field_name = field.replace('__gte', '')
                query = query.filter(getattr(Todo, field_name) >= value)
            elif '__lte' in field:
                field_name = field.replace('__lte', '')
                query = query.filter(getattr(Todo, field_name) <= value)
            elif '__lt' in field:
                field_name = field.replace('__lt', '')
                query = query.filter(getattr(Todo, field_name) < value)
            elif '__in' in field:
                field_name = field.replace('__in', '')
                query = query.filter(getattr(Todo, field_name).in_(value))
            else:
                query = query.filter(getattr(Todo, field) == value)

        return query.all()
```

## Reminder Patterns

### Reminder Types

**1. Time-Based Reminders**
```yaml
Type: Scheduled notification at specific date/time
Use Cases:
  - "Remind me tomorrow at 9am"
  - "Remind me 1 hour before due date"
  - "Remind me every Monday at 8am" (recurring)

Implementation:
  - Store reminder_time in database
  - Background job checks every minute for due reminders
  - Send notification when current_time >= reminder_time
```

**2. Relative Reminders**
```yaml
Type: Reminder based on task due date
Use Cases:
  - "Remind me 1 day before due date"
  - "Remind me 2 hours before due date"
  - "Remind me when overdue"

Implementation:
  - Store reminder_offset (e.g., -1 day, -2 hours)
  - Calculate reminder_time = due_date + reminder_offset
  - Trigger when current_time >= reminder_time
```

**3. Location-Based Reminders** (Advanced)
```yaml
Type: Reminder when user enters/exits geofence
Use Cases:
  - "Remind me when I arrive at work"
  - "Remind me when I leave home"

Implementation:
  - Store latitude, longitude, radius
  - Mobile app tracks location in background
  - Trigger when user enters geofence
```

### Reminder Data Model

**Database Schema:**
```sql
CREATE TABLE reminders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    todo_id UUID NOT NULL REFERENCES todos(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    reminder_type VARCHAR(20) NOT NULL,
        -- Values: 'absolute', 'relative', 'location'

    -- Time-based reminders
    reminder_time TIMESTAMP WITH TIME ZONE,
    reminder_offset INTERVAL,  -- For relative: INTERVAL '-1 day'

    -- Location-based reminders (advanced)
    location_lat DECIMAL(10, 8),
    location_lng DECIMAL(11, 8),
    location_radius INTEGER,  -- Meters
    location_name VARCHAR(200),

    -- Notification channels
    notify_email BOOLEAN DEFAULT TRUE,
    notify_push BOOLEAN DEFAULT TRUE,
    notify_in_app BOOLEAN DEFAULT TRUE,

    -- Tracking
    triggered_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    INDEX idx_reminders_user_id (user_id),
    INDEX idx_reminders_todo_id (todo_id),
    INDEX idx_reminders_time (reminder_time),
    CHECK (reminder_type IN ('absolute', 'relative', 'location'))
);
```

**Background Job (Celery):**
```python
@celery_app.task
def check_due_reminders():
    """Check for due reminders and send notifications (runs every minute)"""
    now = datetime.utcnow()

    # Find reminders due in the next minute
    due_reminders = db.query(Reminder).filter(
        Reminder.is_active == True,
        Reminder.triggered_at.is_(None),
        Reminder.reminder_time <= now + timedelta(minutes=1),
        Reminder.reminder_time > now - timedelta(minutes=1),
    ).all()

    for reminder in due_reminders:
        # Get associated todo
        todo = db.query(Todo).get(reminder.todo_id)
        if not todo:
            continue

        # Send notifications
        if reminder.notify_email:
            send_reminder_email(reminder.user_id, todo)
        if reminder.notify_push:
            send_reminder_push(reminder.user_id, todo)
        if reminder.notify_in_app:
            create_in_app_notification(reminder.user_id, todo)

        # Mark as triggered
        reminder.triggered_at = now
        db.commit()

        # Analytics
        analytics.track('reminder_triggered', {
            'reminder_id': str(reminder.id),
            'todo_id': str(todo.id),
            'reminder_type': reminder.reminder_type,
        })
```

## Subtask Patterns

### Subtask Model

**Database Schema:**
```sql
-- Subtasks as child tasks with parent_id reference
ALTER TABLE todos ADD COLUMN parent_id UUID REFERENCES todos(id) ON DELETE CASCADE;
CREATE INDEX idx_todos_parent_id ON todos(parent_id);

-- Add depth limit constraint (prevent excessive nesting)
ALTER TABLE todos ADD COLUMN depth INTEGER DEFAULT 0;
ALTER TABLE todos ADD CONSTRAINT check_depth CHECK (depth <= 3);  -- Max 3 levels
```

**Backend Logic:**
```python
class TodoService:
    def create_subtask(self, parent_id: UUID, subtask_data: TodoCreate, user_id: UUID):
        """Create a subtask under a parent task"""

        # Verify parent exists and belongs to user
        parent = db.query(Todo).filter(
            Todo.id == parent_id,
            Todo.user_id == user_id
        ).first()

        if not parent:
            raise HTTPException(status_code=404, detail="Parent task not found")

        # Check depth limit
        if parent.depth >= 3:
            raise HTTPException(status_code=400, detail="Maximum nesting depth reached")

        # Create subtask
        subtask = Todo(
            **subtask_data.dict(),
            user_id=user_id,
            parent_id=parent_id,
            depth=parent.depth + 1
        )

        db.add(subtask)
        db.commit()
        db.refresh(subtask)

        return subtask

    def get_subtasks(self, parent_id: UUID, user_id: UUID):
        """Get all subtasks for a parent task"""
        return db.query(Todo).filter(
            Todo.parent_id == parent_id,
            Todo.user_id == user_id
        ).order_by(Todo.created_at).all()

    def calculate_progress(self, parent_id: UUID):
        """Calculate completion percentage based on subtasks"""
        subtasks = db.query(Todo).filter(Todo.parent_id == parent_id).all()

        if not subtasks:
            return 0

        completed = sum(1 for st in subtasks if st.status == 'completed')
        return int((completed / len(subtasks)) * 100)
```

**Frontend Component:**
```typescript
// src/components/SubtaskList.tsx
export function SubtaskList({ parentId }: SubtaskListProps) {
  const { data: subtasks } = useQuery({
    queryKey: ['subtasks', parentId],
    queryFn: () => todoApi.getSubtasks(parentId),
  });

  const progress = useMemo(() => {
    if (!subtasks || subtasks.length === 0) return 0;
    const completed = subtasks.filter(st => st.status === 'completed').length;
    return Math.round((completed / subtasks.length) * 100);
  }, [subtasks]);

  return (
    <div className="subtask-list">
      <div className="subtask-header">
        <h4>Subtasks</h4>
        <ProgressBar value={progress} />
        <span>{progress}% complete</span>
      </div>
      <ul>
        {subtasks?.map(subtask => (
          <SubtaskItem key={subtask.id} subtask={subtask} />
        ))}
      </ul>
      <AddSubtaskButton parentId={parentId} />
    </div>
  );
}
```

### Subtask Business Rules

**Completion Rules:**
```python
def complete_parent_task(parent: Todo, db: Session):
    """Business rule: Cannot complete parent if subtasks are incomplete"""
    subtasks = db.query(Todo).filter(Todo.parent_id == parent.id).all()

    if subtasks:
        incomplete = [st for st in subtasks if st.status != 'completed']
        if incomplete:
            raise ValidationError(
                f"Cannot complete task with {len(incomplete)} incomplete subtask(s). "
                "Complete all subtasks first or delete them."
            )

    parent.status = 'completed'
    parent.completed_at = datetime.utcnow()
    db.commit()

def auto_complete_parent(subtask: Todo, db: Session):
    """Business rule: Auto-complete parent when all subtasks are completed"""
    if not subtask.parent_id:
        return

    parent = db.query(Todo).get(subtask.parent_id)
    siblings = db.query(Todo).filter(Todo.parent_id == parent.id).all()

    all_completed = all(sibling.status == 'completed' for sibling in siblings)

    if all_completed and parent.status != 'completed':
        parent.status = 'completed'
        parent.completed_at = datetime.utcnow()
        db.commit()

        # Analytics
        analytics.track('parent_auto_completed', {
            'parent_id': str(parent.id),
            'subtask_count': len(siblings)
        })
```

## Label/Tag/Category Patterns

### Tagging System

**Database Schema:**
```sql
-- Tags table
CREATE TABLE tags (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    name VARCHAR(50) NOT NULL,
    color VARCHAR(7) DEFAULT '#6B7280',  -- Hex color
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    UNIQUE (user_id, name),
    INDEX idx_tags_user_id (user_id)
);

-- Many-to-many relationship: tasks can have multiple tags
CREATE TABLE todo_tags (
    todo_id UUID NOT NULL REFERENCES todos(id) ON DELETE CASCADE,
    tag_id UUID NOT NULL REFERENCES tags(id) ON DELETE CASCADE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    PRIMARY KEY (todo_id, tag_id),
    INDEX idx_todo_tags_todo_id (todo_id),
    INDEX idx_todo_tags_tag_id (tag_id)
);
```

**Backend API:**
```python
# Tag endpoints
@router.post("/tags", response_model=TagResponse)
async def create_tag(
    tag_data: TagCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Create a new tag"""
    # Check for duplicate
    existing = db.query(Tag).filter(
        Tag.user_id == current_user.id,
        Tag.name == tag_data.name
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Tag already exists")

    tag = Tag(**tag_data.dict(), user_id=current_user.id)
    db.add(tag)
    db.commit()
    db.refresh(tag)
    return tag

@router.post("/todos/{todo_id}/tags/{tag_id}")
async def add_tag_to_todo(
    todo_id: UUID,
    tag_id: UUID,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Add tag to todo"""
    # Verify ownership
    todo = db.query(Todo).filter(
        Todo.id == todo_id,
        Todo.user_id == current_user.id
    ).first()

    tag = db.query(Tag).filter(
        Tag.id == tag_id,
        Tag.user_id == current_user.id
    ).first()

    if not todo or not tag:
        raise HTTPException(status_code=404)

    # Create association (idempotent)
    assoc = TodoTag(todo_id=todo_id, tag_id=tag_id)
    db.merge(assoc)  # Insert or ignore if exists
    db.commit()

    return {"message": "Tag added"}

@router.get("/todos", response_model=List[TodoResponse])
async def list_todos_by_tags(
    tags: List[str] = Query([]),  # ?tags=work&tags=urgent
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List todos filtered by tags (AND logic)"""
    query = db.query(Todo).filter(Todo.user_id == current_user.id)

    if tags:
        for tag_name in tags:
            query = query.join(TodoTag).join(Tag).filter(Tag.name == tag_name)

    return query.all()
```

**Frontend Tag Input:**
```typescript
// src/components/TagInput.tsx
export function TagInput({ todoId, existingTags }: TagInputProps) {
  const [inputValue, setInputValue] = useState('');
  const { data: allTags } = useQuery(['tags'], tagApi.list);

  const addTagMutation = useMutation({
    mutationFn: (tagName: string) => {
      // Create tag if doesn't exist, then add to todo
      const tag = allTags?.find(t => t.name === tagName) ||
                  tagApi.create({ name: tagName });
      return todoApi.addTag(todoId, tag.id);
    },
  });

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && inputValue.trim()) {
      addTagMutation.mutate(inputValue.trim());
      setInputValue('');
    }
  };

  return (
    <div className="tag-input">
      {existingTags.map(tag => (
        <TagBadge key={tag.id} tag={tag} removable />
      ))}
      <input
        type="text"
        value={inputValue}
        onChange={(e) => setInputValue(e.target.value)}
        onKeyPress={handleKeyPress}
        placeholder="Add tag..."
        list="tag-suggestions"
      />
      <datalist id="tag-suggestions">
        {allTags?.map(tag => (
          <option key={tag.id} value={tag.name} />
        ))}
      </datalist>
    </div>
  );
}
```

### Tag Auto-Suggestions

**Smart Tag Suggestions:**
```python
class TagSuggestionService:
    """Suggest tags based on task content and user history"""

    def suggest_tags(self, task_title: str, user_id: UUID) -> List[str]:
        """Suggest tags using keyword matching and ML"""
        suggestions = []

        # 1. Keyword-based suggestions
        keywords = {
            'work': ['meeting', 'email', 'report', 'project'],
            'home': ['clean', 'laundry', 'groceries', 'repair'],
            'urgent': ['urgent', 'asap', 'important', 'critical'],
            'personal': ['birthday', 'call', 'dentist', 'doctor'],
        }

        title_lower = task_title.lower()
        for tag, keywords_list in keywords.items():
            if any(kw in title_lower for kw in keywords_list):
                suggestions.append(tag)

        # 2. Historical suggestions (frequently used tags)
        user_tags = db.query(Tag).filter(Tag.user_id == user_id).all()
        tag_usage = {tag.name: self.get_tag_usage_count(tag.id) for tag in user_tags}
        frequent_tags = sorted(tag_usage.items(), key=lambda x: x[1], reverse=True)[:5]
        suggestions.extend([tag for tag, _ in frequent_tags])

        return list(set(suggestions))  # Remove duplicates
```

## Recurring Task Patterns

### Recurrence Model

**Database Schema:**
```sql
CREATE TABLE recurrence_rules (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    todo_id UUID NOT NULL REFERENCES todos(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,

    frequency VARCHAR(20) NOT NULL,
        -- Values: 'daily', 'weekly', 'monthly', 'yearly', 'custom'
    interval INTEGER DEFAULT 1,  -- Every N days/weeks/months

    -- Weekly recurrence: days of week (0=Monday, 6=Sunday)
    days_of_week INTEGER[],  -- e.g., [0, 2, 4] = Mon, Wed, Fri

    -- Monthly recurrence
    day_of_month INTEGER,    -- e.g., 15 = 15th of each month

    -- End conditions
    end_date DATE,
    end_after_occurrences INTEGER,

    -- Tracking
    last_generated_date DATE,
    next_occurrence_date DATE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),

    INDEX idx_recurrence_user_id (user_id),
    INDEX idx_recurrence_next_occurrence (next_occurrence_date),
    CHECK (frequency IN ('daily', 'weekly', 'monthly', 'yearly', 'custom'))
);
```

**Recurrence Generation:**
```python
class RecurrenceService:
    """Generate recurring tasks based on recurrence rules"""

    def generate_next_occurrence(self, recurrence_rule: RecurrenceRule):
        """Generate the next occurrence of a recurring task"""

        # Check if we should continue generating
        if recurrence_rule.end_date and date.today() > recurrence_rule.end_date:
            return None  # Recurrence ended

        # Get original task (template)
        template_task = db.query(Todo).get(recurrence_rule.todo_id)

        if not template_task:
            return None

        # Calculate next occurrence date
        next_date = self.calculate_next_date(recurrence_rule)

        # Create new task instance
        new_task = Todo(
            user_id=recurrence_rule.user_id,
            title=template_task.title,
            description=template_task.description,
            priority=template_task.priority,
            list_id=template_task.list_id,
            due_date=datetime.combine(next_date, time(23, 59)),  # End of day
            status='pending',
        )

        db.add(new_task)

        # Update recurrence rule
        recurrence_rule.last_generated_date = next_date
        recurrence_rule.next_occurrence_date = self.calculate_next_date(recurrence_rule)

        db.commit()

        return new_task

    def calculate_next_date(self, rule: RecurrenceRule) -> date:
        """Calculate next occurrence date based on recurrence rule"""

        if rule.frequency == 'daily':
            return rule.last_generated_date + timedelta(days=rule.interval)

        elif rule.frequency == 'weekly':
            # Find next matching day of week
            current = rule.last_generated_date + timedelta(days=1)
            while current.weekday() not in rule.days_of_week:
                current += timedelta(days=1)
            return current

        elif rule.frequency == 'monthly':
            # Same day next month
            next_month = rule.last_generated_date.month + rule.interval
            next_year = rule.last_generated_date.year + (next_month - 1) // 12
            next_month = (next_month - 1) % 12 + 1
            day = min(rule.day_of_month, calendar.monthrange(next_year, next_month)[1])
            return date(next_year, next_month, day)

        elif rule.frequency == 'yearly':
            return date(
                rule.last_generated_date.year + rule.interval,
                rule.last_generated_date.month,
                rule.last_generated_date.day
            )

@celery_app.task
def generate_recurring_tasks():
    """Background job to generate recurring tasks (runs daily)"""
    today = date.today()

    # Find recurrence rules due for generation
    due_rules = db.query(RecurrenceRule).filter(
        RecurrenceRule.next_occurrence_date <= today
    ).all()

    service = RecurrenceService()

    for rule in due_rules:
        try:
            new_task = service.generate_next_occurrence(rule)
            if new_task:
                logger.info(f"Generated recurring task: {new_task.id}")
        except Exception as e:
            logger.error(f"Failed to generate recurring task: {e}")
```

**Frontend Recurrence Picker:**
```typescript
// src/components/RecurrencePicker.tsx
export function RecurrencePicker({ value, onChange }: RecurrencePickerProps) {
  const [frequency, setFrequency] = useState<Frequency>('daily');
  const [interval, setInterval] = useState(1);
  const [daysOfWeek, setDaysOfWeek] = useState<number[]>([]);

  return (
    <div className="recurrence-picker">
      <Select value={frequency} onChange={(e) => setFrequency(e.target.value)}>
        <option value="daily">Daily</option>
        <option value="weekly">Weekly</option>
        <option value="monthly">Monthly</option>
        <option value="yearly">Yearly</option>
      </Select>

      <label>Every</label>
      <input
        type="number"
        min="1"
        value={interval}
        onChange={(e) => setInterval(parseInt(e.target.value))}
      />
      <span>{frequency === 'daily' ? 'day(s)' : frequency.slice(0, -2) + '(s)'}</span>

      {frequency === 'weekly' && (
        <DayOfWeekPicker
          selected={daysOfWeek}
          onChange={setDaysOfWeek}
        />
      )}

      <button onClick={() => onChange({ frequency, interval, daysOfWeek })}>
        Set Recurrence
      </button>
    </div>
  );
}
```

## Integration Points

### Frontend ↔ Backend Integration

**API Client Pattern:**
```typescript
// src/api/todoApi.ts
class TodoApi {
  private baseUrl = '/api/todos';

  async list(filters?: TodoFilters): Promise<Todo[]> {
    const params = new URLSearchParams(filters as any);
    const response = await fetch(`${this.baseUrl}?${params}`);
    return response.json();
  }

  async create(data: TodoCreate): Promise<Todo> {
    const response = await fetch(this.baseUrl, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return response.json();
  }

  async update(id: string, data: TodoUpdate): Promise<Todo> {
    const response = await fetch(`${this.baseUrl}/${id}`, {
      method: 'PUT',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(data),
    });
    return response.json();
  }

  async delete(id: string): Promise<void> {
    await fetch(`${this.baseUrl}/${id}`, { method: 'DELETE' });
  }
}

export const todoApi = new TodoApi();
```

### Analytics Integration

**Track All Feature Interactions:**
```typescript
// Feature analytics events
const TodoFeatureAnalytics = {
  // Task events
  taskCreated: (task: Todo) => analytics.track('task_created', {
    task_id: task.id,
    priority: task.priority,
    has_due_date: !!task.due_date,
    has_description: !!task.description,
    list_id: task.list_id,
  }),

  taskCompleted: (task: Todo, timeToComplete: number) => analytics.track('task_completed', {
    task_id: task.id,
    priority: task.priority,
    time_to_complete_hours: timeToComplete / 3600,
  }),

  // List events
  listCreated: (list: List) => analytics.track('list_created', {
    list_id: list.id,
    is_smart: list.is_smart,
  }),

  // Tag events
  tagAdded: (todoId: string, tagName: string) => analytics.track('tag_added', {
    todo_id: todoId,
    tag_name: tagName,
  }),

  // Subtask events
  subtaskCreated: (parentId: string, depth: number) => analytics.track('subtask_created', {
    parent_id: parentId,
    depth,
  }),

  // Recurring task events
  recurringTaskSetup: (frequency: string) => analytics.track('recurring_task_setup', {
    frequency,
  }),
};
```

### Notification Integration

**Notification Triggers:**
```python
class NotificationService:
    """Trigger notifications for feature events"""

    def on_task_assigned(self, task: Todo, assigned_to: User):
        """Send notification when task is assigned"""
        self.send_email(
            to=assigned_to.email,
            subject=f"New task assigned: {task.title}",
            template='task_assigned',
            context={'task': task}
        )

        self.send_push(
            user_id=assigned_to.id,
            title="New Task",
            body=f"You've been assigned: {task.title}"
        )

    def on_task_overdue(self, task: Todo):
        """Send notification when task becomes overdue"""
        self.send_push(
            user_id=task.user_id,
            title="Task Overdue",
            body=f"{task.title} is overdue!"
        )

    def on_subtasks_completed(self, parent: Todo, user: User):
        """Send notification when all subtasks are completed"""
        self.send_in_app(
            user_id=user.id,
            type='achievement',
            message=f"All subtasks completed for '{parent.title}'! 🎉"
        )
```

## Common Feature Anti-Patterns

### 1. Feature Bloat (Too Many Features)

**Problem:**
Adding every possible feature without considering user needs or maintenance cost.

**Bad Example:**
```
Features:
  - Tasks with 20 fields (title, description, priority, status, due_date,
    start_date, estimated_time, actual_time, color, icon, mood, weather,
    location, energy_level, difficulty, importance, category, tags, notes, attachments)
  ← Overwhelming for users, difficult to maintain
```

**Good Example:**
```
MVP Features (Phase 1):
  - Tasks: title, description, status, due_date, priority
  - Lists: name, color
  - Tags: name, color

Enhancement Features (Phase 2):
  - Subtasks
  - Reminders
  - Recurring tasks

Advanced Features (Phase 3):
  - Time tracking
  - Attachments
  - Collaboration
```

**Rule:** Start minimal, add features based on user demand.

### 2. Inconsistent UX Patterns

**Problem:**
Different features use different interaction patterns, confusing users.

**Bad Example:**
```
Task completion: Click checkbox
List completion: Click "Mark all complete" button
Subtask completion: Swipe right gesture
← Inconsistent interaction patterns
```

**Good Example:**
```
All completions: Checkbox click
All deletions: Swipe left + confirm
All edits: Tap to open detail view
← Consistent patterns across features
```

### 3. Missing Undo/Redo

**Problem:**
Destructive actions without ability to undo.

**Bad Example:**
```
User deletes task → Task permanently deleted
User accidentally deletes list with 50 tasks → Data lost forever
```

**Good Example:**
```
User deletes task → Soft delete (archived_at set, can restore)
User accidentally deletes list → Toast: "Undo" button for 5 seconds
User confirms delete → Task archived for 30 days, then hard deleted
```

### 4. Performance Issues with Large Datasets

**Problem:**
Features work well with 10 tasks, break with 1000 tasks.

**Bad Example:**
```
Load all tasks at once: SELECT * FROM todos WHERE user_id = ?
→ Slow with 1000+ tasks, crashes browser
```

**Good Example:**
```
Pagination: SELECT * FROM todos WHERE user_id = ? LIMIT 20 OFFSET 0
Virtual scrolling: Only render visible tasks
Lazy loading: Load subtasks on demand
```

### 5. No Offline Support

**Problem:**
App becomes unusable without internet.

**Bad Example:**
```
User opens app offline → Blank screen, "No connection" error
User creates task offline → Lost when page refreshes
```

**Good Example:**
```
User opens app offline → Shows cached tasks (IndexedDB)
User creates task offline → Queued in local storage
User comes online → Syncs queued tasks to server
```

### 6. Ignoring Mobile Constraints

**Problem:**
Features designed for desktop don't work on mobile.

**Bad Example:**
```
Hover interactions: Required for menus
Drag-and-drop: Only works with mouse
Small touch targets: <44px buttons
```

**Good Example:**
```
Touch-first design: All interactions work on mobile
Swipe gestures: Complete (swipe right), delete (swipe left)
Large touch targets: ≥44px buttons
Responsive layout: Works on all screen sizes
```

### 7. Weak Search/Filter

**Problem:**
Users can't find tasks as the list grows.

**Bad Example:**
```
Search: Only searches task titles
Filter: Can only filter by one property
Sort: No sorting options
```

**Good Example:**
```
Search: Full-text search (title, description, tags)
Filter: Combine multiple filters (status + priority + tags)
Sort: Sort by due_date, priority, created_at, alphabetical
Saved filters: Save commonly used filter combinations
```

### 8. No Batch Operations

**Problem:**
Users must perform actions one task at a time.

**Bad Example:**
```
User wants to complete 10 tasks → Must click each individually
User wants to delete 20 old tasks → Must delete one by one
```

**Good Example:**
```
Multi-select mode: Tap "Select" → Select multiple tasks
Batch actions: Complete selected, Delete selected, Move to list
Select all: Quick action to select all visible tasks
```

### 9. Poor Error Messages

**Problem:**
Generic errors don't help users understand what went wrong.

**Bad Example:**
```
Error: "Something went wrong"
Error: "Error 500"
Error: "Task creation failed"
```

**Good Example:**
```
Error: "Task title is required (max 500 characters)"
Error: "Cannot complete task with incomplete subtasks. Complete all 3 subtasks first."
Error: "Due date must be in the future"
```

### 10. No Feature Discovery

**Problem:**
Users don't know features exist.

**Bad Example:**
```
Recurring tasks feature exists → Hidden in settings, no tutorial
Subtasks feature → No indication that tasks can have subtasks
```

**Good Example:**
```
Onboarding tour: Shows key features on first use
Empty states: "No tasks yet. Try creating your first task!"
Tooltips: Hover over icons shows "Add subtask", "Set reminder"
Feature announcements: "New: Recurring tasks! Click here to learn more"
```

## Explicit Non-Goals

This skill does NOT cover:

1. **UI/UX Design Details**: Not about visual design, typography, color schemes (see UI-Enhancer-Skill)

2. **Database Performance Tuning**: Not about query optimization, indexing strategies (see Database-Design-Skill)

3. **Backend Implementation Details**: Not about service layers, middleware, transactions (see Backend-Enhancer-Skill)

4. **Frontend State Management**: Not about React Query, Context, Redux patterns (see Frontend-Enhancer-Skill)

5. **Authentication/Authorization**: Not about user login, permissions, RBAC (see Authentication-Authorization-Skill)

6. **Real-Time Sync**: Not about WebSocket implementation, conflict resolution (see Notification-System-Skill)

7. **AI/ML Features**: Not about task auto-categorization, smart suggestions using ML (future skill)

8. **Collaboration Features**: Not about shared lists, comments, mentions (future enhancement)

9. **Calendar Integration**: Not about syncing with Google Calendar, iCal (separate integration)

10. **Third-Party Integrations**: Not about Zapier, IFTTT, email forwarding (separate skill)

## Skill Authority

**Version:** 1.0.0
**Created:** 2026-01-01
**Maintained By:** Senior Skill Creator
**Applies To:** Todo Application (Feature Development)

## Related Skills

- **Backend-Enhancer-Skill**: Implement backend services for features
- **Frontend-Enhancer-Skill**: Implement frontend components for features
- **Database-Design-Skill**: Design database schema for features
- **API-CRUD-Skill**: Design RESTful APIs for features
- **Analytics-Tracking-Skill**: Track feature usage and metrics
- **Notification-System-Skill**: Trigger notifications for feature events
- **Testing-QA-Skill**: Test features across all layers
- **Subagent-Orchestrator-Skill**: Coordinate multiple agents for complex features

---

**Summary:** Use this skill to generate complete Todo app features (tasks, lists, reminders, subtasks, tags, recurring tasks) with consistent patterns across all layers. Every feature must include database schema, backend API, frontend UI, analytics tracking, and notifications. Avoid anti-patterns like feature bloat, inconsistent UX, missing undo, and poor performance with large datasets. Start with MVP, then progressively enhance based on user needs.
