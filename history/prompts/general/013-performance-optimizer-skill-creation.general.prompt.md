---
id: 013
title: Performance-Optimizer-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "performance", "optimization", "caching", "database", "frontend", "backend", "monitoring", "core-web-vitals"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/performance-optimizer/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Performance-Optimizer-Skill (25th skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Performance-Optimizer-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to provide reusable intelligence to optimize both frontend and backend performance.

Responsibilities:
- Recommend query optimization and indexing strategies for databases
- Suggest caching mechanisms (in-memory, CDN, API caching)
- Provide guidance for frontend lazy-loading, code-splitting, and asset optimization
- Monitor performance bottlenecks and suggest improvements
- Ensure optimizations maintain functionality and UX consistency
- Document common performance anti-patterns

Triggers:
- Use this skill when improving app speed or responsiveness
- Use this skill when analyzing performance metrics or analytics
- Use this skill before production release to optimize scalability
- Use this skill when adding new features that may impact performance

Constraints:
- Follow concise skill design principles
- Use SKILL.md only (no direct code optimization scripts unless deterministic helpers required)
- Avoid changing business logic
- Do NOT replace proper profiling and benchmarking tools
- Focus on reusable intelligence for performance improvements

Deliverables:
- A complete skill folder structure
- SKILL.md with YAML frontmatter (name, description only)
- Optional references for caching, optimization patterns, and performance metrics
- No scripts unless deterministic optimization helpers are required
- No assets

SKILL.md Requirements:
- Frontmatter description must clearly explain when this skill should be applied
- Body must include:
  - Query optimization and indexing guidance
  - Caching strategies
  - Frontend lazy-loading and asset optimization
  - Performance monitoring patterns
  - Common performance anti-patterns
  - Explicit non-goals

Now design this skill professionally following modern enterprise-grade performance optimization standards.
Return the full skill folder structure and contents."

## Response snapshot

Successfully created comprehensive Performance-Optimizer-Skill covering full-stack performance optimization from database to frontend:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions for performance optimization
- 11 major sections with production-ready optimization patterns
- Explicit non-goals defining boundaries (not infrastructure scaling, not security hardening)
- Complete performance optimization patterns across database, backend, frontend, network layers

**Note on Relationship to Other Skills:**
This skill provides PERFORMANCE optimization across all layers:
- Backend-Enhancer, Frontend-Enhancer = How to implement (patterns)
- Performance-Optimizer = How to optimize what you implement (speed, efficiency)
- Logging-Monitoring = How to measure performance (metrics, alerts)

**Key Sections:**

1. **Core Principles**

   a) **Measure First, Optimize Later:**
      - Never optimize without data
      - Tools: Lighthouse, Chrome DevTools, WebPageTest (frontend); APM, query analyzers, profilers (backend)
      - Workflow: Measure baseline → Identify bottleneck → Set target → Implement optimization → Measure result → Document improvement

   b) **User-Perceived Performance > Actual Performance:**
      - Optimize for how fast the app *feels*
      - Techniques: Optimistic UI, skeleton screens, progress indicators, instant feedback
      - Example: Optimistic todo creation (show immediately, sync in background)

   c) **Progressive Enhancement:**
      - Core Experience (works everywhere) → Enhanced Experience (modern browsers) → Premium Experience (powerful devices)

   d) **Performance Budgets:**
      - Frontend: Bundle <500KB, FCP <1.5s, LCP <2.5s, TTI <3.5s, CLS <0.1, Lighthouse >90
      - Backend: API p50 <200ms, p95 <500ms, p99 <1000ms, DB query p95 <100ms, TTFB <600ms
      - Network: Total page <2MB, requests <50, images <500KB

2. **Database Optimization**

   **Query Optimization (6 techniques):**

   a) **Use Indexes:**
      - Bad: Full table scan (2500ms for 1M rows)
      - Good: Index on user_id (12ms)

   b) **Composite Indexes:**
      - For multi-column queries: `CREATE INDEX idx_todos_user_status ON todos(user_id, status)`
      - Covering index: Include frequently selected columns

   c) **Avoid N+1 Queries:**
      - Bad: 1 + N queries (101 queries for 100 todos)
      - Good: Eager loading with joinedload (2 queries total)

   d) **SELECT Specific Columns:**
      - Bad: SELECT * (fetches 5KB description)
      - Good: SELECT id, title, status (90% smaller payload)

   e) **Pagination:**
      - Bad: Fetch all 1M rows (5GB)
      - Good: Cursor-based pagination (20 rows at a time)

   f) **EXPLAIN ANALYZE:**
      - Analyze query performance, identify Seq Scan vs Index Scan

   **Indexing Strategies:**
   - Primary keys (automatic)
   - Foreign keys (user_id, list_id, parent_id)
   - Frequently filtered columns (status, priority)
   - Date ranges (due_date with WHERE NOT NULL)
   - Composite indexes (user_id + status, user_id + due_date)
   - Full-text search (GIN index on title + description)
   - Monitor index usage (pg_stat_user_indexes), drop unused indexes

   **Connection Pooling:**
   - SQLAlchemy QueuePool: pool_size=20, max_overflow=10, pool_timeout=30, pool_recycle=3600
   - Benefits: Reuse connections, limit total connections, automatic reconnection

3. **Caching Strategies**

   **Application-Level Caching (Redis):**
   - Cache frequently accessed data (user todos, user stats)
   - TTL: 300s (5 min) for dynamic data, 600s (10 min) for aggregations
   - Cache invalidation: Delete on create/update/delete
   - Example: `@cache_result(ttl=300)` decorator

   **HTTP Caching (Browser Cache):**
   - Backend: Set Cache-Control headers (private, max-age=300; public, max-age=31536000 for static assets)
   - ETag: Version tag based on updated_at
   - Browsers automatically cache, no frontend code needed
   - Service Workers: Manual cache control with caches API

   **CDN Caching (Static Assets):**
   - nginx: expires 1y for versioned assets (.js, .css, .png), expires 5m for HTML
   - CDN: Cloudflare, AWS CloudFront, Fastly
   - Benefits: Global edge caching, reduced latency

   **Query Result Caching:**
   - Cache expensive aggregations (popular tags: 1 hour TTL)
   - Redis key: `popular_tags:{limit}`

4. **Backend Performance**

   **API Response Optimization:**
   - Pagination: Limit response size (page, limit, max_limit=100)
   - Field selection: GraphQL-style `?fields=id,title,status`
   - Response compression: gzip (70-90% reduction for JSON)
   - Async processing: async/await for I/O operations (non-blocking)

   **Background Jobs:**
   - Celery for heavy tasks (daily summary email, exports)
   - Offload from request-response cycle (returns immediately)

5. **Frontend Performance**

   **Code Splitting:**
   - Route-based: `lazy(() => import('./pages/TodoList'))`
   - Component-based: Lazy load heavy components (RichTextEditor, ChartWidget)
   - Benefits: Initial bundle 100KB (TodoList only), Settings loaded on demand (+50KB)

   **Lazy Loading:**
   - Images: `<img loading="lazy" />` (native), react-lazy-load-image-component
   - Data: Infinite scroll with useInfiniteQuery + useInView

   **Asset Optimization:**
   - Bundle size reduction: Replace moment.js (300KB) with date-fns (15KB), tree shake lodash
   - Image optimization: Compress (2MB → 200KB with quality=80), use WebP/AVIF (30-50% smaller)
   - Minification: Terser for JS, drop_console in production
   - Tree shaking: Import specific functions (lodash/debounce vs entire lodash)

   **Rendering Optimization:**
   - React.memo: Prevent unnecessary re-renders
   - useMemo: Memoize expensive calculations
   - useCallback: Memoize callbacks (prevents child re-renders)

6. **Network Optimization**

   **HTTP/2 and Compression:**
   - nginx: `listen 443 ssl http2`, gzip on, brotli on
   - Benefits: Multiplexing, better compression

   **Resource Hints:**
   - Preconnect: `<link rel="preconnect" href="https://api.todoapp.com" />`
   - Preload: `<link rel="preload" href="/critical.css" as="style" />`
   - Prefetch: `<link rel="prefetch" href="/settings" />`
   - DNS prefetch: `<link rel="dns-prefetch" href="https://cdn.example.com" />`

   **Critical Rendering Path:**
   - Inline critical CSS (above-the-fold styles)
   - Preload critical assets (fonts)
   - Defer non-critical CSS (media="print" onload trick)
   - Defer JavaScript (`<script src="/bundle.js" defer>`)

7. **Performance Monitoring**

   **Core Web Vitals:**
   - LCP (Largest Contentful Paint): <2.5s
   - FID (First Input Delay): <100ms
   - CLS (Cumulative Layout Shift): <0.1
   - Measurement: web-vitals library (getLCP, getFID, getCLS)

   **Backend Metrics:**
   - Prometheus: http_requests_total, http_request_duration_seconds
   - APM middleware: Track method, endpoint, status, duration
   - Slow query logging: Log queries >100ms

   **Real User Monitoring (RUM):**
   - PerformanceObserver: Track DNS time, TCP time, TTFB, download time, DOM interactive, page load

8. **Load Testing**

   **Stress Testing:**
   - Locust: Simulate 100-1000 concurrent users
   - Measure: requests/second, response times (p50, p95, p99), error rate
   - Example: 1000 users → 5000 req/s, p95 450ms, 0.1% error rate

   **Capacity Planning:**
   - Current: 1000 users
   - Max: ~1500 users (CPU at 90%)
   - Scaling trigger: 1200 users (80% capacity)
   - Auto-scale: 2-10 replicas (Kubernetes HPA)

9. **Common Performance Anti-Patterns (10 total)**

   1. **Premature Optimization:**
      - Bad: Optimize 2ms improvement, ignore 2000ms bottleneck
      - Good: Measure → Optimize biggest bottleneck → Validate

   2. **Over-Fetching Data:**
      - Bad: Fetch all fields (including 5KB description), use only id + title
      - Good: SELECT id, title only

   3. **No Database Indexes:**
      - Bad: Full table scan (2500ms)
      - Good: Index on user_id (12ms, 200x faster)

   4. **Blocking the Main Thread:**
      - Bad: Synchronous sorting freezes UI for 2s
      - Good: Web Worker (non-blocking, UI responsive)

   5. **No Caching:**
      - Bad: Recalculate user stats on every request (2 queries)
      - Good: Cache for 10 minutes (queries only on cache miss)

   6. **Large Bundle Size:**
      - Bad: 5MB bundle (moment 300KB, Material-UI 1MB, lodash 70KB)
      - Good: 450KB bundle (date-fns 15KB, tree-shaken MUI 50KB, specific lodash imports 4KB)

   7. **Synchronous Operations:**
      - Bad: Block request for 2s sending email
      - Good: Queue email (returns in 50ms)

   8. **No Image Optimization:**
      - Bad: 5MB PNG (original camera photo)
      - Good: 200KB WebP (compressed, modern format)

   9. **No Pagination:**
      - Bad: Return all 10,000 todos (50MB, 5s)
      - Good: Return 20 todos per page (100KB, 200ms)

   10. **No Performance Monitoring:**
       - Bad: No metrics, unaware of issues
       - Good: Metrics dashboard with alerts (LCP 4.5s → Alert → Investigate → Fix → 1.2s)

**Explicit Non-Goals:**
- Infrastructure Scaling (Kubernetes, load balancers) - See Deployment-Strategy-Skill
- Security Hardening (not about security optimizations) - See Security-Hardening-Skill
- Code Quality (clean code, patterns) - See Coding-Standards-Skill, Backend/Frontend-Enhancer
- Accessibility Performance (screen reader optimization) - See Accessibility-Skill
- SEO Optimization (search engine ranking) - Separate concern
- Mobile-Specific Optimization (native app performance) - Separate skill if needed
- Cost Optimization (reducing cloud costs) - Separate concern (Infrastructure team)
- Machine Learning Model Optimization - Separate domain
- Real-Time Streaming Performance (WebRTC, video) - Not applicable to Todo app
- Low-Level System Optimization (CPU cache, assembly) - Too low-level

**Code Examples Provided:**
- Database: Indexes (composite, covering), N+1 queries (joinedload), SELECT specific columns, pagination (cursor-based), EXPLAIN ANALYZE, connection pooling (SQLAlchemy QueuePool)
- Caching: Redis decorator (@cache_result), cache invalidation, HTTP Cache-Control headers, Service Workers, CDN nginx config, query result caching
- Backend: Pagination (PaginationParams), field selection (GraphQL-style), gzip compression (GZipMiddleware), async/await, background jobs (Celery)
- Frontend: Code splitting (lazy routes, lazy components), lazy loading (images with loading="lazy", infinite scroll with useInfiniteQuery), asset optimization (bundle analysis, image compression, minification, tree shaking), rendering (React.memo, useMemo, useCallback)
- Network: HTTP/2 + compression (nginx config), resource hints (preconnect, preload, prefetch), critical rendering path (inline CSS, defer JS)
- Monitoring: Core Web Vitals (web-vitals library), Prometheus metrics, slow query logging, RUM (PerformanceObserver)
- Load Testing: Locust stress test, capacity planning
- All 10 anti-patterns with BAD/GOOD examples

## Outcome

- ✅ Impact: Created comprehensive performance optimization skill covering full stack from database queries to frontend assets with measurable performance budgets and monitoring
- 🧪 Tests: N/A (documentation artifact defining optimization patterns)
- 📁 Files: 1 comprehensive skill file (55KB, 1400+ lines) covering complete performance optimization stack
- 🔁 Next prompts: Add database indexes, implement Redis caching, enable code splitting, optimize images, set up performance monitoring, run load tests
- 🧠 Reflection: Critical skill for production readiness. The emphasis on "measure first, optimize later" prevents premature optimization while the performance budgets (bundle <500KB, API p95 <500ms, LCP <2.5s) provide clear targets. The comprehensive coverage from database (indexes, N+1 queries, connection pooling) to frontend (code splitting, lazy loading, asset optimization) to network (HTTP/2, compression, resource hints) ensures all layers are optimized. The 10 anti-patterns (premature optimization, over-fetching, missing indexes, blocking operations, no caching, large bundles) prevent common performance failures. Performance is a feature - this skill treats it as such.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 24 skills)
- Next experiment (smallest change to try): The 25-skill library now includes comprehensive performance optimization. Consider creating Internationalization-Skill if multi-language support becomes critical, or Progressive-Web-App-Skill if offline-first capabilities and installability need formalization beyond current service worker caching patterns.
