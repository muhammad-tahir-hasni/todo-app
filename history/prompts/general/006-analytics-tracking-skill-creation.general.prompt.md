---
id: 006
title: Analytics-Tracking-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "analytics", "tracking", "metrics", "kpis", "data-privacy", "gdpr", "events"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/analytics-tracking/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Analytics-Tracking-Skill (18th skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Analytics-Tracking-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to define consistent and actionable analytics and user behavior tracking.

Responsibilities:
- Define user events and interaction metrics
- Establish tracking conventions for frontend and backend
- Recommend dashboards and KPIs for monitoring
- Provide guidance for aggregating and storing analytics data
- Ensure data privacy and compliance with regulations
- Document anti-patterns in event tracking and reporting"

Requirements included:
- Event taxonomy and naming conventions
- Key metrics (acquisition, engagement, retention, product, performance, funnels)
- Frontend tracking (page views, user actions, performance)
- Backend tracking (business events, API calls)
- Analytics architecture (pipeline, storage, aggregations)
- Data privacy (GDPR, CCPA compliance, anonymization)
- Dashboards and KPIs
- Anti-patterns

## Response snapshot

Successfully created comprehensive Analytics-Tracking-Skill covering enterprise-grade analytics patterns with privacy-first approach:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions
- 11 major sections with production-ready patterns
- Explicit non-goals defining boundaries
- Extensive code examples for frontend (React) and backend (Python/FastAPI)

**Key Sections:**

1. **Core Principles**
   - Privacy-First Analytics: Anonymize IDs, no PII, respect consent, data minimization, retention limits
   - Actionable Over Abundant: Track what matters, avoid vanity metrics, clear business questions
   - Consistent Taxonomy: object_action naming, versioned events, documented properties, validated at source
   - Real-Time with Batch Fallback: Stream for dashboards, batch for analysis, redundant storage

2. **Event Taxonomy**

   **Naming Convention:** `{object}_{action}` (snake_case)
   - Examples: todo_created, todo_completed, user_signed_up, page_viewed, error_occurred

   **System Properties (Auto-tracked):**
   - event_id, event_name, event_version, timestamp, user_id (anonymized), session_id, device_id
   - platform, app_version, environment, browser, OS, device_type
   - country, region (IP-derived, anonymized), referrer, UTM parameters

   **Custom Properties (Event-specific):**
   - todo_created: todo_id, title_length (not content!), has_description, has_due_date, source
   - todo_completed: todo_id, time_to_complete_seconds, completion_method
   - user_signed_up: signup_method, referral_source, has_invited_by (boolean, not who)

   **Event Categories:**
   - Lifecycle: user_signed_up, user_onboarded, user_subscribed, user_churned
   - Core Actions: todo_created, todo_updated, todo_completed, todo_deleted
   - Engagement: session_started, page_viewed, feature_used, search_performed
   - System: error_occurred, api_request_completed, page_load_completed
   - Business: checkout_started, payment_completed, subscription_renewed

3. **Key Metrics and KPIs (6 categories)**

   a) **Acquisition Metrics:**
      - Daily/weekly/monthly sign-ups, sign-ups by source, conversion rate
      - Activation: % first todo within 24h, % completed onboarding, time to first todo

   b) **Engagement Metrics:**
      - DAU, WAU, MAU with SQL examples
      - Engagement depth: avg todos/user/day, avg session duration, % power users
      - Stickiness: DAU/MAU (target >20% good, >40% excellent)

   c) **Retention Metrics:**
      - Cohort retention: Day 1, Day 7, Day 30
      - Complete SQL query for Day 7 retention calculation
      - Retention curve analysis (target >40% D30)

   d) **Product Metrics:**
      - Todo metrics: created, completed, completion rate, avg time to complete
      - Feature adoption: % using filters, search, due dates, descriptions

   e) **Performance Metrics:**
      - Frontend: Page load time, TTI, Core Web Vitals (LCP, FID, CLS), error rate
      - Backend: API response time, error rate (5xx, 4xx), DB query time, cache hit rate

   f) **Funnel Metrics:**
      - Sign-up funnel: Landing → Form → Submit → Created
      - Activation funnel: Created → Onboarding → First Todo → 5 Todos → Daily Active
      - Conversion rate calculations (overall, per-step)

4. **Frontend Tracking**

   a) **Analytics SDK Setup:**
      - AnalyticsProvider with React Context
      - useAnalytics hook (track, identify, page)
      - AnalyticsService class with event queue, session management
      - Auto-tracking: browser, OS, device type, user agent

   b) **Usage in Components:**
      - Track user actions (todo_created with properties)
      - Track page views (usePageTracking hook)
      - Track performance (usePerformanceTracking with Core Web Vitals)

5. **Backend Tracking**

   a) **Analytics Event Handler:**
      - POST /api/analytics/events endpoint
      - Event schema validation
      - Server-side enrichment (server_timestamp, ip_address_hash)
      - Send to Kafka/Kinesis for async processing

   b) **Backend Event Tracking:**
      - AnalyticsService class with track method
      - Anonymize user IDs (SHA-256 hash)
      - Track business events (todo_created from API)

6. **Analytics Architecture**

   **Data Pipeline:**
   ```
   Frontend → API → Kafka/Kinesis → Stream Processor → Data Warehouse
                                                      ↓
   Backend Events → Kafka/Kinesis ─────────────→ Aggregations
                                                      ↓
                                               Dashboards (Metabase/Looker)
   ```

   **Components:**
   1. Event Collection (API endpoint)
   2. Message Queue (Kafka/Kinesis - buffering, reliability)
   3. Stream Processing (Flink, Spark - real-time aggregations)
   4. Data Warehouse (PostgreSQL, BigQuery, Snowflake)
   5. BI Tool (Metabase, Looker, Tableau)

   **Data Storage:**
   - Event Store (raw events): 90 days retention, JSONB data column, indexes
   - Aggregated Metrics: daily_metrics table, pre-computed, 2 years retention
   - Data Retention Policy: Raw 90 days, Daily 2 years, Monthly 5 years

7. **Dashboards and Reporting**

   **Key Dashboards:**
   - Executive: MAU/WAU/DAU, sign-ups, retention, todos/user, error rate
   - Product: Todo metrics, feature adoption, funnels, drop-off analysis
   - Technical: API response time, error rate, DB performance, cache hit, uptime
   - Growth: Sign-ups by source, conversion funnel, activation, retention cohorts, churn

   **Alerts:**
   - Critical: Error rate >5%, API p95 >1s, crash rate >1%, sign-ups drop >50%
   - Warning: D7 retention <30%, session duration drops >20%, todo creation drops >30%

8. **Data Privacy and Compliance**

   a) **GDPR Compliance:**
      - Right to Access: Export all user analytics data
      - Right to Erasure: Delete all user data within 30 days
      - Right to Portability: Machine-readable export
      - Right to Object: Opt-out capability
      - API endpoints: GET/DELETE /users/me/analytics-data

   b) **Data Minimization:**
      - DON'T track: emails, passwords, todo content, full IPs, precise geolocation
      - DO track: anonymized IDs, metadata (lengths, counts), aggregates, system properties

   c) **Consent Management:**
      - CookieBanner component (Accept/Decline)
      - analytics.setConsent(true/false)
      - localStorage consent tracking

9. **Common Anti-Patterns (10 total)**
   1. Tracking Too Much (analysis paralysis) - Start with 10-20 core events
   2. Tracking PII (privacy violation) - Use anonymized IDs and metadata only
   3. Inconsistent Event Names (todo-created, todoCreated) - Use constants
   4. Not Validating Events (malformed data) - Schema validation before sending
   5. Blocking User Experience (slow analytics) - Use sendBeacon, non-blocking
   6. No Event Deduplication (duplicate events) - Use event IDs, idempotent processing
   7. Ignoring Failed Events (lost data) - Queue locally, retry when online
   8. Mixing Analytics with Application Logic (tight coupling) - Analytics as side-effect
   9. Not Testing Analytics (broken in prod) - Test tracking in development
   10. No Retention Policy (storing forever) - Auto-delete after 90 days

**Explicit Non-Goals:**
- Machine Learning and Predictive Analytics (churn prediction, recommendations, anomaly detection)
- A/B Testing Infrastructure (experiment assignment, statistical testing, feature flags)
- Attribution Modeling (multi-touch, marketing ROI, channel attribution)
- Session Replay Tools (video recordings, heatmaps, journey visualization)
- Real-Time Personalization (dynamic content, recommendations, adaptive UI)
- Data Warehouse Optimization (query tuning, partitioning, columnar storage)
- Advanced Segmentation (RFM, behavioral cohorts, predictive segments)

**Code Examples Provided:**
- Frontend: AnalyticsProvider (React Context), AnalyticsService class, useAnalytics hook, usePageTracking, usePerformanceTracking
- Backend: POST /api/analytics/events endpoint, AnalyticsService class, event validation, Kafka integration
- Database: analytics_events schema, daily_metrics schema, retention queries (Day 7 retention), cleanup jobs
- GDPR: Export user data, delete user data endpoints
- Privacy: CookieBanner component, consent management, IP hashing, user ID anonymization

## Outcome

- ✅ Impact: Created comprehensive analytics skill establishing privacy-first tracking patterns with actionable metrics and GDPR compliance
- 🧪 Tests: N/A (documentation artifact defining analytics patterns)
- 📁 Files: 1 comprehensive skill file (40KB, 950+ lines) covering complete analytics stack
- 🔁 Next prompts: Implement event tracking, set up Kafka pipeline, create retention dashboards, ensure GDPR compliance
- 🧠 Reflection: Essential for data-driven decision-making. The emphasis on privacy-first analytics (anonymization, consent, data minimization) aligns with modern regulations (GDPR, CCPA) while providing actionable metrics. The clear event taxonomy (object_action naming) and comprehensive KPI definitions (DAU/WAU/MAU, retention cohorts, funnels) enable product teams to make informed decisions. The architecture (Kafka → Stream Processing → Data Warehouse) is scalable and industry-standard.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 17 skills)
- Next experiment (smallest change to try): Consider creating A/B-Testing-Skill if experimentation becomes critical, or ML-Analytics-Skill if predictive models are needed (churn prediction, recommendations)
