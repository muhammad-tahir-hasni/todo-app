---
id: 005
title: Notification-System-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "notifications", "real-time", "websocket", "sse", "email", "push", "messaging"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/notification-system/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Notification-System-Skill (17th skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Notification-System-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to standardize notifications, alerts, and real-time event delivery.

Responsibilities:
- Define in-app notification conventions
- Establish email and push notification patterns
- Provide guidance for real-time updates (WebSocket, SSE, or pub/sub)
- Ensure notifications are consistent and non-intrusive
- Recommend logging and monitoring for notification delivery
- Document anti-patterns (spamming, missed notifications, slow delivery)"

Requirements included:
- In-app notifications (toast, banner, badge, notification center)
- Email notifications (transactional, digest, promotional)
- Push notifications (Web Push API)
- Real-time protocols (WebSocket, SSE, Long Polling, Polling)
- User preferences and opt-out
- Delivery tracking and monitoring
- Anti-patterns (spam, synchronous sending, no tracking)

## Response snapshot

Successfully created comprehensive Notification-System-Skill covering enterprise-grade notification and real-time communication patterns:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions
- 11 major sections with production-ready patterns
- Explicit non-goals defining boundaries
- Extensive code examples for backend (Python/FastAPI) and frontend (React)

**Key Sections:**

1. **Core Principles**
   - User Control First: Opt-out capability, respect preferences, granular controls, no spam
   - Reliability Over Speed: Guarantee delivery (queues), track status, retry on failure, graceful degradation
   - Contextual and Timely: Right info at right time, actionable, time-sensitive delivery, group related
   - Non-Intrusive by Default: Appropriate urgency, auto-dismiss, respect DND, progressive disclosure

2. **Notification Types**

   a) **In-App Notifications:**
      - Toast (Transient): 3-5s auto-dismiss, top/bottom-right, success/info/warning
      - Banner (Persistent): Until dismissed, full-width top, warnings/errors/announcements
      - Badge/Count: Until read, on navigation items, unread count
      - Notification Center: 30-90 day retention, dropdown panel, read/unread tracking

   b) **Email Notifications:**
      - Transactional: Cannot opt-out (password reset, email verification, purchase)
      - Digest: Batched updates (daily/weekly), reduce email volume
      - Promotional: Must opt-out enabled, product updates, tips

   c) **Push Notifications (Web Push API):**
      - Real-Time Alerts: Immediate attention, requires permission
      - Background Sync: Offline data sync when reconnecting

3. **Notification Priorities**
   - P0 (Critical): Immediate, modal+email+push, 5 retries, account security/payment failure
   - P1 (High): 1 hour, banner+email, 3 retries, password reset/deadline approaching
   - P2 (Medium): 24 hours, toast+digest, 2 retries, todo assigned/comment
   - P3 (Low): Best effort, in-app only, 1 retry, todo completed/weekly summary

4. **Real-Time Update Strategies (4 protocols)**

   a) **WebSocket (Bidirectional)**
      - When: Chat, collaborative editing, low latency (<100ms), high-frequency
      - Architecture: Client ↔ WebSocket Server ↔ Redis Pub/Sub ↔ Backend
      - Backend: FastAPI WebSocket endpoint with Redis pub/sub
      - Frontend: useWebSocket hook with reconnection logic

   b) **Server-Sent Events (SSE) - RECOMMENDED for Todo App**
      - When: Server-to-client only, simple implementation, auto-reconnection
      - Architecture: Client → SSE endpoint (EventSource) → Redis Pub/Sub
      - Backend: FastAPI with sse-starlette, EventSourceResponse
      - Frontend: useSSE hook with EventSource API

   c) **Long Polling (Fallback)**
      - When: WebSocket/SSE not supported, proxy/firewall restrictions
      - Backend: 30s timeout endpoint, check for new notifications
      - Frontend: Recursive polling with error recovery

   d) **Polling (Simple Fallback)**
      - When: Simple implementation, infrequent updates (<1/min), can tolerate delay (30-60s)
      - Frontend: setInterval every 30 seconds

   **Protocol Comparison:**
   - WebSocket: Very low latency (<50ms), medium server load, 95%+ support, high complexity
   - SSE: Low latency (<100ms), low server load, 90%+ support, medium complexity, **RECOMMENDED**
   - Long Polling: Medium latency (1-2s), high server load, 100% support, fallback only
   - Polling: High latency (30-60s), medium server load, 100% support, low priority updates

5. **Backend Architecture**

   a) **Notification Service:**
      - NotificationService class with create_notification method
      - Priority enum (P0-P3), Channel enum (in_app, email, push)
      - Check user preferences before sending
      - Dispatch to channels: in_app (Redis pub/sub), email (Celery queue), push (Celery queue)

   b) **Message Queue (Celery + Redis):**
      - send_email_notification task with max_retries=3, exponential backoff
      - send_push_notification task with max_retries=5
      - Priority queue based on notification priority

   c) **Delivery Tracking:**
      - Database schema: in_app_delivered_at, email_delivered_at, push_delivered_at
      - Track read state: read_at timestamp
      - mark_notification_delivered function per channel

6. **Frontend Integration**

   a) **Notification Center Component:**
      - Bell icon with unread badge count
      - Dropdown with notification list
      - Mark as read, mark all as read, delete actions
      - NotificationItem component with timestamp formatting

   b) **Toast Notifications:**
      - useToast hook with ToastContext
      - Methods: success, error, warning, info
      - Auto-dismiss for success/info, persist for errors

7. **Email Notifications**

   a) **Email Templates:**
      - HTML template with responsive design (600px width)
      - Header, content area, CTA button, footer with unsubscribe
      - Template variables: {{ assigned_by }}, {{ todo_title }}, {{ todo_url }}

   b) **Email Deliverability:**
      - SPF, DKIM, DMARC authentication
      - Dedicated IP for high volume, warm-up schedule
      - Unsubscribe link (required by law)
      - Monitor: bounce rate (<5%), complaint rate (<0.1%)
      - Use reputable ESP (SendGrid, Mailgun, AWS SES)
      - EmailService class with tracking (click, open)

8. **User Preferences**
   - Database schema: NotificationPreference model
   - Global controls: all_notifications_enabled, email_enabled, push_enabled
   - Per-type controls: todo_assigned_enabled, comment_added_enabled, etc.
   - Digest preferences: daily_digest_enabled, weekly_digest_enabled
   - Quiet hours: quiet_hours_enabled, start time, end time
   - API endpoints: GET/PUT /users/me/notification-preferences

9. **Monitoring and Reliability**

   a) **Delivery Metrics:**
      - Delivery Rate (% success), Delivery Time (p95/p99), Read Rate (% read)
      - Channel Health (success per channel), Queue Depth (pending count)
      - Prometheus metrics: notifications_created, notifications_delivered, delivery_duration, queue_depth

   b) **Retry Logic:**
      - Exponential backoff: 2s, 4s, 8s, 16s, 32s
      - Max retries based on priority (3-5)
      - Distinguish temporary vs permanent errors
      - Don't retry permanent failures (invalid email, etc.)

10. **Common Anti-Patterns (10 total)**
    1. Notification Spam (send too many) - Batch related notifications
    2. Synchronous Notification Sending (blocks API) - Use message queues
    3. No Delivery Tracking (can't tell if delivered) - Track delivery status
    4. Ignoring User Preferences (send after opt-out) - Always check preferences
    5. No Retry Logic (lost on failure) - Exponential backoff retry
    6. Missing Unsubscribe Links (legal requirement) - Include in all marketing emails
    7. Not Handling Offline Users (real-time lost) - Store in database, fetch on reconnect
    8. Poor Error Messages ("Error occurred") - Specific, actionable messages
    9. No Rate Limiting (thousands at once) - Limit per user per hour
    10. Not Testing Notification Delivery (broken in prod) - Monitor metrics, set up alerts

**Explicit Non-Goals:**
- SMS Notifications (Twilio, SNS, regulations, 2FA SMS)
- Mobile Push Notifications (APNs, FCM, device tokens - only Web Push covered)
- Real-Time Collaboration Features (OT, CRDTs, collaborative editing)
- Notification Analytics (CTR, A/B testing, engagement scoring)
- Advanced Email Features (template builders, campaign management, automation)
- Chat/Messaging Systems (in-app chat, group messaging, message search)
- Third-Party Integrations (Slack, Teams, webhooks)

**Code Examples Provided:**
- Backend: FastAPI WebSocket endpoint with Redis pub/sub, SSE with EventSourceResponse, NotificationService class, Celery tasks for email/push
- Frontend: useWebSocket hook, useSSE hook, NotificationCenter component, useToast hook
- Email: HTML template (responsive), EmailService with SendGrid
- User Preferences: Database schema, API endpoints
- Monitoring: Prometheus metrics, retry logic with exponential backoff

## Outcome

- ✅ Impact: Created comprehensive notification system skill establishing enterprise-grade patterns for multi-channel notifications and real-time updates
- 🧪 Tests: N/A (documentation artifact defining notification patterns)
- 📁 Files: 1 comprehensive skill file (47KB, 1100+ lines) covering complete notification stack
- 🔁 Next prompts: Implement SSE for real-time updates, set up notification preferences, integrate Celery for async email delivery
- 🧠 Reflection: Critical addition for user engagement and system responsiveness. The recommendation of SSE over WebSocket for the Todo App is pragmatic - SSE is simpler, built on HTTP, has automatic reconnection, and is sufficient for unidirectional server-to-client updates. The emphasis on user control (preferences, opt-out, quiet hours) and reliability (queues, retry logic, delivery tracking) aligns with production-grade requirements.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 16 skills)
- Next experiment (smallest change to try): Consider creating SMS-Skill if SMS notifications become critical, or Real-Time-Collaboration-Skill if Todo App evolves to support collaborative editing
