---
name: logging-monitoring
description: Use this skill when implementing logging, error tracking, metrics collection, or monitoring for any service or feature. Apply during development to ensure consistent observability practices, before production releases to verify monitoring coverage, and when investigating system health or debugging production issues.
---

# Logging & Monitoring Skill

## Purpose

Establish production-grade observability through standardized logging, error tracking, metrics collection, and alerting strategies that enable rapid debugging, performance optimization, and proactive incident response.

---

## Core Principles

### 1. Structured Logging
- **Always use JSON format** for machine-readable logs
- **Include correlation IDs** to trace requests across services
- **Add contextual metadata** (user_id, request_id, session_id, timestamp)
- **Never log sensitive data** (passwords, tokens, PII without redaction)

### 2. Progressive Disclosure
- **Log at appropriate levels** based on severity and audience
- **Include enough context** for debugging without noise
- **Use sampling** for high-volume debug logs in production
- **Aggregate similar events** to prevent log flooding

### 3. Actionable Monitoring
- **Monitor what matters** (user impact, business metrics, SLOs)
- **Alert on symptoms, not causes** (user-facing failures, not component states)
- **Make alerts actionable** (include runbook links, context, severity)
- **Avoid alert fatigue** (tune thresholds, aggregate, silence non-critical)

### 4. Defense in Depth
- **Multiple observation layers** (logs, metrics, traces, errors)
- **Redundant critical alerts** (multiple channels for P0/P1)
- **Graceful degradation** (monitoring failures should not break the app)
- **Security event logging** (authentication, authorization, data access)

---

## Logging Conventions

### Log Levels (Python & JavaScript)

| Level | When to Use | Retention | Examples |
|-------|-------------|-----------|----------|
| **DEBUG** | Detailed diagnostic info for development | 1-3 days | Variable values, function entry/exit, loop iterations |
| **INFO** | General informational events | 7-14 days | User login, API request started/completed, background job started |
| **WARNING** | Potentially harmful situations | 30 days | Deprecated API usage, slow query (>1s), retry attempt, rate limit approached |
| **ERROR** | Error events that allow app to continue | 90 days | API call failed, database connection lost, validation failure, unhandled exception |
| **CRITICAL** | Severe errors causing service degradation | 1 year | Database unreachable, payment gateway down, service crash, data corruption |

### Structured Log Format (JSON)

**Required Fields:**
```json
{
  "timestamp": "2026-01-01T12:34:56.789Z",
  "level": "INFO",
  "message": "User login successful",
  "service": "todo-api",
  "environment": "production",
  "correlation_id": "req-abc123",
  "version": "1.2.3"
}
```

**Optional Contextual Fields:**
```json
{
  "user_id": "user-456",
  "session_id": "sess-789",
  "request_id": "req-abc123",
  "trace_id": "trace-xyz",
  "span_id": "span-001",
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "endpoint": "/api/todos",
  "method": "POST",
  "status_code": 201,
  "duration_ms": 42,
  "error_type": "ValidationError",
  "stack_trace": "..."
}
```

### Backend Logging (Python/FastAPI)

**Logger Setup:**
```python
import logging
import json
from datetime import datetime
from contextvars import ContextVar

# Correlation ID context
correlation_id: ContextVar[str] = ContextVar('correlation_id', default='')

class JSONFormatter(logging.Formatter):
    def format(self, record):
        log_data = {
            'timestamp': datetime.utcnow().isoformat() + 'Z',
            'level': record.levelname,
            'message': record.getMessage(),
            'service': 'todo-api',
            'environment': os.getenv('ENVIRONMENT', 'development'),
            'correlation_id': correlation_id.get(),
            'version': os.getenv('APP_VERSION', '0.0.0'),
        }

        # Add exception info if present
        if record.exc_info:
            log_data['error_type'] = record.exc_info[0].__name__
            log_data['stack_trace'] = self.formatException(record.exc_info)

        # Add extra fields
        if hasattr(record, 'user_id'):
            log_data['user_id'] = record.user_id
        if hasattr(record, 'duration_ms'):
            log_data['duration_ms'] = record.duration_ms

        return json.dumps(log_data)

# Configure logger
logger = logging.getLogger('todo-api')
handler = logging.StreamHandler()
handler.setFormatter(JSONFormatter())
logger.addHandler(handler)
logger.setLevel(logging.INFO)
```

**Usage Examples:**
```python
# INFO: Normal operations
logger.info("User login successful", extra={'user_id': user_id})

# WARNING: Degraded performance
logger.warning(
    "Slow database query detected",
    extra={'duration_ms': 1500, 'query': 'SELECT * FROM todos'}
)

# ERROR: Recoverable failures
try:
    result = external_api.call()
except APIError as e:
    logger.error(
        "External API call failed",
        exc_info=True,
        extra={'api': 'payment-gateway', 'retry_count': 3}
    )

# CRITICAL: Service degradation
logger.critical(
    "Database connection pool exhausted",
    extra={'active_connections': 100, 'max_connections': 100}
)
```

### Frontend Logging (JavaScript/React)

**Logger Setup:**
```javascript
class Logger {
  constructor(service = 'todo-ui') {
    this.service = service;
    this.environment = import.meta.env.VITE_ENVIRONMENT || 'development';
    this.version = import.meta.env.VITE_APP_VERSION || '0.0.0';
  }

  _log(level, message, context = {}) {
    const logData = {
      timestamp: new Date().toISOString(),
      level,
      message,
      service: this.service,
      environment: this.environment,
      version: this.version,
      correlation_id: this._getCorrelationId(),
      url: window.location.href,
      user_agent: navigator.userAgent,
      ...context
    };

    // Send to backend logging endpoint in production
    if (this.environment === 'production' && level !== 'DEBUG') {
      this._sendToBackend(logData);
    }

    // Also log to console
    console[level.toLowerCase()](JSON.stringify(logData));
  }

  debug(message, context) { this._log('DEBUG', message, context); }
  info(message, context) { this._log('INFO', message, context); }
  warn(message, context) { this._log('WARNING', message, context); }
  error(message, context) { this._log('ERROR', message, context); }

  _getCorrelationId() {
    return sessionStorage.getItem('correlation_id') || 'unknown';
  }

  _sendToBackend(logData) {
    // Non-blocking fire-and-forget
    navigator.sendBeacon('/api/logs', JSON.stringify(logData));
  }
}

export const logger = new Logger();
```

**Usage Examples:**
```javascript
// INFO: User actions
logger.info('Todo created', { todo_id: newTodo.id, user_id: userId });

// WARNING: Client-side issues
logger.warn('API response slow', {
  endpoint: '/api/todos',
  duration_ms: 3000
});

// ERROR: Application errors
try {
  await api.createTodo(data);
} catch (error) {
  logger.error('Failed to create todo', {
    error_type: error.name,
    error_message: error.message,
    stack_trace: error.stack,
    user_id: userId
  });
}
```

---

## Error Tracking

### Error Severity Classification

| Severity | Impact | Response Time | Notification | Examples |
|----------|--------|---------------|--------------|----------|
| **P0 - Critical** | Service down or major data loss | Immediate | Page on-call + Slack + Email | Database unreachable, auth service down, payment processing broken |
| **P1 - High** | Core feature broken for all users | 1 hour | Slack + Email | Todo creation failing, login broken for subset of users |
| **P2 - Medium** | Feature degraded or broken for some users | 4 hours | Slack | Slow API responses, intermittent failures, UI glitches |
| **P3 - Low** | Minor issue, workaround exists | 24 hours | Email | Cosmetic bugs, non-critical feature broken |
| **P4 - Trivial** | Inconvenience, no workaround needed | Next sprint | Ticket only | Typos, minor UI inconsistencies |

### Error Context Requirements

**Minimum Context for All Errors:**
- Error type/class
- Error message
- Stack trace (for exceptions)
- Correlation/Request ID
- User ID (if authenticated)
- Timestamp
- Environment (dev/staging/prod)
- Application version

**Additional Context for Production Errors:**
- Request payload (sanitized)
- Response status/headers
- Database query (if applicable)
- External API details (if applicable)
- User agent and IP
- Recent user actions (breadcrumbs)

### Error Handling Patterns

**Backend (Python):**
```python
from typing import Optional
import logging

logger = logging.getLogger(__name__)

class ErrorContext:
    def __init__(self, user_id: Optional[str] = None, request_id: Optional[str] = None):
        self.user_id = user_id
        self.request_id = request_id
        self.breadcrumbs = []

    def add_breadcrumb(self, action: str, data: dict = None):
        self.breadcrumbs.append({'action': action, 'data': data, 'timestamp': datetime.utcnow()})

def handle_error(error: Exception, context: ErrorContext, severity: str = 'ERROR'):
    """Centralized error handling with rich context"""
    error_data = {
        'error_type': type(error).__name__,
        'error_message': str(error),
        'user_id': context.user_id,
        'request_id': context.request_id,
        'breadcrumbs': context.breadcrumbs,
    }

    if severity == 'CRITICAL':
        logger.critical("Critical error occurred", exc_info=True, extra=error_data)
        # Trigger immediate alert
        send_page_alert(error_data)
    elif severity == 'ERROR':
        logger.error("Error occurred", exc_info=True, extra=error_data)
    else:
        logger.warning("Warning occurred", extra=error_data)
```

**Frontend (JavaScript):**
```javascript
class ErrorTracker {
  constructor() {
    this.breadcrumbs = [];
    this.maxBreadcrumbs = 50;

    // Global error handler
    window.addEventListener('error', this._handleGlobalError.bind(this));
    window.addEventListener('unhandledrejection', this._handleUnhandledRejection.bind(this));
  }

  addBreadcrumb(category, message, data = {}) {
    this.breadcrumbs.push({
      timestamp: new Date().toISOString(),
      category,
      message,
      data
    });

    if (this.breadcrumbs.length > this.maxBreadcrumbs) {
      this.breadcrumbs.shift();
    }
  }

  captureException(error, context = {}) {
    const errorData = {
      error_type: error.name,
      error_message: error.message,
      stack_trace: error.stack,
      breadcrumbs: this.breadcrumbs,
      url: window.location.href,
      user_agent: navigator.userAgent,
      ...context
    };

    // Send to error tracking service
    logger.error('Exception captured', errorData);

    // Send to backend
    fetch('/api/errors', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(errorData)
    }).catch(() => {
      // Fail silently - don't break the app if error tracking fails
    });
  }

  _handleGlobalError(event) {
    this.captureException(event.error, { type: 'global_error' });
  }

  _handleUnhandledRejection(event) {
    this.captureException(event.reason, { type: 'unhandled_rejection' });
  }
}

export const errorTracker = new ErrorTracker();
```

---

## Metrics Collection

### Metric Naming Convention (Prometheus-style)

**Format:** `{namespace}_{subsystem}_{name}_{unit}`

**Examples:**
- `todo_api_requests_total` (counter)
- `todo_api_request_duration_seconds` (histogram)
- `todo_db_connections_active` (gauge)
- `todo_cache_hits_total` (counter)
- `todo_queue_jobs_pending` (gauge)

### Metric Types

| Type | Purpose | Examples |
|------|---------|----------|
| **Counter** | Monotonically increasing value | Requests, errors, jobs completed |
| **Gauge** | Point-in-time value that can go up/down | Active connections, memory usage, queue depth |
| **Histogram** | Distribution of values | Request duration, response size |
| **Summary** | Similar to histogram, client-side quantiles | Request latency percentiles |

### The Four Golden Signals

**1. Latency**
- Measure: Time to service a request
- Metrics:
  - `todo_api_request_duration_seconds` (histogram)
  - `todo_db_query_duration_seconds` (histogram)
- Thresholds: p95 < 200ms, p99 < 500ms

**2. Traffic**
- Measure: Demand on the system
- Metrics:
  - `todo_api_requests_total` (counter)
  - `todo_api_active_connections` (gauge)
- Thresholds: Monitor for unusual spikes (>200% baseline)

**3. Errors**
- Measure: Rate of failed requests
- Metrics:
  - `todo_api_errors_total` (counter, labeled by error_type)
  - `todo_api_http_status_codes_total` (counter, labeled by status_code)
- Thresholds: Error rate < 1%, 5xx errors < 0.1%

**4. Saturation**
- Measure: How "full" the service is
- Metrics:
  - `todo_db_connections_active` / `todo_db_connections_max` (utilization)
  - `todo_memory_usage_bytes` (gauge)
  - `todo_cpu_usage_percent` (gauge)
- Thresholds: CPU < 70%, Memory < 80%, DB connections < 80%

### Backend Metrics (Python/FastAPI)

**Setup:**
```python
from prometheus_client import Counter, Histogram, Gauge, generate_latest
import time

# Define metrics
requests_total = Counter(
    'todo_api_requests_total',
    'Total API requests',
    ['method', 'endpoint', 'status_code']
)

request_duration = Histogram(
    'todo_api_request_duration_seconds',
    'Request duration in seconds',
    ['method', 'endpoint']
)

active_connections = Gauge(
    'todo_api_active_connections',
    'Number of active connections'
)

# Middleware for automatic tracking
@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    active_connections.inc()
    start_time = time.time()

    response = await call_next(request)

    duration = time.time() - start_time
    request_duration.labels(
        method=request.method,
        endpoint=request.url.path
    ).observe(duration)

    requests_total.labels(
        method=request.method,
        endpoint=request.url.path,
        status_code=response.status_code
    ).inc()

    active_connections.dec()

    return response

# Metrics endpoint
@app.get("/metrics")
async def metrics():
    return Response(content=generate_latest(), media_type="text/plain")
```

### Frontend Metrics (JavaScript)

**Web Vitals:**
```javascript
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals';

function sendToAnalytics(metric) {
  const body = {
    name: metric.name,
    value: metric.value,
    rating: metric.rating,
    delta: metric.delta,
    id: metric.id,
    url: window.location.href,
    timestamp: new Date().toISOString()
  };

  // Send to backend metrics endpoint
  navigator.sendBeacon('/api/metrics', JSON.stringify(body));
}

// Track Core Web Vitals
getCLS(sendToAnalytics);  // Cumulative Layout Shift
getFID(sendToAnalytics);  // First Input Delay
getFCP(sendToAnalytics);  // First Contentful Paint
getLCP(sendToAnalytics);  // Largest Contentful Paint
getTTFB(sendToAnalytics); // Time to First Byte
```

**Custom Metrics:**
```javascript
class MetricsCollector {
  trackTodoCreation(duration_ms) {
    this._send('todo_creation_duration_ms', duration_ms);
  }

  trackTodoListLoad(count, duration_ms) {
    this._send('todo_list_load_duration_ms', duration_ms, { count });
  }

  trackSearchQuery(duration_ms, results_count) {
    this._send('todo_search_duration_ms', duration_ms, { results_count });
  }

  _send(metric_name, value, labels = {}) {
    const payload = {
      metric_name,
      value,
      labels,
      timestamp: new Date().toISOString(),
      url: window.location.href
    };

    navigator.sendBeacon('/api/metrics', JSON.stringify(payload));
  }
}

export const metrics = new MetricsCollector();
```

---

## Dashboards

### Essential Dashboards

**1. Service Health Dashboard**
- Request rate (requests/sec)
- Error rate (errors/sec and %)
- Request duration (p50, p95, p99)
- Active connections
- 5xx error count by endpoint
- Time range: Last 1 hour, auto-refresh every 30s

**2. Business Metrics Dashboard**
- Daily active users
- Todos created per day
- Todos completed per day
- User sign-ups per day
- Average todos per user
- Time range: Last 30 days

**3. Infrastructure Dashboard**
- CPU usage (%)
- Memory usage (%)
- Disk usage (%)
- Network I/O
- Database connections (active/max)
- Cache hit rate
- Time range: Last 24 hours

**4. Error Analysis Dashboard**
- Error count by type
- Error count by endpoint
- Error rate trend (7-day)
- Top 10 errors by frequency
- P0/P1 incident timeline
- Time range: Last 7 days

### Dashboard Design Principles

1. **At-a-Glance Understanding**
   - Most critical metric in top-left
   - Use colors consistently (green=good, yellow=warning, red=critical)
   - Display current value + trend indicator

2. **Actionable Insights**
   - Link to runbooks from anomaly panels
   - Include thresholds/SLOs as reference lines
   - Enable drill-down to logs/traces

3. **Performance**
   - Limit to 20-30 panels per dashboard
   - Use appropriate time windows (don't query unnecessary data)
   - Cache expensive queries

---

## Alerting Strategy

### Alerting Best Practices

**DO:**
- Alert on symptoms (user-facing issues), not causes (component failures)
- Include runbook links in alert descriptions
- Set up multi-channel notifications based on severity
- Use alert aggregation for related issues
- Regularly review and tune alert thresholds

**DON'T:**
- Alert on metrics that don't require action
- Send alerts without context or next steps
- Use the same notification channel for all severities
- Create alerts that fire constantly (alert fatigue)
- Alert on predicted issues (only alert on actual issues)

### Alert Configuration

**P0 - Critical (Immediate Response)**
```yaml
alert: ServiceDown
severity: P0
condition: up == 0
for: 1m
description: "{{ $labels.service }} is down"
runbook: https://wiki.example.com/runbooks/service-down
notifications:
  - pagerduty: on-call-engineer
  - slack: #incidents
  - email: team@example.com
```

**P1 - High (1 Hour Response)**
```yaml
alert: HighErrorRate
severity: P1
condition: rate(errors_total[5m]) > 0.05
for: 5m
description: "Error rate above 5% for {{ $labels.service }}"
runbook: https://wiki.example.com/runbooks/high-error-rate
notifications:
  - slack: #alerts
  - email: team@example.com
```

**P2 - Medium (4 Hour Response)**
```yaml
alert: SlowAPIResponse
severity: P2
condition: histogram_quantile(0.95, request_duration_seconds) > 1.0
for: 15m
description: "P95 latency above 1s for {{ $labels.endpoint }}"
runbook: https://wiki.example.com/runbooks/slow-response
notifications:
  - slack: #alerts
```

### Alert Thresholds (Todo App)

| Metric | Warning | Critical | Window |
|--------|---------|----------|--------|
| Error rate | > 1% | > 5% | 5 minutes |
| P95 latency | > 500ms | > 1s | 10 minutes |
| P99 latency | > 1s | > 2s | 10 minutes |
| CPU usage | > 70% | > 90% | 5 minutes |
| Memory usage | > 80% | > 95% | 5 minutes |
| DB connections | > 80% | > 95% | 2 minutes |
| 5xx errors | > 10/min | > 50/min | 5 minutes |
| Service availability | < 99.5% | < 99% | 1 hour |

---

## Security Event Logging

### Events to Always Log

**Authentication Events:**
- Login attempts (success/failure)
- Logout events
- Password changes
- Password reset requests
- Multi-factor authentication events
- Token generation/refresh

**Authorization Events:**
- Permission denied (403)
- Access to sensitive resources
- Role/permission changes
- API key usage

**Data Access Events:**
- Bulk data exports
- Administrative actions (user deletion, data modification)
- Failed validation attempts (possible injection attacks)
- Unusual query patterns

**Infrastructure Events:**
- Configuration changes
- Deployment events
- Database schema migrations
- Service restarts/crashes

### Security Log Format

```json
{
  "timestamp": "2026-01-01T12:34:56.789Z",
  "event_type": "authentication",
  "event_action": "login_failed",
  "severity": "WARNING",
  "user_id": "user-456",
  "ip_address": "192.168.1.100",
  "user_agent": "Mozilla/5.0...",
  "reason": "invalid_password",
  "attempt_count": 3,
  "correlation_id": "req-abc123",
  "service": "todo-api",
  "environment": "production"
}
```

### PII Handling in Logs

**NEVER log:**
- Passwords (even hashed)
- Credit card numbers
- Social security numbers
- Full names (use user_id instead)
- Email addresses in production (use hashed version)
- Phone numbers
- API keys or tokens

**Redaction Strategy:**
```python
import re

def redact_sensitive_data(data: dict) -> dict:
    """Redact sensitive information from log data"""
    redacted = data.copy()

    # Redact email (keep domain for debugging)
    if 'email' in redacted:
        email = redacted['email']
        redacted['email'] = re.sub(r'^[^@]+', '***', email)

    # Redact credit card
    if 'card_number' in redacted:
        redacted['card_number'] = '************' + redacted['card_number'][-4:]

    # Remove sensitive fields entirely
    for field in ['password', 'token', 'api_key', 'ssn']:
        redacted.pop(field, None)

    return redacted
```

---

## Log Retention Policy

| Log Type | Retention | Storage | Reason |
|----------|-----------|---------|--------|
| DEBUG | 1-3 days | Hot | Short-term debugging only |
| INFO | 7-14 days | Hot | Recent operational history |
| WARNING | 30 days | Warm | Trend analysis, pattern detection |
| ERROR | 90 days | Warm | Debugging, incident investigation |
| CRITICAL | 1 year | Cold | Compliance, long-term analysis |
| Security events | 1 year+ | Cold | Compliance, forensics |
| Audit logs | 7 years | Archive | Legal/regulatory requirements |
| Metrics | 90 days | Hot | Trend analysis, capacity planning |

**Storage Tiers:**
- **Hot:** Fast SSD, immediate query access
- **Warm:** Cheaper storage, slower queries (1-5s)
- **Cold:** Archive storage, manual restore required
- **Archive:** Compliance-only, rarely accessed

---

## Common Anti-Patterns

### 1. **Logging Sensitive Data**
**Problem:** Passwords, tokens, or PII in logs
**Solution:** Use redaction functions, log user_id instead of email, never log passwords
**Detection:** Audit logs for patterns (password=, token=, ssn=)

### 2. **Console.log in Production**
**Problem:** Unstructured logs, missing context, performance impact
**Solution:** Use structured logger with proper levels, disable DEBUG in production
**Detection:** Search codebase for console.log, console.error

### 3. **No Correlation IDs**
**Problem:** Can't trace requests across services
**Solution:** Generate correlation_id at entry point, propagate through all logs
**Detection:** Logs missing correlation_id field

### 4. **Alert Fatigue**
**Problem:** Too many alerts, all treated as noise
**Solution:** Tune thresholds, aggregate similar alerts, silence non-actionable alerts
**Detection:** >50 alerts/week, low alert response rate

### 5. **Logging Without Context**
**Problem:** "Error occurred" without what/where/why
**Solution:** Include user_id, request_id, endpoint, error type, stack trace
**Detection:** Log messages < 20 characters, missing contextual fields

### 6. **No Error Budgets**
**Problem:** Don't know acceptable error rate
**Solution:** Define SLOs (e.g., 99.9% availability = 43min downtime/month)
**Detection:** No documented SLOs or error budgets

### 7. **Metrics Without Labels**
**Problem:** Can't drill down into issues (which endpoint is slow?)
**Solution:** Add labels (method, endpoint, status_code) to all metrics
**Detection:** Metrics with no labels in Prometheus

### 8. **Synchronous Logging**
**Problem:** Logging blocks request processing, increases latency
**Solution:** Use async logging, batch log writes, fire-and-forget for frontend
**Detection:** High p99 latency spikes correlated with log volume

### 9. **No Sampling for High-Volume Logs**
**Problem:** Debug logs in hot path overwhelm logging system
**Solution:** Sample 1% of debug logs in production, 100% in development
**Detection:** Log volume >10GB/day, high logging costs

### 10. **Monitoring the Monitors**
**Problem:** Monitoring system fails silently
**Solution:** Dead man's switch (alert if no metrics received in 5min), redundant monitoring
**Detection:** Gaps in metric timeseries, monitoring dashboards down

---

## Explicit Non-Goals

This skill does NOT cover:

1. **Tool-Specific Setup**
   - How to configure Grafana, Prometheus, Sentry, DataDog
   - Deployment of monitoring infrastructure
   - Third-party service integrations

2. **Distributed Tracing**
   - OpenTelemetry implementation details
   - Trace sampling strategies
   - Cross-service trace propagation
   (Consider creating a separate Distributed-Tracing-Skill if needed)

3. **Application Performance Monitoring (APM)**
   - Code-level profiling
   - Memory leak detection
   - CPU flamegraphs
   (Use debugging and profiling tools separately)

4. **Log Analysis and Machine Learning**
   - Anomaly detection algorithms
   - Log parsing and pattern extraction
   - Predictive alerting based on ML models

5. **Compliance-Specific Logging**
   - HIPAA, PCI-DSS, SOC2 audit requirements
   - Legal hold procedures
   - E-discovery workflows
   (Consult legal/compliance teams for specific requirements)

6. **Cost Optimization**
   - How to reduce logging costs
   - Cloud-specific pricing models
   - Log compression strategies
   (Address if costs become prohibitive)

---

## Skill Authority

- **Version:** 1.0.0
- **Created:** 2026-01-01
- **Target:** Full-stack Todo application (production-grade)
- **Scope:** Logging conventions, error tracking, metrics collection, alerting strategies, security event logging
- **Audience:** Developers implementing features, SREs setting up monitoring, Teams investigating production issues

