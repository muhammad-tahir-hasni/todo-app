---
name: notification-system
description: Use this skill when implementing notification features (in-app, email, push), setting up real-time updates (WebSocket, SSE), or improving notification reliability and user experience. Apply when multiple services need to send notifications, when integrating notification preferences, or when ensuring consistent notification delivery across channels.
---

# Notification System Skill

## Purpose

Establish production-grade notification and real-time communication patterns that enable reliable, timely, and user-controlled delivery of updates across multiple channels (in-app, email, push) while maintaining system performance and user experience.

---

## Core Principles

### 1. User Control First
- **Users must be able to opt-out** of any non-critical notifications
- **Respect notification preferences** across all channels
- **Provide granular controls** (per-feature, per-channel)
- **Never spam users** - batch related notifications when appropriate

### 2. Reliability Over Speed
- **Guarantee delivery** for critical notifications (use queues)
- **Track delivery status** and retry on failure
- **Graceful degradation** if real-time fails, fall back to polling
- **Store notifications** for later retrieval if user is offline

### 3. Contextual and Timely
- **Right information at the right time** - avoid notification fatigue
- **Actionable notifications** - include links, CTAs, or context
- **Time-sensitive delivery** - use appropriate channels for urgency
- **Group related notifications** to reduce noise

### 4. Non-Intrusive by Default
- **Use appropriate urgency levels** (toast for info, banner for warning, modal for critical)
- **Auto-dismiss transient notifications** (3-5 seconds for success, persist for errors)
- **Respect Do Not Disturb** and working hours when possible
- **Progressive disclosure** - summary first, details on demand

---

## Notification Types

### 1. In-App Notifications

**Toast (Transient)**
- **Purpose:** Temporary feedback for user actions
- **Duration:** 3-5 seconds (auto-dismiss)
- **Position:** Top-right or bottom-right
- **Use Cases:** Success confirmations, info messages, warnings
- **Examples:** "Todo created successfully", "Changes saved"

**Banner (Persistent)**
- **Purpose:** Important information requiring acknowledgment
- **Duration:** Until dismissed by user
- **Position:** Top of page (full-width)
- **Use Cases:** Warnings, errors, system announcements
- **Examples:** "Your session will expire in 5 minutes", "Scheduled maintenance tonight"

**Badge/Count**
- **Purpose:** Indicate unread items or pending actions
- **Duration:** Until items are read/resolved
- **Position:** On navigation items, icons
- **Use Cases:** Unread notifications, pending approvals
- **Examples:** Notification bell with count "5"

**Notification Center**
- **Purpose:** Persistent history of all notifications
- **Duration:** Configurable retention (30-90 days)
- **Position:** Dropdown panel or dedicated page
- **Use Cases:** All notifications, read/unread tracking
- **Examples:** "John assigned you to 'Deploy v2.0'"

### 2. Email Notifications

**Transactional Emails**
- **Purpose:** Critical account or action confirmations
- **Opt-out:** Cannot opt-out (required by law/security)
- **Examples:** Password reset, email verification, purchase confirmation

**Digest Emails**
- **Purpose:** Batched updates to reduce email volume
- **Frequency:** Daily, weekly, or configurable
- **Examples:** "Your weekly todo summary", "5 todos completed this week"

**Promotional/Marketing**
- **Purpose:** Product updates, tips, announcements
- **Opt-out:** Must be opt-out enabled
- **Examples:** "New features in Todo App", "Tips for productivity"

### 3. Push Notifications (Web Push API)

**Real-Time Alerts**
- **Purpose:** Immediate attention for time-sensitive events
- **Permission:** Requires user permission
- **Examples:** "Todo deadline in 1 hour", "New comment on your todo"

**Background Sync**
- **Purpose:** Sync data when online after offline period
- **Permission:** Requires user permission
- **Examples:** "5 todos synced from offline edits"

---

## Notification Priorities

### Priority Matrix

| Priority | Urgency | Channels | Retry | Examples |
|----------|---------|----------|-------|----------|
| **P0 - Critical** | Immediate | In-app (modal) + Email + Push | 5 times, exponential backoff | Account security alert, payment failure, data loss |
| **P1 - High** | Within 1 hour | In-app (banner) + Email | 3 times | Password reset requested, todo deadline approaching |
| **P2 - Medium** | Within 24 hours | In-app (toast) + Digest email | 2 times | Todo assigned to you, comment on your todo |
| **P3 - Low** | Best effort | In-app only (notification center) | 1 time | Todo completed, new follower, weekly summary |

---

## Real-Time Update Strategies

### 1. WebSocket (Recommended for Bidirectional)

**When to Use:**
- Need bidirectional communication (chat, collaborative editing)
- Low-latency requirements (< 100ms)
- High-frequency updates (multiple per second)

**Architecture:**
```
Client (React) ←→ WebSocket Server ←→ Redis Pub/Sub ←→ Backend Services
```

**Backend (Python/FastAPI):**
```python
# main.py
from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from typing import Dict, Set
import json
import redis

app = FastAPI()

# Redis for pub/sub across multiple WebSocket server instances
redis_client = redis.Redis(host='localhost', port=6379, decode_responses=True)
pubsub = redis_client.pubsub()

# Active connections per user
connections: Dict[int, Set[WebSocket]] = {}

@app.websocket("/ws/{user_id}")
async def websocket_endpoint(websocket: WebSocket, user_id: int):
    await websocket.accept()

    # Register connection
    if user_id not in connections:
        connections[user_id] = set()
    connections[user_id].add(websocket)

    # Subscribe to user's Redis channel
    channel_name = f"user:{user_id}:notifications"

    try:
        while True:
            # Listen for messages from Redis
            message = pubsub.get_message(ignore_subscribe_messages=True)
            if message and message['type'] == 'message':
                notification = json.loads(message['data'])
                await websocket.send_json(notification)

    except WebSocketDisconnect:
        # Unregister connection
        connections[user_id].remove(websocket)
        if not connections[user_id]:
            del connections[user_id]

# Publishing notifications (from any backend service)
def publish_notification(user_id: int, notification: dict):
    """Publish notification to user's Redis channel"""
    channel_name = f"user:{user_id}:notifications"
    redis_client.publish(channel_name, json.dumps(notification))

# Example usage
@app.post("/todos")
async def create_todo(todo_data: dict, current_user: User):
    # Create todo...
    todo = create_todo_in_db(todo_data)

    # Notify user via WebSocket
    publish_notification(current_user.id, {
        "type": "todo_created",
        "data": {
            "id": todo.id,
            "title": todo.title,
        },
        "timestamp": datetime.utcnow().isoformat(),
    })

    return todo
```

**Frontend (React):**
```javascript
// hooks/useWebSocket.js
import { useEffect, useRef, useState } from 'react';

export function useWebSocket(userId) {
  const [notifications, setNotifications] = useState([]);
  const [isConnected, setIsConnected] = useState(false);
  const wsRef = useRef(null);

  useEffect(() => {
    if (!userId) return;

    const ws = new WebSocket(`ws://localhost:8000/ws/${userId}`);

    ws.onopen = () => {
      console.log('WebSocket connected');
      setIsConnected(true);
    };

    ws.onmessage = (event) => {
      const notification = JSON.parse(event.data);
      setNotifications((prev) => [notification, ...prev]);

      // Show toast notification
      showToast(notification);
    };

    ws.onerror = (error) => {
      console.error('WebSocket error:', error);
    };

    ws.onclose = () => {
      console.log('WebSocket disconnected');
      setIsConnected(false);

      // Reconnect after 3 seconds
      setTimeout(() => {
        console.log('Attempting to reconnect...');
      }, 3000);
    };

    wsRef.current = ws;

    return () => {
      ws.close();
    };
  }, [userId]);

  return { notifications, isConnected };
}

function showToast(notification) {
  // Use your toast library
  toast.info(notification.data.title);
}
```

### 2. Server-Sent Events (SSE) (Recommended for Unidirectional)

**When to Use:**
- Only need server-to-client updates (no client-to-server messages)
- Simple implementation, built on HTTP
- Automatic reconnection
- Lower resource usage than WebSocket

**Backend (Python/FastAPI):**
```python
from fastapi import FastAPI
from fastapi.responses import StreamingResponse
from sse_starlette.sse import EventSourceResponse
import asyncio
import json

@app.get("/notifications/stream/{user_id}")
async def notification_stream(user_id: int):
    async def event_generator():
        # Subscribe to user's Redis channel
        channel_name = f"user:{user_id}:notifications"
        pubsub = redis_client.pubsub()
        pubsub.subscribe(channel_name)

        try:
            while True:
                message = pubsub.get_message(ignore_subscribe_messages=True)
                if message and message['type'] == 'message':
                    notification = json.loads(message['data'])
                    yield {
                        "event": notification.get("type", "notification"),
                        "data": json.dumps(notification),
                    }

                await asyncio.sleep(0.1)  # Small delay to prevent CPU spin

        except asyncio.CancelledError:
            pubsub.unsubscribe(channel_name)
            pubsub.close()

    return EventSourceResponse(event_generator())
```

**Frontend (React):**
```javascript
// hooks/useSSE.js
import { useEffect, useState } from 'react';

export function useSSE(userId) {
  const [notifications, setNotifications] = useState([]);
  const [isConnected, setIsConnected] = useState(false);

  useEffect(() => {
    if (!userId) return;

    const eventSource = new EventSource(
      `http://localhost:8000/notifications/stream/${userId}`
    );

    eventSource.onopen = () => {
      console.log('SSE connected');
      setIsConnected(true);
    };

    eventSource.onmessage = (event) => {
      const notification = JSON.parse(event.data);
      setNotifications((prev) => [notification, ...prev]);
      showToast(notification);
    };

    eventSource.onerror = (error) => {
      console.error('SSE error:', error);
      setIsConnected(false);
      eventSource.close();
    };

    return () => {
      eventSource.close();
    };
  }, [userId]);

  return { notifications, isConnected };
}
```

### 3. Long Polling (Fallback)

**When to Use:**
- WebSocket/SSE not supported
- Behind corporate proxy/firewall
- Minimal infrastructure changes

**Backend:**
```python
@app.get("/notifications/poll/{user_id}")
async def poll_notifications(user_id: int, last_id: int = 0):
    """Long polling endpoint with 30s timeout"""
    timeout = 30
    start_time = time.time()

    while time.time() - start_time < timeout:
        # Check for new notifications
        notifications = get_notifications_since(user_id, last_id)
        if notifications:
            return {"notifications": notifications}

        # Wait 1 second before checking again
        await asyncio.sleep(1)

    # Timeout - return empty
    return {"notifications": []}
```

**Frontend:**
```javascript
// Recursive long polling
async function startPolling(userId, lastId = 0) {
  try {
    const response = await fetch(
      `/notifications/poll/${userId}?last_id=${lastId}`
    );
    const { notifications } = await response.json();

    if (notifications.length > 0) {
      // Process notifications
      notifications.forEach(showToast);

      // Update last_id
      lastId = notifications[notifications.length - 1].id;
    }

    // Continue polling
    startPolling(userId, lastId);
  } catch (error) {
    console.error('Polling error:', error);
    // Retry after 5 seconds
    setTimeout(() => startPolling(userId, lastId), 5000);
  }
}
```

### 4. Polling (Simple Fallback)

**When to Use:**
- Simple implementation, no special infrastructure
- Infrequent updates (< 1 per minute)
- Can tolerate delay (30-60 seconds)

**Frontend:**
```javascript
// Simple polling every 30 seconds
useEffect(() => {
  const interval = setInterval(async () => {
    const notifications = await api.getNotifications();
    setNotifications(notifications);
  }, 30000); // 30 seconds

  return () => clearInterval(interval);
}, []);
```

**Comparison:**

| Protocol | Latency | Server Load | Client Support | Complexity | Recommended |
|----------|---------|-------------|----------------|------------|-------------|
| WebSocket | Very Low (< 50ms) | Medium | 95%+ | High | Bidirectional, real-time |
| SSE | Low (< 100ms) | Low | 90%+ | Medium | **Todo App (✓)** |
| Long Polling | Medium (1-2s) | High | 100% | Medium | Fallback only |
| Polling | High (30-60s) | Medium | 100% | Low | Low-priority updates |

**Recommendation for Todo App: Server-Sent Events (SSE)**
- Simpler than WebSocket
- Automatic reconnection
- Built on HTTP (easier deployment)
- Sufficient for one-way notifications

---

## Backend Architecture

### 1. Notification Service

**Structure:**
```
API Layer → Notification Service → Message Queue → Workers → Delivery Channels
```

**Notification Service (Python):**
```python
# services/notification_service.py
from enum import Enum
from typing import List, Optional
from datetime import datetime
import json

class NotificationType(str, Enum):
    TODO_CREATED = "todo_created"
    TODO_ASSIGNED = "todo_assigned"
    TODO_COMPLETED = "todo_completed"
    TODO_DEADLINE_APPROACHING = "todo_deadline_approaching"
    COMMENT_ADDED = "comment_added"

class NotificationPriority(str, Enum):
    CRITICAL = "P0"
    HIGH = "P1"
    MEDIUM = "P2"
    LOW = "P3"

class NotificationChannel(str, Enum):
    IN_APP = "in_app"
    EMAIL = "email"
    PUSH = "push"

class NotificationService:
    def __init__(self, db_session, redis_client, celery_app):
        self.db = db_session
        self.redis = redis_client
        self.celery = celery_app

    def create_notification(
        self,
        user_id: int,
        notification_type: NotificationType,
        priority: NotificationPriority,
        channels: List[NotificationChannel],
        data: dict,
    ):
        """Create and dispatch notification"""

        # 1. Check user preferences
        user_prefs = self.get_user_preferences(user_id)
        if not user_prefs.is_enabled(notification_type):
            return None  # User opted out

        # 2. Filter channels based on preferences
        allowed_channels = [
            ch for ch in channels if user_prefs.is_channel_enabled(ch)
        ]

        # 3. Create notification record
        notification = Notification(
            user_id=user_id,
            type=notification_type,
            priority=priority,
            data=data,
            created_at=datetime.utcnow(),
        )
        self.db.add(notification)
        self.db.commit()

        # 4. Dispatch to channels
        for channel in allowed_channels:
            if channel == NotificationChannel.IN_APP:
                self._send_in_app(notification)
            elif channel == NotificationChannel.EMAIL:
                self._send_email(notification)
            elif channel == NotificationChannel.PUSH:
                self._send_push(notification)

        return notification

    def _send_in_app(self, notification):
        """Send in-app notification via WebSocket/SSE"""
        # Publish to Redis for real-time delivery
        self.redis.publish(
            f"user:{notification.user_id}:notifications",
            json.dumps({
                "id": notification.id,
                "type": notification.type,
                "data": notification.data,
                "timestamp": notification.created_at.isoformat(),
            })
        )

    def _send_email(self, notification):
        """Queue email for async delivery"""
        # Use Celery for async email sending
        self.celery.send_task(
            'tasks.send_email_notification',
            args=[notification.id],
            priority=self._get_celery_priority(notification.priority),
        )

    def _send_push(self, notification):
        """Queue push notification for async delivery"""
        self.celery.send_task(
            'tasks.send_push_notification',
            args=[notification.id],
        )

    def _get_celery_priority(self, priority: NotificationPriority) -> int:
        return {
            NotificationPriority.CRITICAL: 9,
            NotificationPriority.HIGH: 7,
            NotificationPriority.MEDIUM: 5,
            NotificationPriority.LOW: 3,
        }[priority]

# Usage in API endpoints
@app.post("/todos/{todo_id}/assign")
async def assign_todo(todo_id: int, assignee_id: int):
    # Assign todo...

    # Send notification
    notification_service.create_notification(
        user_id=assignee_id,
        notification_type=NotificationType.TODO_ASSIGNED,
        priority=NotificationPriority.MEDIUM,
        channels=[
            NotificationChannel.IN_APP,
            NotificationChannel.EMAIL,
        ],
        data={
            "todo_id": todo_id,
            "todo_title": todo.title,
            "assigned_by": current_user.username,
        },
    )
```

### 2. Message Queue (Celery + Redis)

**Celery Tasks:**
```python
# tasks/notification_tasks.py
from celery import Celery
from services.email_service import EmailService
from services.push_service import PushService

celery_app = Celery('notifications', broker='redis://localhost:6379/0')

@celery_app.task(bind=True, max_retries=3)
def send_email_notification(self, notification_id: int):
    """Send email notification with retry logic"""
    try:
        notification = get_notification_by_id(notification_id)
        email_service = EmailService()

        # Render email template
        html_content = render_email_template(
            template=f"{notification.type}.html",
            context=notification.data,
        )

        # Send email
        email_service.send(
            to=notification.user.email,
            subject=get_email_subject(notification.type),
            html=html_content,
        )

        # Mark as delivered
        mark_notification_delivered(notification_id, 'email')

    except Exception as exc:
        # Retry with exponential backoff
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)

@celery_app.task(bind=True, max_retries=5)
def send_push_notification(self, notification_id: int):
    """Send push notification with retry logic"""
    try:
        notification = get_notification_by_id(notification_id)
        push_service = PushService()

        # Send push notification
        push_service.send(
            user_id=notification.user_id,
            title=get_push_title(notification.type),
            body=get_push_body(notification.type, notification.data),
            data=notification.data,
        )

        # Mark as delivered
        mark_notification_delivered(notification_id, 'push')

    except Exception as exc:
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)
```

### 3. Delivery Tracking

**Database Schema:**
```python
# models/notification.py
class Notification(Base):
    __tablename__ = 'notifications'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    type = Column(String(50), nullable=False)
    priority = Column(String(10), nullable=False)
    data = Column(JSON, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    read_at = Column(DateTime, nullable=True)

    # Delivery tracking
    in_app_delivered_at = Column(DateTime, nullable=True)
    email_delivered_at = Column(DateTime, nullable=True)
    push_delivered_at = Column(DateTime, nullable=True)

    # Relationships
    user = relationship('User', back_populates='notifications')

def mark_notification_delivered(notification_id: int, channel: str):
    """Mark notification as delivered on specific channel"""
    notification = db.query(Notification).get(notification_id)
    if channel == 'in_app':
        notification.in_app_delivered_at = datetime.utcnow()
    elif channel == 'email':
        notification.email_delivered_at = datetime.utcnow()
    elif channel == 'push':
        notification.push_delivered_at = datetime.utcnow()
    db.commit()
```

---

## Frontend Integration

### 1. Notification Center Component

**React Component:**
```javascript
// components/NotificationCenter.jsx
import { useState } from 'react';
import { useNotifications } from '@/hooks/useNotifications';
import { Bell, Check, Trash2 } from 'lucide-react';

export function NotificationCenter() {
  const [isOpen, setIsOpen] = useState(false);
  const {
    notifications,
    unreadCount,
    markAsRead,
    markAllAsRead,
    deleteNotification,
  } = useNotifications();

  return (
    <div className="notification-center">
      {/* Bell icon with badge */}
      <button onClick={() => setIsOpen(!isOpen)} className="relative">
        <Bell size={24} />
        {unreadCount > 0 && (
          <span className="absolute -top-1 -right-1 bg-red-500 text-white text-xs rounded-full w-5 h-5 flex items-center justify-center">
            {unreadCount > 9 ? '9+' : unreadCount}
          </span>
        )}
      </button>

      {/* Notification dropdown */}
      {isOpen && (
        <div className="absolute right-0 mt-2 w-96 bg-white shadow-lg rounded-lg">
          <div className="p-4 border-b flex justify-between items-center">
            <h3 className="font-semibold">Notifications</h3>
            {unreadCount > 0 && (
              <button
                onClick={markAllAsRead}
                className="text-sm text-blue-600"
              >
                Mark all as read
              </button>
            )}
          </div>

          <div className="max-h-96 overflow-y-auto">
            {notifications.length === 0 ? (
              <div className="p-8 text-center text-gray-500">
                No notifications
              </div>
            ) : (
              notifications.map((notification) => (
                <NotificationItem
                  key={notification.id}
                  notification={notification}
                  onMarkAsRead={markAsRead}
                  onDelete={deleteNotification}
                />
              ))
            )}
          </div>
        </div>
      )}
    </div>
  );
}

function NotificationItem({ notification, onMarkAsRead, onDelete }) {
  const isUnread = !notification.read_at;

  return (
    <div
      className={`p-4 border-b hover:bg-gray-50 ${
        isUnread ? 'bg-blue-50' : ''
      }`}
    >
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <h4 className="font-medium">{notification.data.title}</h4>
          <p className="text-sm text-gray-600 mt-1">
            {notification.data.message}
          </p>
          <span className="text-xs text-gray-400 mt-2 block">
            {formatTimeAgo(notification.created_at)}
          </span>
        </div>

        <div className="flex gap-2 ml-4">
          {isUnread && (
            <button
              onClick={() => onMarkAsRead(notification.id)}
              className="text-blue-600 hover:text-blue-800"
              title="Mark as read"
            >
              <Check size={16} />
            </button>
          )}
          <button
            onClick={() => onDelete(notification.id)}
            className="text-red-600 hover:text-red-800"
            title="Delete"
          >
            <Trash2 size={16} />
          </button>
        </div>
      </div>
    </div>
  );
}
```

### 2. Toast Notifications

**React Hook:**
```javascript
// hooks/useToast.js
import { useContext } from 'react';
import { ToastContext } from '@/contexts/ToastContext';

export function useToast() {
  const context = useContext(ToastContext);

  return {
    success: (message, options) =>
      context.addToast({ type: 'success', message, ...options }),

    error: (message, options) =>
      context.addToast({ type: 'error', message, ...options }),

    warning: (message, options) =>
      context.addToast({ type: 'warning', message, ...options }),

    info: (message, options) =>
      context.addToast({ type: 'info', message, ...options }),
  };
}

// Usage
const toast = useToast();

toast.success('Todo created successfully');
toast.error('Failed to delete todo');
toast.warning('Todo deadline approaching');
toast.info('Syncing todos...');
```

---

## Email Notifications

### 1. Email Templates

**Transactional Email (HTML):**
```html
<!DOCTYPE html>
<html>
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Todo Assigned</title>
</head>
<body style="margin: 0; padding: 0; font-family: Arial, sans-serif; background-color: #f4f4f4;">
  <table width="100%" cellpadding="0" cellspacing="0">
    <tr>
      <td align="center" style="padding: 40px 0;">
        <table width="600" cellpadding="0" cellspacing="0" style="background-color: #ffffff; border-radius: 8px;">
          <!-- Header -->
          <tr>
            <td style="padding: 40px 40px 20px;">
              <h1 style="margin: 0; color: #333; font-size: 24px;">
                You've been assigned a new todo
              </h1>
            </td>
          </tr>

          <!-- Content -->
          <tr>
            <td style="padding: 0 40px 20px;">
              <p style="margin: 0 0 20px; color: #666; line-height: 1.6;">
                {{ assigned_by }} assigned you to:
              </p>

              <div style="background-color: #f8f9fa; padding: 20px; border-radius: 4px; border-left: 4px solid #007bff;">
                <h2 style="margin: 0 0 10px; color: #333; font-size: 18px;">
                  {{ todo_title }}
                </h2>
                {% if todo_description %}
                <p style="margin: 0; color: #666;">
                  {{ todo_description }}
                </p>
                {% endif %}
              </div>
            </td>
          </tr>

          <!-- CTA Button -->
          <tr>
            <td style="padding: 0 40px 40px;">
              <a href="{{ todo_url }}" style="display: inline-block; padding: 12px 32px; background-color: #007bff; color: #ffffff; text-decoration: none; border-radius: 4px; font-weight: 600;">
                View Todo
              </a>
            </td>
          </tr>

          <!-- Footer -->
          <tr>
            <td style="padding: 20px 40px; border-top: 1px solid #eee;">
              <p style="margin: 0; color: #999; font-size: 12px;">
                You're receiving this email because you're a member of Todo App.
                <a href="{{ preferences_url }}" style="color: #007bff;">
                  Manage your notification preferences
                </a>
              </p>
            </td>
          </tr>
        </table>
      </td>
    </tr>
  </table>
</body>
</html>
```

### 2. Email Deliverability

**Best Practices:**
- **SPF, DKIM, DMARC** - Configure email authentication
- **Dedicated IP** for high-volume senders
- **Warm-up schedule** for new IPs
- **Unsubscribe link** in every email (required by law)
- **Monitor bounce rates** (< 5%), complaint rates (< 0.1%)
- **Use reputable ESP** (SendGrid, Mailgun, AWS SES)

**Email Service (Python):**
```python
# services/email_service.py
import sendgrid
from sendgrid.helpers.mail import Mail

class EmailService:
    def __init__(self):
        self.sg = sendgrid.SendGridAPIClient(api_key=os.environ['SENDGRID_API_KEY'])

    def send(self, to: str, subject: str, html: str, track_opens: bool = True):
        """Send email with tracking"""
        message = Mail(
            from_email='notifications@todoapp.com',
            to_emails=to,
            subject=subject,
            html_content=html,
        )

        # Enable tracking
        message.tracking_settings = {
            "click_tracking": {"enable": True},
            "open_tracking": {"enable": track_opens},
        }

        # Send
        response = self.sg.send(message)

        # Log delivery
        logger.info(f"Email sent to {to}", extra={
            'status_code': response.status_code,
            'message_id': response.headers.get('X-Message-Id'),
        })

        return response
```

---

## User Preferences

### 1. Preference Management

**Database Schema:**
```python
class NotificationPreference(Base):
    __tablename__ = 'notification_preferences'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), unique=True)

    # Global controls
    all_notifications_enabled = Column(Boolean, default=True)
    email_enabled = Column(Boolean, default=True)
    push_enabled = Column(Boolean, default=False)

    # Per-notification-type controls
    todo_assigned_enabled = Column(Boolean, default=True)
    todo_completed_enabled = Column(Boolean, default=True)
    comment_added_enabled = Column(Boolean, default=True)
    deadline_reminder_enabled = Column(Boolean, default=True)

    # Digest preferences
    daily_digest_enabled = Column(Boolean, default=False)
    weekly_digest_enabled = Column(Boolean, default=True)

    # Quiet hours
    quiet_hours_enabled = Column(Boolean, default=False)
    quiet_hours_start = Column(Time, nullable=True)  # e.g., 22:00
    quiet_hours_end = Column(Time, nullable=True)    # e.g., 08:00
```

**API Endpoints:**
```python
@app.get("/users/me/notification-preferences")
async def get_preferences(current_user: User):
    """Get user's notification preferences"""
    prefs = db.query(NotificationPreference).filter_by(
        user_id=current_user.id
    ).first()

    if not prefs:
        # Create default preferences
        prefs = NotificationPreference(user_id=current_user.id)
        db.add(prefs)
        db.commit()

    return prefs

@app.put("/users/me/notification-preferences")
async def update_preferences(
    preferences: NotificationPreferenceUpdate,
    current_user: User
):
    """Update user's notification preferences"""
    prefs = db.query(NotificationPreference).filter_by(
        user_id=current_user.id
    ).first()

    for key, value in preferences.dict(exclude_unset=True).items():
        setattr(prefs, key, value)

    db.commit()
    return prefs
```

---

## Monitoring and Reliability

### 1. Delivery Metrics

**Key Metrics:**
- **Delivery Rate:** % of notifications successfully delivered
- **Delivery Time:** p95/p99 time from creation to delivery
- **Read Rate:** % of delivered notifications that are read
- **Channel Health:** Success rate per channel (in-app, email, push)
- **Queue Depth:** Number of pending notifications

**Monitoring (Prometheus):**
```python
from prometheus_client import Counter, Histogram, Gauge

# Metrics
notifications_created = Counter(
    'notifications_created_total',
    'Total notifications created',
    ['type', 'priority']
)

notifications_delivered = Counter(
    'notifications_delivered_total',
    'Total notifications delivered',
    ['type', 'channel', 'status']  # status: success/failure
)

notification_delivery_duration = Histogram(
    'notification_delivery_duration_seconds',
    'Time to deliver notification',
    ['channel']
)

notification_queue_depth = Gauge(
    'notification_queue_depth',
    'Number of pending notifications in queue'
)
```

### 2. Retry Logic

**Exponential Backoff:**
```python
@celery_app.task(bind=True, max_retries=5)
def send_email_notification(self, notification_id: int):
    try:
        # Attempt to send email
        send_email(notification_id)

    except TemporaryError as exc:
        # Retry with exponential backoff: 2s, 4s, 8s, 16s, 32s
        raise self.retry(
            exc=exc,
            countdown=2 ** self.request.retries,
            max_retries=5
        )

    except PermanentError:
        # Don't retry for permanent failures (invalid email, etc.)
        logger.error(f"Permanent failure for notification {notification_id}")
        mark_notification_failed(notification_id)
```

---

## Common Anti-Patterns

### 1. **Notification Spam**
**Problem:** Sending too many notifications, causing user fatigue
**Solution:** Batch related notifications, respect user preferences, use digest emails
```python
# BAD: Send notification for every todo completion
for todo in completed_todos:
    send_notification(user, f"Todo '{todo.title}' completed")

# GOOD: Batch into single notification
if len(completed_todos) > 0:
    send_notification(user, f"{len(completed_todos)} todos completed today")
```

### 2. **Synchronous Notification Sending**
**Problem:** Blocking API requests while sending notifications
**Solution:** Use message queues for async processing
```python
# BAD: Synchronous email sending
@app.post("/todos")
def create_todo(todo_data):
    todo = create_todo_in_db(todo_data)
    send_email(todo.user.email, "Todo created")  # Blocks request!
    return todo

# GOOD: Async via queue
@app.post("/todos")
def create_todo(todo_data):
    todo = create_todo_in_db(todo_data)
    celery.send_task('send_email', args=[todo.id])  # Non-blocking
    return todo
```

### 3. **No Delivery Tracking**
**Problem:** Can't tell if notifications were delivered or read
**Solution:** Track delivery status and read state
```python
# Track delivery
mark_notification_delivered(notification_id, channel='email')

# Track read state
@app.post("/notifications/{notification_id}/read")
def mark_as_read(notification_id: int):
    notification = get_notification(notification_id)
    notification.read_at = datetime.utcnow()
    db.commit()
```

### 4. **Ignoring User Preferences**
**Problem:** Sending notifications user opted out of
**Solution:** Check preferences before sending
```python
# ALWAYS check preferences
if user_prefs.is_notification_enabled('todo_assigned'):
    send_notification(...)
```

### 5. **No Retry Logic**
**Problem:** Notifications lost on temporary failures
**Solution:** Implement retry with exponential backoff
```python
# Use Celery retry mechanism
@celery_app.task(bind=True, max_retries=3)
def send_push(self, notification_id):
    try:
        push_service.send(notification_id)
    except TemporaryError as exc:
        raise self.retry(exc=exc, countdown=2 ** self.request.retries)
```

### 6. **Missing Unsubscribe Links**
**Problem:** Legal requirement for marketing emails
**Solution:** Include unsubscribe link in every non-transactional email
```html
<a href="{{ unsubscribe_url }}">Unsubscribe from these emails</a>
```

### 7. **Not Handling Offline Users**
**Problem:** Real-time notifications lost if user is offline
**Solution:** Store notifications in database, fetch on reconnect
```python
# Store all notifications
save_to_database(notification)

# Send via WebSocket if online
if is_user_online(user_id):
    send_via_websocket(notification)
```

### 8. **Poor Error Messages in Notifications**
**Problem:** Generic "Error occurred" messages
**Solution:** Provide actionable, specific error messages
```python
# BAD
"An error occurred"

# GOOD
"Failed to save todo: Title is required"
```

### 9. **No Rate Limiting**
**Problem:** System sends thousands of notifications in short time
**Solution:** Implement rate limiting per user
```python
# Limit to 100 notifications per user per hour
if get_notification_count(user_id, last_hour) > 100:
    logger.warning(f"Rate limit exceeded for user {user_id}")
    return  # Don't send
```

### 10. **Not Testing Notification Delivery**
**Problem:** Broken notification system discovered in production
**Solution:** Monitor delivery metrics, set up alerts
```python
# Alert if delivery rate drops below 95%
if delivery_rate < 0.95:
    send_alert_to_ops_team("Notification delivery rate is low")
```

---

## Explicit Non-Goals

This skill does NOT cover:

1. **SMS Notifications**
   - SMS gateway integration (Twilio, SNS)
   - International SMS regulations
   - Two-factor authentication SMS
   (Add separate SMS-Skill if needed)

2. **Mobile Push Notifications (Native Apps)**
   - APNs (iOS), FCM (Android) setup
   - Device token management
   - Native mobile app integration
   (Only covers Web Push API for Todo App)

3. **Real-Time Collaboration Features**
   - Operational Transformation (OT)
   - Conflict-Free Replicated Data Types (CRDTs)
   - Collaborative editing
   (Todo App doesn't require collaborative editing)

4. **Notification Analytics**
   - Click-through rates, conversion tracking
   - A/B testing notification content
   - User engagement scoring
   (Basic delivery tracking covered)

5. **Advanced Email Features**
   - Email template builders (drag-and-drop)
   - Email campaign management
   - Marketing automation workflows
   (Focus on transactional emails)

6. **Chat/Messaging Systems**
   - In-app chat, direct messaging
   - Group messaging, channels
   - Message history and search
   (Out of scope for Todo App)

7. **Third-Party Integrations**
   - Slack notifications
   - Microsoft Teams notifications
   - Webhook delivery
   (Can be added later if needed)

---

## Skill Authority

- **Version:** 1.0.0
- **Created:** 2026-01-01
- **Target:** Full-stack Todo application (production-grade)
- **Scope:** In-app notifications, email notifications, web push, real-time updates (WebSocket/SSE), user preferences, delivery tracking, reliability patterns
- **Audience:** Developers implementing notification features, Backend engineers setting up real-time infrastructure, Frontend developers integrating notifications, Teams ensuring reliable notification delivery
