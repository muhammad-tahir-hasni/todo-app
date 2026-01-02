---
name: Performance-Optimizer-Skill
description: |
  Optimize frontend and backend performance for the Todo application. Provides database query
  optimization, indexing strategies, caching mechanisms (Redis, CDN, HTTP), frontend code splitting,
  lazy loading, asset optimization, and performance monitoring. Use this skill when improving app
  speed, analyzing performance metrics, or preparing for production release. Ensures optimizations
  maintain functionality and user experience while meeting performance budgets.
---

# Performance-Optimizer-Skill

## Purpose

This skill defines comprehensive patterns and best practices for optimizing application performance across the entire stack. It ensures the Todo application delivers fast, responsive experiences through database optimization, strategic caching, efficient frontend asset delivery, and continuous performance monitoring.

## When to Use This Skill

**Triggers:**
- Improving app speed or responsiveness (reduce page load time, API latency)
- Analyzing performance metrics (Core Web Vitals, API response times below targets)
- Preparing for production release (optimize before launch, capacity planning)
- Adding new features that may impact performance (large datasets, complex queries, heavy components)
- Responding to user complaints about slowness
- Scaling application to handle increased traffic

**Examples:**
- "Todo list loads slowly with 1000+ tasks" → Implement pagination, indexes, lazy loading
- "API response time p95 is 2 seconds" → Add caching, optimize queries, use connection pooling
- "Bundle size is 5MB" → Code splitting, tree shaking, lazy load components
- "Lighthouse score is 45" → Optimize images, critical CSS, reduce JavaScript

## Core Principles

### 1. Measure First, Optimize Later
Never optimize without data. Measure before and after to validate improvements.

**Measurement Tools:**
- **Frontend**: Lighthouse, Chrome DevTools, WebPageTest, Real User Monitoring (RUM)
- **Backend**: Application Performance Monitoring (APM), database query analyzers, profilers
- **Network**: Chrome DevTools Network tab, HAR files

**Workflow:**
```
1. Measure baseline (e.g., Lighthouse score: 45, API p95: 2000ms)
2. Identify bottleneck (e.g., large JavaScript bundle: 5MB)
3. Set target (e.g., bundle < 500KB, score > 90)
4. Implement optimization (e.g., code splitting, lazy loading)
5. Measure result (e.g., bundle: 450KB, score: 92)
6. Document improvement (e.g., 90% reduction, 47-point increase)
```

### 2. User-Perceived Performance > Actual Performance
Optimize for how fast the app *feels*, not just objective metrics.

**Perception Techniques:**
- **Optimistic UI**: Show result immediately, sync in background
- **Skeleton Screens**: Show content placeholders while loading
- **Progress Indicators**: Show spinners for operations >300ms
- **Instant Feedback**: Acknowledge user actions within 100ms
- **Perceived Speed**: Load critical content first, defer non-critical

**Example:**
```typescript
// ❌ Bad: User waits for server response
const handleCreateTodo = async (title: string) => {
  const newTodo = await api.createTodo({ title });
  setTodos([...todos, newTodo]);
};

// ✅ Good: Optimistic update (instant feedback)
const handleCreateTodo = async (title: string) => {
  const tempId = generateTempId();
  const optimisticTodo = { id: tempId, title, status: 'pending' };

  // Show immediately
  setTodos([...todos, optimisticTodo]);

  try {
    // Sync in background
    const newTodo = await api.createTodo({ title });
    setTodos(todos.map(t => t.id === tempId ? newTodo : t));
  } catch (error) {
    // Rollback on error
    setTodos(todos.filter(t => t.id !== tempId));
    showError('Failed to create todo');
  }
};
```

### 3. Progressive Enhancement
Start with a fast baseline, add enhancements for capable devices.

**Layers:**
1. **Core Experience** (works everywhere): Basic HTML, critical CSS, essential JS
2. **Enhanced Experience** (modern browsers): Interactive features, animations, real-time updates
3. **Premium Experience** (powerful devices): Advanced features, high-res images, offline support

### 4. Performance Budgets
Set measurable limits to prevent performance regression.

**Budget Targets:**
```yaml
Frontend:
  - Bundle Size (JS): < 500 KB (gzipped)
  - Bundle Size (CSS): < 100 KB (gzipped)
  - First Contentful Paint (FCP): < 1.5s
  - Largest Contentful Paint (LCP): < 2.5s
  - Time to Interactive (TTI): < 3.5s
  - Cumulative Layout Shift (CLS): < 0.1
  - Lighthouse Score: > 90

Backend:
  - API Response Time (p50): < 200ms
  - API Response Time (p95): < 500ms
  - API Response Time (p99): < 1000ms
  - Database Query Time (p95): < 100ms
  - Time to First Byte (TTFB): < 600ms

Network:
  - Total Page Size: < 2 MB
  - Number of Requests: < 50
  - Image Size: < 500 KB total
```

## Database Optimization

### Query Optimization

**1. Use Indexes for Frequently Queried Columns**

```sql
-- ❌ Bad: No index on user_id (full table scan)
SELECT * FROM todos WHERE user_id = '123e4567-e89b-12d3-a456-426614174000';
-- Execution time: 2500ms (1M rows)

-- ✅ Good: Index on user_id
CREATE INDEX idx_todos_user_id ON todos(user_id);
SELECT * FROM todos WHERE user_id = '123e4567-e89b-12d3-a456-426614174000';
-- Execution time: 12ms (uses index)
```

**2. Composite Indexes for Multi-Column Queries**

```sql
-- Common query: Filter by user and status
SELECT * FROM todos WHERE user_id = ? AND status = 'pending';

-- ✅ Composite index (most selective column first)
CREATE INDEX idx_todos_user_status ON todos(user_id, status);

-- Even better: Include frequently selected columns (covering index)
CREATE INDEX idx_todos_user_status_covering ON todos(user_id, status)
INCLUDE (id, title, priority, due_date, created_at);
-- PostgreSQL can satisfy query entirely from index (no table lookup)
```

**3. Avoid N+1 Queries (Use Eager Loading)**

```python
# ❌ Bad: N+1 query problem
todos = db.query(Todo).filter(Todo.user_id == user_id).all()  # 1 query
for todo in todos:
    tags = todo.tags  # N queries (one per todo)
# Total: 1 + N queries (1 + 100 = 101 queries for 100 todos)

# ✅ Good: Eager loading with joinedload
from sqlalchemy.orm import joinedload

todos = db.query(Todo).options(joinedload(Todo.tags)).filter(
    Todo.user_id == user_id
).all()
# Total: 2 queries (1 for todos, 1 for all tags via JOIN)
```

**4. Use SELECT Specific Columns (Not SELECT *)**

```python
# ❌ Bad: Fetch all columns (including large description field)
todos = db.query(Todo).all()  # Fetches id, title, description (5KB), status, etc.

# ✅ Good: Select only needed columns
todos = db.query(Todo.id, Todo.title, Todo.status).all()
# 90% smaller payload
```

**5. Pagination for Large Result Sets**

```python
# ❌ Bad: Fetch all todos (1M rows, 5GB)
todos = db.query(Todo).filter(Todo.user_id == user_id).all()

# ✅ Good: Cursor-based pagination
from sqlalchemy import and_

def get_todos_page(user_id: UUID, cursor: datetime = None, limit: int = 20):
    query = db.query(Todo).filter(Todo.user_id == user_id)

    if cursor:
        query = query.filter(Todo.created_at < cursor)

    todos = query.order_by(Todo.created_at.desc()).limit(limit).all()

    next_cursor = todos[-1].created_at if todos else None
    return todos, next_cursor
```

**6. Use EXPLAIN ANALYZE**

```sql
-- Analyze query performance
EXPLAIN ANALYZE
SELECT * FROM todos
WHERE user_id = '123e4567-e89b-12d3-a456-426614174000'
  AND status = 'pending';

-- Output shows:
-- - Seq Scan (bad) vs Index Scan (good)
-- - Execution time
-- - Rows scanned vs returned
```

### Indexing Strategies

**Indexes to Create:**

```sql
-- 1. Primary keys (automatically indexed)
-- Already exists: PRIMARY KEY (id)

-- 2. Foreign keys (for joins and filters)
CREATE INDEX idx_todos_user_id ON todos(user_id);
CREATE INDEX idx_todos_list_id ON todos(list_id);
CREATE INDEX idx_todos_parent_id ON todos(parent_id);

-- 3. Frequently filtered columns
CREATE INDEX idx_todos_status ON todos(status);
CREATE INDEX idx_todos_priority ON todos(priority);

-- 4. Date ranges (due_date queries)
CREATE INDEX idx_todos_due_date ON todos(due_date) WHERE due_date IS NOT NULL;

-- 5. Composite indexes for common queries
CREATE INDEX idx_todos_user_status ON todos(user_id, status);
CREATE INDEX idx_todos_user_due_date ON todos(user_id, due_date);
CREATE INDEX idx_todos_user_priority ON todos(user_id, priority);

-- 6. Full-text search (for title/description search)
CREATE INDEX idx_todos_search ON todos USING GIN(to_tsvector('english', title || ' ' || COALESCE(description, '')));
```

**Index Maintenance:**

```sql
-- Monitor index usage
SELECT schemaname, tablename, indexname, idx_scan, idx_tup_read, idx_tup_fetch
FROM pg_stat_user_indexes
WHERE schemaname = 'public'
ORDER BY idx_scan ASC;
-- Indexes with idx_scan = 0 are never used (consider dropping)

-- Find missing indexes (slow queries without indexes)
SELECT * FROM pg_stat_statements
WHERE mean_exec_time > 100  -- Queries >100ms
ORDER BY mean_exec_time DESC;
```

### Connection Pooling

```python
# ✅ Use connection pooling (SQLAlchemy)
from sqlalchemy import create_engine
from sqlalchemy.pool import QueuePool

engine = create_engine(
    DATABASE_URL,
    poolclass=QueuePool,
    pool_size=20,          # Max connections in pool
    max_overflow=10,       # Additional connections if pool full
    pool_timeout=30,       # Wait 30s for connection
    pool_recycle=3600,     # Recycle connections after 1 hour
    pool_pre_ping=True,    # Verify connection before using
)

# Benefits:
# - Reuse connections (avoid TCP handshake overhead)
# - Limit total connections (prevent database overload)
# - Automatic reconnection (handle connection failures)
```

## Caching Strategies

### Application-Level Caching (Redis)

**1. Cache Frequently Accessed Data**

```python
import redis
import json
from functools import wraps

redis_client = redis.Redis(host='localhost', port=6379, db=0)

def cache_result(ttl: int = 300):
    """Cache function result in Redis for `ttl` seconds"""
    def decorator(func):
        @wraps(func)
        async def wrapper(*args, **kwargs):
            # Generate cache key from function name and arguments
            cache_key = f"{func.__name__}:{args}:{kwargs}"

            # Check cache
            cached = redis_client.get(cache_key)
            if cached:
                return json.loads(cached)

            # Cache miss: execute function
            result = await func(*args, **kwargs)

            # Store in cache
            redis_client.setex(cache_key, ttl, json.dumps(result))

            return result
        return wrapper
    return decorator

@cache_result(ttl=300)  # Cache for 5 minutes
async def get_user_todos(user_id: UUID) -> List[Todo]:
    """Fetch user todos (cached)"""
    return db.query(Todo).filter(Todo.user_id == user_id).all()
```

**2. Cache Invalidation Strategies**

```python
class TodoService:
    def create_todo(self, user_id: UUID, todo_data: TodoCreate):
        """Create todo and invalidate cache"""
        todo = Todo(**todo_data.dict(), user_id=user_id)
        db.add(todo)
        db.commit()

        # Invalidate user's todo cache
        redis_client.delete(f"get_user_todos:({user_id},):{{}}")

        return todo

    def update_todo(self, todo_id: UUID, updates: TodoUpdate):
        """Update todo and invalidate cache"""
        todo = db.query(Todo).get(todo_id)
        # ... update todo

        # Invalidate cache
        redis_client.delete(f"get_user_todos:({todo.user_id},):{{}}")
        redis_client.delete(f"get_todo:{(todo_id,)}:{{}}")

        return todo
```

**3. Cache Popular Aggregations**

```python
@cache_result(ttl=600)  # 10 minutes
async def get_user_stats(user_id: UUID) -> dict:
    """Get user statistics (expensive aggregation, cached)"""
    total = db.query(Todo).filter(Todo.user_id == user_id).count()
    completed = db.query(Todo).filter(
        Todo.user_id == user_id,
        Todo.status == 'completed'
    ).count()
    pending = total - completed

    return {
        'total': total,
        'completed': completed,
        'pending': pending,
        'completion_rate': completed / total if total > 0 else 0
    }
```

### HTTP Caching (Browser Cache)

**Backend: Set Cache-Control Headers**

```python
from fastapi import Response

@router.get("/todos/{todo_id}")
async def get_todo(todo_id: UUID, response: Response):
    """Get todo with HTTP caching"""
    todo = db.query(Todo).get(todo_id)

    # Set cache headers
    response.headers["Cache-Control"] = "private, max-age=300"  # Cache for 5 min
    response.headers["ETag"] = f'"{todo.updated_at.isoformat()}"'  # Version tag

    return todo

@router.get("/static/logo.png")
async def get_logo(response: Response):
    """Serve static asset with long cache"""
    response.headers["Cache-Control"] = "public, max-age=31536000, immutable"
    # Cache for 1 year (asset has versioned filename like logo.v2.png)
    # ...
```

**Frontend: Respect Cache Headers**

```typescript
// Browsers automatically cache based on Cache-Control headers
// No code needed! Just ensure backend sets correct headers.

// For manual control (Service Workers):
self.addEventListener('fetch', (event) => {
  event.respondWith(
    caches.match(event.request).then((cachedResponse) => {
      // Return cached response if available
      if (cachedResponse) {
        return cachedResponse;
      }

      // Fetch from network and cache
      return fetch(event.request).then((response) => {
        return caches.open('v1').then((cache) => {
          cache.put(event.request, response.clone());
          return response;
        });
      });
    })
  );
});
```

### CDN Caching (Static Assets)

```nginx
# nginx configuration for static assets
location /static/ {
    alias /app/static/;

    # Long cache for versioned assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Short cache for HTML (may change)
    location ~* \.html$ {
        expires 5m;
        add_header Cache-Control "public, must-revalidate";
    }
}

# CDN setup (Cloudflare, AWS CloudFront, Fastly)
# 1. Upload static assets to CDN
# 2. Update frontend to use CDN URLs:
#    <script src="https://cdn.todoapp.com/static/bundle.js"></script>
# 3. CDN caches assets globally (edge locations)
# 4. Users download from nearest edge (reduced latency)
```

### Query Result Caching (Database)

```python
# Use Redis to cache expensive queries
def get_popular_tags(limit: int = 10) -> List[str]:
    """Get most popular tags (cached for 1 hour)"""
    cache_key = f"popular_tags:{limit}"

    cached = redis_client.get(cache_key)
    if cached:
        return json.loads(cached)

    # Expensive query: count tag usage across all todos
    result = db.execute("""
        SELECT tags.name, COUNT(*) as usage_count
        FROM tags
        JOIN todo_tags ON tags.id = todo_tags.tag_id
        GROUP BY tags.name
        ORDER BY usage_count DESC
        LIMIT :limit
    """, {"limit": limit})

    tags = [row.name for row in result]

    redis_client.setex(cache_key, 3600, json.dumps(tags))  # Cache 1 hour

    return tags
```

## Backend Performance

### API Response Optimization

**1. Pagination (Limit Response Size)**

```python
from pydantic import BaseModel

class PaginationParams(BaseModel):
    page: int = 1
    limit: int = 20
    max_limit: int = 100

@router.get("/todos")
async def list_todos(
    pagination: PaginationParams = Depends(),
    current_user: User = Depends(get_current_user),
):
    """List todos with pagination"""
    limit = min(pagination.limit, pagination.max_limit)  # Enforce max
    offset = (pagination.page - 1) * limit

    todos = db.query(Todo).filter(
        Todo.user_id == current_user.id
    ).offset(offset).limit(limit).all()

    total = db.query(Todo).filter(Todo.user_id == current_user.id).count()

    return {
        "data": todos,
        "pagination": {
            "page": pagination.page,
            "limit": limit,
            "total": total,
            "pages": (total + limit - 1) // limit
        }
    }
```

**2. Field Selection (GraphQL-style)**

```python
@router.get("/todos")
async def list_todos(
    fields: str = Query(None, description="Comma-separated fields: id,title,status"),
    current_user: User = Depends(get_current_user),
):
    """List todos with optional field selection"""

    if fields:
        # Select only requested fields
        field_list = [getattr(Todo, f.strip()) for f in fields.split(',')]
        query = db.query(*field_list)
    else:
        # Select all fields
        query = db.query(Todo)

    todos = query.filter(Todo.user_id == current_user.id).all()
    return todos

# Usage: GET /todos?fields=id,title,status
# Returns only id, title, status (smaller payload)
```

**3. Response Compression (gzip/brotli)**

```python
from fastapi.middleware.gzip import GZipMiddleware

app = FastAPI()

# Enable gzip compression
app.add_middleware(GZipMiddleware, minimum_size=1000)
# Compresses responses >1KB (typically 70-90% reduction for JSON)
```

**4. Async Processing (Non-Blocking I/O)**

```python
# ✅ Use async/await for I/O operations
@router.post("/todos/{todo_id}/email-reminder")
async def send_reminder(todo_id: UUID):
    """Send email reminder (async, non-blocking)"""
    todo = db.query(Todo).get(todo_id)

    # Send email asynchronously (doesn't block request)
    await email_service.send_async(
        to=todo.user.email,
        subject=f"Reminder: {todo.title}",
        body="..."
    )

    return {"message": "Reminder sent"}
```

### Background Jobs (Offload Heavy Tasks)

```python
from celery import Celery

celery_app = Celery('tasks', broker='redis://localhost:6379/0')

@celery_app.task
def generate_daily_summary_email(user_id: UUID):
    """Generate daily summary (runs in background)"""
    user = db.query(User).get(user_id)
    todos = db.query(Todo).filter(
        Todo.user_id == user_id,
        Todo.due_date == date.today()
    ).all()

    # Generate email (expensive: rendering, attachments)
    email_html = render_template('daily_summary.html', todos=todos)

    # Send email
    send_email(user.email, "Daily Summary", email_html)

# Trigger from API (returns immediately, executes in background)
@router.post("/users/me/daily-summary")
async def request_daily_summary(current_user: User = Depends(get_current_user)):
    """Request daily summary email (background job)"""
    generate_daily_summary_email.delay(current_user.id)
    return {"message": "Summary email queued"}
```

## Frontend Performance

### Code Splitting (Reduce Initial Bundle)

**1. Route-Based Code Splitting**

```typescript
// ❌ Bad: Import all routes upfront (large initial bundle)
import TodoList from './pages/TodoList';
import TodoDetail from './pages/TodoDetail';
import Settings from './pages/Settings';

const App = () => (
  <Routes>
    <Route path="/todos" element={<TodoList />} />
    <Route path="/todos/:id" element={<TodoDetail />} />
    <Route path="/settings" element={<Settings />} />
  </Routes>
);

// ✅ Good: Lazy load routes (separate chunks)
import { lazy, Suspense } from 'react';

const TodoList = lazy(() => import('./pages/TodoList'));
const TodoDetail = lazy(() => import('./pages/TodoDetail'));
const Settings = lazy(() => import('./pages/Settings'));

const App = () => (
  <Suspense fallback={<Spinner />}>
    <Routes>
      <Route path="/todos" element={<TodoList />} />
      <Route path="/todos/:id" element={<TodoDetail />} />
      <Route path="/settings" element={<Settings />} />
    </Routes>
  </Suspense>
);
// Initial bundle: 100KB (TodoList only)
// Settings loaded on demand: +50KB (when user navigates)
```

**2. Component-Based Code Splitting**

```typescript
// Lazy load heavy components
const RichTextEditor = lazy(() => import('./components/RichTextEditor'));
const ChartWidget = lazy(() => import('./components/ChartWidget'));

function TodoDetail() {
  const [showEditor, setShowEditor] = useState(false);

  return (
    <div>
      <h1>Todo Details</h1>

      {showEditor && (
        <Suspense fallback={<Spinner />}>
          <RichTextEditor />
        </Suspense>
      )}
      {/* RichTextEditor (500KB) only loaded when user clicks "Edit" */}
    </div>
  );
}
```

### Lazy Loading (Images, Data)

**1. Image Lazy Loading**

```typescript
// ✅ Native lazy loading (modern browsers)
<img
  src="/uploads/avatar.jpg"
  alt="User avatar"
  loading="lazy"  // Only load when image enters viewport
  width="48"
  height="48"
/>

// ✅ React library (react-lazy-load-image-component)
import { LazyLoadImage } from 'react-lazy-load-image-component';

<LazyLoadImage
  src="/uploads/photo.jpg"
  alt="Todo attachment"
  effect="blur"  // Show blur while loading
  placeholderSrc="/placeholder.jpg"  // Low-res placeholder
/>
```

**2. Infinite Scroll (Load Data on Demand)**

```typescript
import { useInfiniteQuery } from '@tanstack/react-query';
import { useInView } from 'react-intersection-observer';

function TodoList() {
  const { ref, inView } = useInView();

  const {
    data,
    fetchNextPage,
    hasNextPage,
    isFetchingNextPage,
  } = useInfiniteQuery({
    queryKey: ['todos'],
    queryFn: ({ pageParam = 1 }) => todoApi.list({ page: pageParam }),
    getNextPageParam: (lastPage) => lastPage.pagination.next_page,
  });

  // Load more when user scrolls to bottom
  useEffect(() => {
    if (inView && hasNextPage) {
      fetchNextPage();
    }
  }, [inView]);

  return (
    <div>
      {data.pages.map(page =>
        page.data.map(todo => <TodoItem key={todo.id} todo={todo} />)
      )}
      {/* Sentinel element for scroll detection */}
      <div ref={ref}>{isFetchingNextPage && <Spinner />}</div>
    </div>
  );
}
```

### Asset Optimization

**1. Bundle Size Reduction**

```bash
# Analyze bundle size
npm run build
npx vite-bundle-visualizer

# Identify large dependencies:
# - moment.js (300KB) → Replace with date-fns (15KB)
# - lodash (70KB) → Import specific functions: import debounce from 'lodash/debounce'
# - Material-UI (1MB) → Use tree shaking: import { Button } from '@mui/material/Button'
```

**2. Image Optimization**

```bash
# Compress images (ImageOptim, Squoosh, Sharp)
npx sharp-cli compress input.jpg --output output.jpg --quality 80
# Reduces 2MB → 200KB (90% reduction, minimal quality loss)

# Use modern formats (WebP, AVIF)
<picture>
  <source srcset="photo.avif" type="image/avif" />
  <source srcset="photo.webp" type="image/webp" />
  <img src="photo.jpg" alt="Photo" />
</picture>
# WebP: 30% smaller than JPEG
# AVIF: 50% smaller than JPEG
```

**3. Minification and Tree Shaking**

```javascript
// vite.config.ts (automatic with Vite)
export default {
  build: {
    minify: 'terser',  // Minify JavaScript
    terserOptions: {
      compress: {
        drop_console: true,  // Remove console.log in production
      },
    },
    cssMinify: true,  // Minify CSS
  },
};

// Tree shaking (remove unused code)
// ❌ Bad: Import entire library
import _ from 'lodash';
_.debounce(fn, 300);  // Bundles all of lodash (70KB)

// ✅ Good: Import specific function
import debounce from 'lodash/debounce';
debounce(fn, 300);  // Bundles only debounce (2KB)
```

### Rendering Optimization

**1. React.memo (Prevent Unnecessary Re-renders)**

```typescript
// ❌ Bad: TodoItem re-renders when parent state changes
function TodoItem({ todo }: { todo: Todo }) {
  return <div>{todo.title}</div>;
}

// ✅ Good: TodoItem only re-renders when todo changes
const TodoItem = React.memo(({ todo }: { todo: Todo }) => {
  return <div>{todo.title}</div>;
});
```

**2. useMemo and useCallback**

```typescript
function TodoList({ todos }: { todos: Todo[] }) {
  // ❌ Bad: Recalculates on every render
  const completedCount = todos.filter(t => t.status === 'completed').length;

  // ✅ Good: Memoize expensive calculation
  const completedCount = useMemo(
    () => todos.filter(t => t.status === 'completed').length,
    [todos]
  );

  // ✅ Good: Memoize callback (prevents child re-renders)
  const handleDelete = useCallback((id: string) => {
    deleteTodo(id);
  }, [deleteTodo]);

  return <div>Completed: {completedCount}</div>;
}
```

## Network Optimization

### HTTP/2 and Compression

```nginx
# nginx configuration
http {
    # Enable HTTP/2
    listen 443 ssl http2;

    # Enable gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml;
    gzip_min_length 1000;
    gzip_comp_level 6;

    # Enable Brotli (better compression than gzip)
    brotli on;
    brotli_types text/plain text/css application/json application/javascript;
}
```

### Resource Hints (Prefetch, Preload, Preconnect)

```html
<!-- Preconnect to API server (early TCP handshake) -->
<link rel="preconnect" href="https://api.todoapp.com" />

<!-- Preload critical CSS (high priority) -->
<link rel="preload" href="/critical.css" as="style" />

<!-- Prefetch next page (low priority, when idle) -->
<link rel="prefetch" href="/settings" />

<!-- DNS prefetch for third-party domains -->
<link rel="dns-prefetch" href="https://cdn.example.com" />
```

### Critical Rendering Path

```html
<!DOCTYPE html>
<html>
<head>
  <!-- 1. Critical CSS (inline for fastest render) -->
  <style>
    /* Above-the-fold styles only (header, hero, skeleton) */
    body { margin: 0; font-family: sans-serif; }
    .header { background: #3B82F6; color: white; }
  </style>

  <!-- 2. Preload critical assets -->
  <link rel="preload" href="/fonts/inter.woff2" as="font" crossorigin />

  <!-- 3. Defer non-critical CSS (load asynchronously) -->
  <link rel="stylesheet" href="/styles.css" media="print" onload="this.media='all'" />
</head>
<body>
  <!-- 4. Content (visible immediately) -->
  <div class="header">Todo App</div>

  <!-- 5. Defer JavaScript (load after content) -->
  <script src="/bundle.js" defer></script>
</body>
</html>
```

## Performance Monitoring

### Core Web Vitals

**Metrics:**
1. **Largest Contentful Paint (LCP)**: < 2.5s (main content visible)
2. **First Input Delay (FID)**: < 100ms (interactive responsiveness)
3. **Cumulative Layout Shift (CLS)**: < 0.1 (visual stability)

**Measurement:**

```typescript
// web-vitals library
import { getLCP, getFID, getCLS } from 'web-vitals';

getLCP(metric => {
  console.log('LCP:', metric.value);
  analytics.track('performance_metric', {
    metric: 'LCP',
    value: metric.value,
    rating: metric.rating,  // 'good', 'needs-improvement', 'poor'
  });
});

getFID(metric => {
  analytics.track('performance_metric', { metric: 'FID', value: metric.value });
});

getCLS(metric => {
  analytics.track('performance_metric', { metric: 'CLS', value: metric.value });
});
```

### Backend Metrics

**Application Performance Monitoring (APM):**

```python
from prometheus_client import Counter, Histogram
import time

# Metrics
http_requests_total = Counter('http_requests_total', 'Total HTTP requests', ['method', 'endpoint', 'status'])
http_request_duration_seconds = Histogram('http_request_duration_seconds', 'HTTP request duration', ['method', 'endpoint'])

@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()

    response = await call_next(request)

    duration = time.time() - start_time

    http_requests_total.labels(
        method=request.method,
        endpoint=request.url.path,
        status=response.status_code
    ).inc()

    http_request_duration_seconds.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)

    return response

# Expose metrics endpoint
@app.get("/metrics")
async def metrics():
    return Response(prometheus_client.generate_latest(), media_type="text/plain")
```

**Database Query Monitoring:**

```python
# Log slow queries
import logging
from sqlalchemy import event
from sqlalchemy.engine import Engine

logger = logging.getLogger(__name__)

@event.listens_for(Engine, "before_cursor_execute")
def before_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    context._query_start_time = time.time()

@event.listens_for(Engine, "after_cursor_execute")
def after_cursor_execute(conn, cursor, statement, parameters, context, executemany):
    duration = time.time() - context._query_start_time

    if duration > 0.1:  # Log queries >100ms
        logger.warning(f"Slow query ({duration:.2f}s): {statement[:200]}")
```

### Real User Monitoring (RUM)

```typescript
// Track real user performance
const observer = new PerformanceObserver((list) => {
  for (const entry of list.getEntries()) {
    if (entry.entryType === 'navigation') {
      analytics.track('page_load', {
        dns_time: entry.domainLookupEnd - entry.domainLookupStart,
        tcp_time: entry.connectEnd - entry.connectStart,
        ttfb: entry.responseStart - entry.requestStart,
        download_time: entry.responseEnd - entry.responseStart,
        dom_interactive: entry.domInteractive - entry.fetchStart,
        page_load: entry.loadEventEnd - entry.fetchStart,
      });
    }
  }
});

observer.observe({ entryTypes: ['navigation'] });
```

## Load Testing

### Stress Testing

```python
# Using Locust (Python load testing tool)
from locust import HttpUser, task, between

class TodoAppUser(HttpUser):
    wait_time = between(1, 3)  # Wait 1-3s between requests

    def on_start(self):
        """Login before tests"""
        response = self.client.post("/auth/login", json={
            "email": "test@example.com",
            "password": "password"
        })
        self.token = response.json()["access_token"]

    @task(3)  # 3x weight (more frequent)
    def list_todos(self):
        """GET /todos"""
        self.client.get("/todos", headers={"Authorization": f"Bearer {self.token}"})

    @task(1)
    def create_todo(self):
        """POST /todos"""
        self.client.post("/todos", json={
            "title": "Test todo",
            "priority": "medium"
        }, headers={"Authorization": f"Bearer {self.token}"})

# Run: locust -f loadtest.py --host=https://api.todoapp.com
# Simulates 100 concurrent users, ramp up to 1000
# Measures: requests/second, response times (p50, p95, p99), error rate
```

### Capacity Planning

```yaml
Load Test Results:
  Concurrent Users: 1000
  Requests/Second: 5000
  Response Time (p95): 450ms
  Error Rate: 0.1%
  CPU Usage: 60%
  Memory Usage: 4GB / 8GB

Capacity Headroom:
  Current: 1000 users
  Max (before degradation): ~1500 users (CPU at 90%)
  Recommended scaling trigger: 1200 users (80% capacity)

Scaling Plan:
  - Add horizontal replicas when users > 1200
  - Current: 2 replicas
  - Auto-scale: 2-10 replicas (Kubernetes HPA)
```

## Common Performance Anti-Patterns

### 1. Premature Optimization

**Problem:**
Optimizing before measuring, wasting time on negligible gains.

**Bad Example:**
```python
# Spend 5 hours optimizing algorithm (2ms → 1ms improvement)
# Ignore database query taking 2000ms
```

**Good Example:**
```
1. Measure: Identify bottleneck (database query: 2000ms)
2. Optimize: Add index (2000ms → 50ms, 97.5% improvement)
3. Validate: Confirm improvement with metrics
```

**Rule:** Measure first, optimize the biggest bottleneck, then measure again.

### 2. Over-Fetching Data

**Problem:**
Fetching more data than needed.

**Bad Example:**
```python
# Fetch all fields (including 5KB description) for todo list
todos = db.query(Todo).all()
return [{"id": t.id, "title": t.title} for t in todos]
# Fetched description but didn't use it!
```

**Good Example:**
```python
# Fetch only needed fields
todos = db.query(Todo.id, Todo.title).all()
return [{"id": t.id, "title": t.title} for t in todos]
```

### 3. No Database Indexes

**Problem:**
Full table scans for every query.

**Bad Example:**
```sql
-- No index on user_id (scans 1M rows)
SELECT * FROM todos WHERE user_id = '123...';
-- Execution time: 2500ms
```

**Good Example:**
```sql
CREATE INDEX idx_todos_user_id ON todos(user_id);
-- Execution time: 12ms (200x faster)
```

### 4. Blocking the Main Thread

**Problem:**
Heavy computation blocks UI.

**Bad Example:**
```typescript
// Synchronous sorting (freezes UI for 2s with 10000 items)
const sortedTodos = todos.sort((a, b) => a.title.localeCompare(b.title));
```

**Good Example:**
```typescript
// Web Worker (non-blocking)
const worker = new Worker('sort-worker.js');
worker.postMessage(todos);
worker.onmessage = (e) => {
  setSortedTodos(e.data);  // UI remains responsive
};
```

### 5. No Caching

**Problem:**
Recalculating/refetching same data repeatedly.

**Bad Example:**
```python
# Every request queries database for user stats
@router.get("/users/me/stats")
def get_stats(user_id: UUID):
    total = db.query(Todo).filter(Todo.user_id == user_id).count()
    completed = db.query(Todo).filter(Todo.user_id == user_id, Todo.status == 'completed').count()
    # Runs 2 queries every time (expensive)
```

**Good Example:**
```python
@cache_result(ttl=600)  # Cache for 10 minutes
def get_stats(user_id: UUID):
    # Queries only on cache miss
```

### 6. Large Bundle Size

**Problem:**
Shipping 5MB of JavaScript for a todo app.

**Bad Example:**
```
bundle.js: 5MB
- moment.js: 300KB (unused)
- entire Material-UI: 1MB (use 3 components)
- all of lodash: 70KB (use 2 functions)
```

**Good Example:**
```
bundle.js: 450KB (90% reduction)
- date-fns: 15KB (replace moment)
- Material-UI (tree shaken): 50KB
- lodash (specific imports): 4KB
```

### 7. Synchronous Operations

**Problem:**
Blocking requests waiting for slow operations.

**Bad Example:**
```python
@router.post("/todos")
def create_todo(todo_data: TodoCreate):
    todo = Todo(**todo_data.dict())
    db.add(todo)
    db.commit()

    # Blocks request for 2s while sending email
    send_email(user.email, f"New todo: {todo.title}")

    return todo
```

**Good Example:**
```python
@router.post("/todos")
def create_todo(todo_data: TodoCreate):
    todo = Todo(**todo_data.dict())
    db.add(todo)
    db.commit()

    # Queue email (returns immediately)
    send_email_task.delay(user.id, todo.id)

    return todo  # Returns in 50ms
```

### 8. No Image Optimization

**Problem:**
Serving 5MB uncompressed images.

**Bad Example:**
```html
<!-- 5MB PNG (original camera photo) -->
<img src="/uploads/photo.png" />
```

**Good Example:**
```html
<!-- 200KB WebP (compressed, modern format) -->
<picture>
  <source srcset="/uploads/photo.webp" type="image/webp" />
  <img src="/uploads/photo.jpg" loading="lazy" width="800" height="600" />
</picture>
```

### 9. No Pagination

**Problem:**
Loading all data at once.

**Bad Example:**
```python
# Return all 10,000 todos (50MB response, 5s load time)
@router.get("/todos")
def list_todos(user_id: UUID):
    return db.query(Todo).filter(Todo.user_id == user_id).all()
```

**Good Example:**
```python
# Return 20 todos per page (100KB response, 200ms load time)
@router.get("/todos")
def list_todos(user_id: UUID, page: int = 1, limit: int = 20):
    offset = (page - 1) * limit
    return db.query(Todo).filter(Todo.user_id == user_id).offset(offset).limit(limit).all()
```

### 10. No Performance Monitoring

**Problem:**
Not measuring performance, unaware of issues.

**Bad Example:**
```
(No metrics, no monitoring)
User: "App is slow!"
Dev: "Seems fine to me?" 🤷
```

**Good Example:**
```
Metrics Dashboard:
  - LCP: 4.5s (POOR) ← Alert triggered
  - API p95: 2000ms ← Alert triggered
  - Error rate: 5% ← Alert triggered

Dev: Investigates, finds slow query, adds index, LCP → 1.2s ✅
```

## Explicit Non-Goals

This skill does NOT cover:

1. **Infrastructure Scaling** (Kubernetes, load balancers) - See Deployment-Strategy-Skill
2. **Security Hardening** (not about security optimizations) - See Security-Hardening-Skill
3. **Code Quality** (not about clean code, patterns) - See Coding-Standards-Skill, Backend/Frontend-Enhancer
4. **Accessibility Performance** (screen reader optimization) - See Accessibility-Skill
5. **SEO Optimization** (not about search engine ranking) - Separate concern
6. **Mobile-Specific Optimization** (native app performance) - Separate skill if needed
7. **Cost Optimization** (reducing cloud costs) - Separate concern (Infrastructure team)
8. **Machine Learning Model Optimization** (not applicable to Todo app) - Separate domain
9. **Real-Time Streaming Performance** (WebRTC, video) - Not applicable to Todo app
10. **Low-Level System Optimization** (CPU cache, assembly) - Too low-level for application development

## Skill Authority

**Version:** 1.0.0
**Created:** 2026-01-01
**Maintained By:** Senior Skill Creator
**Applies To:** Todo Application (Performance Optimization)

## Related Skills

- **Database-Design-Skill**: Schema design affects query performance
- **Backend-Enhancer-Skill**: Service patterns affect backend performance
- **Frontend-Enhancer-Skill**: Component patterns affect frontend performance
- **Frontend-Performance-Skill**: Specific frontend performance patterns
- **Logging-Monitoring-Skill**: Monitor performance metrics
- **Deployment-Strategy-Skill**: Infrastructure affects performance
- **CI-CD-Automation-Skill**: Include performance tests in CI/CD

---

**Summary:** Use this skill to optimize application performance across the stack. Measure before optimizing, set performance budgets, and validate improvements with metrics. Optimize databases (indexes, queries, connection pooling), implement caching (Redis, HTTP, CDN), optimize frontend (code splitting, lazy loading, asset optimization), and monitor performance (Core Web Vitals, APM, RUM). Avoid anti-patterns like premature optimization, over-fetching, missing indexes, blocking operations, large bundles, and no monitoring. Performance is a feature - prioritize user-perceived speed.
