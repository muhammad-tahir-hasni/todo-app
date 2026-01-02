---
name: authentication-authorization
description: Use this skill before implementing user authentication features, when refactoring auth logic, when multiple services or endpoints require access control, or to standardize auth across frontend and backend. Defines login/registration workflows, token/session management, role-based access control, password security, and frontend/backend auth responsibilities.
---

# Authentication and Authorization Skill

## Core Authentication Principles

### 1. Security First
- Never trust client-side validation alone
- Always validate on backend
- Use industry-standard algorithms (bcrypt, Argon2)
- Follow OWASP guidelines
- Defense in depth (multiple security layers)

### 2. Stateless Authentication
- Token-based authentication (JWT recommended)
- No server-side session storage (scalable)
- Self-contained tokens with claims
- Tokens verified on each request

### 3. Separation of Concerns
- Authentication: Who are you? (verify identity)
- Authorization: What can you do? (check permissions)
- Clear boundary between the two

### 4. Least Privilege
- Users get minimum permissions needed
- Grant access explicitly, deny by default
- Revoke access when no longer needed

### 5. Defense in Depth
- Multiple security layers
- HTTPS always (encrypt in transit)
- Secure password hashing (protect at rest)
- Rate limiting (prevent abuse)
- Input validation (prevent injection)

## Authentication Workflows

### Registration Workflow

**Steps:**
1. User submits registration form (email, password)
2. Backend validates input (format, length, uniqueness)
3. Backend hashes password (bcrypt/Argon2)
4. Backend creates user record in database
5. Backend generates authentication token
6. Backend returns token to frontend
7. Frontend stores token securely
8. Frontend redirects to app

**Backend Responsibilities:**
- Validate email format (regex)
- Check email uniqueness (query database)
- Enforce password strength (min 8 chars, complexity)
- Hash password securely (bcrypt with salt)
- Create user record (store hashed password only)
- Generate JWT token
- Return token + user info

**Frontend Responsibilities:**
- Collect user input
- Client-side validation (UX only, not security)
- Submit to backend API
- Handle errors (email taken, weak password)
- Store token securely (httpOnly cookie or localStorage with caution)
- Update UI (logged in state)

**Security Considerations:**
- Never store plain-text passwords
- Use HTTPS for registration (prevent interception)
- Rate limit registration endpoint (prevent abuse)
- Verify email ownership (send confirmation email)
- Block disposable email addresses (optional)

### Login Workflow

**Steps:**
1. User submits login form (email, password)
2. Backend validates input
3. Backend retrieves user by email
4. Backend verifies password hash
5. Backend generates authentication token
6. Backend returns token to frontend
7. Frontend stores token securely
8. Frontend redirects to app

**Backend Responsibilities:**
- Validate input format
- Retrieve user by email (constant-time lookup)
- Verify password hash (bcrypt.compare)
- Generate JWT token with user claims
- Return token + user info
- Log failed login attempts

**Frontend Responsibilities:**
- Collect credentials
- Submit to backend API
- Handle errors (invalid credentials, account locked)
- Store token securely
- Update UI (logged in state)

**Security Considerations:**
- Use constant-time comparison (prevent timing attacks)
- Rate limit login endpoint (prevent brute force)
- Lock account after N failed attempts (e.g., 5)
- Log failed attempts (monitor for attacks)
- Return generic error ("Invalid credentials" not "Email not found")

### Logout Workflow

**Steps:**
1. User clicks logout
2. Frontend removes token from storage
3. Frontend optionally calls logout endpoint
4. Backend adds token to blacklist (optional)
5. Frontend redirects to login page

**Backend Responsibilities (Optional):**
- Add token to blacklist/revocation list
- Clean up user sessions (if using sessions)

**Frontend Responsibilities:**
- Remove token from storage
- Clear user state
- Redirect to login page
- Remove auth headers from API client

**Security Considerations:**
- Clear all sensitive data from memory
- Invalidate token on backend (if using blacklist)
- Clear browser history (sensitive operations)

### Password Reset Workflow

**Steps:**
1. User requests password reset (provide email)
2. Backend generates reset token
3. Backend sends reset link via email
4. User clicks link, submits new password
5. Backend validates reset token
6. Backend updates password hash
7. Backend invalidates all existing auth tokens
8. Frontend redirects to login

**Backend Responsibilities:**
- Generate secure reset token (random, unique)
- Store reset token with expiry (15-30 minutes)
- Send reset email with link
- Validate reset token (not expired, matches user)
- Update password hash
- Invalidate existing auth tokens (force re-login)

**Frontend Responsibilities:**
- Request reset email form
- Display confirmation message
- Reset password form (from email link)
- Handle errors (invalid/expired token)

**Security Considerations:**
- Reset tokens expire quickly (15-30 min)
- One-time use only (invalidate after use)
- Send to registered email only
- Rate limit reset requests (prevent spam)
- Don't reveal if email exists (generic success message)

## Token-Based Authentication (JWT)

### JWT Structure

**Header:**
```json
{
  "alg": "HS256",        // Algorithm (HMAC SHA-256)
  "typ": "JWT"           // Type
}
```

**Payload (Claims):**
```json
{
  "sub": "123",          // Subject (user ID)
  "email": "user@example.com",
  "role": "user",
  "iat": 1735654800,     // Issued at (timestamp)
  "exp": 1735658400      // Expiry (timestamp)
}
```

**Signature:**
```
HMACSHA256(
  base64UrlEncode(header) + "." + base64UrlEncode(payload),
  secret
)
```

### JWT Best Practices

**Token Claims:**
- `sub`: User ID (subject)
- `email`: User email
- `role`: User role (for authorization)
- `iat`: Issued at timestamp
- `exp`: Expiry timestamp (1 hour recommended)
- `jti`: JWT ID (for revocation, optional)

**Do NOT Include:**
- Passwords or password hashes
- Sensitive personal information
- Large amounts of data (tokens should be small)

**Token Expiry:**
- Access token: Short-lived (15 min - 1 hour)
- Refresh token: Long-lived (7-30 days)
- Never indefinite expiry

**Secret Key:**
- Strong, random secret (256+ bits)
- Store in environment variables
- Rotate periodically (every 90 days)
- Never commit to version control

### Token Storage (Frontend)

**Option 1: httpOnly Cookie (Most Secure)**
```
Pros:
- Not accessible to JavaScript (XSS protection)
- Sent automatically with requests
- Secure flag ensures HTTPS only

Cons:
- Requires CORS configuration
- Vulnerable to CSRF (mitigate with SameSite)
```

**Option 2: localStorage**
```
Pros:
- Easy to implement
- Works with CORS
- Persists across sessions

Cons:
- Accessible to JavaScript (XSS vulnerable)
- Shared across tabs
- Not sent automatically
```

**Option 3: sessionStorage**
```
Pros:
- Per-tab isolation
- Cleared on tab close
- Accessible to JavaScript

Cons:
- XSS vulnerable
- Lost on page reload (unless restored)
```

**Recommendation for Todo App:**
- **Development**: localStorage (simple, debuggable)
- **Production**: httpOnly cookie + CSRF token (most secure)

### Token Validation (Backend)

**Steps:**
1. Extract token from request (header or cookie)
2. Verify token signature
3. Check token expiry
4. Extract user claims
5. Optionally check token blacklist
6. Attach user to request context

**Validation Middleware Pattern:**
```python
# Pseudocode (not implementation)
def authenticate_request(request):
    # Extract token
    token = extract_token_from_header(request)
    if not token:
        raise UnauthorizedException("Missing token")

    # Verify signature and expiry
    try:
        payload = verify_jwt(token, secret_key)
    except TokenExpiredException:
        raise UnauthorizedException("Token expired")
    except InvalidTokenException:
        raise UnauthorizedException("Invalid token")

    # Check blacklist (optional)
    if is_token_blacklisted(payload['jti']):
        raise UnauthorizedException("Token revoked")

    # Attach user to request
    request.user = get_user_by_id(payload['sub'])
    return request
```

### Refresh Token Pattern

**Purpose:** Get new access token without re-login

**Flow:**
1. Access token expires
2. Frontend detects 401 response
3. Frontend sends refresh token to `/auth/refresh`
4. Backend validates refresh token
5. Backend generates new access token
6. Backend returns new access token
7. Frontend retries original request

**Refresh Token Properties:**
- Long-lived (7-30 days)
- Stored securely (httpOnly cookie or encrypted localStorage)
- One-time use (invalidate after refresh)
- Revokable (maintain in database)

**Implementation Pattern:**
```python
# Pseudocode
def refresh_access_token(refresh_token):
    # Validate refresh token
    payload = verify_jwt(refresh_token, secret_key)

    # Check if revoked
    if is_refresh_token_revoked(payload['jti']):
        raise UnauthorizedException("Refresh token revoked")

    # Get user
    user = get_user_by_id(payload['sub'])

    # Generate new access token
    new_access_token = generate_access_token(user)

    # Optionally: Generate new refresh token (rotation)
    new_refresh_token = generate_refresh_token(user)
    revoke_refresh_token(payload['jti'])

    return {
        'access_token': new_access_token,
        'refresh_token': new_refresh_token
    }
```

## Session-Based Authentication (Alternative)

**When to Use:**
- Small-scale applications
- Server-side rendering
- Traditional web apps (not SPAs)

**How It Works:**
1. User logs in successfully
2. Server creates session (store in database/cache)
3. Server returns session ID (in cookie)
4. Client sends session ID with each request
5. Server validates session on each request

**Pros:**
- Server controls sessions (easy revocation)
- Smaller cookies (just session ID)
- Traditional, well-understood

**Cons:**
- Server-side state (not stateless)
- Doesn't scale horizontally without shared session store
- Requires sticky sessions or centralized cache

**Recommendation for Todo App:**
- Use JWT (stateless, scales better)
- Use sessions only if server-side rendering

## Password Management

### Password Hashing

**Algorithm Choice:**
```
Argon2   (Best - winner of password hashing competition)
bcrypt   (Good - industry standard, widely supported)
scrypt   (Good - memory-hard)
PBKDF2   (Acceptable - slower than above)
SHA-256  (DO NOT USE - too fast, no salt)
MD5      (DO NOT USE - broken, too fast)
```

**Recommendation for Todo App: bcrypt**
- Industry standard
- Widely supported libraries
- Configurable work factor (cost)
- Built-in salt

**bcrypt Parameters:**
```
Cost factor: 12 (recommended)
- Higher = slower, more secure
- Lower = faster, less secure
- Increase over time (as hardware improves)

Salt: Automatic
- bcrypt generates unique salt per password
- 128-bit salt (very strong)
```

**Hashing Pattern:**
```python
# Pseudocode
import bcrypt

def hash_password(plain_password: str) -> str:
    # Generate salt and hash
    salt = bcrypt.gensalt(rounds=12)
    hashed = bcrypt.hashpw(plain_password.encode('utf-8'), salt)
    return hashed.decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    # Compare in constant time
    return bcrypt.checkpw(
        plain_password.encode('utf-8'),
        hashed_password.encode('utf-8')
    )
```

### Password Strength Requirements

**Minimum Requirements:**
```
Length: 8+ characters (12+ recommended)
Complexity: At least 3 of 4:
  - Uppercase letters (A-Z)
  - Lowercase letters (a-z)
  - Numbers (0-9)
  - Special characters (!@#$%^&*)

Prohibited:
- Common passwords ("password", "123456")
- User's email or name
- Sequential characters ("abcdef", "123456")
- Repeated characters ("aaaaaa")
```

**Validation Pattern:**
```python
# Pseudocode
def validate_password_strength(password: str, email: str) -> bool:
    # Check length
    if len(password) < 8:
        raise ValidationError("Password must be at least 8 characters")

    # Check complexity
    has_upper = any(c.isupper() for c in password)
    has_lower = any(c.islower() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in '!@#$%^&*()_+-=' for c in password)

    complexity = sum([has_upper, has_lower, has_digit, has_special])
    if complexity < 3:
        raise ValidationError("Password must include 3 of: uppercase, lowercase, numbers, special characters")

    # Check against common passwords
    if password.lower() in COMMON_PASSWORDS:
        raise ValidationError("Password is too common")

    # Check against email
    if email.split('@')[0].lower() in password.lower():
        raise ValidationError("Password cannot contain your email")

    return True
```

### Password Storage

**Never:**
- Store plain-text passwords
- Store reversibly encrypted passwords
- Log passwords (even in errors)
- Send passwords in URLs
- Include passwords in tokens

**Always:**
- Hash passwords before storage
- Use unique salt per password
- Use appropriate cost factor
- Validate strength before hashing
- Use HTTPS for password transmission

## Authorization Patterns

### Role-Based Access Control (RBAC)

**Roles Definition:**
```
admin       # Full access to all resources
user        # Access to own resources only
guest       # Read-only access (if applicable)
```

**For Todo App (Single User):**
```
Current: No roles needed (single user owns all todos)
Future: Add roles when multi-user support added
```

**Role Assignment:**
- Default role on registration: `user`
- Admin role: Manually assigned in database
- Store role in user record
- Include role in JWT token

### Permission Patterns

**Resource Ownership:**
```python
# Check if user owns resource
def can_access_todo(user_id: int, todo_id: int) -> bool:
    todo = get_todo_by_id(todo_id)
    if not todo:
        return False
    return todo.user_id == user_id
```

**Role-Based Permissions:**
```python
# Check if user has permission
def require_role(required_role: str):
    def decorator(func):
        def wrapper(request, *args, **kwargs):
            user = request.user
            if user.role != required_role and user.role != 'admin':
                raise ForbiddenException("Insufficient permissions")
            return func(request, *args, **kwargs)
        return wrapper
    return decorator

# Usage
@require_role('admin')
def delete_user(request, user_id):
    # Only admins can delete users
    pass
```

**Resource-Based Authorization:**
```python
# Middleware pattern
def authorize_todo_access(request, todo_id):
    user = request.user
    todo = get_todo_by_id(todo_id)

    # Admin can access all
    if user.role == 'admin':
        return True

    # Owner can access
    if todo.user_id == user.id:
        return True

    # Everyone else denied
    raise ForbiddenException("Cannot access this todo")
```

### Authorization vs Authentication

**Authentication (401 Unauthorized):**
- Who are you?
- Token missing or invalid
- Credentials incorrect
- Token expired

**Authorization (403 Forbidden):**
- What can you do?
- Valid user but insufficient permissions
- Not owner of resource
- Not correct role

**HTTP Status Codes:**
```
401 Unauthorized    # Authentication failed (no/invalid token)
403 Forbidden       # Authorization failed (valid user, no permission)
```

## Frontend Auth Responsibilities

### Token Storage

**Storing Token:**
```javascript
// localStorage (simple, persistent)
localStorage.setItem('access_token', token);

// sessionStorage (per-tab, cleared on close)
sessionStorage.setItem('access_token', token);

// Memory only (most secure, lost on refresh)
let authToken = token;
```

**Retrieving Token:**
```javascript
const token = localStorage.getItem('access_token');
```

**Removing Token:**
```javascript
localStorage.removeItem('access_token');
// Or clear all
localStorage.clear();
```

### API Request Interceptor

**Add Token to Requests:**
```javascript
// Axios interceptor example
axios.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem('access_token');
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    return config;
  },
  (error) => Promise.reject(error)
);
```

**Handle Token Expiry:**
```javascript
// Response interceptor
axios.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // Token expired
    if (error.response?.status === 401 && !originalRequest._retry) {
      originalRequest._retry = true;

      try {
        // Refresh token
        const refreshToken = localStorage.getItem('refresh_token');
        const response = await axios.post('/auth/refresh', { refreshToken });
        const { access_token } = response.data;

        // Store new token
        localStorage.setItem('access_token', access_token);

        // Retry original request
        originalRequest.headers.Authorization = `Bearer ${access_token}`;
        return axios(originalRequest);
      } catch (refreshError) {
        // Refresh failed, logout
        logout();
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);
```

### Protected Routes

**React Router Example:**
```javascript
function ProtectedRoute({ children }) {
  const token = localStorage.getItem('access_token');

  if (!token) {
    // Redirect to login
    return <Navigate to="/login" replace />;
  }

  // Optionally verify token validity
  // (decode and check expiry)

  return children;
}

// Usage
<Route path="/todos" element={
  <ProtectedRoute>
    <TodosPage />
  </ProtectedRoute>
} />
```

### Auth State Management

**Global Auth State:**
```javascript
// Context API example
const AuthContext = createContext();

export function AuthProvider({ children }) {
  const [user, setUser] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    // Check for existing token on mount
    const token = localStorage.getItem('access_token');
    if (token) {
      // Optionally fetch current user
      fetchCurrentUser(token)
        .then(setUser)
        .catch(() => logout());
    }
    setLoading(false);
  }, []);

  const login = async (email, password) => {
    const response = await api.post('/auth/login', { email, password });
    const { access_token, user } = response.data;
    localStorage.setItem('access_token', access_token);
    setUser(user);
  };

  const logout = () => {
    localStorage.removeItem('access_token');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, loading }}>
      {children}
    </AuthContext.Provider>
  );
}
```

## Backend Auth Responsibilities

### Token Generation

**Generate Access Token:**
```python
# Pseudocode
import jwt
from datetime import datetime, timedelta

def generate_access_token(user):
    payload = {
        'sub': user.id,
        'email': user.email,
        'role': user.role,
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(hours=1)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')
    return token
```

**Generate Refresh Token:**
```python
def generate_refresh_token(user):
    payload = {
        'sub': user.id,
        'jti': generate_unique_id(),  # JWT ID for revocation
        'iat': datetime.utcnow(),
        'exp': datetime.utcnow() + timedelta(days=30)
    }
    token = jwt.encode(payload, SECRET_KEY, algorithm='HS256')

    # Store refresh token in database
    store_refresh_token(user.id, payload['jti'], payload['exp'])

    return token
```

### Authentication Middleware

**Extract and Validate Token:**
```python
# Dependency injection pattern (FastAPI)
def get_current_user(token: str = Depends(oauth2_scheme)):
    try:
        # Decode and verify token
        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])
        user_id = payload.get('sub')

        if user_id is None:
            raise UnauthorizedException("Invalid token")

        # Get user from database
        user = get_user_by_id(user_id)
        if user is None:
            raise UnauthorizedException("User not found")

        return user
    except jwt.ExpiredSignatureError:
        raise UnauthorizedException("Token expired")
    except jwt.InvalidTokenError:
        raise UnauthorizedException("Invalid token")
```

**Protect Endpoint:**
```python
@router.get("/todos")
def get_todos(current_user: User = Depends(get_current_user)):
    # User is authenticated
    todos = repository.get_todos_by_user_id(current_user.id)
    return todos
```

### Authorization Middleware

**Role-Based Protection:**
```python
def require_admin(current_user: User = Depends(get_current_user)):
    if current_user.role != 'admin':
        raise ForbiddenException("Admin access required")
    return current_user

@router.delete("/users/{user_id}")
def delete_user(user_id: int, admin: User = Depends(require_admin)):
    # Only admins can delete users
    user_service.delete_user(user_id)
    return {"message": "User deleted"}
```

**Resource Ownership Protection:**
```python
def get_authorized_todo(todo_id: int, current_user: User = Depends(get_current_user)):
    todo = todo_repository.get_by_id(todo_id)
    if not todo:
        raise NotFoundException("Todo not found")

    # Check ownership (or admin)
    if todo.user_id != current_user.id and current_user.role != 'admin':
        raise ForbiddenException("Cannot access this todo")

    return todo

@router.put("/todos/{todo_id}")
def update_todo(
    todo_id: int,
    updates: TodoUpdate,
    todo: Todo = Depends(get_authorized_todo)
):
    # User owns todo, can update
    updated_todo = todo_service.update(todo, updates)
    return updated_todo
```

## Security Best Practices

### Transport Security

**HTTPS Always:**
- All authentication endpoints must use HTTPS
- No plain-text passwords over HTTP
- Use HSTS header (HTTP Strict Transport Security)

**CORS Configuration:**
```python
# Allow only specific origins
ALLOWED_ORIGINS = [
    "https://app.example.com",
    "http://localhost:3000"  # Development only
]

# Configure CORS middleware
cors_middleware(
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,  # For cookies
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["Authorization", "Content-Type"]
)
```

### Rate Limiting

**Protect Auth Endpoints:**
```
Login:          5 attempts per 15 minutes per IP
Registration:   3 attempts per hour per IP
Password Reset: 3 attempts per hour per email
Token Refresh:  10 attempts per minute per user
```

**Implementation Pattern:**
```python
# Pseudocode
@rate_limit(max_attempts=5, window_minutes=15, key='ip')
def login(request):
    # Login logic
    pass
```

### Input Validation

**Validate All Inputs:**
```python
# Email validation
def validate_email(email: str):
    if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
        raise ValidationError("Invalid email format")
    if len(email) > 255:
        raise ValidationError("Email too long")
    return email.lower().strip()

# Password validation (see Password Management section)
def validate_password(password: str):
    # Check length, complexity, etc.
    pass
```

### Audit Logging

**Log Security Events:**
```
Successful login
Failed login (with IP, reason)
Password changes
Password reset requests
Account lockouts
Token refreshes
Permission denials (403)
```

**Log Format:**
```
timestamp | event_type | user_id | ip_address | user_agent | result
2025-12-31T10:00:00Z | login_attempt | 123 | 192.168.1.1 | ... | success
2025-12-31T10:05:00Z | login_attempt | null | 192.168.1.2 | ... | failed_invalid_credentials
```

## Common Auth Anti-Patterns

### 1. Storing Passwords in Plain Text

**Problem:**
```sql
-- NEVER DO THIS
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255),
    password VARCHAR(255)  -- Plain text!
);
```

**Solution:**
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255),
    password_hash VARCHAR(255)  -- bcrypt hash
);
```

### 2. Using Weak Hashing Algorithms

**Problem:**
```python
# NEVER DO THIS
import hashlib
password_hash = hashlib.md5(password.encode()).hexdigest()
password_hash = hashlib.sha256(password.encode()).hexdigest()
```

**Solution:**
```python
import bcrypt
password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt(12))
```

### 3. Storing Tokens in Local Storage (XSS Vulnerable)

**Problem:**
```javascript
// Vulnerable to XSS attacks
localStorage.setItem('access_token', token);
```

**Better Solution:**
```javascript
// Use httpOnly cookie (not accessible to JavaScript)
// Set by backend:
Set-Cookie: access_token=...; HttpOnly; Secure; SameSite=Strict
```

### 4. Not Validating Tokens on Backend

**Problem:**
```python
# NEVER trust client without verification
@router.get("/todos")
def get_todos(user_id: int):  # Client provides user_id!
    # No token validation, trusts client
    return repository.get_todos(user_id)
```

**Solution:**
```python
@router.get("/todos")
def get_todos(current_user: User = Depends(get_current_user)):
    # Token validated, user authenticated
    return repository.get_todos(current_user.id)
```

### 5. Long-Lived Tokens Without Refresh

**Problem:**
```python
# Token expires in 30 days (too long)
exp = datetime.utcnow() + timedelta(days=30)
```

**Solution:**
```python
# Short access token + long refresh token
access_exp = datetime.utcnow() + timedelta(hours=1)
refresh_exp = datetime.utcnow() + timedelta(days=30)
```

### 6. Exposing Sensitive Info in Tokens

**Problem:**
```json
{
  "sub": "123",
  "email": "user@example.com",
  "password_hash": "$2b$12$...",  // NEVER include!
  "ssn": "123-45-6789"             // NEVER include!
}
```

**Solution:**
```json
{
  "sub": "123",
  "email": "user@example.com",
  "role": "user"
}
```

### 7. No HTTPS in Production

**Problem:**
```
http://api.example.com/auth/login
```

**Solution:**
```
https://api.example.com/auth/login
```

### 8. Generic Error Messages Revealing Info

**Problem:**
```json
// Reveals that email exists
{"error": "Password incorrect for user@example.com"}

// Reveals that email doesn't exist
{"error": "Email not found"}
```

**Solution:**
```json
// Generic message
{"error": "Invalid email or password"}
```

### 9. No Rate Limiting

**Problem:**
```python
# No rate limiting - allows brute force
@router.post("/auth/login")
def login(credentials):
    # Process login
    pass
```

**Solution:**
```python
@rate_limit(max_attempts=5, window_minutes=15)
@router.post("/auth/login")
def login(credentials):
    # Process login
    pass
```

### 10. Token in URL Parameters

**Problem:**
```
GET /api/todos?token=eyJhbGc...
```

**Solution:**
```
GET /api/todos
Authorization: Bearer eyJhbGc...
```

## Explicit Non-Goals

**This skill does NOT:**
- Define OAuth2/OpenID Connect implementation (use library)
- Cover social authentication (Google, Facebook, GitHub)
- Define two-factor authentication (2FA/MFA) implementation
- Cover single sign-on (SSO) or SAML integration
- Define biometric authentication patterns
- Cover passwordless authentication (magic links, WebAuthn)
- Define specific framework implementations (use framework docs)
- Cover compliance requirements (GDPR, HIPAA, SOC 2)

**Focus ONLY on:**
- Basic username/password authentication
- Token-based authentication (JWT)
- Role-based authorization (RBAC)
- Password security best practices
- Frontend/backend auth responsibilities
- Common security anti-patterns
- Production-ready auth patterns

## Auth Implementation Checklist

### Before Implementing Auth

- [ ] Decide: JWT or session-based (JWT recommended)
- [ ] Plan user schema (id, email, password_hash, role)
- [ ] Choose password hashing algorithm (bcrypt recommended)
- [ ] Define password strength requirements
- [ ] Plan token expiry (access: 1h, refresh: 30d)
- [ ] Decide token storage (httpOnly cookie or localStorage)
- [ ] Plan rate limiting for auth endpoints
- [ ] Ensure HTTPS in production

### During Implementation

- [ ] Hash passwords before storage (bcrypt)
- [ ] Validate password strength on registration
- [ ] Generate secure JWT tokens
- [ ] Include minimal claims in token (id, email, role)
- [ ] Implement authentication middleware
- [ ] Implement authorization checks
- [ ] Add rate limiting to login/register
- [ ] Return generic error messages
- [ ] Log security events (login, failures)
- [ ] Test token expiry and refresh

### After Implementation

- [ ] Test registration flow (happy path + errors)
- [ ] Test login flow (valid + invalid credentials)
- [ ] Test logout (token removal)
- [ ] Test protected routes (with/without token)
- [ ] Test token refresh (expiry + refresh)
- [ ] Test password reset flow
- [ ] Test authorization (role checks, ownership)
- [ ] Security audit (no plain passwords, HTTPS, etc.)
- [ ] Penetration testing (brute force, token tampering)
- [ ] Monitor for suspicious activity

## Skill Authority

This skill defines authoritative authentication and authorization patterns for the Todo application. All auth implementations must comply with these security standards.

**Version**: 1.0.0
**Created**: 2025-12-31
**Target**: Secure, industry-standard authentication and authorization following OWASP guidelines
