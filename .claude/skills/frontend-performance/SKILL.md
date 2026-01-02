---
name: frontend-performance
description: Use this skill when reviewing frontend for speed, before production release, when adding large features or components, or when improving user experience under slow networks. Ensures optimal frontend performance through rendering optimizations, bundle size management, and efficient asset loading without breaking functionality.
---

# Frontend Performance Skill

## Core Performance Principles

### 1. Measure First, Optimize Later
- Never optimize without data
- Identify actual bottlenecks before making changes
- Use profiling tools to find real issues
- Avoid premature optimization

### 2. User-Centric Performance Metrics
- **First Contentful Paint (FCP)**: < 1.8s
- **Largest Contentful Paint (LCP)**: < 2.5s
- **Time to Interactive (TTI)**: < 3.8s
- **Total Blocking Time (TBT)**: < 200ms
- **Cumulative Layout Shift (CLS)**: < 0.1

### 3. Progressive Enhancement
- Core functionality works on slow connections
- Enhanced features load progressively
- Graceful degradation for older browsers
- Resilient to JavaScript failures

### 4. Perceived Performance > Actual Performance
- Users care about how fast it *feels*
- Show loading indicators immediately
- Use skeleton screens over spinners
- Provide instant feedback for user actions

### 5. Performance Budgets
- **JavaScript Bundle**: < 200KB (gzipped)
- **Initial Page Load**: < 500KB total (all resources)
- **Time to Interactive**: < 3.5s on 3G
- **Lighthouse Score**: ≥ 90 (Performance)

## Rendering Optimization

### Component Memoization

**React.memo for Presentational Components:**
```javascript
// Use memo to prevent re-renders when props haven't changed
const TodoItem = React.memo(({ todo, onComplete, onDelete }) => {
  return (
    <li>
      <input
        type="checkbox"
        checked={todo.completed}
        onChange={() => onComplete(todo.id)}
      />
      <span>{todo.title}</span>
      <button onClick={() => onDelete(todo.id)}>Delete</button>
    </li>
  );
});

// Optional: Custom comparison function
const TodoItem = React.memo(
  ({ todo, onComplete, onDelete }) => { /* ... */ },
  (prevProps, nextProps) => {
    // Return true if props are equal (skip re-render)
    return (
      prevProps.todo.id === nextProps.todo.id &&
      prevProps.todo.completed === nextProps.todo.completed &&
      prevProps.todo.title === nextProps.todo.title
    );
  }
);
```

**When to use React.memo:**
- Presentational components that re-render often
- Components with expensive rendering
- List items that receive same props frequently
- Components deep in the tree with stable props

**When NOT to use React.memo:**
- Components that always re-render anyway
- Simple, cheap-to-render components
- Components with frequently changing props
- Premature optimization without profiling

### useMemo for Expensive Computations

```javascript
function TodoList({ todos, filter }) {
  // GOOD: Memoize expensive filtering/sorting
  const filteredTodos = useMemo(() => {
    return todos
      .filter(todo => {
        if (filter === 'completed') return todo.completed;
        if (filter === 'pending') return !todo.completed;
        return true;
      })
      .sort((a, b) => new Date(b.createdAt) - new Date(a.createdAt));
  }, [todos, filter]);

  return (
    <ul>
      {filteredTodos.map(todo => (
        <TodoItem key={todo.id} todo={todo} />
      ))}
    </ul>
  );
}

// BAD: Expensive computation on every render
function TodoList({ todos, filter }) {
  const filteredTodos = todos
    .filter(/* ... */)
    .sort(/* ... */); // Runs every render!

  return <ul>{/* ... */}</ul>;
}
```

**When to use useMemo:**
- Expensive calculations (filtering, sorting large arrays)
- Complex object transformations
- Dependencies that change infrequently
- Passing objects/arrays as props (referential equality)

**When NOT to use useMemo:**
- Simple calculations (addition, string concatenation)
- Dependencies that change on every render
- Premature optimization (measure first!)

### useCallback for Stable Callbacks

```javascript
function TodoListContainer() {
  const [todos, setTodos] = useState([]);

  // GOOD: Memoize callbacks passed to child components
  const handleComplete = useCallback((id) => {
    setTodos(prev =>
      prev.map(todo =>
        todo.id === id ? { ...todo, completed: true } : todo
      )
    );
  }, []); // No dependencies, stable reference

  const handleDelete = useCallback(async (id) => {
    await todoService.delete(id);
    setTodos(prev => prev.filter(todo => todo.id !== id));
  }, []);

  return (
    <TodoList
      todos={todos}
      onComplete={handleComplete}
      onDelete={handleDelete}
    />
  );
}
```

**When to use useCallback:**
- Callbacks passed to memoized child components
- Callbacks used in useEffect dependencies
- Event handlers for large lists
- Callbacks passed to third-party libraries

**When NOT to use useCallback:**
- Simple inline handlers in small components
- Callbacks that change on every render anyway
- Over-optimization without profiling

### Lazy Loading Components

```javascript
// Code splitting with React.lazy
const AddTodoForm = lazy(() => import('./components/AddTodoForm'));
const TodoStats = lazy(() => import('./components/TodoStats'));

function App() {
  const [showForm, setShowForm] = useState(false);

  return (
    <div>
      <Suspense fallback={<FormSkeleton />}>
        {showForm && <AddTodoForm />}
      </Suspense>

      <Suspense fallback={<div>Loading stats...</div>}>
        <TodoStats />
      </Suspense>
    </div>
  );
}
```

**What to lazy load:**
- Modal/dialog components (loaded on-demand)
- Routes (route-based code splitting)
- Below-the-fold content
- Admin panels or settings (infrequently used)
- Heavy third-party libraries

**What NOT to lazy load:**
- Critical above-the-fold content
- Small components (overhead > benefit)
- Frequently accessed components

### Virtualization for Long Lists

```javascript
// For lists > 100 items, use virtualization
import { FixedSizeList } from 'react-window';

function VirtualizedTodoList({ todos }) {
  const Row = ({ index, style }) => (
    <div style={style}>
      <TodoItem todo={todos[index]} />
    </div>
  );

  return (
    <FixedSizeList
      height={600}
      itemCount={todos.length}
      itemSize={60}
      width="100%"
    >
      {Row}
    </FixedSizeList>
  );
}
```

**When to virtualize:**
- Lists with 100+ items
- Infinite scroll scenarios
- Large datasets (e.g., 1000+ todos)
- Performance issues with large lists

**When NOT to virtualize:**
- Small lists (< 50 items)
- Server-side pagination already in place
- Adds unnecessary complexity for simple use cases

## State Management Performance

### Avoid Unnecessary Re-Renders

```javascript
// BAD: Creates new object on every render
function TodoList() {
  const config = { limit: 10, offset: 0 }; // New object every render!
  const { data } = useTodos(config);
  return <div>{/* ... */}</div>;
}

// GOOD: Stable reference
function TodoList() {
  const config = useMemo(() => ({ limit: 10, offset: 0 }), []);
  const { data } = useTodos(config);
  return <div>{/* ... */}</div>;
}

// BETTER: Primitive values
function TodoList() {
  const { data } = useTodos(10, 0);
  return <div>{/* ... */}</div>;
}
```

### Derived State vs Stored State

```javascript
// BAD: Storing derived state
function TodoList({ todos }) {
  const [completedCount, setCompletedCount] = useState(0);

  useEffect(() => {
    setCompletedCount(todos.filter(t => t.completed).length);
  }, [todos]); // Extra state + effect

  return <div>{completedCount} completed</div>;
}

// GOOD: Compute on render (cheap calculation)
function TodoList({ todos }) {
  const completedCount = todos.filter(t => t.completed).length;
  return <div>{completedCount} completed</div>;
}

// ALSO GOOD: Memoize if expensive
function TodoList({ todos }) {
  const completedCount = useMemo(
    () => todos.filter(t => t.completed).length,
    [todos]
  );
  return <div>{completedCount} completed</div>;
}
```

### State Colocation

```javascript
// BAD: Global state for local concern
function App() {
  const [isModalOpen, setIsModalOpen] = useState(false);
  return (
    <div>
      <TodoList />
      <AddButton onClick={() => setIsModalOpen(true)} />
      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} />
    </div>
  );
}

// GOOD: Colocate state with usage
function AddTodoSection() {
  const [isModalOpen, setIsModalOpen] = useState(false);
  return (
    <>
      <AddButton onClick={() => setIsModalOpen(true)} />
      <Modal isOpen={isModalOpen} onClose={() => setIsModalOpen(false)} />
    </>
  );
}

function App() {
  return (
    <div>
      <TodoList />
      <AddTodoSection />
    </div>
  );
}
```

### Context API Performance

```javascript
// BAD: Single context with everything
const AppContext = createContext();

function AppProvider({ children }) {
  const [user, setUser] = useState(null);
  const [todos, setTodos] = useState([]);
  const [theme, setTheme] = useState('light');
  const [settings, setSettings] = useState({});

  // Any state change re-renders ALL consumers!
  return (
    <AppContext.Provider value={{ user, todos, theme, settings, ... }}>
      {children}
    </AppContext.Provider>
  );
}

// GOOD: Separate contexts by concern
const UserContext = createContext();
const TodoContext = createContext();
const ThemeContext = createContext();

// Components only re-render when their context changes
function TodoList() {
  const { todos } = useContext(TodoContext); // Only todos changes
  return <ul>{/* ... */}</ul>;
}

function ThemeSwitcher() {
  const { theme, setTheme } = useContext(ThemeContext); // Only theme changes
  return <button onClick={() => setTheme('dark')}>Toggle</button>;
}
```

## Bundle Optimization

### Code Splitting Strategies

**1. Route-based splitting:**
```javascript
// Split by route (most impactful)
const TodosPage = lazy(() => import('./pages/TodosPage'));
const StatsPage = lazy(() => import('./pages/StatsPage'));
const SettingsPage = lazy(() => import('./pages/SettingsPage'));

function App() {
  return (
    <Router>
      <Suspense fallback={<PageLoader />}>
        <Routes>
          <Route path="/" element={<TodosPage />} />
          <Route path="/stats" element={<StatsPage />} />
          <Route path="/settings" element={<SettingsPage />} />
        </Routes>
      </Suspense>
    </Router>
  );
}
```

**2. Feature-based splitting:**
```javascript
// Split large features
const RichTextEditor = lazy(() => import('./components/RichTextEditor'));
const ChartDashboard = lazy(() => import('./components/ChartDashboard'));

function TodoDescription({ onEdit }) {
  const [isEditing, setIsEditing] = useState(false);

  return (
    <div>
      {isEditing ? (
        <Suspense fallback={<TextareaSkeleton />}>
          <RichTextEditor />
        </Suspense>
      ) : (
        <p onClick={() => setIsEditing(true)}>Click to edit</p>
      )}
    </div>
  );
}
```

**3. Vendor splitting (build configuration):**
```javascript
// Vite config example
export default {
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          // Separate vendor chunks
          'vendor-react': ['react', 'react-dom'],
          'vendor-utils': ['date-fns', 'lodash-es'],
        },
      },
    },
  },
};
```

### Tree Shaking

```javascript
// GOOD: Named imports (tree-shakeable)
import { formatDate } from 'date-fns';
import { debounce } from 'lodash-es';

// BAD: Default imports (entire library)
import _ from 'lodash'; // Imports entire lodash!
import moment from 'moment'; // Imports entire moment!

// GOOD: Individual lodash packages
import debounce from 'lodash-es/debounce';

// GOOD: Use lightweight alternatives
import dayjs from 'dayjs'; // Much smaller than moment
```

### Bundle Size Limits

**Per-Route Budgets:**
```
Main route:      < 150KB (gzipped)
Secondary route: < 100KB (gzipped)
Vendor chunks:   < 150KB (gzipped)
Total initial:   < 200KB (gzipped)
```

**Analyze Bundle:**
```bash
# Use bundle analyzer
npm install --save-dev vite-plugin-bundle-analyzer

# Identify large dependencies
# Replace with lighter alternatives when possible
```

### Dynamic Imports for Heavy Libraries

```javascript
// Heavy library loaded only when needed
async function exportToCSV(data) {
  // Load library on-demand
  const Papa = await import('papaparse');
  const csv = Papa.unparse(data);
  downloadFile(csv, 'todos.csv');
}

// Heavy date formatting loaded conditionally
async function formatComplexDate(date) {
  const { format } = await import('date-fns');
  return format(date, 'PPPppp');
}
```

## Asset Optimization

### Image Optimization

```html
<!-- Use modern formats with fallbacks -->
<picture>
  <source srcset="image.avif" type="image/avif" />
  <source srcset="image.webp" type="image/webp" />
  <img src="image.jpg" alt="Description" loading="lazy" />
</picture>

<!-- Responsive images -->
<img
  srcset="
    small.jpg 400w,
    medium.jpg 800w,
    large.jpg 1200w
  "
  sizes="
    (max-width: 640px) 400px,
    (max-width: 1024px) 800px,
    1200px
  "
  src="medium.jpg"
  alt="Description"
  loading="lazy"
/>

<!-- Lazy load images below the fold -->
<img src="image.jpg" alt="Description" loading="lazy" />
```

**Image Optimization Checklist:**
- [ ] Compress images (TinyPNG, ImageOptim)
- [ ] Use appropriate formats (WebP, AVIF for modern browsers)
- [ ] Lazy load below-the-fold images
- [ ] Use responsive images (srcset, sizes)
- [ ] Specify width and height to prevent CLS
- [ ] Use CDN for image delivery

### Font Optimization

```css
/* Preload critical fonts */
<link
  rel="preload"
  href="/fonts/inter-var.woff2"
  as="font"
  type="font/woff2"
  crossorigin
/>

/* Use font-display: swap */
@font-face {
  font-family: 'Inter';
  src: url('/fonts/inter-var.woff2') format('woff2');
  font-display: swap; /* Show fallback immediately */
  font-weight: 100 900;
}

/* Subset fonts (only include needed characters) */
/* Use tools like glyphhanger or subsetting services */

/* Variable fonts (single file for all weights) */
@font-face {
  font-family: 'Inter';
  src: url('/fonts/inter-var.woff2') format('woff2');
  font-weight: 100 900; /* All weights in one file */
}
```

**Font Loading Strategy:**
1. System fonts for instant rendering
2. Preload critical custom fonts
3. Use `font-display: swap`
4. Subset fonts to reduce size
5. Use variable fonts when possible

### Script Loading

```html
<!-- Critical inline scripts in <head> -->
<script>
  // Minimal theme detection
  const theme = localStorage.getItem('theme') || 'light';
  document.documentElement.className = theme;
</script>

<!-- Defer non-critical scripts -->
<script src="/analytics.js" defer></script>

<!-- Async for independent scripts -->
<script src="/third-party.js" async></script>

<!-- Preconnect to third-party domains -->
<link rel="preconnect" href="https://api.example.com" />
<link rel="dns-prefetch" href="https://cdn.example.com" />
```

## Network Performance

### Caching Strategies

```javascript
// Service Worker caching (if using PWA)
// Cache static assets aggressively
const CACHE_NAME = 'todo-app-v1';
const STATIC_ASSETS = [
  '/',
  '/index.html',
  '/styles.css',
  '/main.js',
  '/fonts/inter-var.woff2',
];

// Cache-first for static assets
// Network-first for API calls
```

**HTTP Caching Headers:**
```
# Static assets (immutable, versioned)
Cache-Control: public, max-age=31536000, immutable

# HTML (revalidate on every request)
Cache-Control: no-cache

# API responses (short-lived)
Cache-Control: private, max-age=300
```

### Compression

```javascript
// Enable gzip/brotli compression at server level
// Vite automatically compresses in production

// Ensure all text assets are compressed:
// - HTML, CSS, JavaScript
// - JSON API responses
// - SVG images
```

### HTTP/2 Considerations

- Multiplexing: Multiple requests over single connection
- Server push: Push critical resources (use sparingly)
- Header compression: Reduced overhead
- No need for domain sharding or sprite sheets

## Perceived Performance

### Skeleton Screens

```javascript
// Better than spinners - show structure immediately
function TodoListSkeleton() {
  return (
    <div className="todo-list-skeleton">
      {[...Array(5)].map((_, i) => (
        <div key={i} className="skeleton-item">
          <div className="skeleton-checkbox" />
          <div className="skeleton-text" />
          <div className="skeleton-button" />
        </div>
      ))}
    </div>
  );
}

function TodoList() {
  const { data, loading } = useTodos();

  if (loading) return <TodoListSkeleton />;
  return <ul>{data.map(/* ... */)}</ul>;
}
```

```css
.skeleton-text,
.skeleton-checkbox,
.skeleton-button {
  background: linear-gradient(
    90deg,
    #f0f0f0 25%,
    #e0e0e0 50%,
    #f0f0f0 75%
  );
  background-size: 200% 100%;
  animation: loading 1.5s infinite;
}

@keyframes loading {
  0% { background-position: 200% 0; }
  100% { background-position: -200% 0; }
}
```

### Optimistic Updates

```javascript
// Update UI immediately, rollback on error
async function handleToggleComplete(todo) {
  // Optimistic update
  setTodos(prev =>
    prev.map(t =>
      t.id === todo.id ? { ...t, completed: !t.completed } : t
    )
  );

  try {
    await todoService.update(todo.id, { completed: !todo.completed });
  } catch (error) {
    // Rollback on error
    setTodos(prev =>
      prev.map(t => t.id === todo.id ? todo : t)
    );
    showError('Failed to update todo');
  }
}
```

### Progressive Loading

```javascript
// Load critical content first, enhance progressively
function TodoPage() {
  return (
    <>
      {/* Critical: Load immediately */}
      <TodoList />

      {/* Nice-to-have: Load after */}
      <Suspense fallback={null}>
        <TodoStats />
      </Suspense>

      {/* Optional: Load on interaction */}
      <Suspense fallback={null}>
        <TodoExportButton />
      </Suspense>
    </>
  );
}
```

### Instant Feedback

```javascript
// Provide immediate visual feedback
function AddTodoButton({ onClick }) {
  const [isLoading, setIsLoading] = useState(false);

  const handleClick = async () => {
    setIsLoading(true); // Immediate feedback
    try {
      await onClick();
    } finally {
      setIsLoading(false);
    }
  };

  return (
    <button onClick={handleClick} disabled={isLoading}>
      {isLoading ? (
        <>
          <Spinner /> Saving...
        </>
      ) : (
        'Add Todo'
      )}
    </button>
  );
}
```

## Performance Budgets and Metrics

### Performance Budgets

```
Metric                    Target       Maximum
────────────────────────────────────────────────
First Contentful Paint    < 1.5s       < 2.0s
Largest Contentful Paint  < 2.0s       < 2.5s
Time to Interactive       < 3.0s       < 4.0s
Total Blocking Time       < 150ms      < 300ms
Cumulative Layout Shift   < 0.05       < 0.1

JavaScript Bundle         < 150KB      < 200KB
CSS Bundle               < 30KB       < 50KB
Total Page Weight        < 400KB      < 500KB
API Response Time        < 200ms      < 500ms
```

### Measuring Performance

**Chrome DevTools:**
```javascript
// Performance tab
// - Record page load
// - Identify long tasks (> 50ms)
// - Analyze flame chart for bottlenecks

// Lighthouse
// - Performance score
// - Opportunities for improvement
// - Diagnostics

// Performance Monitor
// - CPU usage
// - JS heap size
// - DOM nodes
// - Layout/frame rate
```

**User Timing API:**
```javascript
// Measure custom metrics
performance.mark('todos-fetch-start');
await fetchTodos();
performance.mark('todos-fetch-end');

performance.measure(
  'todos-fetch',
  'todos-fetch-start',
  'todos-fetch-end'
);

const measure = performance.getEntriesByName('todos-fetch')[0];
console.log(`Todos fetch took ${measure.duration}ms`);
```

**Web Vitals:**
```javascript
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals';

getCLS(console.log);
getFID(console.log);
getFCP(console.log);
getLCP(console.log);
getTTFB(console.log);
```

## Common Performance Anti-Patterns

### 1. Inline Function in Render
```javascript
// BAD: Creates new function on every render
function TodoList({ todos }) {
  return (
    <ul>
      {todos.map(todo => (
        <TodoItem
          key={todo.id}
          todo={todo}
          onComplete={() => handleComplete(todo.id)} // New function!
        />
      ))}
    </ul>
  );
}

// GOOD: Stable callback
function TodoList({ todos }) {
  const handleComplete = useCallback((id) => {
    // Handle completion
  }, []);

  return (
    <ul>
      {todos.map(todo => (
        <TodoItem
          key={todo.id}
          todo={todo}
          onComplete={handleComplete}
        />
      ))}
    </ul>
  );
}
```

### 2. Missing Keys in Lists
```javascript
// BAD: Index as key (causes re-renders)
{todos.map((todo, index) => (
  <TodoItem key={index} todo={todo} />
))}

// GOOD: Stable unique key
{todos.map(todo => (
  <TodoItem key={todo.id} todo={todo} />
))}
```

### 3. Large Bundle Imports
```javascript
// BAD: Import entire library
import _ from 'lodash';
import moment from 'moment';

// GOOD: Import specific functions
import debounce from 'lodash-es/debounce';
import { formatDistanceToNow } from 'date-fns';
```

### 4. Not Debouncing/Throttling
```javascript
// BAD: Expensive operation on every keystroke
function SearchInput() {
  const [query, setQuery] = useState('');

  const handleChange = (e) => {
    setQuery(e.target.value);
    searchTodos(e.target.value); // Called on every keystroke!
  };

  return <input onChange={handleChange} />;
}

// GOOD: Debounced search
function SearchInput() {
  const [query, setQuery] = useState('');

  const debouncedSearch = useMemo(
    () => debounce((value) => searchTodos(value), 300),
    []
  );

  const handleChange = (e) => {
    setQuery(e.target.value);
    debouncedSearch(e.target.value);
  };

  return <input value={query} onChange={handleChange} />;
}
```

### 5. Unnecessary useEffect
```javascript
// BAD: useEffect for derived state
function TodoList({ todos }) {
  const [count, setCount] = useState(0);

  useEffect(() => {
    setCount(todos.length);
  }, [todos]);

  return <div>{count} todos</div>;
}

// GOOD: Compute directly
function TodoList({ todos }) {
  const count = todos.length;
  return <div>{count} todos</div>;
}
```

### 6. Over-Fetching Data
```javascript
// BAD: Fetch all fields even if not needed
const query = `
  query GetTodos {
    todos {
      id
      title
      description
      status
      createdAt
      updatedAt
      userId
      tags
      attachments
      comments
    }
  }
`;

// GOOD: Fetch only needed fields
const query = `
  query GetTodosList {
    todos {
      id
      title
      status
    }
  }
`;
```

### 7. Blocking Main Thread
```javascript
// BAD: Heavy computation on main thread
function processLargeDataset(data) {
  // Blocks UI for 2 seconds
  return data.map(item => heavyTransformation(item));
}

// GOOD: Use Web Worker for heavy computation
const worker = new Worker('data-processor.worker.js');

function processLargeDataset(data) {
  return new Promise((resolve) => {
    worker.postMessage(data);
    worker.onmessage = (e) => resolve(e.data);
  });
}

// ALSO GOOD: Chunk the work
async function processLargeDataset(data) {
  const chunkSize = 100;
  const results = [];

  for (let i = 0; i < data.length; i += chunkSize) {
    const chunk = data.slice(i, i + chunkSize);
    results.push(...chunk.map(heavyTransformation));

    // Yield to main thread
    await new Promise(resolve => setTimeout(resolve, 0));
  }

  return results;
}
```

## Todo App Specific Optimizations

### Optimizing Todo List Rendering

```javascript
// Memoize individual todo items
const TodoItem = React.memo(({ todo, onComplete, onDelete }) => {
  return (
    <li>
      <input
        type="checkbox"
        checked={todo.completed}
        onChange={() => onComplete(todo.id)}
      />
      <span>{todo.title}</span>
      <button onClick={() => onDelete(todo.id)}>Delete</button>
    </li>
  );
});

// Virtualize for large lists
function TodoList({ todos }) {
  if (todos.length > 100) {
    return <VirtualizedTodoList todos={todos} />;
  }

  return (
    <ul>
      {todos.map(todo => (
        <TodoItem key={todo.id} todo={todo} />
      ))}
    </ul>
  );
}
```

### Lazy Load Add Todo Form

```javascript
const AddTodoForm = lazy(() => import('./AddTodoForm'));

function App() {
  const [showForm, setShowForm] = useState(false);

  return (
    <div>
      <button onClick={() => setShowForm(true)}>Add Todo</button>

      {showForm && (
        <Suspense fallback={<FormSkeleton />}>
          <AddTodoForm onClose={() => setShowForm(false)} />
        </Suspense>
      )}
    </div>
  );
}
```

### Optimistic Todo Updates

```javascript
function useTodoActions() {
  const [todos, setTodos] = useState([]);

  const addTodo = useCallback(async (newTodo) => {
    const tempId = `temp-${Date.now()}`;
    const optimisticTodo = { ...newTodo, id: tempId, createdAt: new Date() };

    // Add immediately
    setTodos(prev => [optimisticTodo, ...prev]);

    try {
      const savedTodo = await todoService.create(newTodo);
      // Replace temp with real
      setTodos(prev =>
        prev.map(t => t.id === tempId ? savedTodo : t)
      );
    } catch (error) {
      // Remove temp on error
      setTodos(prev => prev.filter(t => t.id !== tempId));
      throw error;
    }
  }, []);

  return { todos, addTodo };
}
```

### Debounced Search

```javascript
function TodoSearch({ onSearch }) {
  const [query, setQuery] = useState('');

  const debouncedSearch = useMemo(
    () => debounce((value) => onSearch(value), 300),
    [onSearch]
  );

  useEffect(() => {
    return () => debouncedSearch.cancel();
  }, [debouncedSearch]);

  const handleChange = (e) => {
    const value = e.target.value;
    setQuery(value);
    debouncedSearch(value);
  };

  return (
    <input
      type="search"
      value={query}
      onChange={handleChange}
      placeholder="Search todos..."
    />
  );
}
```

## Explicit Non-Goals

**This skill does NOT:**
- Cover backend performance optimization (API, database, caching)
- Mandate specific bundlers (Webpack, Vite, Rollup)
- Require complex build pipelines or CDN setup
- Cover server-side rendering (SSR) or static site generation (SSG)
- Mandate specific performance monitoring services
- Cover mobile app performance (React Native, etc.)
- Require advanced techniques like WebAssembly or Web Workers for simple apps
- Define infrastructure or deployment performance

**Focus ONLY on:**
- Frontend rendering performance
- Component optimization (memoization, lazy loading)
- Bundle size and code splitting
- Asset optimization (images, fonts, scripts)
- Perceived performance (loading states, skeletons, optimistic updates)
- Network efficiency (caching, compression)
- Practical, high-impact optimizations for Todo app
- Performance budgets and measurement

## Performance Optimization Checklist

### Before Production Release
- [ ] Bundle size < 200KB (gzipped)
- [ ] Lighthouse performance score ≥ 90
- [ ] LCP < 2.5s on 3G
- [ ] No layout shifts (CLS < 0.1)
- [ ] Images optimized and lazy loaded
- [ ] Fonts optimized with font-display: swap
- [ ] Code splitting implemented for routes
- [ ] Unnecessary re-renders eliminated
- [ ] Heavy computations memoized
- [ ] Large lists virtualized (if > 100 items)

### When Adding New Features
- [ ] Lazy load if not critical
- [ ] Use React.memo for expensive components
- [ ] Debounce/throttle frequent operations
- [ ] Avoid inline functions in lists
- [ ] Use stable keys for lists
- [ ] Profile before and after changes
- [ ] Check bundle size impact

### Ongoing Monitoring
- [ ] Monitor bundle size on every build
- [ ] Track Core Web Vitals in production
- [ ] Profile performance periodically
- [ ] Review Lighthouse reports
- [ ] Test on slow devices/networks
- [ ] Monitor user-reported performance issues

## Skill Authority

This skill defines performance optimization standards for the Todo application frontend. All performance improvements must maintain functionality and code quality.

**Version**: 1.0.0
**Created**: 2025-12-31
**Target**: Lighthouse Performance Score ≥ 90, LCP < 2.5s, Bundle < 200KB
