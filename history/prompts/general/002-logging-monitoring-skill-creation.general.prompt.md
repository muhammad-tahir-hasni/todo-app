---
id: 002
title: Logging-Monitoring-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "observability", "logging", "monitoring", "alerting", "metrics"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/logging-monitoring/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Logging-Monitoring-Skill (14th skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Logging-Monitoring-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to standardize logging, monitoring, and observability practices.

Responsibilities:
- Define logging conventions for frontend and backend
- Establish error tracking strategies and severity levels
- Provide guidance on metrics collection and dashboards
- Define alerting thresholds and notification rules
- Ensure monitoring supports both performance and security oversight
- Document common pitfalls and anti-patterns in logging and monitoring"

Requirements included:
- Structured logging (JSON format)
- Error severity classification (P0-P4)
- Metrics collection patterns
- Dashboard design principles
- Alerting best practices
- Security event logging
- PII handling and redaction
- Log retention policies
- Common anti-patterns

## Response snapshot

Successfully created comprehensive Logging-Monitoring-Skill covering enterprise-grade observability practices:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions
- 10 major sections with production-ready patterns
- Explicit non-goals defining boundaries
- Code examples for Python/FastAPI and JavaScript/React

**Key Sections:**

1. **Core Principles**
   - Structured logging (JSON format for machine-readability)
   - Progressive disclosure (appropriate levels, sampling, aggregation)
   - Actionable monitoring (user impact focus, runbooks, avoid alert fatigue)
   - Defense in depth (multiple layers, redundancy, graceful degradation)

2. **Logging Conventions**
   - Five log levels: DEBUG, INFO, WARNING, ERROR, CRITICAL
   - Retention policies: 1-3 days (DEBUG) to 1 year (CRITICAL)
   - Structured JSON format with required fields (timestamp, level, message, service, environment, correlation_id, version)
   - Backend: Python logging with JSONFormatter, correlation IDs via ContextVar
   - Frontend: JavaScript Logger class with beacon API for production

3. **Error Tracking**
   - Severity classification: P0 (Critical/Immediate) to P4 (Trivial/Next sprint)
   - Response time SLAs: P0 immediate, P1 1hr, P2 4hr, P3 24hr, P4 next sprint
   - Minimum context requirements: error type, message, stack trace, correlation ID, user ID, timestamp, environment, version
   - Additional production context: request payload (sanitized), response, database query, API details, user agent, breadcrumbs
   - Backend: ErrorContext class with breadcrumb tracking, centralized handle_error function
   - Frontend: ErrorTracker class with global error handlers, automatic breadcrumb collection

4. **Metrics Collection**
   - Prometheus naming convention: `{namespace}_{subsystem}_{name}_{unit}`
   - Four metric types: Counter (monotonic), Gauge (point-in-time), Histogram (distribution), Summary (quantiles)
   - The Four Golden Signals:
     * Latency: Request/query duration (p95 < 200ms, p99 < 500ms)
     * Traffic: Request rate, active connections (spike detection >200% baseline)
     * Errors: Failed requests, status codes (error rate <1%, 5xx <0.1%)
     * Saturation: Resource utilization (CPU <70%, memory <80%, DB connections <80%)
   - Backend: Prometheus client metrics with FastAPI middleware
   - Frontend: Web Vitals (CLS, FID, FCP, LCP, TTFB) + custom business metrics

5. **Dashboards**
   - Four essential dashboards: Service Health, Business Metrics, Infrastructure, Error Analysis
   - Design principles: At-a-glance understanding, actionable insights, performance optimization
   - Service Health: request rate, error rate, latency percentiles, active connections, 5xx errors
   - Business Metrics: DAU, todos created/completed, sign-ups, avg todos per user
   - Infrastructure: CPU, memory, disk, network, DB connections, cache hit rate
   - Error Analysis: errors by type/endpoint, trend analysis, top 10 errors, incident timeline

6. **Alerting Strategy**
   - Best practices: Alert on symptoms not causes, include runbooks, multi-channel notifications, aggregation, regular tuning
   - Anti-patterns: Non-actionable alerts, missing context, single channel for all severities, constant alerts, predicted issues
   - P0 (Critical): PagerDuty + Slack + Email, 1min for condition, immediate response
   - P1 (High): Slack + Email, 5min for condition, 1hr response
   - P2 (Medium): Slack only, 15min for condition, 4hr response
   - Specific thresholds: Error rate (>1% warn, >5% critical), P95 latency (>500ms warn, >1s critical), CPU (>70% warn, >90% critical)

7. **Security Event Logging**
   - Authentication events: Login attempts, logout, password changes/resets, MFA, token operations
   - Authorization events: Permission denied (403), sensitive resource access, role changes, API key usage
   - Data access events: Bulk exports, admin actions, failed validations, unusual query patterns
   - Infrastructure events: Config changes, deployments, migrations, service restarts/crashes
   - Security log format with event_type, event_action, severity, user_id, ip_address, user_agent, reason

8. **PII Handling**
   - NEVER log: Passwords (even hashed), credit cards, SSNs, full names, email (production), phone numbers, API keys
   - Redaction strategy: Email domain preservation, card number masking (last 4 digits), complete removal of sensitive fields
   - Python redaction function with regex-based email obfuscation

9. **Log Retention Policy**
   - Seven tiers based on log type and regulatory requirements
   - DEBUG: 1-3 days (hot storage)
   - INFO: 7-14 days (hot)
   - WARNING: 30 days (warm)
   - ERROR: 90 days (warm)
   - CRITICAL: 1 year (cold)
   - Security events: 1+ year (cold)
   - Audit logs: 7 years (archive) for compliance
   - Storage tiers: Hot (fast SSD), Warm (slower queries), Cold (manual restore), Archive (compliance-only)

10. **Common Anti-Patterns** (10 total)
    - Logging sensitive data (passwords, tokens, PII)
    - Console.log in production (unstructured, missing context)
    - No correlation IDs (can't trace requests)
    - Alert fatigue (too many alerts, all noise)
    - Logging without context (no user_id, request_id, error type)
    - No error budgets (undefined SLOs)
    - Metrics without labels (can't drill down)
    - Synchronous logging (blocks requests, increases latency)
    - No sampling for high-volume logs (overwhelms system)
    - Not monitoring the monitors (silent failures)

**Explicit Non-Goals:**
- Tool-specific setup (Grafana, Prometheus, Sentry, DataDog configuration)
- Distributed tracing (OpenTelemetry, trace propagation)
- APM (profiling, memory leaks, flamegraphs)
- Log analysis and ML (anomaly detection, predictive alerting)
- Compliance-specific logging (HIPAA, PCI-DSS, SOC2)
- Cost optimization strategies

**Code Examples Provided:**
- Python: JSONFormatter for structured logging, ErrorContext class, redaction function, Prometheus metrics middleware
- JavaScript: Logger class with beacon API, ErrorTracker with global handlers, Web Vitals collection, MetricsCollector

## Outcome

- ✅ Impact: Created production-grade observability skill establishing enterprise standards for logging, error tracking, metrics, and alerting
- 🧪 Tests: N/A (documentation artifact)
- 📁 Files: 1 comprehensive skill file (26KB, 700+ lines) covering complete observability stack
- 🔁 Next prompts: Apply logging patterns when implementing features, use error tracking for production debugging, create dashboards for monitoring
- 🧠 Reflection: Completes the 14-skill library with critical operational intelligence. Observability is essential for production systems - this skill ensures consistent, actionable monitoring across the entire stack with proper security considerations (PII redaction, security event logging).

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 13 skills)
- Next experiment (smallest change to try): Consider creating complementary Distributed-Tracing-Skill if microservices architecture is adopted, or Performance-Optimization-Skill for systematic performance improvements
