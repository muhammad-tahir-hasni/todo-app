---
name: frontend-architecture
description: Use this skill before building frontend features, when refactoring frontend code, when complexity increases, or when multiple contributors work on frontend. Defines component hierarchy, state management strategy, data-fetching patterns, and separation of concerns for scalable, maintainable frontend architecture.
---

# Frontend Architecture Skill

## Core Architectural Principles

### 1. Unidirectional Data Flow
- Data flows down through props
- Events flow up through callbacks
- State changes trigger re-renders
- No circular dependencies between components

### 2. Single Responsibility per Layer
- **UI Layer**: Rendering and user interaction
- **Logic Layer**: Business rules and data transformation
- **Data Layer**: API communication and caching

### 3. Loose Coupling, High Cohesion
- Components depend on abstractions, not implementations
- Related functionality grouped together
- Minimal dependencies between modules
- Easy to change one part without affecting others

### 4. Colocation
- Keep related files together
- Tests next to components
- Styles next to components
- Types next to usage
- Extract only when reused

### 5. Explicit Over Implicit
- Clear component contracts (prop types)
- Explicit state ownership (obvious where state lives)
- Explicit dependencies (no hidden global state)
- Explicit error handling (no silent failures)

## Component Responsibility Rules

### Container Components (Smart Components)

**Responsibilities:**
- Fetch data from APIs
- Manage local state
- Handle side effects
- Connect to global state
- Orchestrate child components
- Handle business logic

**Characteristics:**
- Few or no DOM elements
- Mostly composition of presentational components
- Pass data and callbacks down
- Stateful

**Example Structure:**
```jsx
// containers/TodoListContainer.jsx
export function TodoListContainer() {
  // Data fetching
  const { todos, loading, error } = useTodos();

  // State management
  const [filter, setFilter] = useState('all');

  // Business logic
  const filteredTodos = useMemo(() => {
    return filterTodos(todos, filter);
  }, [todos, filter]);

  // Event handlers
  const handleComplete = useCallback(async (id) => {
    await todoService.complete(id);
    // Handle result
  }, []);

  // Render presentational components
  return (
    <TodoList
      todos={filteredTodos}
      loading={loading}
      error={error}
      onComplete={handleComplete}
      onFilterChange={setFilter}
      currentFilter={filter}
    />
  );
}
```

### Presentational Components (Dumb Components)

**Responsibilities:**
- Render UI based on props
- Emit events via callbacks
- Minimal or no state (UI state only)
- No data fetching
- No business logic

**Characteristics:**
- Mostly DOM elements
- Receive all data via props
- Highly reusable
- Easy to test (pure functions of props)
- Stateless or local UI state only

**Example Structure:**
```jsx
// components/TodoList.jsx
export function TodoList({
  todos,
  loading,
  error,
  onComplete,
  onFilterChange,
  currentFilter,
}) {
  if (loading) return <LoadingSpinner />;
  if (error) return <ErrorMessage error={error} />;
  if (todos.length === 0) return <EmptyState />;

  return (
    <div>
      <FilterBar
        currentFilter={currentFilter}
        onFilterChange={onFilterChange}
      />
      <ul>
        {todos.map(todo => (
          <TodoItem
            key={todo.id}
            todo={todo}
            onComplete={onComplete}
          />
        ))}
      </ul>
    </div>
  );
}
```

### Specialized Component Types

**Layout Components:**
- Define page structure
- No business logic
- Generic and reusable
- Examples: `PageLayout`, `Sidebar`, `Header`, `Container`

**Feature Components:**
- Combine related functionality
- May be container or presentational
- Feature-specific, not globally reused
- Examples: `TodoForm`, `TodoFilters`, `TodoStats`

**Common/Shared Components:**
- Highly reusable across features
- No feature-specific logic
- Well-documented and tested
- Examples: `Button`, `Input`, `Card`, `Modal`

## Folder Structure and Module Organization

### Recommended Structure

```
frontend/src/
├── components/           # Shared presentational components
│   ├── common/           # Generic UI components (Button, Input, Card)
│   │   ├── Button/
│   │   │   ├── Button.jsx
│   │   │   ├── Button.test.jsx
│   │   │   ├── Button.module.css
│   │   │   └── index.js
│   │   └── Input/
│   └── layouts/          # Layout components (Header, Sidebar)
│       └── PageLayout/
│
├── features/             # Feature-specific code (colocated)
│   ├── todos/
│   │   ├── components/   # Feature-specific presentational components
│   │   │   ├── TodoItem.jsx
│   │   │   ├── TodoList.jsx
│   │   │   └── TodoForm.jsx
│   │   ├── containers/   # Feature-specific container components
│   │   │   ├── TodoListContainer.jsx
│   │   │   └── AddTodoContainer.jsx
│   │   ├── hooks/        # Feature-specific custom hooks
│   │   │   ├── useTodos.js
│   │   │   ├── useTodoForm.js
│   │   │   └── useTodoFilters.js
│   │   ├── services/     # Feature-specific API calls
│   │   │   └── todoService.js
│   │   ├── types/        # Feature-specific TypeScript types
│   │   │   └── todo.types.js
│   │   ├── utils/        # Feature-specific utilities
│   │   │   └── todoHelpers.js
│   │   └── index.js      # Public API of the feature
│   └── auth/             # (Future feature example)
│
├── hooks/                # Shared custom hooks
│   ├── useApi.js
│   ├── useLocalStorage.js
│   └── useDebounce.js
│
├── services/             # Shared services (API client, etc.)
│   ├── api.js            # Base API client
│   └── storage.js        # Storage abstraction
│
├── utils/                # Shared utilities
│   ├── formatDate.js
│   ├── validators.js
│   └── helpers.js
│
├── constants/            # Shared constants
│   ├── apiEndpoints.js
│   ├── routes.js
│   └── config.js
│
├── styles/               # Global styles
│   ├── variables.css
│   ├── reset.css
│   └── global.css
│
├── App.jsx               # Root component
└── index.js              # Application entry point
```

### Module Organization Rules

**1. Barrel Exports (index.js)**
- Each feature exports a public API via `index.js`
- Hide internal implementation details
- Simplify imports for consumers

```javascript
// features/todos/index.js
export { TodoListContainer } from './containers/TodoListContainer';
export { AddTodoContainer } from './containers/AddTodoContainer';
export { useTodos } from './hooks/useTodos';
// Do NOT export internal components like TodoItem (used only within feature)
```

**2. Feature Independence**
- Features should not directly import from other features
- Shared code goes in top-level directories (`components/`, `hooks/`, `utils/`)
- If feature A needs feature B's functionality, extract to shared

```javascript
// BAD: Cross-feature import
import { TodoItem } from '../todos/components/TodoItem';

// GOOD: Import from shared
import { TodoItem } from '../../components/todos/TodoItem';

// BETTER: Use feature's public API
import { TodoListContainer } from '../todos';
```

**3. Dependency Direction**
```
┌─────────────────┐
│   Features      │  ← Can use shared, cannot use other features
├─────────────────┤
│   Shared        │  ← Cannot use features
│ (components,    │
│  hooks, utils)  │
├─────────────────┤
│   Services      │  ← Lowest level, no UI dependencies
└─────────────────┘
```

## State Management Strategy

### State Classification

**1. Server State (Remote Data)**
- Data from API (todos, user data)
- Cached and synchronized
- Source of truth is backend
- **Pattern**: Custom hooks with data fetching

```javascript
// features/todos/hooks/useTodos.js
export function useTodos(filter) {
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    let cancelled = false;

    async function fetchTodos() {
      setLoading(true);
      try {
        const todos = await todoService.getAll(filter);
        if (!cancelled) {
          setData(todos);
          setError(null);
        }
      } catch (err) {
        if (!cancelled) {
          setError(err);
        }
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    }

    fetchTodos();
    return () => { cancelled = true; };
  }, [filter]);

  return { data, loading, error, refetch: /* ... */ };
}
```

**2. Local UI State**
- Form inputs, modals, dropdowns, filters
- Component-specific, not shared
- Destroyed when component unmounts
- **Pattern**: `useState` in component

```javascript
function TodoForm() {
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  // Local UI state
}
```

**3. Shared Client State**
- User preferences, theme, navigation state
- Shared across multiple components
- Persists during session
- **Pattern**: Context API or lightweight state library

```javascript
// contexts/ThemeContext.jsx
const ThemeContext = createContext();

export function ThemeProvider({ children }) {
  const [theme, setTheme] = useState('light');
  return (
    <ThemeContext.Provider value={{ theme, setTheme }}>
      {children}
    </ThemeContext.Provider>
  );
}

export function useTheme() {
  return useContext(ThemeContext);
}
```

### State Ownership Rules

**1. Lift State Only When Necessary**
- Keep state as low as possible in component tree
- Lift only when siblings need to share
- Don't prematurely lift to global state

**2. Colocation Principle**
- State should live close to where it's used
- If only one component uses it, keep it there
- If siblings use it, lift to nearest common parent

**3. Avoid Prop Drilling**
- If passing props through 3+ levels, consider:
  - Component composition (pass children instead)
  - Context API for shared state
  - Refactor component hierarchy

### When to Use Global State

**Use global state for:**
- User authentication/authorization
- User preferences (theme, language)
- Application-wide settings
- Rarely: Shared data needed across distant components

**Avoid global state for:**
- Server data (use data-fetching hooks)
- Local UI state (modals, dropdowns, forms)
- Temporary data that could be URL params
- Data that can be computed from other state

## Data Fetching Patterns

### Where to Fetch Data

**Container Components or Custom Hooks:**
```javascript
// GOOD: Data fetching in container
function TodoListContainer() {
  const { todos, loading, error } = useTodos();
  return <TodoList todos={todos} loading={loading} />;
}

// GOOD: Data fetching in custom hook
function useTodos() {
  // Fetch logic here
}
```

**Never in Presentational Components:**
```javascript
// BAD: Data fetching in presentational component
function TodoList() {
  const [todos, setTodos] = useState([]);
  useEffect(() => {
    fetch('/api/todos').then(/* ... */); // ❌ Wrong layer
  }, []);
  // ...
}
```

### Data Fetching Responsibilities

**Service Layer (API Abstraction):**
```javascript
// features/todos/services/todoService.js
import { apiClient } from '../../../services/api';

export const todoService = {
  getAll: async (filter) => {
    const params = filter ? { status: filter } : {};
    const response = await apiClient.get('/api/todos', { params });
    return response.data;
  },

  create: async (todoData) => {
    const response = await apiClient.post('/api/todos', todoData);
    return response.data;
  },

  update: async (id, updates) => {
    const response = await apiClient.put(`/api/todos/${id}`, updates);
    return response.data;
  },

  delete: async (id) => {
    await apiClient.delete(`/api/todos/${id}`);
  },
};
```

**Hook Layer (State Management):**
```javascript
// features/todos/hooks/useTodos.js
import { todoService } from '../services/todoService';

export function useTodos(filter) {
  // State management
  // Error handling
  // Loading states
  // Refetch logic
  // Return data + helpers
}
```

**Container Layer (Orchestration):**
```javascript
// features/todos/containers/TodoListContainer.jsx
export function TodoListContainer() {
  const { todos, loading, error, refetch } = useTodos('all');

  const handleComplete = async (id) => {
    await todoService.update(id, { status: 'completed' });
    refetch(); // Refresh list
  };

  return <TodoList todos={todos} onComplete={handleComplete} />;
}
```

### Data Fetching Best Practices

**1. Handle All States:**
```javascript
function useTodos() {
  return {
    data: todos,        // Success state
    loading: isLoading, // Loading state
    error: error,       // Error state
    refetch: refetch,   // Retry mechanism
  };
}
```

**2. Cleanup on Unmount:**
```javascript
useEffect(() => {
  let cancelled = false;

  fetchData().then(data => {
    if (!cancelled) setData(data);
  });

  return () => { cancelled = true; }; // Cleanup
}, []);
```

**3. Request Deduplication:**
```javascript
// Prevent duplicate requests for same data
const requestCache = new Map();

async function fetchWithCache(key, fetchFn) {
  if (requestCache.has(key)) {
    return requestCache.get(key);
  }

  const promise = fetchFn();
  requestCache.set(key, promise);

  try {
    const result = await promise;
    return result;
  } finally {
    requestCache.delete(key);
  }
}
```

**4. Optimistic Updates (Optional):**
```javascript
async function handleToggleComplete(todo) {
  // Optimistic update
  setTodos(prev =>
    prev.map(t => t.id === todo.id
      ? { ...t, status: 'completed' }
      : t
    )
  );

  try {
    await todoService.complete(todo.id);
  } catch (error) {
    // Rollback on error
    setTodos(prev =>
      prev.map(t => t.id === todo.id ? todo : t)
    );
    showError('Failed to update todo');
  }
}
```

## Side Effect Management

### Side Effect Boundaries

**Side effects should only occur in:**
1. Custom hooks (data fetching, subscriptions)
2. Container components (orchestration)
3. Event handlers (user actions)

**Side effects should NOT occur in:**
1. Presentational components (except local UI side effects)
2. Utility functions (pure functions only)
3. Render phase (use `useEffect`)

### useEffect Rules

**1. Declare Dependencies Correctly:**
```javascript
// GOOD: All dependencies declared
useEffect(() => {
  fetchTodos(filter);
}, [filter]); // ✓ filter is used and declared

// BAD: Missing dependencies
useEffect(() => {
  fetchTodos(filter);
}, []); // ❌ filter used but not declared
```

**2. Cleanup Side Effects:**
```javascript
useEffect(() => {
  const subscription = eventBus.subscribe(handleEvent);

  return () => {
    subscription.unsubscribe(); // Cleanup
  };
}, []);
```

**3. Separate Concerns:**
```javascript
// GOOD: One concern per effect
useEffect(() => {
  fetchTodos();
}, [userId]);

useEffect(() => {
  logAnalytics('page_view');
}, [pathname]);

// BAD: Multiple unrelated concerns
useEffect(() => {
  fetchTodos();
  logAnalytics('page_view');
  startWebSocket();
}, [userId, pathname, wsConfig]); // Hard to reason about
```

## Component Composition Patterns

### 1. Children Prop (Slots)
```javascript
function Card({ title, children, footer }) {
  return (
    <div className="card">
      <h2>{title}</h2>
      <div className="card-body">
        {children}
      </div>
      {footer && <div className="card-footer">{footer}</div>}
    </div>
  );
}

// Usage
<Card
  title="Todo List"
  footer={<Button>Add Todo</Button>}
>
  <TodoList todos={todos} />
</Card>
```

### 2. Render Props (Advanced)
```javascript
function DataLoader({ url, children }) {
  const { data, loading, error } = useFetch(url);
  return children({ data, loading, error });
}

// Usage
<DataLoader url="/api/todos">
  {({ data, loading, error }) => {
    if (loading) return <Spinner />;
    if (error) return <Error />;
    return <TodoList todos={data} />;
  }}
</DataLoader>
```

### 3. Compound Components
```javascript
function Tabs({ children, defaultTab }) {
  const [activeTab, setActiveTab] = useState(defaultTab);

  return (
    <TabsContext.Provider value={{ activeTab, setActiveTab }}>
      {children}
    </TabsContext.Provider>
  );
}

Tabs.List = function TabsList({ children }) {
  return <div className="tabs-list">{children}</div>;
};

Tabs.Tab = function Tab({ id, children }) {
  const { activeTab, setActiveTab } = useTabsContext();
  return (
    <button
      className={activeTab === id ? 'active' : ''}
      onClick={() => setActiveTab(id)}
    >
      {children}
    </button>
  );
};

Tabs.Panel = function TabPanel({ id, children }) {
  const { activeTab } = useTabsContext();
  return activeTab === id ? <div>{children}</div> : null;
};

// Usage
<Tabs defaultTab="all">
  <Tabs.List>
    <Tabs.Tab id="all">All</Tabs.Tab>
    <Tabs.Tab id="pending">Pending</Tabs.Tab>
  </Tabs.List>
  <Tabs.Panel id="all">All todos...</Tabs.Panel>
  <Tabs.Panel id="pending">Pending todos...</Tabs.Panel>
</Tabs>
```

## Dependency Rules and Boundaries

### Import Rules

**Allowed:**
```javascript
// Components can import from:
import { Button } from '../../components/common/Button';      // ✓ Shared components
import { useTodos } from '../hooks/useTodos';                 // ✓ Same feature hooks
import { todoService } from '../services/todoService';        // ✓ Same feature services
import { formatDate } from '../../utils/formatDate';          // ✓ Shared utilities
import { API_BASE_URL } from '../../constants/apiEndpoints';  // ✓ Shared constants
```

**Prohibited:**
```javascript
// Components CANNOT import from:
import { TodoItem } from '../../features/todos/components/TodoItem'; // ❌ Other feature internals
import { authService } from '../../features/auth/services';          // ❌ Other feature services
```

**Exception - Feature Public API:**
```javascript
// OK if exported from feature's index.js
import { TodoListContainer } from '../../features/todos';  // ✓ Public API
```

### Layering Rules

**Top to Bottom (allowed dependencies):**
```
Containers → Hooks, Services, Components
Hooks → Services, Utilities
Services → API Client, Utilities
Components → Components (composition)
Utilities → (no dependencies)
```

**Bottom to Top (prohibited):**
```
Services ❌→ Hooks
Services ❌→ Components
Utilities ❌→ Hooks
Utilities ❌→ Components
```

## Error Handling and Loading States

### Component-Level Error Boundaries

```javascript
class ErrorBoundary extends React.Component {
  state = { hasError: false, error: null };

  static getDerivedStateFromError(error) {
    return { hasError: true, error };
  }

  componentDidCatch(error, errorInfo) {
    logErrorToService(error, errorInfo);
  }

  render() {
    if (this.state.hasError) {
      return <ErrorFallback error={this.state.error} />;
    }
    return this.props.children;
  }
}

// Usage
<ErrorBoundary>
  <TodoListContainer />
</ErrorBoundary>
```

### Async Error Handling Pattern

```javascript
function TodoListContainer() {
  const { data, loading, error } = useTodos();

  // Declarative error handling
  if (error) {
    return <ErrorMessage error={error} onRetry={refetch} />;
  }

  if (loading) {
    return <LoadingSpinner />;
  }

  return <TodoList todos={data} />;
}
```

### Loading State Patterns

**Skeleton Loaders (Preferred):**
```javascript
if (loading) {
  return <TodoListSkeleton />;
}
```

**Spinners (Simple):**
```javascript
if (loading) {
  return <Spinner />;
}
```

**Inline Loading (Partial Updates):**
```javascript
<Button disabled={loading}>
  {loading ? 'Saving...' : 'Save'}
</Button>
```

## Testing Boundaries

### What to Test at Each Layer

**Presentational Components:**
- Rendering with different props
- User interactions (clicks, input)
- Conditional rendering
- Accessibility

```javascript
test('TodoItem displays todo title', () => {
  render(<TodoItem todo={mockTodo} />);
  expect(screen.getByText(mockTodo.title)).toBeInTheDocument();
});

test('TodoItem calls onComplete when checkbox clicked', () => {
  const onComplete = jest.fn();
  render(<TodoItem todo={mockTodo} onComplete={onComplete} />);
  fireEvent.click(screen.getByRole('checkbox'));
  expect(onComplete).toHaveBeenCalledWith(mockTodo.id);
});
```

**Container Components:**
- Data fetching integration
- State management
- Error handling
- Loading states

```javascript
test('TodoListContainer fetches and displays todos', async () => {
  mockTodoService.getAll.mockResolvedValue([mockTodo]);
  render(<TodoListContainer />);

  expect(screen.getByText(/loading/i)).toBeInTheDocument();
  await waitFor(() => {
    expect(screen.getByText(mockTodo.title)).toBeInTheDocument();
  });
});
```

**Services:**
- API calls with correct parameters
- Response transformation
- Error handling

```javascript
test('todoService.create sends correct data', async () => {
  const todoData = { title: 'Test', description: 'Test todo' };
  mockApi.post.mockResolvedValue({ data: { id: 1, ...todoData } });

  const result = await todoService.create(todoData);

  expect(mockApi.post).toHaveBeenCalledWith('/api/todos', todoData);
  expect(result.id).toBe(1);
});
```

**Hooks:**
- State changes
- Side effects
- Return values

```javascript
test('useTodos returns loading state initially', () => {
  const { result } = renderHook(() => useTodos());
  expect(result.current.loading).toBe(true);
});
```

## Anti-Patterns to Avoid

### 1. God Components
```javascript
// BAD: Component does everything
function TodoPage() {
  // Data fetching, state, business logic, rendering all in one
  // 500+ lines of code
}

// GOOD: Separate concerns
function TodoPage() {
  return (
    <PageLayout>
      <TodoListContainer />
      <TodoStatsContainer />
    </PageLayout>
  );
}
```

### 2. Prop Drilling Hell
```javascript
// BAD: Passing props through many levels
<App>
  <Dashboard user={user} theme={theme}>
    <Sidebar user={user} theme={theme}>
      <Nav user={user} theme={theme}>
        <UserMenu user={user} theme={theme} />

// GOOD: Use context or composition
<ThemeProvider>
  <UserProvider>
    <App>
      <Dashboard>
        <Sidebar>
          <Nav>
            <UserMenu />
```

### 3. Mixed Responsibilities
```javascript
// BAD: Mixing data fetching in presentational component
function TodoList() {
  const [todos, setTodos] = useState([]);
  useEffect(() => { fetchTodos(); }, []); // ❌ Wrong layer
  return <ul>{todos.map(/* ... */)}</ul>;
}

// GOOD: Separate container and presentational
function TodoListContainer() {
  const { todos } = useTodos();
  return <TodoList todos={todos} />;
}

function TodoList({ todos }) {
  return <ul>{todos.map(/* ... */)}</ul>;
}
```

### 4. Tight Coupling to Backend
```javascript
// BAD: Components know about API details
function TodoItem({ todo }) {
  const handleDelete = () => {
    fetch(`${API_URL}/api/todos/${todo.id}`, { method: 'DELETE' });
  };
  // ...
}

// GOOD: Abstract API through service layer
function TodoItem({ todo, onDelete }) {
  return <button onClick={() => onDelete(todo.id)}>Delete</button>;
}
```

### 5. Premature Abstraction
```javascript
// BAD: Creating abstractions for single use
function useGenericDataFetcher(config) {
  // Complex generic logic for one use case
}

// GOOD: Keep it simple, extract when pattern emerges
function useTodos() {
  // Simple, specific logic
  // Extract common patterns after 3rd similar hook
}
```

### 6. State Duplication
```javascript
// BAD: Duplicating server state in local state
function TodoList() {
  const { todos } = useTodos(); // Server state
  const [localTodos, setLocalTodos] = useState(todos); // ❌ Duplicate
  // Now must sync localTodos with todos
}

// GOOD: Single source of truth
function TodoList() {
  const { todos } = useTodos(); // Server state
  const filteredTodos = useMemo(() => filterTodos(todos), [todos]); // Derive
}
```

### 7. Side Effects in Render
```javascript
// BAD: Side effects during render
function TodoList({ todos }) {
  todos.forEach(todo => {
    analytics.track('todo_viewed', { id: todo.id }); // ❌ Side effect in render
  });
  return <ul>...</ul>;
}

// GOOD: Side effects in useEffect
function TodoList({ todos }) {
  useEffect(() => {
    todos.forEach(todo => {
      analytics.track('todo_viewed', { id: todo.id });
    });
  }, [todos]);

  return <ul>...</ul>;
}
```

## Explicit Non-Goals

**This skill does NOT:**
- Define specific state management libraries (Redux, MobX, Zustand)
- Specify styling approaches (CSS-in-JS, CSS Modules, Tailwind)
- Define routing implementation details
- Mandate specific testing frameworks
- Define build configuration or bundler setup
- Specify performance optimization techniques (unless architectural)
- Define specific UI component libraries (Material-UI, Ant Design)
- Cover backend integration beyond API abstraction

**Focus ONLY on:**
- Component architecture and responsibilities
- State ownership and flow
- Data fetching patterns and boundaries
- Module organization and dependencies
- Separation of concerns
- Architectural patterns that ensure maintainability

## Architecture Decision Checklist

### Before Adding New Component
- [ ] Is this presentational or container?
- [ ] What are its responsibilities (single responsibility)?
- [ ] What props does it receive?
- [ ] Does it manage state? If yes, why?
- [ ] Is it reusable or feature-specific?
- [ ] Where should it live in folder structure?

### Before Adding State
- [ ] Is this server state, UI state, or shared state?
- [ ] Where should this state live (component, context, global)?
- [ ] Do siblings need this state? (lift to common parent)
- [ ] Can this be derived from other state?
- [ ] Is this state truly necessary or can props suffice?

### Before Adding Data Fetching
- [ ] Should this be in a hook or container?
- [ ] Is there an existing service for this API?
- [ ] How will loading, error, and success states be handled?
- [ ] Is cleanup needed (abort requests, unsubscribe)?
- [ ] Should this data be cached?

### Before Creating Abstraction
- [ ] Is this pattern used 3+ times? (rule of three)
- [ ] Will this make code more or less readable?
- [ ] Does this reduce or increase complexity?
- [ ] Is the abstraction's purpose clear?
- [ ] Can others understand and use this abstraction?

## Skill Authority

This skill defines the authoritative frontend architecture for the Todo application. All frontend code must comply with these architectural principles.

**Version**: 1.0.0
**Created**: 2025-12-31
**Precedence**: Architectural decisions override implementation convenience
