---
name: security-hardening
description: Use this skill when implementing authentication/authorization, preparing for production deployment, handling sensitive user data, or integrating third-party services. Apply during security audits, when reviewing OWASP Top 10 vulnerabilities, and when establishing security baseline for the application. Essential for protecting against common attacks and ensuring enterprise-grade security.
---

# Security Hardening Skill

## Purpose

Establish enterprise-grade security practices that protect the Todo application against OWASP Top 10 vulnerabilities and common attacks through defense-in-depth strategies, proper encryption, secure authentication, input validation, and comprehensive security monitoring.

**Note:** This skill complements Authentication-Authorization-Skill. Use Authentication-Authorization for implementation patterns (JWT, bcrypt, RBAC). Use this skill for security hardening, vulnerability mitigation, and production security practices.

---

## Core Principles

### 1. Defense in Depth
- **Multiple security layers** - Never rely on single control
- **Assume breach** - Plan for security failures
- **Fail securely** - Default to deny, explicit allow
- **Minimize attack surface** - Disable unused features, close unnecessary ports

### 2. Secure by Default
- **Deny by default** - Require explicit permission grants
- **Least privilege** - Minimal permissions needed for function
- **Secure configurations** - No default passwords, secure defaults
- **Encryption everywhere** - TLS for transit, encryption at rest

### 3. Input Validation, Output Encoding
- **Never trust user input** - Validate, sanitize, escape all inputs
- **Whitelist over blacklist** - Define what's allowed, not what's forbidden
- **Encode outputs** - Prevent XSS, injection attacks
- **Parameterize queries** - Prevent SQL injection

### 4. Security Logging and Monitoring
- **Log security events** - Authentication, authorization, data access
- **Detect anomalies** - Unusual patterns, brute force attempts
- **Alert on threats** - Automated alerts for security incidents
- **Audit trail** - Immutable logs for forensics

---

## OWASP Top 10 (2021) Mitigations

### 1. Broken Access Control (A01:2021)

**Vulnerability:** Users can access resources they shouldn't.

**Mitigations:**

**Backend (Python/FastAPI):**
```python
# Enforce ownership checks on every resource access
def get_todo(todo_id: int, current_user: User, db: Session):
    todo = db.query(Todo).filter(Todo.id == todo_id).first()

    if not todo:
        raise HTTPException(status_code=404, detail="Todo not found")

    # CRITICAL: Check ownership
    if todo.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="Access denied: You don't own this resource"
        )

    return todo

# Deny by default - require explicit permissions
@router.delete("/admin/users/{user_id}")
async def delete_user(
    user_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Explicit admin check
    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Admin access required")

    # Prevent self-deletion
    if user_id == current_user.id:
        raise HTTPException(status_code=400, detail="Cannot delete your own account")

    # Delete user
    user_service.delete_user(user_id, db)
    return {"success": True}

# Rate limit sensitive endpoints
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/auth/login")
@limiter.limit("5/minute")  # Max 5 login attempts per minute
async def login(credentials: LoginRequest):
    # Login logic...
    pass
```

**Checklist:**
- ✅ Validate user ownership on every resource access
- ✅ Implement RBAC (admin, user roles)
- ✅ Use UUIDs instead of sequential IDs (prevent enumeration)
- ✅ Deny by default, explicit allow
- ✅ Rate limit authentication endpoints
- ✅ Disable directory listing
- ✅ Invalidate tokens on logout/password change

### 2. Cryptographic Failures (A02:2021)

**Vulnerability:** Weak encryption, plaintext sensitive data.

**Mitigations:**

**Password Hashing (bcrypt):**
```python
import bcrypt

def hash_password(password: str) -> str:
    """Hash password with bcrypt (cost factor 12)"""
    salt = bcrypt.gensalt(rounds=12)  # Min 10, recommended 12+
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')

def verify_password(password: str, hashed: str) -> bool:
    """Verify password against hash"""
    return bcrypt.checkpw(password.encode('utf-8'), hashed.encode('utf-8'))

# NEVER store plain passwords
# NEVER use weak hashing (MD5, SHA1, SHA256 without salt)
```

**Data Encryption at Rest:**
```python
from cryptography.fernet import Fernet

class EncryptionService:
    """Encrypt sensitive data before storing in database"""

    def __init__(self, key: bytes):
        self.cipher = Fernet(key)

    def encrypt(self, plaintext: str) -> str:
        """Encrypt string to base64"""
        return self.cipher.encrypt(plaintext.encode()).decode()

    def decrypt(self, ciphertext: str) -> str:
        """Decrypt base64 to string"""
        return self.cipher.decrypt(ciphertext.encode()).decode()

# Usage: Encrypt API keys, tokens, sensitive notes
encryption_key = os.environ['ENCRYPTION_KEY']  # 32-byte key from env
encryptor = EncryptionService(encryption_key.encode())

# Store encrypted
user.api_key = encryptor.encrypt(api_key)

# Retrieve decrypted
api_key = encryptor.decrypt(user.api_key)
```

**TLS/HTTPS Everywhere:**
```python
# Redirect HTTP to HTTPS
from fastapi.middleware.httpsredirect import HTTPSRedirectMiddleware

if os.environ.get('ENVIRONMENT') == 'production':
    app.add_middleware(HTTPSRedirectMiddleware)

# Enforce HTTPS in cookies
response.set_cookie(
    "session_token",
    value=token,
    httponly=True,
    secure=True,  # HTTPS only
    samesite="strict"
)
```

**Checklist:**
- ✅ Use bcrypt/argon2 for passwords (cost factor 12+)
- ✅ Never store plaintext passwords
- ✅ Encrypt sensitive data at rest (API keys, tokens)
- ✅ Use TLS 1.2+ for all connections
- ✅ Generate strong random secrets (secrets.token_urlsafe(32))
- ✅ Rotate encryption keys periodically
- ✅ Use environment variables for secrets, never hardcode

### 3. Injection (A03:2021)

**Vulnerability:** SQL, NoSQL, OS command injection.

**Mitigations:**

**SQL Injection Prevention:**
```python
# BAD: String concatenation (SQL injection!)
def get_user_todos_UNSAFE(user_id: int, search: str):
    query = f"SELECT * FROM todos WHERE user_id = {user_id} AND title LIKE '%{search}%'"
    return db.execute(query)  # VULNERABLE!

# GOOD: Parameterized queries (ORM)
def get_user_todos(user_id: int, search: str, db: Session):
    return db.query(Todo).filter(
        Todo.user_id == user_id,
        Todo.title.ilike(f"%{search}%")  # SQLAlchemy handles escaping
    ).all()

# GOOD: Parameterized queries (raw SQL)
def get_user_todos_raw(user_id: int, search: str, db: Session):
    query = text("SELECT * FROM todos WHERE user_id = :user_id AND title ILIKE :search")
    return db.execute(query, {"user_id": user_id, "search": f"%{search}%"}).fetchall()
```

**NoSQL Injection Prevention:**
```python
# BAD: Passing user input directly to MongoDB
def find_user_UNSAFE(username: str):
    return mongo.users.find_one({"username": username})  # If username is {"$ne": null}, returns all!

# GOOD: Validate and sanitize input
from pydantic import BaseModel, validator

class UsernameQuery(BaseModel):
    username: str

    @validator('username')
    def validate_username(cls, v):
        if not v.isalnum():
            raise ValueError("Username must be alphanumeric")
        return v

def find_user(query: UsernameQuery):
    return mongo.users.find_one({"username": query.username})
```

**Command Injection Prevention:**
```python
# BAD: Shell injection
import os
filename = request.form['filename']
os.system(f"cat {filename}")  # VULNERABLE!

# GOOD: Use safe libraries, validate input
import subprocess
from pathlib import Path

def read_file(filename: str):
    # Validate filename (whitelist)
    if not filename.replace('_', '').replace('-', '').isalnum():
        raise ValueError("Invalid filename")

    # Use pathlib to prevent path traversal
    file_path = Path("/safe/directory") / filename

    # Prevent path traversal
    if not file_path.resolve().is_relative_to("/safe/directory"):
        raise ValueError("Path traversal attempt detected")

    # Use subprocess with list (no shell)
    result = subprocess.run(
        ["cat", str(file_path)],
        capture_output=True,
        text=True,
        shell=False  # CRITICAL: Never use shell=True with user input
    )
    return result.stdout
```

**Checklist:**
- ✅ Use ORM (SQLAlchemy) or parameterized queries (never string concat)
- ✅ Validate and sanitize all user input
- ✅ Use whitelist validation (allow known good, not block known bad)
- ✅ Avoid shell commands with user input
- ✅ Use subprocess with list, never shell=True
- ✅ Escape special characters in outputs

### 4. Insecure Design (A04:2021)

**Vulnerability:** Missing or ineffective security controls.

**Mitigations:**

**Threat Modeling:**
```
1. Identify assets (user data, todos, API keys)
2. Identify threats (data breach, unauthorized access, DoS)
3. Identify vulnerabilities (weak passwords, no rate limiting)
4. Mitigate risks (enforce strong passwords, rate limiting, MFA)
```

**Security Requirements:**
```python
# Password policy
class PasswordPolicy:
    MIN_LENGTH = 12
    REQUIRE_UPPERCASE = True
    REQUIRE_LOWERCASE = True
    REQUIRE_DIGIT = True
    REQUIRE_SPECIAL = True

    @staticmethod
    def validate(password: str) -> tuple[bool, str]:
        if len(password) < PasswordPolicy.MIN_LENGTH:
            return False, f"Password must be at least {PasswordPolicy.MIN_LENGTH} characters"

        if PasswordPolicy.REQUIRE_UPPERCASE and not any(c.isupper() for c in password):
            return False, "Password must contain uppercase letter"

        if PasswordPolicy.REQUIRE_LOWERCASE and not any(c.islower() for c in password):
            return False, "Password must contain lowercase letter"

        if PasswordPolicy.REQUIRE_DIGIT and not any(c.isdigit() for c in password):
            return False, "Password must contain digit"

        if PasswordPolicy.REQUIRE_SPECIAL and not any(c in '!@#$%^&*' for c in password):
            return False, "Password must contain special character"

        return True, "Password meets requirements"

# Account lockout after failed attempts
class AccountLockout:
    MAX_ATTEMPTS = 5
    LOCKOUT_DURATION_MINUTES = 15

    @staticmethod
    def record_failed_login(username: str, cache):
        key = f"failed_logins:{username}"
        attempts = cache.get(key) or 0
        cache.set(key, attempts + 1, timeout=60 * AccountLockout.LOCKOUT_DURATION_MINUTES)

        if attempts + 1 >= AccountLockout.MAX_ATTEMPTS:
            cache.set(f"locked:{username}", True, timeout=60 * AccountLockout.LOCKOUT_DURATION_MINUTES)
            logger.warning(f"Account locked: {username} (too many failed attempts)")

    @staticmethod
    def is_locked(username: str, cache) -> bool:
        return cache.get(f"locked:{username}") or False
```

**Checklist:**
- ✅ Perform threat modeling before development
- ✅ Define security requirements (password policy, session timeout)
- ✅ Implement account lockout (5 attempts, 15min lockout)
- ✅ Require MFA for admin accounts
- ✅ Implement security by default (secure defaults)
- ✅ Review designs with security team

### 5. Security Misconfiguration (A05:2021)

**Vulnerability:** Insecure defaults, verbose error messages, exposed admin panels.

**Mitigations:**

**Security Headers:**
```python
# security_middleware.py
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

class SecurityHeadersMiddleware(BaseHTTPMiddleware):
    """Add security headers to all responses"""

    async def dispatch(self, request: Request, call_next):
        response = await call_next(request)

        # Content Security Policy (prevent XSS)
        response.headers["Content-Security-Policy"] = (
            "default-src 'self'; "
            "script-src 'self'; "
            "style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data: https:; "
            "font-src 'self'; "
            "connect-src 'self'; "
            "frame-ancestors 'none';"
        )

        # Prevent clickjacking
        response.headers["X-Frame-Options"] = "DENY"

        # XSS protection
        response.headers["X-Content-Type-Options"] = "nosniff"

        # Force HTTPS
        response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

        # Referrer policy
        response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

        # Permissions policy
        response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

        return response

app.add_middleware(SecurityHeadersMiddleware)
```

**Secure Error Handling:**
```python
# BAD: Exposing stack traces in production
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=500,
        content={"error": str(exc), "traceback": traceback.format_exc()}  # LEAKS INFO!
    )

# GOOD: Generic error messages in production
@app.exception_handler(Exception)
async def generic_exception_handler(request: Request, exc: Exception):
    # Log full error internally
    logger.error(f"Unhandled exception: {exc}", exc_info=True, extra={
        'request_id': request.state.request_id,
        'user_id': getattr(request.state, 'user_id', None),
    })

    # Return generic message to user
    if os.environ.get('ENVIRONMENT') == 'production':
        return JSONResponse(
            status_code=500,
            content={
                "error": "Internal server error",
                "request_id": request.state.request_id,  # For support
            }
        )
    else:
        # Development: Show details
        return JSONResponse(
            status_code=500,
            content={"error": str(exc), "type": type(exc).__name__}
        )
```

**Disable Debug Mode:**
```python
# settings.py
from pydantic import BaseSettings

class Settings(BaseSettings):
    debug: bool = False  # Default to False (secure)
    secret_key: str
    environment: str = "production"

    class Config:
        env_file = ".env"

    def __init__(self, **kwargs):
        super().__init__(**kwargs)

        # Enforce debug=False in production
        if self.environment == "production" and self.debug:
            raise ValueError("Debug mode cannot be enabled in production")

settings = Settings()

# Use in FastAPI
app = FastAPI(debug=settings.debug)
```

**Checklist:**
- ✅ Add security headers (CSP, HSTS, X-Frame-Options)
- ✅ Disable debug mode in production
- ✅ Remove default accounts and passwords
- ✅ Generic error messages in production (no stack traces)
- ✅ Disable unnecessary features and endpoints
- ✅ Keep frameworks and dependencies updated
- ✅ Use security linters (bandit for Python)

### 6. Vulnerable and Outdated Components (A06:2021)

**Vulnerability:** Using libraries with known vulnerabilities.

**Mitigations:**

**Dependency Management:**
```bash
# Check for vulnerabilities (Python)
pip install safety
safety check  # Scan for known vulnerabilities

# Check for vulnerabilities (Node.js)
npm audit
npm audit fix

# Automated scanning in CI/CD
# .github/workflows/security.yml
name: Security Scan
on: [push, pull_request]
jobs:
  security:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run Safety
        run: |
          pip install safety
          safety check --json
      - name: Run Bandit
        run: |
          pip install bandit
          bandit -r . -f json
```

**Pin Dependencies:**
```
# requirements.txt - Pin exact versions
fastapi==0.104.1
pydantic==2.5.0
sqlalchemy==2.0.23
bcrypt==4.1.1

# Use lock files
pip freeze > requirements.txt  # Generate pinned versions
```

**Checklist:**
- ✅ Pin dependency versions (requirements.txt, package-lock.json)
- ✅ Run vulnerability scanners (safety, npm audit, Snyk)
- ✅ Update dependencies monthly
- ✅ Subscribe to security advisories
- ✅ Automate dependency updates (Dependabot)
- ✅ Remove unused dependencies

### 7. Identification and Authentication Failures (A07:2021)

**Vulnerability:** Weak authentication, session hijacking.

**Mitigations:**

**Multi-Factor Authentication:**
```python
import pyotp

class MFAService:
    """Multi-factor authentication with TOTP"""

    @staticmethod
    def generate_secret() -> str:
        """Generate MFA secret for user"""
        return pyotp.random_base32()

    @staticmethod
    def get_qr_code_url(secret: str, username: str) -> str:
        """Get QR code URL for authenticator apps"""
        totp = pyotp.TOTP(secret)
        return totp.provisioning_uri(
            name=username,
            issuer_name="Todo App"
        )

    @staticmethod
    def verify_token(secret: str, token: str) -> bool:
        """Verify TOTP token"""
        totp = pyotp.TOTP(secret)
        return totp.verify(token, valid_window=1)  # Allow 30s window

# Enable MFA for user
@router.post("/auth/mfa/enable")
async def enable_mfa(current_user: User):
    secret = MFAService.generate_secret()
    qr_url = MFAService.get_qr_code_url(secret, current_user.email)

    # Store encrypted secret
    current_user.mfa_secret = encryption_service.encrypt(secret)
    db.commit()

    return {"qr_code_url": qr_url}

# Verify MFA during login
@router.post("/auth/login")
async def login(credentials: LoginRequest):
    user = authenticate_user(credentials.email, credentials.password)

    if not user:
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Check if MFA is enabled
    if user.mfa_enabled:
        # Return intermediate token
        return {
            "mfa_required": True,
            "temp_token": create_temp_token(user.id)  # Valid for 5 minutes
        }

    # No MFA: Return access token
    return {"access_token": create_access_token(user.id)}

@router.post("/auth/mfa/verify")
async def verify_mfa(temp_token: str, mfa_code: str):
    user_id = verify_temp_token(temp_token)
    user = get_user(user_id)

    secret = encryption_service.decrypt(user.mfa_secret)

    if not MFAService.verify_token(secret, mfa_code):
        raise HTTPException(status_code=401, detail="Invalid MFA code")

    # MFA verified: Return access token
    return {"access_token": create_access_token(user.id)}
```

**Session Security:**
```python
# Secure session management
class SessionService:
    SESSION_TIMEOUT_MINUTES = 30
    ABSOLUTE_TIMEOUT_HOURS = 8

    @staticmethod
    def create_session(user_id: int, cache) -> str:
        """Create secure session"""
        session_id = secrets.token_urlsafe(32)

        session_data = {
            'user_id': user_id,
            'created_at': datetime.utcnow().isoformat(),
            'last_activity': datetime.utcnow().isoformat(),
            'ip_address': request.client.host,
            'user_agent': request.headers.get('user-agent'),
        }

        # Store in cache with timeout
        cache.set(
            f"session:{session_id}",
            json.dumps(session_data),
            timeout=60 * SessionService.SESSION_TIMEOUT_MINUTES
        )

        return session_id

    @staticmethod
    def validate_session(session_id: str, cache) -> Optional[int]:
        """Validate session and return user_id"""
        session_json = cache.get(f"session:{session_id}")

        if not session_json:
            return None  # Session expired or invalid

        session = json.loads(session_json)

        # Check absolute timeout (8 hours)
        created_at = datetime.fromisoformat(session['created_at'])
        if datetime.utcnow() - created_at > timedelta(hours=SessionService.ABSOLUTE_TIMEOUT_HOURS):
            cache.delete(f"session:{session_id}")
            return None

        # Update last activity (sliding window)
        session['last_activity'] = datetime.utcnow().isoformat()
        cache.set(
            f"session:{session_id}",
            json.dumps(session),
            timeout=60 * SessionService.SESSION_TIMEOUT_MINUTES
        )

        return session['user_id']

    @staticmethod
    def invalidate_session(session_id: str, cache):
        """Logout: Invalidate session"""
        cache.delete(f"session:{session_id}")
```

**Checklist:**
- ✅ Implement MFA (TOTP) for all users (mandatory for admins)
- ✅ Enforce strong password policy (12+ chars, complexity)
- ✅ Account lockout after 5 failed attempts
- ✅ Session timeout (30min idle, 8hr absolute)
- ✅ Invalidate sessions on logout/password change
- ✅ Use secure session tokens (32+ bytes, cryptographically random)
- ✅ Protect against credential stuffing (rate limiting)

### 8. Software and Data Integrity Failures (A08:2021)

**Vulnerability:** Insecure CI/CD, unsigned updates, deserialization attacks.

**Mitigations:**

**Code Signing:**
```bash
# Sign releases with GPG
gpg --sign --detach-sign --armor release-v1.0.0.tar.gz

# Verify signature
gpg --verify release-v1.0.0.tar.gz.asc release-v1.0.0.tar.gz
```

**Secure Deserialization:**
```python
# BAD: Pickle deserialization (code execution!)
import pickle
data = pickle.loads(user_input)  # VULNERABLE!

# GOOD: Use JSON (safe)
import json
data = json.loads(user_input)

# If you must use pickle, verify source
import hmac

def secure_pickle_dumps(obj, secret_key: bytes) -> bytes:
    """Serialize with HMAC signature"""
    pickled = pickle.dumps(obj)
    signature = hmac.new(secret_key, pickled, digestmod='sha256').digest()
    return signature + pickled

def secure_pickle_loads(data: bytes, secret_key: bytes):
    """Deserialize with HMAC verification"""
    signature, pickled = data[:32], data[32:]
    expected_signature = hmac.new(secret_key, pickled, digestmod='sha256').digest()

    if not hmac.compare_digest(signature, expected_signature):
        raise ValueError("Invalid signature - data may be tampered")

    return pickle.loads(pickled)
```

**Checklist:**
- ✅ Sign releases and verify signatures
- ✅ Use integrity checks (checksums, HMAC)
- ✅ Avoid deserialization of untrusted data
- ✅ Use JSON over pickle/yaml for user input
- ✅ Secure CI/CD pipeline (signed commits, protected branches)
- ✅ Verify dependencies (lock files, checksums)

### 9. Security Logging and Monitoring Failures (A09:2021)

**Vulnerability:** Missing logs, no alerting, insufficient monitoring.

**Mitigations:**

**Security Event Logging:**
```python
# Log security events
class SecurityLogger:
    @staticmethod
    def log_auth_success(user_id: int, ip: str):
        logger.info("Authentication successful", extra={
            'event_type': 'auth_success',
            'user_id': user_id,
            'ip_address': ip,
            'timestamp': datetime.utcnow().isoformat(),
        })

    @staticmethod
    def log_auth_failure(username: str, ip: str, reason: str):
        logger.warning("Authentication failed", extra={
            'event_type': 'auth_failure',
            'username': username,  # Not user_id (doesn't exist yet)
            'ip_address': ip,
            'reason': reason,
            'timestamp': datetime.utcnow().isoformat(),
        })

    @staticmethod
    def log_permission_denied(user_id: int, resource: str, action: str):
        logger.warning("Permission denied", extra={
            'event_type': 'permission_denied',
            'user_id': user_id,
            'resource': resource,
            'action': action,
            'timestamp': datetime.utcnow().isoformat(),
        })

    @staticmethod
    def log_data_access(user_id: int, table: str, record_id: int, action: str):
        logger.info("Data access", extra={
            'event_type': 'data_access',
            'user_id': user_id,
            'table': table,
            'record_id': record_id,
            'action': action,  # read, write, delete
            'timestamp': datetime.utcnow().isoformat(),
        })

# Usage in API
@router.post("/auth/login")
async def login(credentials: LoginRequest, request: Request):
    user = authenticate_user(credentials.email, credentials.password)

    if not user:
        SecurityLogger.log_auth_failure(
            credentials.email,
            request.client.host,
            "invalid_credentials"
        )
        raise HTTPException(status_code=401, detail="Invalid credentials")

    SecurityLogger.log_auth_success(user.id, request.client.host)
    return {"access_token": create_access_token(user.id)}
```

**Anomaly Detection:**
```python
# Detect suspicious patterns
class AnomalyDetector:
    @staticmethod
    def detect_brute_force(username: str, cache) -> bool:
        """Detect brute force login attempts"""
        key = f"login_attempts:{username}"
        attempts = cache.get(key) or []

        # Add current attempt
        attempts.append(time.time())

        # Keep last 100 attempts
        attempts = attempts[-100:]
        cache.set(key, attempts, timeout=3600)  # 1 hour

        # Check if >20 attempts in last 5 minutes
        recent = [t for t in attempts if time.time() - t < 300]
        if len(recent) > 20:
            logger.critical(f"Brute force detected: {username}", extra={
                'event_type': 'brute_force_detected',
                'username': username,
                'attempts_5min': len(recent),
            })
            return True

        return False

    @staticmethod
    def detect_account_takeover(user_id: int, ip: str, cache) -> bool:
        """Detect suspicious login from new location"""
        key = f"known_ips:{user_id}"
        known_ips = cache.get(key) or []

        if ip not in known_ips:
            logger.warning(f"Login from new IP: user={user_id}, ip={ip}", extra={
                'event_type': 'new_ip_login',
                'user_id': user_id,
                'ip_address': ip,
            })

            # Send notification to user
            send_security_alert(user_id, f"Login from new location: {ip}")

            # Add to known IPs
            known_ips.append(ip)
            cache.set(key, known_ips[-10:], timeout=86400 * 30)  # 30 days

            return True

        return False
```

**Checklist:**
- ✅ Log all authentication events (success/failure)
- ✅ Log authorization failures (403)
- ✅ Log data access (read/write/delete sensitive data)
- ✅ Log configuration changes
- ✅ Detect brute force (>20 attempts in 5min)
- ✅ Detect account takeover (login from new IP)
- ✅ Alert on critical events (immediate email/Slack)
- ✅ Immutable logs (write-only, tamper-proof)
- ✅ Log retention (90 days minimum, 1 year for security events)

### 10. Server-Side Request Forgery (SSRF) (A10:2021)

**Vulnerability:** Application fetches remote resources without validation.

**Mitigations:**

**Validate URLs:**
```python
from urllib.parse import urlparse
import ipaddress

class URLValidator:
    """Validate URLs to prevent SSRF"""

    ALLOWED_SCHEMES = {'http', 'https'}
    BLOCKED_IPS = {
        '127.0.0.1',  # Localhost
        '0.0.0.0',
        '::1',  # IPv6 localhost
    }
    BLOCKED_NETWORKS = [
        ipaddress.ip_network('10.0.0.0/8'),      # Private
        ipaddress.ip_network('172.16.0.0/12'),   # Private
        ipaddress.ip_network('192.168.0.0/16'),  # Private
        ipaddress.ip_network('169.254.0.0/16'),  # Link-local
    ]

    @staticmethod
    def is_safe_url(url: str) -> bool:
        """Check if URL is safe to fetch"""
        try:
            parsed = urlparse(url)

            # Check scheme
            if parsed.scheme not in URLValidator.ALLOWED_SCHEMES:
                return False

            # Check for blocked IPs
            if parsed.hostname in URLValidator.BLOCKED_IPS:
                return False

            # Resolve hostname to IP
            import socket
            ip = socket.gethostbyname(parsed.hostname)
            ip_obj = ipaddress.ip_address(ip)

            # Check if IP is in blocked networks
            for network in URLValidator.BLOCKED_NETWORKS:
                if ip_obj in network:
                    return False

            return True

        except Exception:
            return False

# Usage: Fetch external URL
@router.post("/webhooks/fetch")
async def fetch_url(url: str):
    if not URLValidator.is_safe_url(url):
        raise HTTPException(status_code=400, detail="Invalid or unsafe URL")

    # Fetch with timeout
    import httpx
    async with httpx.AsyncClient() as client:
        response = await client.get(url, timeout=5.0, follow_redirects=False)
        return {"status": response.status_code, "content": response.text[:1000]}
```

**Checklist:**
- ✅ Validate all URLs before fetching
- ✅ Block private IP ranges (10.x, 192.168.x, 127.0.0.1)
- ✅ Use allowlist for external domains
- ✅ Disable redirects or validate redirect targets
- ✅ Set request timeouts (5s)
- ✅ Don't expose raw responses to users

---

## Encryption Standards

### 1. Data in Transit (TLS/HTTPS)

**Enforce HTTPS:**
```nginx
# nginx.conf
server {
    listen 80;
    server_name todoapp.com;
    return 301 https://$server_name$request_uri;  # Redirect to HTTPS
}

server {
    listen 443 ssl http2;
    server_name todoapp.com;

    # SSL certificates
    ssl_certificate /etc/letsencrypt/live/todoapp.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/todoapp.com/privkey.pem;

    # SSL protocols and ciphers (A+ rating)
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers 'ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256';
    ssl_prefer_server_ciphers on;

    # HSTS
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
}
```

### 2. Data at Rest

**Database Encryption:**
```sql
-- PostgreSQL: Encrypt sensitive columns
CREATE EXTENSION IF NOT EXISTS pgcrypto;

-- Encrypt data
INSERT INTO users (email, api_key)
VALUES (
    'user@example.com',
    pgp_sym_encrypt('secret-api-key', 'encryption-passphrase')
);

-- Decrypt data
SELECT email, pgp_sym_decrypt(api_key, 'encryption-passphrase') AS api_key
FROM users
WHERE email = 'user@example.com';
```

**File Encryption:**
```python
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes
from cryptography.hazmat.backends import default_backend
import os

def encrypt_file(input_file: str, output_file: str, key: bytes):
    """Encrypt file with AES-256-CBC"""
    # Generate random IV
    iv = os.urandom(16)

    # Create cipher
    cipher = Cipher(
        algorithms.AES(key),
        modes.CBC(iv),
        backend=default_backend()
    )
    encryptor = cipher.encryptor()

    # Read and encrypt
    with open(input_file, 'rb') as f_in:
        plaintext = f_in.read()

    # Pad to block size (16 bytes)
    pad_length = 16 - (len(plaintext) % 16)
    plaintext += bytes([pad_length]) * pad_length

    # Encrypt
    ciphertext = encryptor.update(plaintext) + encryptor.finalize()

    # Write IV + ciphertext
    with open(output_file, 'wb') as f_out:
        f_out.write(iv + ciphertext)
```

---

## Security Monitoring and Alerts

### Security Metrics

**Track:**
- Failed login attempts (per user, per IP)
- 403 Forbidden responses (permission denied)
- 401 Unauthorized responses (authentication failure)
- Unusual data access patterns (bulk downloads, unusual times)
- Configuration changes
- New IP addresses per user

**Alert Thresholds:**
```python
# Prometheus metrics
from prometheus_client import Counter, Gauge

auth_failures = Counter(
    'auth_failures_total',
    'Total authentication failures',
    ['username', 'reason']
)

permission_denials = Counter(
    'permission_denials_total',
    'Total authorization failures',
    ['user_id', 'resource']
)

# Alert if >100 auth failures in 5 minutes
# Alert if single user has >50 permission denials in 1 hour
```

---

## Common Security Anti-Patterns

### 1. **Hardcoded Secrets**
```python
# BAD
SECRET_KEY = "my-secret-key-123"  # NEVER!
DATABASE_URL = "postgresql://user:pass@localhost/db"

# GOOD
SECRET_KEY = os.environ['SECRET_KEY']
DATABASE_URL = os.environ['DATABASE_URL']
```

### 2. **Weak Password Hashing**
```python
# BAD
import hashlib
password_hash = hashlib.md5(password.encode()).hexdigest()  # WEAK!

# GOOD
import bcrypt
password_hash = bcrypt.hashpw(password.encode(), bcrypt.gensalt(12))
```

### 3. **SQL Injection via String Concatenation**
```python
# BAD
query = f"SELECT * FROM users WHERE id = {user_id}"  # VULNERABLE!

# GOOD
user = db.query(User).filter(User.id == user_id).first()
```

### 4. **No Rate Limiting**
```python
# BAD: No protection
@router.post("/auth/login")
async def login(credentials):
    ...

# GOOD: Rate limited
@router.post("/auth/login")
@limiter.limit("5/minute")
async def login(credentials):
    ...
```

### 5. **Exposing Stack Traces**
```python
# BAD: Leak information
except Exception as e:
    return {"error": str(e), "traceback": traceback.format_exc()}

# GOOD: Generic message
except Exception as e:
    logger.error("Error", exc_info=True)
    return {"error": "Internal server error", "request_id": request_id}
```

### 6. **No Input Validation**
```python
# BAD
@router.post("/todos")
async def create_todo(data: dict):  # No validation!
    todo = Todo(**data)

# GOOD
@router.post("/todos")
async def create_todo(data: TodoCreate):  # Pydantic validation
    todo = Todo(**data.dict())
```

### 7. **Missing Authorization Checks**
```python
# BAD
@router.delete("/todos/{todo_id}")
async def delete_todo(todo_id: int):
    db.delete(todo)  # Anyone can delete!

# GOOD
@router.delete("/todos/{todo_id}")
async def delete_todo(todo_id: int, current_user: User):
    if todo.user_id != current_user.id:
        raise HTTPException(403)
    db.delete(todo)
```

### 8. **Session Fixation**
```python
# BAD: Reuse session ID after login
@router.post("/login")
async def login(credentials):
    user = authenticate(credentials)
    session_id = request.cookies.get('session_id')  # REUSE!

# GOOD: Generate new session after login
@router.post("/login")
async def login(credentials):
    user = authenticate(credentials)
    new_session_id = secrets.token_urlsafe(32)  # NEW SESSION
    response.set_cookie('session_id', new_session_id)
```

### 9. **Missing CSRF Protection**
```python
# BAD: No CSRF token
@router.post("/todos")
async def create_todo(data: TodoCreate):
    ...

# GOOD: CSRF protection
from starlette_csrf import CSRFMiddleware
app.add_middleware(CSRFMiddleware, secret="your-secret-key")
```

### 10. **Storing Passwords in Plaintext**
```python
# BAD
user.password = password  # NEVER!

# GOOD
user.password_hash = hash_password(password)
```

---

## Explicit Non-Goals

This skill does NOT cover:

1. **Penetration Testing**
   - Active exploitation of vulnerabilities
   - Red team exercises
   (Hire security professionals)

2. **Compliance Certifications**
   - SOC 2, ISO 27001, PCI-DSS compliance
   - HIPAA technical safeguards
   (Consult compliance experts)

3. **Advanced Threat Detection**
   - Machine learning-based anomaly detection
   - Behavioral analysis
   (Use specialized security tools)

4. **DDoS Mitigation**
   - Volumetric attack prevention
   - CDN configuration
   (Use Cloudflare, AWS Shield)

5. **Physical Security**
   - Data center security
   - Hardware security modules (HSM)
   (Infrastructure team responsibility)

6. **Incident Response**
   - Forensics, breach investigation
   - Disaster recovery planning
   (Create separate IR plan)

7. **Cryptocurrency/Blockchain Security**
   - Wallet security, smart contract audits
   (Not applicable to Todo app)

---

## Skill Authority

- **Version:** 1.0.0
- **Created:** 2026-01-01
- **Target:** Full-stack Todo application (production-grade)
- **Scope:** OWASP Top 10 mitigations, encryption standards, authentication hardening, API security, database security, security monitoring, vulnerability prevention
- **Audience:** Security engineers, Backend developers implementing security controls, DevOps teams hardening production, Compliance teams ensuring security baseline
