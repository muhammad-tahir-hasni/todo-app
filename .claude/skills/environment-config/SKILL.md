---
name: environment-config
description: Use this skill before writing configuration code, setting up deployment environments, introducing new services or integrations, or debugging environment-related issues. Enforces safe, consistent configuration practices across development, staging, and production.
---

# Environment Configuration Skill

## Environment Separation Strategy

### Three-Tier Environment Model

```
Development → Staging → Production
(local)       (cloud)   (cloud)
```

**Development (Local)**
- Running on developer machines
- Uses local database (SQLite or local PostgreSQL)
- Relaxed CORS, verbose logging, hot reload enabled
- Safe to use mock/test data
- Debug tools enabled

**Staging (Cloud)**
- Production-like environment for final validation
- Uses dedicated staging database (PostgreSQL)
- Production-equivalent configuration (CORS, logging, security)
- Can use anonymized production data
- Performance monitoring enabled

**Production (Cloud)**
- Live user-facing environment
- Production database with backups
- Strict security, minimal logging, rate limiting enabled
- Real user data
- Full observability stack

### Environment Detection

**Backend (Python):**
```python
# app/core/config.py
import os
from enum import Enum

class Environment(str, Enum):
    DEVELOPMENT = "development"
    STAGING = "staging"
    PRODUCTION = "production"

def get_environment() -> Environment:
    env = os.getenv("APP_ENV", "development").lower()
    return Environment(env)

def is_production() -> bool:
    return get_environment() == Environment.PRODUCTION
```

**Frontend (JavaScript):**
```javascript
// src/config/environment.js
export const ENVIRONMENTS = {
  DEVELOPMENT: 'development',
  STAGING: 'staging',
  PRODUCTION: 'production',
};

export function getEnvironment() {
  return import.meta.env.VITE_APP_ENV || 'development';
}

export function isProduction() {
  return getEnvironment() === ENVIRONMENTS.PRODUCTION;
}
```

## Variable Naming Conventions

### General Rules

**Format:** `COMPONENT_CATEGORY_NAME`

- **COMPONENT**: Service identifier (APP, DB, API, REDIS, etc.)
- **CATEGORY**: Functional grouping (HOST, PORT, URL, etc.)
- **NAME**: Specific descriptor (TIMEOUT, MAX_CONNECTIONS, etc.)

**Examples:**
- `APP_ENV` (application environment)
- `DB_HOST` (database host)
- `API_BASE_URL` (API base URL)
- `REDIS_MAX_CONNECTIONS` (Redis connection pool size)
- `JWT_SECRET_KEY` (JWT signing secret)

### Required Prefixes by Component

**Application:**
- `APP_*` - Application-level configuration
- `LOG_*` - Logging configuration
- `DEBUG_*` - Debug flags

**Database:**
- `DB_*` - Primary database configuration
- `DATABASE_URL` - Full connection string (exception to prefix rule)

**API/Backend:**
- `API_*` - API server configuration
- `CORS_*` - CORS configuration
- `RATE_LIMIT_*` - Rate limiting

**Frontend:**
- `VITE_*` - Vite/build tool prefix (framework requirement)
- All frontend env vars MUST start with `VITE_` to be exposed

**External Services:**
- `SMTP_*` - Email service
- `REDIS_*` - Cache service
- `S3_*` - Object storage
- `STRIPE_*` - Payment service

### Naming Patterns

**Boolean Flags:**
- Use `ENABLE_` or `DISABLE_` prefix
- Examples: `ENABLE_DEBUG`, `DISABLE_RATE_LIMITING`

**Secrets:**
- Use `*_SECRET` or `*_KEY` or `*_TOKEN` suffix
- Examples: `JWT_SECRET_KEY`, `API_AUTH_TOKEN`, `DB_PASSWORD`

**URLs:**
- Use `*_URL` suffix for full URLs
- Use `*_HOST` and `*_PORT` for separate components
- Examples: `API_BASE_URL`, `DB_HOST`, `DB_PORT`

**Timeouts/Durations:**
- Use `*_TIMEOUT` or `*_DURATION` suffix
- Include unit in name if not obvious: `*_TIMEOUT_MS`, `*_CACHE_TTL_SECONDS`
- Examples: `API_REQUEST_TIMEOUT`, `JWT_EXPIRY_SECONDS`

**Limits/Thresholds:**
- Use `*_LIMIT`, `*_MAX`, `*_MIN` prefix/suffix
- Examples: `MAX_UPLOAD_SIZE`, `RATE_LIMIT_PER_MINUTE`, `MIN_PASSWORD_LENGTH`

## Frontend Configuration Rules

### Visibility and Security

**CRITICAL:** Only variables prefixed with `VITE_` are exposed to the browser.

**NEVER expose in frontend:**
- Database credentials
- API secrets or private keys
- Internal service URLs (backend-to-backend)
- Encryption keys
- Third-party API secrets

**Safe to expose in frontend:**
- Public API URLs (user-facing endpoints)
- Feature flags (UI behavior)
- Public analytics IDs (Google Analytics, Sentry DSN)
- Build information (version, environment name)

### Frontend Environment Files

```
frontend/
  .env.example              # Template (committed to git)
  .env.development          # Local development (gitignored)
  .env.staging              # Staging build (gitignored)
  .env.production           # Production build (gitignored)
```

### Frontend .env.example Template

```bash
# Environment identifier
VITE_APP_ENV=development

# API Configuration
VITE_API_BASE_URL=http://localhost:8000

# Feature Flags
VITE_ENABLE_DEBUG_PANEL=false
VITE_ENABLE_ANALYTICS=false

# Limits
VITE_MAX_TODO_TITLE_LENGTH=200
VITE_MAX_TODO_DESCRIPTION_LENGTH=2000

# Build Information
VITE_APP_VERSION=1.0.0
VITE_BUILD_TIMESTAMP=
```

### Frontend Configuration Loading

```javascript
// src/config/index.js

// Type-safe configuration object
const config = {
  env: import.meta.env.VITE_APP_ENV || 'development',
  api: {
    baseUrl: import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000',
  },
  features: {
    debugPanel: import.meta.env.VITE_ENABLE_DEBUG_PANEL === 'true',
    analytics: import.meta.env.VITE_ENABLE_ANALYTICS === 'true',
  },
  limits: {
    maxTodoTitleLength: parseInt(import.meta.env.VITE_MAX_TODO_TITLE_LENGTH || '200'),
    maxTodoDescriptionLength: parseInt(import.meta.env.VITE_MAX_TODO_DESCRIPTION_LENGTH || '2000'),
  },
  version: import.meta.env.VITE_APP_VERSION || 'unknown',
};

// Validation on startup
function validateConfig() {
  if (!config.api.baseUrl) {
    throw new Error('VITE_API_BASE_URL is required');
  }
  if (config.limits.maxTodoTitleLength < 1) {
    throw new Error('VITE_MAX_TODO_TITLE_LENGTH must be positive');
  }
}

validateConfig();

export default config;
```

### Frontend Configuration Usage

```javascript
// In components - import centralized config
import config from '../config';

async function fetchTodos() {
  const response = await fetch(`${config.api.baseUrl}/api/todos`);
  // ...
}

// For feature flags
if (config.features.debugPanel) {
  // Render debug panel
}
```

## Backend Configuration Rules

### Backend Environment Files

```
backend/
  .env.example              # Template (committed to git)
  .env.development          # Local development (gitignored)
  .env.test                 # Test environment (gitignored)
  .env.staging              # Staging (gitignored, deployed via CI/CD)
  .env.production           # Production (gitignored, deployed via CI/CD)
```

### Backend .env.example Template

```bash
# ============================================
# APPLICATION
# ============================================
APP_ENV=development
APP_NAME=todo-api
APP_VERSION=1.0.0
DEBUG=true
LOG_LEVEL=INFO

# ============================================
# SERVER
# ============================================
API_HOST=0.0.0.0
API_PORT=8000
API_WORKERS=4

# ============================================
# DATABASE
# ============================================
# For development: SQLite
DATABASE_URL=sqlite:///./todos.db

# For staging/production: PostgreSQL
# DATABASE_URL=postgresql://user:password@host:5432/dbname

DB_POOL_SIZE=5
DB_MAX_OVERFLOW=10
DB_POOL_TIMEOUT=30
DB_ECHO_SQL=false

# ============================================
# SECURITY
# ============================================
# CRITICAL: Generate secure random values for production
# Use: python -c "import secrets; print(secrets.token_urlsafe(32))"
SECRET_KEY=change-me-in-production
JWT_SECRET_KEY=change-me-in-production
JWT_ALGORITHM=HS256
JWT_EXPIRY_SECONDS=3600

# ============================================
# CORS
# ============================================
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
CORS_ALLOW_CREDENTIALS=true

# ============================================
# RATE LIMITING
# ============================================
ENABLE_RATE_LIMITING=false
RATE_LIMIT_PER_MINUTE=60

# ============================================
# EXTERNAL SERVICES (Optional)
# ============================================
# SMTP_HOST=
# SMTP_PORT=587
# SMTP_USER=
# SMTP_PASSWORD=
# SMTP_FROM_EMAIL=

# REDIS_URL=redis://localhost:6379/0
# REDIS_MAX_CONNECTIONS=10

# ============================================
# MONITORING (Optional)
# ============================================
# SENTRY_DSN=
# SENTRY_ENVIRONMENT=development
# SENTRY_TRACES_SAMPLE_RATE=0.1
```

### Backend Configuration Loading (Pydantic)

```python
# app/core/config.py
from typing import Optional, List
from pydantic import Field, field_validator, ConfigDict
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    """
    Application configuration loaded from environment variables.

    All variables are loaded from .env file or environment.
    Validation happens at startup to fail fast.
    """

    # Application
    app_env: str = Field(default="development", alias="APP_ENV")
    app_name: str = Field(default="todo-api", alias="APP_NAME")
    debug: bool = Field(default=False, alias="DEBUG")
    log_level: str = Field(default="INFO", alias="LOG_LEVEL")

    # Server
    api_host: str = Field(default="0.0.0.0", alias="API_HOST")
    api_port: int = Field(default=8000, alias="API_PORT", ge=1, le=65535)
    api_workers: int = Field(default=4, alias="API_WORKERS", ge=1)

    # Database
    database_url: str = Field(..., alias="DATABASE_URL")  # Required
    db_pool_size: int = Field(default=5, alias="DB_POOL_SIZE", ge=1)
    db_max_overflow: int = Field(default=10, alias="DB_MAX_OVERFLOW", ge=0)
    db_echo_sql: bool = Field(default=False, alias="DB_ECHO_SQL")

    # Security - REQUIRED in production
    secret_key: str = Field(..., alias="SECRET_KEY", min_length=32)
    jwt_secret_key: str = Field(..., alias="JWT_SECRET_KEY", min_length=32)
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    jwt_expiry_seconds: int = Field(default=3600, alias="JWT_EXPIRY_SECONDS", ge=60)

    # CORS
    cors_origins: List[str] = Field(
        default=["http://localhost:3000"],
        alias="CORS_ORIGINS"
    )
    cors_allow_credentials: bool = Field(default=True, alias="CORS_ALLOW_CREDENTIALS")

    # Rate Limiting
    enable_rate_limiting: bool = Field(default=False, alias="ENABLE_RATE_LIMITING")
    rate_limit_per_minute: int = Field(default=60, alias="RATE_LIMIT_PER_MINUTE", ge=1)

    # External Services (Optional)
    redis_url: Optional[str] = Field(default=None, alias="REDIS_URL")
    sentry_dsn: Optional[str] = Field(default=None, alias="SENTRY_DSN")

    model_config = ConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="forbid"  # Fail if unknown variables present
    )

    @field_validator("cors_origins", mode="before")
    @classmethod
    def parse_cors_origins(cls, v):
        """Parse comma-separated CORS origins."""
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(",")]
        return v

    @field_validator("secret_key", "jwt_secret_key")
    @classmethod
    def validate_secrets_in_production(cls, v, info):
        """Ensure secrets are changed from defaults in production."""
        if info.data.get("app_env") == "production":
            if "change-me" in v.lower():
                raise ValueError(f"{info.field_name} must be changed in production")
        return v

    @property
    def is_production(self) -> bool:
        return self.app_env.lower() == "production"

    @property
    def is_development(self) -> bool:
        return self.app_env.lower() == "development"

# Singleton instance
settings = Settings()
```

### Backend Configuration Usage

```python
# In application code
from app.core.config import settings

# Use configuration
DATABASE_URL = settings.database_url
DEBUG_MODE = settings.debug

# Conditional behavior based on environment
if settings.is_production:
    # Production-specific logic
    enable_monitoring()
else:
    # Development helpers
    enable_debug_toolbar()
```

## Secret Management Strategy

### Development Environment
- Use `.env.development` with placeholder values
- Safe to use weak/fake secrets locally
- Example: `SECRET_KEY=dev-secret-not-for-production`

### Staging/Production Environments
- **NEVER commit real secrets to git**
- Use environment variables injected by deployment platform
- Options (in order of preference):
  1. **Cloud provider secret managers** (AWS Secrets Manager, GCP Secret Manager)
  2. **CI/CD platform secrets** (GitHub Actions secrets, GitLab CI variables)
  3. **Container orchestration secrets** (Kubernetes secrets, Docker secrets)
  4. **Encrypted .env files** (git-crypt, Ansible Vault) - last resort

### Secret Generation

**For production secrets, generate cryptographically secure random values:**

```bash
# Python (recommended for this project)
python -c "import secrets; print(secrets.token_urlsafe(32))"

# OpenSSL (alternative)
openssl rand -base64 32

# Node.js (alternative)
node -e "console.log(require('crypto').randomBytes(32).toString('base64'))"
```

### Secret Rotation Policy
- Rotate secrets every 90 days in production
- Immediate rotation if potential exposure detected
- Support multiple valid secrets during rotation (zero-downtime)

### Secret Validation Rules

**Backend must validate at startup:**
```python
def validate_production_secrets():
    """Fail fast if secrets are insecure in production."""
    if not settings.is_production:
        return

    insecure_defaults = [
        "change-me",
        "dev-secret",
        "test-secret",
        "secret",
        "password"
    ]

    for default in insecure_defaults:
        if default in settings.secret_key.lower():
            raise ValueError("Production SECRET_KEY uses insecure default value")
        if default in settings.jwt_secret_key.lower():
            raise ValueError("Production JWT_SECRET_KEY uses insecure default value")

    if len(settings.secret_key) < 32:
        raise ValueError("SECRET_KEY must be at least 32 characters")
```

## Configuration Validation

### Startup Validation

**Both frontend and backend must validate configuration on startup and fail fast.**

**Backend validation checklist:**
- [ ] All required variables present
- [ ] Database connection successful
- [ ] Secrets meet minimum length/complexity
- [ ] URLs are well-formed
- [ ] Numeric values within valid ranges
- [ ] CORS origins are valid URLs
- [ ] Production secrets not using defaults

**Frontend validation checklist:**
- [ ] API base URL is reachable
- [ ] Required feature flags have valid values
- [ ] Numeric limits are positive integers
- [ ] Environment matches expected value (dev/staging/prod)

### Validation Error Handling

```python
# Backend - fail at startup
try:
    settings = Settings()
    validate_production_secrets()
    validate_database_connection()
except ValidationError as e:
    logger.critical(f"Configuration validation failed: {e}")
    sys.exit(1)
```

```javascript
// Frontend - fail at build/startup
try {
  validateConfig();
} catch (error) {
  console.error('Configuration validation failed:', error);
  // In production, show user-friendly error page
  // In development, show detailed error
  if (config.env === 'production') {
    document.body.innerHTML = '<h1>Application configuration error</h1>';
  } else {
    throw error;
  }
}
```

## Default Values Strategy

### Required vs Optional

**Required (no default):**
- Database connection strings
- Security secrets in production
- API base URLs
- Service-specific credentials

**Optional (with safe defaults):**
- Server ports (8000, 3000)
- Pool sizes (5, 10)
- Timeouts (30s, 60s)
- Log levels (INFO)
- Feature flags (false/disabled)

### Environment-Specific Defaults

```python
# Different defaults per environment
class Settings(BaseSettings):
    @property
    def default_db_pool_size(self) -> int:
        if self.is_production:
            return 20  # Higher in production
        return 5       # Lower in development

    @property
    def default_log_level(self) -> str:
        if self.is_production:
            return "WARNING"  # Less verbose
        return "DEBUG"        # More verbose in dev
```

### Fail-Safe Defaults

**Always default to the safer/more restrictive option:**
- Rate limiting: `ENABLE_RATE_LIMITING=true` (default enabled)
- Debug mode: `DEBUG=false` (default disabled)
- CORS: Empty origins list (default deny)
- SQL echo: `DB_ECHO_SQL=false` (default quiet)

## Configuration Loading Precedence

### Priority Order (Highest to Lowest)

1. **Environment variables** (set in shell/container)
2. **`.env` file** (in application directory)
3. **Default values** (in code)

**Example:**
```bash
# If both are set:
export API_PORT=9000              # This wins (environment variable)
echo "API_PORT=8000" >> .env      # This is ignored
```

### Environment File Loading

**Backend (Python):**
```python
# Explicit .env file selection based on APP_ENV
import os
from dotenv import load_dotenv

env = os.getenv("APP_ENV", "development")
env_file = f".env.{env}"

if os.path.exists(env_file):
    load_dotenv(env_file)
else:
    load_dotenv(".env")  # Fallback to default
```

**Frontend (Vite):**
```javascript
// Vite automatically loads .env.[mode] files
// Run with: vite --mode production
// Loads: .env.production

// Override with environment variables
// VITE_API_BASE_URL=https://api.example.com npm run build
```

## Anti-Patterns to Avoid

### 1. Hardcoded Configuration
```python
# WRONG - hardcoded values
API_URL = "http://localhost:8000"
DB_HOST = "localhost"

# CORRECT - from environment
API_URL = os.getenv("API_BASE_URL")
DB_HOST = settings.db_host
```

### 2. Committing Secrets
```bash
# WRONG - real secrets in .env (committed)
.env  # Contains: SECRET_KEY=actual-production-secret

# CORRECT - template only
.env.example  # Contains: SECRET_KEY=change-me-in-production
.gitignore    # Excludes: .env, .env.*, !.env.example
```

### 3. Environment Detection by URL
```javascript
// WRONG - detecting environment by URL
const isProduction = window.location.hostname === 'example.com';

// CORRECT - explicit environment variable
const isProduction = import.meta.env.VITE_APP_ENV === 'production';
```

### 4. Frontend Database Configuration
```javascript
// WRONG - database config in frontend
const DATABASE_URL = import.meta.env.VITE_DATABASE_URL;

// CORRECT - only backend has database config
// Frontend only knows public API URL
const API_URL = import.meta.env.VITE_API_BASE_URL;
```

### 5. Default Secrets in Production
```python
# WRONG - weak default allowed in production
SECRET_KEY = os.getenv("SECRET_KEY", "default-secret")

# CORRECT - fail if missing in production
SECRET_KEY = os.getenv("SECRET_KEY")
if not SECRET_KEY and settings.is_production:
    raise ValueError("SECRET_KEY required in production")
```

### 6. Type Confusion
```python
# WRONG - using strings as booleans
DEBUG = os.getenv("DEBUG")  # Returns "false" string, which is truthy!

# CORRECT - explicit boolean conversion
DEBUG = os.getenv("DEBUG", "false").lower() in ("true", "1", "yes")
```

### 7. Missing Validation
```python
# WRONG - using values without validation
API_PORT = int(os.getenv("API_PORT"))  # Crashes if empty or invalid

# CORRECT - validate and provide defaults
API_PORT = int(os.getenv("API_PORT", "8000"))
if not (1 <= API_PORT <= 65535):
    raise ValueError(f"Invalid API_PORT: {API_PORT}")
```

## .gitignore Configuration

**CRITICAL: Add to .gitignore immediately**

```gitignore
# Environment files (NEVER commit real secrets)
.env
.env.local
.env.development
.env.test
.env.staging
.env.production

# Exception: template is safe to commit
!.env.example

# Database files (development)
*.db
*.sqlite
*.sqlite3

# Logs (may contain sensitive data)
*.log
logs/
```

## Configuration Checklist

### Before Committing Code
- [ ] No hardcoded secrets in code
- [ ] `.env.example` is up to date
- [ ] Real `.env` files are gitignored
- [ ] Configuration validates on startup
- [ ] Default values are safe/restrictive

### Before Deploying to Staging/Production
- [ ] All required variables documented
- [ ] Secrets rotated from development values
- [ ] Environment-specific `.env` file prepared
- [ ] Database connection tested
- [ ] CORS origins updated for deployment domain
- [ ] Rate limiting enabled
- [ ] Debug mode disabled
- [ ] Logging configured appropriately

### After Configuration Changes
- [ ] `.env.example` updated
- [ ] Documentation updated
- [ ] Validation logic updated
- [ ] Team notified of new required variables

## Skill Authority

This skill defines the authoritative configuration strategy for the Todo application. All configuration code must comply with these rules.

**Version**: 1.0.0
**Created**: 2025-12-31
**Precedence**: Overrides framework defaults for security and consistency
