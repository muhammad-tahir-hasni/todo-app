---
name: frontend-enhancer
description: Use this skill when building new React components or features, refactoring existing components for better reusability, implementing API integrations, or maintaining consistency across the frontend codebase. Apply during code reviews to ensure clean component patterns, when multiple developers work on frontend features, and when establishing component library standards.
---

# Frontend Enhancer Skill

## Purpose

Establish practical, reusable component patterns and composition strategies that enable scalable frontend development through clean code practices, effective state management, and maintainable API integration patterns.

**Note:** This skill complements the Frontend Architecture Skill. Use Frontend Architecture for high-level structure (Container/Presentational split, folder organization). Use this skill for practical component patterns, composition, and day-to-day reusability.

---

## Core Principles

### 1. Component Composition Over Inheritance
- **Favor composition** over complex inheritance hierarchies
- **Build small, focused components** that do one thing well
- **Combine simple components** to create complex UIs
- **Use children and render props** for maximum flexibility

### 2. Single Responsibility Principle
- **Each component has one job** (display data, handle form, manage layout)
- **Extract logic to custom hooks** when it's reusable
- **Separate concerns** (presentation vs logic vs data fetching)
- **Components should be replaceable** without breaking the system

### 3. Explicit Over Implicit
- **Props should be obvious** (avoid magic behavior)
- **Name props clearly** (onTodoDelete vs onClick)
- **Document complex props** with TypeScript or PropTypes
- **Avoid too many boolean flags** (use enums/variants instead)

### 4. Progressive Enhancement
- **Start simple, add complexity only when needed**
- **Build base component first**, then variants
- **Don't over-engineer** for hypothetical future requirements
- **Refactor when patterns emerge**, not preemptively

---

## Component Patterns

### 1. Compound Components

**When to Use:**
- Components that work together as a unit (Dropdown, Tabs, Accordion)
- Need flexible composition without complex props
- Child components need access to parent state

**Pattern:**
```javascript
// Compound component with Context
import { createContext, useContext, useState } from 'react';

const TabsContext = createContext();

function Tabs({ children, defaultValue }) {
  const [activeTab, setActiveTab] = useState(defaultValue);

  return (
    <TabsContext.Provider value={{ activeTab, setActiveTab }}>
      <div className="tabs">{children}</div>
    </TabsContext.Provider>
  );
}

function TabList({ children }) {
  return <div className="tab-list" role="tablist">{children}</div>;
}

function Tab({ value, children }) {
  const { activeTab, setActiveTab } = useContext(TabsContext);
  const isActive = activeTab === value;

  return (
    <button
      role="tab"
      aria-selected={isActive}
      onClick={() => setActiveTab(value)}
      className={isActive ? 'tab-active' : 'tab'}
    >
      {children}
    </button>
  );
}

function TabPanel({ value, children }) {
  const { activeTab } = useContext(TabsContext);
  if (activeTab !== value) return null;

  return <div role="tabpanel">{children}</div>;
}

Tabs.List = TabList;
Tabs.Tab = Tab;
Tabs.Panel = TabPanel;

export { Tabs };

// Usage
<Tabs defaultValue="all">
  <Tabs.List>
    <Tabs.Tab value="all">All Todos</Tabs.Tab>
    <Tabs.Tab value="active">Active</Tabs.Tab>
    <Tabs.Tab value="completed">Completed</Tabs.Tab>
  </Tabs.List>

  <Tabs.Panel value="all">
    <TodoList todos={allTodos} />
  </Tabs.Panel>
  <Tabs.Panel value="active">
    <TodoList todos={activeTodos} />
  </Tabs.Panel>
  <Tabs.Panel value="completed">
    <TodoList todos={completedTodos} />
  </Tabs.Panel>
</Tabs>
```

**Benefits:**
- Flexible composition
- Clean API
- Shared state management
- Easy to understand and modify

### 2. Render Props

**When to Use:**
- Need to share logic without sharing UI
- Multiple UIs for the same behavior
- Dynamic rendering based on state

**Pattern:**
```javascript
// Render prop for data fetching
function TodoListLoader({ children, filter }) {
  const { data: todos, isLoading, error } = useTodos(filter);

  return children({ todos, isLoading, error });
}

// Usage - Multiple UIs for the same data
<TodoListLoader filter="active">
  {({ todos, isLoading, error }) => {
    if (isLoading) return <LoadingSpinner />;
    if (error) return <ErrorMessage error={error} />;
    return <TodoList todos={todos} />;
  }}
</TodoListLoader>

// Alternative usage - Different UI
<TodoListLoader filter="completed">
  {({ todos, isLoading, error }) => (
    <CompactTodoList todos={todos} loading={isLoading} />
  )}
</TodoListLoader>
```

### 3. Custom Hooks (Preferred over Render Props/HOCs)

**When to Use:**
- Share stateful logic between components
- Encapsulate complex logic (forms, API calls, timers)
- Make components easier to test

**Pattern:**
```javascript
// Custom hook for form handling
function useForm(initialValues, onSubmit) {
  const [values, setValues] = useState(initialValues);
  const [errors, setErrors] = useState({});
  const [isSubmitting, setIsSubmitting] = useState(false);

  const handleChange = (name, value) => {
    setValues(prev => ({ ...prev, [name]: value }));
    // Clear error on change
    if (errors[name]) {
      setErrors(prev => ({ ...prev, [name]: undefined }));
    }
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    setErrors({});

    try {
      await onSubmit(values);
    } catch (error) {
      if (error.validationErrors) {
        setErrors(error.validationErrors);
      }
    } finally {
      setIsSubmitting(false);
    }
  };

  const reset = () => {
    setValues(initialValues);
    setErrors({});
  };

  return {
    values,
    errors,
    isSubmitting,
    handleChange,
    handleSubmit,
    reset,
  };
}

// Usage
function TodoForm({ onSuccess }) {
  const { values, errors, isSubmitting, handleChange, handleSubmit, reset } = useForm(
    { title: '', description: '' },
    async (formValues) => {
      await api.createTodo(formValues);
      reset();
      onSuccess?.();
    }
  );

  return (
    <form onSubmit={handleSubmit}>
      <input
        value={values.title}
        onChange={(e) => handleChange('title', e.target.value)}
        disabled={isSubmitting}
      />
      {errors.title && <span className="error">{errors.title}</span>}

      <textarea
        value={values.description}
        onChange={(e) => handleChange('description', e.target.value)}
        disabled={isSubmitting}
      />

      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? 'Creating...' : 'Add Todo'}
      </button>
    </form>
  );
}
```

**More Custom Hook Examples:**

```javascript
// useToggle - Simple boolean state
function useToggle(initialValue = false) {
  const [value, setValue] = useState(initialValue);

  const toggle = useCallback(() => setValue(v => !v), []);
  const setTrue = useCallback(() => setValue(true), []);
  const setFalse = useCallback(() => setValue(false), []);

  return [value, { toggle, setTrue, setFalse }];
}

// Usage
const [isOpen, { toggle, setTrue, setFalse }] = useToggle();

// useDebounce - Debounced value
function useDebounce(value, delay = 500) {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return debouncedValue;
}

// Usage - Debounced search
function SearchTodos() {
  const [searchTerm, setSearchTerm] = useState('');
  const debouncedSearchTerm = useDebounce(searchTerm, 300);
  const { data: todos } = useTodos({ search: debouncedSearchTerm });

  return (
    <input
      value={searchTerm}
      onChange={(e) => setSearchTerm(e.target.value)}
      placeholder="Search todos..."
    />
  );
}

// useLocalStorage - Persistent state
function useLocalStorage(key, initialValue) {
  const [storedValue, setStoredValue] = useState(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      console.error(`Error loading ${key} from localStorage`, error);
      return initialValue;
    }
  });

  const setValue = (value) => {
    try {
      const valueToStore = value instanceof Function ? value(storedValue) : value;
      setStoredValue(valueToStore);
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
    } catch (error) {
      console.error(`Error saving ${key} to localStorage`, error);
    }
  };

  return [storedValue, setValue];
}

// Usage
const [filters, setFilters] = useLocalStorage('todo-filters', { status: 'all' });
```

### 4. Component Variants (Better than Many Boolean Props)

**Pattern:**
```javascript
// BAD: Too many boolean props
<Button primary large disabled loading rounded outlined />

// GOOD: Variants + size
const Button = ({ variant = 'default', size = 'md', disabled, loading, children }) => {
  const variantClasses = {
    default: 'bg-gray-200 text-gray-900',
    primary: 'bg-blue-600 text-white',
    danger: 'bg-red-600 text-white',
    ghost: 'bg-transparent text-gray-700 border border-gray-300',
  };

  const sizeClasses = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2 text-base',
    lg: 'px-6 py-3 text-lg',
  };

  const className = `
    ${variantClasses[variant]}
    ${sizeClasses[size]}
    ${disabled || loading ? 'opacity-50 cursor-not-allowed' : ''}
  `.trim();

  return (
    <button className={className} disabled={disabled || loading}>
      {loading ? <Spinner /> : children}
    </button>
  );
};

// Usage - Clean and readable
<Button variant="primary" size="lg">Save</Button>
<Button variant="danger" size="sm">Delete</Button>
<Button variant="ghost">Cancel</Button>
```

### 5. Controlled vs Uncontrolled Components

**Controlled (Recommended for forms):**
```javascript
function TodoForm() {
  const [title, setTitle] = useState('');

  return (
    <input
      value={title}
      onChange={(e) => setTitle(e.target.value)}
    />
  );
}
```

**Uncontrolled (Use when controlled is overkill):**
```javascript
function QuickSearchForm({ onSearch }) {
  const inputRef = useRef();

  const handleSubmit = (e) => {
    e.preventDefault();
    onSearch(inputRef.current.value);
  };

  return (
    <form onSubmit={handleSubmit}>
      <input ref={inputRef} defaultValue="" />
      <button type="submit">Search</button>
    </form>
  );
}
```

**When to use each:**
- **Controlled:** Forms with validation, complex state, conditional rendering based on input
- **Uncontrolled:** Simple forms, file inputs, performance-critical scenarios

---

## State Management Strategies

### 1. Local State (useState)

**When to Use:**
- UI state (modals, dropdowns, form inputs)
- Component-specific state
- No need to share across components

**Pattern:**
```javascript
function TodoItem({ todo }) {
  const [isEditing, setIsEditing] = useState(false);
  const [editedTitle, setEditedTitle] = useState(todo.title);

  // Local state - only this component cares
  return isEditing ? (
    <input value={editedTitle} onChange={(e) => setEditedTitle(e.target.value)} />
  ) : (
    <span onDoubleClick={() => setIsEditing(true)}>{todo.title}</span>
  );
}
```

### 2. Derived State (useMemo)

**When to Use:**
- State computed from other state/props
- Expensive calculations that shouldn't run on every render

**Pattern:**
```javascript
function TodoList({ todos }) {
  // Derived state - calculated from props
  const completedCount = useMemo(
    () => todos.filter(t => t.completed).length,
    [todos]
  );

  const activeTodos = useMemo(
    () => todos.filter(t => !t.completed),
    [todos]
  );

  return (
    <div>
      <p>{completedCount} of {todos.length} completed</p>
      <TodoList todos={activeTodos} />
    </div>
  );
}
```

### 3. Lifted State (Prop Drilling Solution)

**Pattern:**
```javascript
// Instead of prop drilling, lift state to common ancestor
function TodoApp() {
  const [filter, setFilter] = useState('all');

  return (
    <div>
      <TodoFilters filter={filter} onFilterChange={setFilter} />
      <TodoList filter={filter} />
      <TodoStats filter={filter} />
    </div>
  );
}
```

### 4. Context API (Cross-Component State)

**When to Use:**
- Auth state, theme, language
- State needed by many components at different levels
- Avoid prop drilling

**Pattern:**
```javascript
// Create context
const AuthContext = createContext();

// Provider component
export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    // Load user from token
    const loadUser = async () => {
      const token = localStorage.getItem('token');
      if (token) {
        try {
          const userData = await api.getCurrentUser();
          setUser(userData);
        } catch (error) {
          localStorage.removeItem('token');
        }
      }
      setIsLoading(false);
    };
    loadUser();
  }, []);

  const login = async (email, password) => {
    const { user, token } = await api.login(email, password);
    localStorage.setItem('token', token);
    setUser(user);
  };

  const logout = () => {
    localStorage.removeItem('token');
    setUser(null);
  };

  const value = {
    user,
    isLoading,
    isAuthenticated: !!user,
    login,
    logout,
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

// Custom hook for easy access
export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within AuthProvider');
  }
  return context;
}

// Usage in components
function TodoPage() {
  const { user, isAuthenticated } = useAuth();

  if (!isAuthenticated) {
    return <Navigate to="/login" />;
  }

  return <div>Welcome {user.username}</div>;
}
```

**Context Best Practices:**
- Split contexts by domain (AuthContext, ThemeContext, not AppContext)
- Memoize context value to prevent unnecessary re-renders
- Provide custom hooks for consuming context
- Don't use Context for frequently changing state (use state management library)

### 5. Server State (React Query / TanStack Query)

**When to Use:**
- Data from API
- Caching, refetching, synchronization
- Loading/error states

**Pattern:**
```javascript
// Query hook
function useTodos(filter = 'all') {
  return useQuery({
    queryKey: ['todos', filter],
    queryFn: () => api.getTodos({ filter }),
    staleTime: 1000 * 60 * 5, // 5 minutes
  });
}

// Mutation hook
function useCreateTodo() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: (todoData) => api.createTodo(todoData),
    onSuccess: () => {
      // Invalidate and refetch
      queryClient.invalidateQueries({ queryKey: ['todos'] });
    },
  });
}

// Usage
function TodoPage() {
  const { data: todos, isLoading, error } = useTodos('all');
  const createTodo = useCreateTodo();

  const handleCreate = async (todoData) => {
    try {
      await createTodo.mutateAsync(todoData);
    } catch (error) {
      console.error('Failed to create todo', error);
    }
  };

  if (isLoading) return <LoadingSpinner />;
  if (error) return <ErrorMessage error={error} />;

  return <TodoList todos={todos} onCreateTodo={handleCreate} />;
}
```

### 6. Form State (React Hook Form)

**When to Use:**
- Complex forms with validation
- Better performance than controlled inputs
- Schema validation with Zod/Yup

**Pattern:**
```javascript
import { useForm } from 'react-hook-form';
import { zodResolver } from '@hookform/resolvers/zod';
import { z } from 'zod';

const todoSchema = z.object({
  title: z.string().min(1, 'Title is required').max(200),
  description: z.string().max(1000).optional(),
  dueDate: z.date().optional(),
});

function TodoForm({ onSubmit }) {
  const {
    register,
    handleSubmit,
    formState: { errors, isSubmitting },
    reset,
  } = useForm({
    resolver: zodResolver(todoSchema),
    defaultValues: {
      title: '',
      description: '',
    },
  });

  const onSubmitForm = async (data) => {
    await onSubmit(data);
    reset();
  };

  return (
    <form onSubmit={handleSubmit(onSubmitForm)}>
      <div>
        <input {...register('title')} placeholder="Todo title" />
        {errors.title && <span className="error">{errors.title.message}</span>}
      </div>

      <div>
        <textarea {...register('description')} placeholder="Description" />
        {errors.description && <span className="error">{errors.description.message}</span>}
      </div>

      <button type="submit" disabled={isSubmitting}>
        {isSubmitting ? 'Creating...' : 'Add Todo'}
      </button>
    </form>
  );
}
```

---

## Props Patterns

### 1. Props Spreading (Use Carefully)

**Good Use:**
```javascript
// Forwarding HTML attributes to underlying element
function Button({ variant, size, children, ...htmlProps }) {
  return (
    <button
      className={`btn btn-${variant} btn-${size}`}
      {...htmlProps}  // Forward onClick, disabled, type, etc.
    >
      {children}
    </button>
  );
}

// Usage
<Button variant="primary" onClick={handleClick} disabled={isLoading}>
  Save
</Button>
```

**Bad Use:**
```javascript
// Don't spread unknown props blindly
function TodoItem(props) {
  return <div {...props} />;  // What props are expected?
}
```

### 2. Prop Defaults

**Pattern:**
```javascript
// Option 1: Default parameters
function Button({ variant = 'default', size = 'md', children }) {
  // ...
}

// Option 2: Destructuring with defaults
function TodoList({ todos = [], filter = 'all', onTodoClick = () => {} }) {
  // ...
}

// Option 3: Early destructuring for clarity
function ComplexComponent(props) {
  const {
    todos = [],
    filter = 'all',
    showCompleted = true,
    maxItems = 100,
    onSelect,
  } = props;
}
```

### 3. Children Patterns

**Children as JSX:**
```javascript
function Card({ children }) {
  return <div className="card">{children}</div>;
}

<Card>
  <h2>Title</h2>
  <p>Content</p>
</Card>
```

**Children as Function (Render Props):**
```javascript
function DataProvider({ children, data, isLoading }) {
  return children({ data, isLoading });
}

<DataProvider data={todos} isLoading={isLoading}>
  {({ data, isLoading }) => (
    isLoading ? <Spinner /> : <List items={data} />
  )}
</DataProvider>
```

**Named Slots (Better than children for complex layouts):**
```javascript
function Modal({ header, footer, children }) {
  return (
    <div className="modal">
      <div className="modal-header">{header}</div>
      <div className="modal-body">{children}</div>
      <div className="modal-footer">{footer}</div>
    </div>
  );
}

// Usage
<Modal
  header={<h2>Delete Todo</h2>}
  footer={
    <>
      <Button onClick={onCancel}>Cancel</Button>
      <Button variant="danger" onClick={onConfirm}>Delete</Button>
    </>
  }
>
  <p>Are you sure you want to delete this todo?</p>
</Modal>
```

### 4. Callback Props Naming

**Convention:**
```javascript
// Event handlers: on<Event>
onTodoClick
onTodoDelete
onTodoComplete
onFilterChange
onSubmit
onCancel

// Async handlers: on<Event> (same)
onSave  // Could be async
onDelete  // Could be async

// Render props: render<What>
renderHeader
renderFooter
renderItem

// BAD: Inconsistent naming
clickTodo
handleDelete
todoCompleteCallback
```

---

## API Integration Patterns

### 1. Centralized API Service

**Pattern:**
```javascript
// src/services/api.js
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL;

const apiClient = axios.create({
  baseURL: API_BASE_URL,
  headers: {
    'Content-Type': 'application/json',
  },
});

// Request interceptor - Add auth token
apiClient.interceptors.request.use((config) => {
  const token = localStorage.getItem('token');
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Response interceptor - Handle errors
apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login
      window.location.href = '/login';
    }
    return Promise.reject(error);
  }
);

export const api = {
  // Todos
  getTodos: (params) => apiClient.get('/todos', { params }).then(r => r.data),
  getTodo: (id) => apiClient.get(`/todos/${id}`).then(r => r.data),
  createTodo: (data) => apiClient.post('/todos', data).then(r => r.data),
  updateTodo: (id, data) => apiClient.put(`/todos/${id}`, data).then(r => r.data),
  deleteTodo: (id) => apiClient.delete(`/todos/${id}`).then(r => r.data),

  // Auth
  login: (credentials) => apiClient.post('/auth/login', credentials).then(r => r.data),
  register: (userData) => apiClient.post('/auth/register', userData).then(r => r.data),
  logout: () => apiClient.post('/auth/logout').then(r => r.data),
  getCurrentUser: () => apiClient.get('/auth/me').then(r => r.data),
};
```

### 2. React Query Hooks (Recommended)

**Query Hooks:**
```javascript
// src/hooks/useTodos.js
import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query';
import { api } from '@/services/api';

export function useTodos(filter = 'all') {
  return useQuery({
    queryKey: ['todos', filter],
    queryFn: () => api.getTodos({ filter }),
    staleTime: 1000 * 60 * 5, // 5 minutes
  });
}

export function useTodo(id) {
  return useQuery({
    queryKey: ['todo', id],
    queryFn: () => api.getTodo(id),
    enabled: !!id, // Only fetch if ID exists
  });
}

export function useCreateTodo() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: api.createTodo,
    onSuccess: (newTodo) => {
      // Optimistic update
      queryClient.setQueryData(['todos'], (old) => [...(old || []), newTodo]);
      // Invalidate to refetch
      queryClient.invalidateQueries({ queryKey: ['todos'] });
    },
  });
}

export function useUpdateTodo() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, data }) => api.updateTodo(id, data),
    onSuccess: (updatedTodo) => {
      // Update cache
      queryClient.setQueryData(['todo', updatedTodo.id], updatedTodo);
      queryClient.invalidateQueries({ queryKey: ['todos'] });
    },
  });
}

export function useDeleteTodo() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: api.deleteTodo,
    onSuccess: (_, deletedId) => {
      // Remove from cache
      queryClient.setQueryData(['todos'], (old) =>
        old?.filter((todo) => todo.id !== deletedId)
      );
    },
  });
}
```

**Usage in Components:**
```javascript
function TodoPage() {
  const [filter, setFilter] = useState('all');
  const { data: todos, isLoading, error } = useTodos(filter);
  const createTodo = useCreateTodo();
  const deleteTodo = useDeleteTodo();

  const handleCreateTodo = async (todoData) => {
    try {
      await createTodo.mutateAsync(todoData);
      toast.success('Todo created!');
    } catch (error) {
      toast.error('Failed to create todo');
    }
  };

  const handleDeleteTodo = async (todoId) => {
    if (!confirm('Delete this todo?')) return;

    try {
      await deleteTodo.mutateAsync(todoId);
      toast.success('Todo deleted!');
    } catch (error) {
      toast.error('Failed to delete todo');
    }
  };

  if (isLoading) return <LoadingSpinner />;
  if (error) return <ErrorMessage error={error} />;

  return (
    <div>
      <TodoFilters filter={filter} onFilterChange={setFilter} />
      <TodoList todos={todos} onDelete={handleDeleteTodo} />
      <TodoForm onSubmit={handleCreateTodo} />
    </div>
  );
}
```

### 3. Loading and Error States

**Pattern:**
```javascript
function TodoList() {
  const { data: todos, isLoading, error, refetch } = useTodos();

  // Loading state
  if (isLoading) {
    return (
      <div className="flex justify-center items-center py-8">
        <LoadingSpinner />
        <span className="ml-2">Loading todos...</span>
      </div>
    );
  }

  // Error state
  if (error) {
    return (
      <ErrorState
        title="Failed to load todos"
        message={error.message}
        action={
          <Button onClick={() => refetch()}>Try Again</Button>
        }
      />
    );
  }

  // Empty state
  if (!todos || todos.length === 0) {
    return (
      <EmptyState
        icon={<InboxIcon />}
        title="No todos yet"
        message="Create your first todo to get started"
        action={
          <Button variant="primary" onClick={onCreateClick}>
            Create Todo
          </Button>
        }
      />
    );
  }

  // Success state
  return (
    <div className="todo-list">
      {todos.map((todo) => (
        <TodoItem key={todo.id} todo={todo} />
      ))}
    </div>
  );
}
```

### 4. Optimistic Updates

**Pattern:**
```javascript
export function useToggleTodo() {
  const queryClient = useQueryClient();

  return useMutation({
    mutationFn: ({ id, completed }) => api.updateTodo(id, { completed }),

    // Optimistically update UI before request completes
    onMutate: async ({ id, completed }) => {
      // Cancel outgoing refetches
      await queryClient.cancelQueries({ queryKey: ['todos'] });

      // Snapshot previous value
      const previousTodos = queryClient.getQueryData(['todos']);

      // Optimistically update
      queryClient.setQueryData(['todos'], (old) =>
        old?.map((todo) =>
          todo.id === id ? { ...todo, completed } : todo
        )
      );

      // Return context with snapshot
      return { previousTodos };
    },

    // On error, roll back to snapshot
    onError: (err, variables, context) => {
      queryClient.setQueryData(['todos'], context.previousTodos);
      toast.error('Failed to update todo');
    },

    // Always refetch after error or success
    onSettled: () => {
      queryClient.invalidateQueries({ queryKey: ['todos'] });
    },
  });
}
```

---

## Code Organization

### 1. Component File Structure

**Single Component File:**
```javascript
// TodoItem.jsx

// 1. Imports (external → internal)
import { useState } from 'react';
import { Trash2, Edit2, Check } from 'lucide-react';
import { useDeleteTodo, useToggleTodo } from '@/hooks/useTodos';
import { Button } from '@/components/ui/Button';

// 2. Types/Interfaces (if using TypeScript)
// interface TodoItemProps { ... }

// 3. Helper functions (local to this component)
function formatDate(date) {
  return new Date(date).toLocaleDateString();
}

// 4. Main component
export function TodoItem({ todo, onEdit }) {
  // 4a. Hooks
  const [isHovered, setIsHovered] = useState(false);
  const deleteTodo = useDeleteTodo();
  const toggleTodo = useToggleTodo();

  // 4b. Handlers
  const handleDelete = async () => {
    if (confirm('Delete this todo?')) {
      await deleteTodo.mutateAsync(todo.id);
    }
  };

  const handleToggle = async () => {
    await toggleTodo.mutateAsync({
      id: todo.id,
      completed: !todo.completed,
    });
  };

  // 4c. Render
  return (
    <div
      className={`todo-item ${todo.completed ? 'completed' : ''}`}
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
    >
      <input
        type="checkbox"
        checked={todo.completed}
        onChange={handleToggle}
      />

      <div className="todo-content">
        <h3>{todo.title}</h3>
        {todo.description && <p>{todo.description}</p>}
        <span className="date">{formatDate(todo.created_at)}</span>
      </div>

      {isHovered && (
        <div className="actions">
          <Button variant="ghost" size="sm" onClick={() => onEdit(todo)}>
            <Edit2 size={16} />
          </Button>
          <Button variant="ghost" size="sm" onClick={handleDelete}>
            <Trash2 size={16} />
          </Button>
        </div>
      )}
    </div>
  );
}

// 5. Sub-components (if small and only used here)
function TodoItemSkeleton() {
  return <div className="todo-item-skeleton animate-pulse" />;
}

// 6. Exports (if multiple)
export { TodoItemSkeleton };
```

### 2. Feature-Based Folder Structure

**Recommended Structure:**
```
src/
├── components/          # Shared/reusable components
│   ├── ui/             # Base UI components
│   │   ├── Button/
│   │   │   ├── Button.jsx
│   │   │   ├── Button.module.css
│   │   │   └── index.js
│   │   ├── Input/
│   │   ├── Modal/
│   │   └── index.js
│   ├── layout/         # Layout components
│   │   ├── Header.jsx
│   │   ├── Sidebar.jsx
│   │   └── PageLayout.jsx
│   └── feedback/       # Loading, error, empty states
│       ├── LoadingSpinner.jsx
│       ├── ErrorState.jsx
│       └── EmptyState.jsx
├── features/           # Feature-specific code
│   ├── todos/
│   │   ├── components/
│   │   │   ├── TodoList.jsx
│   │   │   ├── TodoItem.jsx
│   │   │   ├── TodoForm.jsx
│   │   │   └── TodoFilters.jsx
│   │   ├── hooks/
│   │   │   ├── useTodos.js
│   │   │   └── useTodoFilters.js
│   │   ├── utils/
│   │   │   └── todoHelpers.js
│   │   └── TodosPage.jsx
│   ├── auth/
│   │   ├── components/
│   │   │   ├── LoginForm.jsx
│   │   │   └── RegisterForm.jsx
│   │   ├── hooks/
│   │   │   └── useAuth.js
│   │   └── AuthPage.jsx
├── hooks/              # Global custom hooks
│   ├── useToggle.js
│   ├── useDebounce.js
│   └── useLocalStorage.js
├── services/           # API clients
│   ├── api.js
│   └── storage.js
├── contexts/           # Global contexts
│   ├── AuthContext.jsx
│   └── ThemeContext.jsx
├── utils/              # Utility functions
│   ├── formatters.js
│   ├── validators.js
│   └── constants.js
├── routes/             # Route configuration
│   ├── AppRoutes.jsx
│   └── ProtectedRoute.jsx
└── App.jsx
```

### 3. Import Organization

**Order:**
```javascript
// 1. React and external libraries
import { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { useQuery } from '@tanstack/react-query';

// 2. Absolute imports (aliased)
import { api } from '@/services/api';
import { useAuth } from '@/contexts/AuthContext';
import { Button } from '@/components/ui/Button';

// 3. Relative imports (same feature)
import { TodoItem } from './TodoItem';
import { TodoFilters } from './TodoFilters';
import { useTodoFilters } from '../hooks/useTodoFilters';

// 4. Styles
import './TodoList.css';
```

---

## Common Anti-Patterns

### 1. **God Components (Too Much Responsibility)**
**Problem:** Component does everything (data fetching, business logic, rendering)
**Solution:** Break into smaller components, extract custom hooks
```javascript
// BAD: God component
function TodoPage() {
  // 200 lines of state, logic, and rendering
  // Data fetching, filtering, sorting, pagination, modals, forms...
}

// GOOD: Separated concerns
function TodoPage() {
  const { todos, isLoading } = useTodos();
  const [filter, setFilter] = useState('all');
  const filteredTodos = useFilteredTodos(todos, filter);

  if (isLoading) return <LoadingSpinner />;

  return (
    <div>
      <TodoFilters filter={filter} onFilterChange={setFilter} />
      <TodoList todos={filteredTodos} />
    </div>
  );
}
```

### 2. **Prop Drilling Hell**
**Problem:** Passing props through 5+ levels
**Solution:** Use Context, composition, or state management
```javascript
// BAD: Prop drilling
<App user={user}>
  <Page user={user}>
    <Layout user={user}>
      <Sidebar user={user}>
        <UserProfile user={user} />

// GOOD: Context
const { user } = useAuth(); // Available anywhere
```

### 3. **Unnecessary State**
**Problem:** Storing derived values in state
**Solution:** Calculate on render or use useMemo
```javascript
// BAD: Redundant state
const [todos, setTodos] = useState([]);
const [completedCount, setCompletedCount] = useState(0);

useEffect(() => {
  setCompletedCount(todos.filter(t => t.completed).length);
}, [todos]);

// GOOD: Derived value
const [todos, setTodos] = useState([]);
const completedCount = todos.filter(t => t.completed).length;

// BETTER: Memoized if expensive
const completedCount = useMemo(
  () => todos.filter(t => t.completed).length,
  [todos]
);
```

### 4. **Inline Functions in Render (Performance Issue)**
**Problem:** Creating new functions on every render
**Solution:** Use useCallback or extract to stable reference
```javascript
// BAD: New function every render
{todos.map(todo => (
  <TodoItem
    key={todo.id}
    todo={todo}
    onDelete={() => handleDelete(todo.id)}  // New function!
  />
))}

// GOOD: Stable callback
const handleDelete = useCallback((id) => {
  deleteTodo.mutate(id);
}, [deleteTodo]);

{todos.map(todo => (
  <TodoItem
    key={todo.id}
    todo={todo}
    onDelete={handleDelete}  // Stable reference
  />
))}
```

### 5. **Missing Keys in Lists**
**Problem:** Using index as key or no key
**Solution:** Use stable unique identifier
```javascript
// BAD: Index as key (breaks when list reorders)
{todos.map((todo, index) => <TodoItem key={index} todo={todo} />)}

// BAD: No key
{todos.map(todo => <TodoItem todo={todo} />)}

// GOOD: Stable unique ID
{todos.map(todo => <TodoItem key={todo.id} todo={todo} />)}
```

### 6. **Mutating State Directly**
**Problem:** Modifying state object directly
**Solution:** Create new objects/arrays
```javascript
// BAD: Direct mutation
const handleToggle = (id) => {
  const todo = todos.find(t => t.id === id);
  todo.completed = !todo.completed;  // Mutating!
  setTodos(todos);  // React won't detect change
};

// GOOD: Immutable update
const handleToggle = (id) => {
  setTodos(todos.map(t =>
    t.id === id ? { ...t, completed: !t.completed } : t
  ));
};
```

### 7. **Not Handling Loading/Error States**
**Problem:** Only showing data, no loading or error UI
**Solution:** Always handle all states
```javascript
// BAD: No loading/error handling
function TodoList() {
  const { data: todos } = useTodos();
  return <div>{todos.map(...)}</div>;  // What if loading or error?
}

// GOOD: All states handled
function TodoList() {
  const { data: todos, isLoading, error } = useTodos();

  if (isLoading) return <LoadingSpinner />;
  if (error) return <ErrorState error={error} />;
  if (!todos || todos.length === 0) return <EmptyState />;

  return <div>{todos.map(...)}</div>;
}
```

### 8. **Mixing Concerns in Components**
**Problem:** API calls, business logic, and rendering in one component
**Solution:** Extract to services and custom hooks
```javascript
// BAD: Mixed concerns
function TodoForm() {
  const handleSubmit = async (data) => {
    // API call in component
    const response = await fetch('/api/todos', {
      method: 'POST',
      body: JSON.stringify(data),
    });
    const todo = await response.json();
    // Business logic in component
    if (todo.title.length > 100) {
      alert('Title too long');
    }
  };
}

// GOOD: Separated concerns
function TodoForm() {
  const createTodo = useCreateTodo();  // Hook handles API
  const { errors, validate } = useTodoValidation();  // Hook handles validation

  const handleSubmit = async (data) => {
    if (!validate(data)) return;
    await createTodo.mutateAsync(data);
  };
}
```

### 9. **Over-Abstracting Too Early**
**Problem:** Creating complex abstractions before patterns emerge
**Solution:** Wait for 3+ uses before abstracting
```javascript
// BAD: Premature abstraction
function useGenericCRUD(resource) {
  // Complex generic hook for any resource...
  // Used only once
}

// GOOD: Wait for pattern to emerge
// Create useTodos first
// Then useUsers
// Then useProjects
// THEN consider useGenericCRUD if pattern is clear
```

### 10. **Not Using Fragments to Avoid Extra Divs**
**Problem:** Unnecessary wrapper divs
**Solution:** Use React.Fragment or <>
```javascript
// BAD: Extra div
function TodoList({ todos }) {
  return (
    <div>  {/* Unnecessary wrapper */}
      {todos.map(todo => <TodoItem key={todo.id} todo={todo} />)}
    </div>
  );
}

// GOOD: Fragment
function TodoList({ todos }) {
  return (
    <>
      {todos.map(todo => <TodoItem key={todo.id} todo={todo} />)}
    </>
  );
}
```

---

## Explicit Non-Goals

This skill does NOT cover:

1. **UI Design and Styling**
   - Design system, spacing, colors, typography
   - Component visual design
   (Covered in UI-Enhancer-Skill)

2. **High-Level Architecture**
   - Container vs Presentational pattern
   - Feature-based folder structure at project level
   (Covered in Frontend-Architecture-Skill)

3. **Performance Optimization**
   - React.memo, useMemo, useCallback usage
   - Code splitting, lazy loading
   - Bundle optimization
   (Covered in Frontend-Performance-Skill)

4. **Testing Patterns**
   - Component testing strategies
   - Integration test patterns
   (Covered in Testing-QA-Skill)

5. **Accessibility**
   - WCAG compliance, ARIA usage
   - Keyboard navigation, screen readers
   (Covered in Accessibility-Skill)

6. **State Management Libraries**
   - Redux, Zustand, Jotai setup
   - Complex global state patterns
   (Use Context API or React Query for Todo app)

7. **TypeScript Patterns**
   - Advanced types, generics
   - Type inference strategies
   (Consider creating TypeScript-Skill if needed)

8. **Build Tools Configuration**
   - Vite, Webpack, Babel setup
   - Build optimization
   (Environment-Config-Skill covers environment variables)

---

## Skill Authority

- **Version:** 1.0.0
- **Created:** 2026-01-01
- **Target:** Full-stack Todo application (production-grade)
- **Scope:** Component patterns, composition, props strategies, state management, API integration, code organization, reusability practices
- **Audience:** Frontend developers implementing features, Teams establishing component standards, Code reviewers ensuring clean patterns, Developers refactoring for maintainability
