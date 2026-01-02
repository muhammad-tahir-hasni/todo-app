---
name: analytics-tracking
description: Use this skill when implementing user behavior tracking, defining product metrics, building analytics dashboards, or ensuring data privacy compliance. Apply before production launches to ensure comprehensive tracking coverage, when multiple teams need analytics data for decision-making, and when establishing KPIs for product success.
---

# Analytics & Tracking Skill

## Purpose

Establish production-grade analytics and event tracking patterns that enable data-driven decision-making through consistent event taxonomy, actionable metrics, privacy-first data collection, and reliable reporting infrastructure.

---

## Core Principles

### 1. Privacy-First Analytics
- **Anonymize user identifiers** - Use hashed/pseudonymized IDs, not email/name
- **No PII in events** - Never track passwords, emails, phone numbers, credit cards
- **Respect user consent** - Track only with explicit consent (GDPR/CCPA)
- **Data minimization** - Collect only what's necessary for business goals
- **Retention limits** - Delete old data per retention policy (90 days - 2 years)

### 2. Actionable Over Abundant
- **Track what matters** - Focus on metrics that drive decisions
- **Avoid vanity metrics** - Don't track just because you can
- **Clear business questions** - Each metric answers a specific question
- **Correlate with outcomes** - Track actions AND results

### 3. Consistent Taxonomy
- **Standard naming** - object_action format (todo_created, user_signed_up)
- **Versioned events** - Schema changes require new versions (todo_created_v2)
- **Documented properties** - Required vs optional, data types, examples
- **Validated at source** - Enforce schema before sending to analytics

### 4. Real-Time with Batch Fallback
- **Stream for dashboards** - Real-time for live metrics
- **Batch for analysis** - Daily/hourly aggregations for reporting
- **Redundant storage** - Event logs + aggregated metrics
- **Idempotent processing** - Handle duplicate events gracefully

---

## Event Taxonomy

### Naming Convention

**Format:** `{object}_{action}` (snake_case)

**Examples:**
- `todo_created` - User created a new todo
- `todo_completed` - User marked todo as complete
- `todo_deleted` - User deleted a todo
- `user_signed_up` - New user registration
- `user_logged_in` - User authentication
- `session_started` - New user session
- `page_viewed` - Page view tracked
- `error_occurred` - Application error

### Event Properties

**System Properties (Auto-tracked):**
```javascript
{
  event_id: "evt_abc123",           // Unique event ID (idempotency)
  event_name: "todo_created",       // Event name
  event_version: "1.0",             // Schema version
  timestamp: "2026-01-01T12:00:00Z", // ISO 8601 UTC
  user_id: "hash_xyz789",           // Anonymized user ID
  session_id: "sess_abc456",        // Session identifier
  device_id: "dev_def789",          // Device identifier

  // Context
  platform: "web",                  // web, ios, android
  app_version: "1.2.3",             // Application version
  environment: "production",        // production, staging, development

  // User agent (derived)
  browser: "Chrome",
  browser_version: "120.0",
  os: "macOS",
  os_version: "14.0",
  device_type: "desktop",           // desktop, mobile, tablet

  // Location (IP-derived, anonymized)
  country: "US",
  region: "CA",
  city: null,                       // Omit for privacy

  // Referrer
  referrer: "https://google.com",
  utm_source: "google",
  utm_medium: "cpc",
  utm_campaign: "spring_2026",
}
```

**Custom Properties (Event-specific):**
```javascript
// todo_created event
{
  event_name: "todo_created",
  todo_id: "todo_123",              // Anonymized todo ID
  title_length: 25,                 // Length, not content (PII)
  has_description: true,
  has_due_date: false,
  source: "quick_add",              // quick_add, full_form, api
}

// todo_completed event
{
  event_name: "todo_completed",
  todo_id: "todo_123",
  time_to_complete_seconds: 3600,   // Time from creation to completion
  completion_method: "checkbox",    // checkbox, swipe, bulk_action
}

// user_signed_up event
{
  event_name: "user_signed_up",
  signup_method: "email",           // email, google, github
  referral_source: "invite_link",   // organic, invite_link, promo
  has_invited_by: true,             // Boolean, not who (PII)
}
```

### Event Categories

**1. Lifecycle Events** (User journey milestones)
- `user_signed_up`
- `user_onboarded` (completed first-time user flow)
- `user_subscribed` (if premium features exist)
- `user_churned` (inactive for 30 days)

**2. Core Actions** (Primary product features)
- `todo_created`
- `todo_updated`
- `todo_completed`
- `todo_deleted`
- `todo_assigned` (if collaboration features exist)

**3. Engagement Events** (User activity)
- `session_started`
- `page_viewed`
- `feature_used` (generic feature interaction)
- `search_performed`
- `filter_applied`

**4. System Events** (Technical monitoring)
- `error_occurred`
- `api_request_completed`
- `page_load_completed`
- `sync_completed`

**5. Business Events** (Revenue/conversion)
- `checkout_started`
- `payment_completed`
- `subscription_renewed`
- `trial_started`

---

## Key Metrics and KPIs

### 1. Acquisition Metrics

**Sign-ups:**
- Daily/Weekly/Monthly sign-ups
- Sign-ups by source (organic, paid, referral)
- Sign-up conversion rate (visitors → sign-ups)

**Activation:**
- % users who create first todo within 24 hours
- % users who complete onboarding
- Time to first todo

### 2. Engagement Metrics

**Daily/Weekly/Monthly Active Users:**
```sql
-- DAU (Daily Active Users)
SELECT COUNT(DISTINCT user_id)
FROM events
WHERE event_name = 'session_started'
  AND DATE(timestamp) = CURRENT_DATE;

-- WAU (Weekly Active Users)
SELECT COUNT(DISTINCT user_id)
FROM events
WHERE event_name = 'session_started'
  AND timestamp >= CURRENT_DATE - INTERVAL '7 days';

-- MAU (Monthly Active Users)
SELECT COUNT(DISTINCT user_id)
FROM events
WHERE event_name = 'session_started'
  AND timestamp >= CURRENT_DATE - INTERVAL '30 days';
```

**Engagement Depth:**
- Avg todos created per user per day
- Avg session duration
- Avg sessions per user per week
- % power users (>10 todos/week)

**Stickiness:**
```
Stickiness = DAU / MAU
Target: >20% (good), >40% (excellent)
```

### 3. Retention Metrics

**Cohort Retention:**
```
Day 1 Retention: % of users who return 1 day after sign-up
Day 7 Retention: % of users who return 7 days after sign-up
Day 30 Retention: % of users who return 30 days after sign-up
```

**Example Query:**
```sql
-- Day 7 Retention
WITH signups AS (
  SELECT user_id, DATE(MIN(timestamp)) AS signup_date
  FROM events
  WHERE event_name = 'user_signed_up'
  GROUP BY user_id
),
day7_active AS (
  SELECT DISTINCT e.user_id, s.signup_date
  FROM events e
  JOIN signups s ON e.user_id = s.user_id
  WHERE e.timestamp::DATE = s.signup_date + INTERVAL '7 days'
    AND e.event_name = 'session_started'
)
SELECT
  s.signup_date,
  COUNT(DISTINCT s.user_id) AS total_signups,
  COUNT(DISTINCT d.user_id) AS day7_active,
  ROUND(100.0 * COUNT(DISTINCT d.user_id) / COUNT(DISTINCT s.user_id), 2) AS day7_retention_pct
FROM signups s
LEFT JOIN day7_active d ON s.user_id = d.user_id
GROUP BY s.signup_date
ORDER BY s.signup_date DESC;
```

**Retention Curve:**
- Plot retention % by day (D0, D1, D7, D14, D30, D60, D90)
- Identify when users drop off
- Target: >40% D30 retention for consumer apps

### 4. Product Metrics

**Todo Metrics:**
- Total todos created (daily/weekly/monthly)
- Total todos completed (daily/weekly/monthly)
- Todo completion rate (completed / created)
- Avg time to complete todo
- Avg todos per active user

**Feature Adoption:**
- % users using filters
- % users using search
- % users using due dates
- % users using descriptions

### 5. Performance Metrics

**Frontend:**
- Page load time (p50, p95, p99)
- Time to Interactive (TTI)
- Core Web Vitals (LCP, FID, CLS)
- Error rate (errors per session)

**Backend:**
- API response time (p50, p95, p99)
- API error rate (5xx, 4xx)
- Database query time
- Cache hit rate

### 6. Funnel Metrics

**Sign-up Funnel:**
```
Landing Page View → Sign-up Form View → Sign-up Submit → Account Created
```

**Activation Funnel:**
```
Account Created → Onboarding Started → First Todo Created → 5 Todos Created → Daily Active User
```

**Conversion Rate:**
```
Overall Conversion = (Users completing final step) / (Users entering funnel)
Step Conversion = (Step N users) / (Step N-1 users)
```

---

## Frontend Tracking

### 1. Analytics SDK Setup

**React Analytics Context:**
```javascript
// contexts/AnalyticsContext.jsx
import { createContext, useContext, useCallback, useEffect } from 'react';
import { analytics } from '@/services/analytics';

const AnalyticsContext = createContext();

export function AnalyticsProvider({ children }) {
  useEffect(() => {
    // Initialize analytics
    analytics.init({
      apiKey: import.meta.env.VITE_ANALYTICS_API_KEY,
      environment: import.meta.env.VITE_ENVIRONMENT,
      appVersion: import.meta.env.VITE_APP_VERSION,
    });

    // Track page views automatically
    analytics.trackPageView();
  }, []);

  const track = useCallback((eventName, properties = {}) => {
    analytics.track(eventName, {
      ...properties,
      timestamp: new Date().toISOString(),
    });
  }, []);

  const identify = useCallback((userId, traits = {}) => {
    analytics.identify(userId, traits);
  }, []);

  const page = useCallback((pageName, properties = {}) => {
    analytics.page(pageName, properties);
  }, []);

  return (
    <AnalyticsContext.Provider value={{ track, identify, page }}>
      {children}
    </AnalyticsContext.Provider>
  );
}

export function useAnalytics() {
  const context = useContext(AnalyticsContext);
  if (!context) {
    throw new Error('useAnalytics must be used within AnalyticsProvider');
  }
  return context;
}
```

**Analytics Service:**
```javascript
// services/analytics.js
class AnalyticsService {
  constructor() {
    this.initialized = false;
    this.queue = [];
    this.userId = null;
    this.sessionId = this.generateSessionId();
  }

  init(config) {
    this.config = config;
    this.initialized = true;

    // Flush queued events
    this.queue.forEach(({ method, args }) => this[method](...args));
    this.queue = [];

    // Track session start
    this.track('session_started');
  }

  track(eventName, properties = {}) {
    if (!this.initialized) {
      this.queue.push({ method: 'track', args: [eventName, properties] });
      return;
    }

    const event = {
      event_id: this.generateEventId(),
      event_name: eventName,
      event_version: '1.0',
      timestamp: new Date().toISOString(),
      user_id: this.userId,
      session_id: this.sessionId,
      device_id: this.getDeviceId(),

      // System properties
      platform: 'web',
      app_version: this.config.appVersion,
      environment: this.config.environment,

      // User agent
      browser: this.getBrowser(),
      browser_version: this.getBrowserVersion(),
      os: this.getOS(),
      device_type: this.getDeviceType(),

      // Page context
      page_url: window.location.href,
      page_path: window.location.pathname,
      referrer: document.referrer,

      // Custom properties
      ...properties,
    };

    // Send to backend
    this.send(event);
  }

  identify(userId, traits = {}) {
    this.userId = userId;

    // Send identify event (without PII)
    this.track('user_identified', {
      has_name: !!traits.name,
      has_email: !!traits.email,
      account_created_at: traits.created_at,
    });
  }

  page(pageName, properties = {}) {
    this.track('page_viewed', {
      page_name: pageName,
      ...properties,
    });
  }

  send(event) {
    // Send to analytics endpoint (non-blocking)
    navigator.sendBeacon('/api/analytics/events', JSON.stringify(event));
  }

  generateEventId() {
    return `evt_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
  }

  generateSessionId() {
    const stored = sessionStorage.getItem('session_id');
    if (stored) return stored;

    const newSessionId = `sess_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    sessionStorage.setItem('session_id', newSessionId);
    return newSessionId;
  }

  getDeviceId() {
    const stored = localStorage.getItem('device_id');
    if (stored) return stored;

    const newDeviceId = `dev_${Date.now()}_${Math.random().toString(36).substr(2, 9)}`;
    localStorage.setItem('device_id', newDeviceId);
    return newDeviceId;
  }

  getBrowser() {
    const ua = navigator.userAgent;
    if (ua.includes('Chrome')) return 'Chrome';
    if (ua.includes('Firefox')) return 'Firefox';
    if (ua.includes('Safari')) return 'Safari';
    return 'Other';
  }

  getOS() {
    const ua = navigator.userAgent;
    if (ua.includes('Mac')) return 'macOS';
    if (ua.includes('Windows')) return 'Windows';
    if (ua.includes('Linux')) return 'Linux';
    return 'Other';
  }

  getDeviceType() {
    const width = window.innerWidth;
    if (width < 768) return 'mobile';
    if (width < 1024) return 'tablet';
    return 'desktop';
  }
}

export const analytics = new AnalyticsService();
```

### 2. Usage in Components

**Track User Actions:**
```javascript
// components/TodoForm.jsx
import { useAnalytics } from '@/contexts/AnalyticsContext';

function TodoForm() {
  const { track } = useAnalytics();
  const createTodo = useCreateTodo();

  const handleSubmit = async (data) => {
    const startTime = Date.now();

    try {
      const todo = await createTodo.mutateAsync(data);

      // Track successful creation
      track('todo_created', {
        todo_id: todo.id,
        title_length: data.title.length,
        has_description: !!data.description,
        has_due_date: !!data.due_date,
        source: 'full_form',
        creation_time_ms: Date.now() - startTime,
      });

    } catch (error) {
      // Track error
      track('error_occurred', {
        error_type: 'todo_creation_failed',
        error_message: error.message,
        form_data_valid: true,
      });
    }
  };

  return <form onSubmit={handleSubmit}>...</form>;
}
```

**Track Page Views:**
```javascript
// hooks/usePageTracking.js
import { useEffect } from 'react';
import { useLocation } from 'react-router-dom';
import { useAnalytics } from '@/contexts/AnalyticsContext';

export function usePageTracking() {
  const location = useLocation();
  const { page } = useAnalytics();

  useEffect(() => {
    page(getPageName(location.pathname), {
      path: location.pathname,
      search: location.search,
    });
  }, [location, page]);
}

function getPageName(path) {
  const routes = {
    '/': 'Home',
    '/todos': 'Todo List',
    '/login': 'Login',
    '/signup': 'Sign Up',
  };
  return routes[path] || 'Unknown';
}

// Usage in App.jsx
function App() {
  usePageTracking();
  return <Routes>...</Routes>;
}
```

**Track Performance:**
```javascript
// utils/performanceTracking.js
import { useEffect } from 'react';
import { useAnalytics } from '@/contexts/AnalyticsContext';

export function usePerformanceTracking() {
  const { track } = useAnalytics();

  useEffect(() => {
    // Track page load performance
    if (window.performance) {
      const perfData = window.performance.timing;
      const pageLoadTime = perfData.loadEventEnd - perfData.navigationStart;

      track('page_load_completed', {
        load_time_ms: pageLoadTime,
        dns_time_ms: perfData.domainLookupEnd - perfData.domainLookupStart,
        tcp_time_ms: perfData.connectEnd - perfData.connectStart,
        request_time_ms: perfData.responseEnd - perfData.requestStart,
        dom_time_ms: perfData.domComplete - perfData.domLoading,
      });
    }

    // Track Core Web Vitals
    if ('web-vitals' in window) {
      getCLS((metric) => track('web_vital_cls', { value: metric.value }));
      getFID((metric) => track('web_vital_fid', { value: metric.value }));
      getLCP((metric) => track('web_vital_lcp', { value: metric.value }));
    }
  }, [track]);
}
```

---

## Backend Tracking

### 1. Analytics Event Handler

**Python/FastAPI:**
```python
# api/analytics.py
from fastapi import APIRouter, Request
from typing import Dict, Any
import hashlib
import json
from datetime import datetime

router = APIRouter(prefix="/analytics", tags=["analytics"])

@router.post("/events")
async def track_event(request: Request, event: Dict[str, Any]):
    """Receive analytics events from frontend"""

    # Validate event schema
    validated_event = validate_event_schema(event)

    # Enrich with server-side data
    enriched_event = {
        **validated_event,
        'server_timestamp': datetime.utcnow().isoformat(),
        'ip_address_hash': hash_ip(request.client.host),  # Anonymized
    }

    # Send to analytics pipeline
    await send_to_analytics_pipeline(enriched_event)

    return {"status": "ok"}

def validate_event_schema(event: Dict[str, Any]) -> Dict[str, Any]:
    """Validate event has required fields"""
    required_fields = ['event_id', 'event_name', 'timestamp', 'user_id']

    for field in required_fields:
        if field not in event:
            raise ValueError(f"Missing required field: {field}")

    return event

def hash_ip(ip: str) -> str:
    """Hash IP address for privacy"""
    return hashlib.sha256(ip.encode()).hexdigest()[:16]

async def send_to_analytics_pipeline(event: Dict[str, Any]):
    """Send event to analytics pipeline (Kafka, Kinesis, etc.)"""
    # Send to message queue for async processing
    await kafka_producer.send('analytics-events', event)

    # Also store in database for backup
    await db.execute(
        "INSERT INTO analytics_events (event_id, event_name, data, timestamp) "
        "VALUES (:event_id, :event_name, :data, :timestamp)",
        {
            'event_id': event['event_id'],
            'event_name': event['event_name'],
            'data': json.dumps(event),
            'timestamp': event['timestamp'],
        }
    )
```

### 2. Backend Event Tracking

**Track Business Events:**
```python
# services/analytics_service.py
from typing import Dict, Any
import hashlib

class AnalyticsService:
    def __init__(self, kafka_producer):
        self.kafka = kafka_producer

    def track(self, event_name: str, user_id: int, properties: Dict[str, Any] = None):
        """Track backend event"""
        event = {
            'event_id': self.generate_event_id(),
            'event_name': event_name,
            'event_version': '1.0',
            'timestamp': datetime.utcnow().isoformat(),
            'user_id': self.anonymize_user_id(user_id),
            'platform': 'backend',
            'environment': os.getenv('ENVIRONMENT', 'production'),
            **(properties or {}),
        }

        # Send to Kafka
        self.kafka.send('analytics-events', event)

    def anonymize_user_id(self, user_id: int) -> str:
        """Convert user ID to anonymous hash"""
        return hashlib.sha256(str(user_id).encode()).hexdigest()[:16]

    def generate_event_id(self) -> str:
        import uuid
        return f"evt_{uuid.uuid4().hex[:16]}"

# Usage in API endpoints
analytics = AnalyticsService(kafka_producer)

@app.post("/todos")
async def create_todo(todo_data: TodoCreate, current_user: User):
    # Create todo
    todo = await todo_service.create(todo_data, current_user.id)

    # Track event
    analytics.track('todo_created', current_user.id, {
        'todo_id': todo.id,
        'title_length': len(todo.title),
        'has_description': bool(todo.description),
        'has_due_date': bool(todo.due_date),
        'source': 'api',
    })

    return todo
```

---

## Analytics Architecture

### 1. Data Pipeline

**Architecture:**
```
Frontend → /api/analytics/events → Kafka/Kinesis → Stream Processor → Data Warehouse
                                                                     ↓
Backend Events → Kafka/Kinesis ──────────────────────────────→ Aggregations
                                                                     ↓
                                                              Dashboards (Metabase/Looker)
```

**Components:**
1. **Event Collection:** API endpoint receives events
2. **Message Queue:** Kafka/Kinesis for buffering and reliability
3. **Stream Processing:** Real-time aggregations (Flink, Spark Streaming)
4. **Data Warehouse:** Long-term storage (PostgreSQL, BigQuery, Snowflake)
5. **BI Tool:** Dashboards and reports (Metabase, Looker, Tableau)

### 2. Data Storage

**Event Store (Raw Events):**
```sql
CREATE TABLE analytics_events (
    id BIGSERIAL PRIMARY KEY,
    event_id VARCHAR(50) UNIQUE NOT NULL,
    event_name VARCHAR(100) NOT NULL,
    event_version VARCHAR(10) NOT NULL,
    user_id VARCHAR(50),  -- Anonymized
    session_id VARCHAR(50),
    timestamp TIMESTAMPTZ NOT NULL,
    data JSONB NOT NULL,  -- All event properties
    created_at TIMESTAMPTZ DEFAULT NOW()
);

-- Indexes for common queries
CREATE INDEX idx_events_user_id ON analytics_events(user_id);
CREATE INDEX idx_events_name ON analytics_events(event_name);
CREATE INDEX idx_events_timestamp ON analytics_events(timestamp);
CREATE INDEX idx_events_data_gin ON analytics_events USING GIN(data);
```

**Aggregated Metrics (Pre-computed):**
```sql
CREATE TABLE daily_metrics (
    id BIGSERIAL PRIMARY KEY,
    date DATE NOT NULL,
    metric_name VARCHAR(100) NOT NULL,
    metric_value NUMERIC NOT NULL,
    dimensions JSONB,  -- {source: 'organic', platform: 'web'}
    created_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE(date, metric_name, dimensions)
);

-- Example rows:
-- ('2026-01-01', 'dau', 1250, {})
-- ('2026-01-01', 'todos_created', 3420, {})
-- ('2026-01-01', 'signups', 45, {source: 'google'})
```

### 3. Data Retention

**Policy:**
- **Raw events:** 90 days (for debugging, compliance)
- **Daily aggregations:** 2 years
- **Monthly aggregations:** 5 years
- **User data:** Deleted on account deletion

**Automated Cleanup:**
```sql
-- Delete old raw events (90 days)
DELETE FROM analytics_events
WHERE timestamp < NOW() - INTERVAL '90 days';

-- Archive to cold storage before deletion
INSERT INTO analytics_events_archive
SELECT * FROM analytics_events
WHERE timestamp < NOW() - INTERVAL '90 days';
```

---

## Dashboards and Reporting

### 1. Key Dashboards

**Executive Dashboard:**
- MAU, WAU, DAU (trend)
- New sign-ups (trend)
- Day 7 retention %
- Avg todos per user
- Error rate

**Product Dashboard:**
- Todo creation rate
- Todo completion rate
- Feature adoption (filters, search, etc.)
- User journey funnels
- Drop-off analysis

**Technical Dashboard:**
- API response time (p50, p95, p99)
- Error rate by endpoint
- Database query performance
- Cache hit rate
- Uptime %

**Growth Dashboard:**
- Sign-ups by source
- Conversion funnel
- Activation rate (first todo within 24h)
- Retention cohorts
- Churn rate

### 2. Alerts

**Critical Alerts:**
- Error rate > 5% (alert ops team)
- API p95 response time > 1s
- Crash rate > 1%
- Sign-up rate drops > 50% (alert growth team)

**Warning Alerts:**
- Day 7 retention drops below 30%
- Avg session duration drops > 20%
- Todo creation rate drops > 30%

---

## Data Privacy and Compliance

### 1. GDPR Compliance

**User Rights:**
- **Right to Access:** Provide all user's analytics data on request
- **Right to Erasure:** Delete all user data within 30 days
- **Right to Portability:** Export user data in machine-readable format
- **Right to Object:** Allow users to opt-out of analytics

**Implementation:**
```python
# api/gdpr.py
@router.get("/users/me/analytics-data")
async def export_user_analytics(current_user: User):
    """Export all analytics data for user (GDPR compliance)"""
    events = await db.fetch_all(
        "SELECT * FROM analytics_events WHERE user_id = :user_id",
        {'user_id': anonymize_user_id(current_user.id)}
    )

    return {
        'user_id': current_user.id,
        'events': events,
        'exported_at': datetime.utcnow().isoformat(),
    }

@router.delete("/users/me/analytics-data")
async def delete_user_analytics(current_user: User):
    """Delete all analytics data for user (GDPR compliance)"""
    await db.execute(
        "DELETE FROM analytics_events WHERE user_id = :user_id",
        {'user_id': anonymize_user_id(current_user.id)}
    )

    return {"status": "deleted"}
```

### 2. Data Minimization

**Don't Track:**
- ❌ Email addresses, phone numbers
- ❌ Passwords (obviously)
- ❌ Todo content (title, description) - use length instead
- ❌ Full IP addresses - hash them
- ❌ Precise geolocation - country/region only

**Do Track:**
- ✅ Anonymized user IDs (hashed)
- ✅ Event metadata (lengths, counts, booleans)
- ✅ Aggregated metrics
- ✅ System properties (browser, OS)
- ✅ Behavioral patterns

### 3. Consent Management

**Cookie Banner:**
```javascript
// components/CookieBanner.jsx
function CookieBanner() {
  const [consent, setConsent] = useState(null);

  const handleAccept = () => {
    // Enable analytics
    analytics.setConsent(true);
    localStorage.setItem('analytics_consent', 'granted');
    setConsent(true);
  };

  const handleDecline = () => {
    // Disable analytics
    analytics.setConsent(false);
    localStorage.setItem('analytics_consent', 'denied');
    setConsent(false);
  };

  if (consent !== null) return null;

  return (
    <div className="cookie-banner">
      <p>We use cookies and analytics to improve your experience.</p>
      <button onClick={handleAccept}>Accept</button>
      <button onClick={handleDecline}>Decline</button>
      <a href="/privacy">Learn more</a>
    </div>
  );
}
```

---

## Common Anti-Patterns

### 1. **Tracking Too Much (Analysis Paralysis)**
**Problem:** Tracking hundreds of events without clear purpose
**Solution:** Start with 10-20 core events tied to business goals
```javascript
// BAD: Tracking everything
track('button_hovered');
track('mouse_moved');
track('scrolled_10px');

// GOOD: Track meaningful actions
track('todo_created');
track('feature_discovered');
```

### 2. **Tracking PII (Privacy Violation)**
**Problem:** Including user emails, names, todo content in events
**Solution:** Use anonymized IDs and metadata only
```javascript
// BAD: PII in events
track('todo_created', {
  user_email: 'john@example.com',  // PII!
  todo_title: 'Call doctor',       // PII!
});

// GOOD: Anonymized data
track('todo_created', {
  user_id: 'hash_abc123',           // Anonymized
  title_length: 11,                 // Metadata
  has_description: false,
});
```

### 3. **Inconsistent Event Names**
**Problem:** Same event with different names across codebase
**Solution:** Use constants for event names
```javascript
// BAD: Inconsistent naming
track('todo-created');
track('todoCreated');
track('create_todo');

// GOOD: Consistent constants
const EVENTS = {
  TODO_CREATED: 'todo_created',
  TODO_COMPLETED: 'todo_completed',
};

track(EVENTS.TODO_CREATED);
```

### 4. **Not Validating Events**
**Problem:** Malformed events sent to analytics
**Solution:** Validate schema before sending
```javascript
// GOOD: Schema validation
function track(eventName, properties) {
  const schema = EVENT_SCHEMAS[eventName];
  if (!schema) {
    console.error(`Unknown event: ${eventName}`);
    return;
  }

  const validated = validateSchema(properties, schema);
  analytics.track(eventName, validated);
}
```

### 5. **Blocking User Experience**
**Problem:** Slow analytics calls block page navigation
**Solution:** Use non-blocking sendBeacon or async requests
```javascript
// BAD: Blocking request
await fetch('/api/analytics', { method: 'POST', body: JSON.stringify(event) });

// GOOD: Non-blocking
navigator.sendBeacon('/api/analytics', JSON.stringify(event));
```

### 6. **No Event Deduplication**
**Problem:** Same event tracked multiple times
**Solution:** Use event IDs and idempotent processing
```python
# Backend deduplication
if event_id_exists(event['event_id']):
    return  # Skip duplicate

insert_event(event)
```

### 7. **Ignoring Failed Events**
**Problem:** Events lost when analytics service is down
**Solution:** Queue events locally and retry
```javascript
// Queue events if offline
if (!navigator.onLine) {
  queueEvent(event);
  return;
}

// Retry failed events
window.addEventListener('online', () => {
  sendQueuedEvents();
});
```

### 8. **Mixing Analytics with Application Logic**
**Problem:** Business logic depends on analytics
**Solution:** Analytics should be side-effect only
```javascript
// BAD: Business logic in analytics
track('todo_created', { todo_id });
if (trackingSuccessful) {
  showSuccessMessage();  // Don't do this!
}

// GOOD: Analytics is side-effect
createTodo(data);
showSuccessMessage();
track('todo_created', { todo_id });  // Independent
```

### 9. **Not Testing Analytics**
**Problem:** Broken tracking discovered in production
**Solution:** Test analytics in development
```javascript
// Test analytics events
it('should track todo creation', async () => {
  const trackSpy = vi.spyOn(analytics, 'track');

  await createTodo({ title: 'Test' });

  expect(trackSpy).toHaveBeenCalledWith('todo_created', {
    title_length: 4,
    has_description: false,
  });
});
```

### 10. **No Retention Policy**
**Problem:** Storing analytics data forever
**Solution:** Define retention policy and auto-delete
```sql
-- Delete events older than 90 days
DELETE FROM analytics_events
WHERE timestamp < NOW() - INTERVAL '90 days';
```

---

## Explicit Non-Goals

This skill does NOT cover:

1. **Machine Learning and Predictive Analytics**
   - User churn prediction models
   - Recommendation engines
   - Anomaly detection algorithms
   (Requires data science expertise)

2. **A/B Testing Infrastructure**
   - Experiment assignment
   - Statistical significance testing
   - Feature flagging for A/B tests
   (Consider creating separate A/B-Testing-Skill if needed)

3. **Attribution Modeling**
   - Multi-touch attribution
   - Marketing ROI calculation
   - Channel attribution
   (Complex marketing analytics)

4. **Session Replay Tools**
   - Video-like session recordings
   - Heatmaps, click maps
   - User journey visualization
   (Use tools like FullStory, Hotjar)

5. **Real-Time Personalization**
   - Dynamic content based on behavior
   - Real-time recommendations
   - Adaptive UI
   (Requires separate personalization system)

6. **Data Warehouse Optimization**
   - Query performance tuning
   - Partitioning strategies
   - Columnar storage optimization
   (DBA/data engineering expertise)

7. **Advanced Segmentation**
   - RFM analysis (Recency, Frequency, Monetary)
   - Behavioral cohorts
   - Predictive segments
   (Marketing analytics specialty)

---

## Skill Authority

- **Version:** 1.0.0
- **Created:** 2026-01-01
- **Target:** Full-stack Todo application (production-grade)
- **Scope:** Event tracking, metrics and KPIs, frontend/backend tracking, analytics architecture, data privacy (GDPR/CCPA), dashboards and reporting
- **Audience:** Product managers defining metrics, Developers implementing tracking, Data analysts building dashboards, Legal/compliance teams ensuring privacy
