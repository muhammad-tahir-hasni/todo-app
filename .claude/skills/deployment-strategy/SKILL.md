---
name: deployment-strategy
description: Use this skill when preparing code for production release, introducing new deployment environments, automating CI/CD workflows, or when multiple developers or teams deploy to shared environments. Defines deployment environments, cloud conventions, release process, rollback guidelines, CI/CD integration, and environment-specific configuration.
---

# Deployment Strategy Skill

## Core Deployment Principles

### 1. Predictability
- Deployments follow consistent, documented process
- Same steps work every time
- No surprises in production
- Automated as much as possible

### 2. Reproducibility
- Infrastructure as code (declarative)
- Version-controlled configurations
- Same result from same inputs
- Environment parity (dev/staging/prod similar)

### 3. Rollback Capability
- Every deployment can be reversed
- Database migrations are reversible
- Previous versions always available
- Rollback tested regularly

### 4. Zero-Downtime Deployments
- No service interruptions for users
- Graceful shutdown and startup
- Database migrations compatible with old code
- Feature flags for gradual rollout

### 5. Observability
- Deployments are logged and tracked
- Health checks before and after
- Metrics and monitoring in place
- Alerts for deployment failures

## Environment Strategy

### Environment Types

**Development (Local)**
```
Purpose:     Individual developer machines
Hosting:     Localhost
Database:    SQLite or local PostgreSQL
API:         http://localhost:8000
Frontend:    http://localhost:3000
Secrets:     .env.development (not committed)
Deployment:  Manual (npm run dev, uvicorn --reload)
```

**Staging (Cloud)**
```
Purpose:     Pre-production testing, QA validation
Hosting:     Cloud platform (AWS, Render, etc.)
Database:    PostgreSQL (dedicated staging instance)
API:         https://api-staging.example.com
Frontend:    https://staging.example.com
Secrets:     Environment variables in platform
Deployment:  Automated (on merge to develop branch)
Data:        Anonymized copy of production or test data
```

**Production (Cloud)**
```
Purpose:     Live user-facing environment
Hosting:     Cloud platform (AWS, Render, etc.)
Database:    PostgreSQL (production instance with backups)
API:         https://api.example.com
Frontend:    https://app.example.com
Secrets:     Environment variables in platform (encrypted)
Deployment:  Automated (on tag/release or merge to main)
Data:        Real user data
```

### Environment Configuration Matrix

```
| Config Item       | Development  | Staging      | Production   |
|-------------------|--------------|--------------|--------------|
| DEBUG             | true         | true         | false        |
| LOG_LEVEL         | DEBUG        | INFO         | WARNING      |
| DATABASE_URL      | sqlite:///   | postgresql:// | postgresql:// |
| CORS_ORIGINS      | localhost:*  | staging.com  | app.com      |
| RATE_LIMITING     | disabled     | enabled      | enabled      |
| ERROR_REPORTING   | console      | Sentry       | Sentry       |
| SSL/HTTPS         | optional     | required     | required     |
| BACKUPS           | none         | daily        | hourly       |
```

### Environment Parity

**Keep environments similar:**
- Same OS and runtime versions (Node 18, Python 3.10)
- Same database type (PostgreSQL everywhere)
- Same dependency versions (lock files)
- Same configuration structure (.env format)

**Differences to manage:**
- Database size (production larger)
- Performance (production scaled higher)
- Secrets (different per environment)
- Third-party integrations (sandbox vs production)

## Cloud Platform Options

### Platform Selection Criteria

**For Todo App (Recommended):**

**Backend (Python/FastAPI):**
- **Render** (Simple, affordable, good for small apps)
- **Railway** (Developer-friendly, automatic deployments)
- **Fly.io** (Global edge deployment, Docker-based)
- AWS Elastic Beanstalk (More complex, enterprise-scale)

**Frontend (React/Vite):**
- **Vercel** (Excellent for React, automatic previews)
- **Netlify** (Great for static sites, edge functions)
- **Cloudflare Pages** (Fast, global CDN)
- AWS S3 + CloudFront (More manual setup)

**Database:**
- **Render PostgreSQL** (Integrated with backend)
- **Railway PostgreSQL** (Same as above)
- **Supabase** (PostgreSQL with additional features)
- AWS RDS (Enterprise-grade, more expensive)

### Recommended Stack for Todo App

**Option 1: Simplest (All-in-One)**
```
Backend:   Render (Web Service + PostgreSQL)
Frontend:  Vercel (Static site deployment)
Secrets:   Platform environment variables
Cost:      ~$7-15/month (Render $7 + Vercel free)
```

**Option 2: Developer-Friendly**
```
Backend:   Railway (Web Service + PostgreSQL)
Frontend:  Netlify (Static site deployment)
Secrets:   Platform environment variables
Cost:      ~$5-10/month (Railway usage-based + Netlify free)
```

**Option 3: Enterprise (More Control)**
```
Backend:   AWS Elastic Beanstalk
Database:  AWS RDS PostgreSQL
Frontend:  AWS S3 + CloudFront
Secrets:   AWS Secrets Manager
Cost:      ~$25-50/month (depends on usage)
```

### Platform-Agnostic Deployment Requirements

**All platforms must support:**
- Environment variables (configuration)
- PostgreSQL database (or easy connection)
- HTTPS/SSL (automatic certificates)
- Custom domains (optional but recommended)
- Health check endpoints
- Graceful shutdown (SIGTERM handling)
- Automatic restarts on failure

## Release Process

### Semantic Versioning

**Format:** `MAJOR.MINOR.PATCH`

```
v1.0.0 → v1.0.1   # Bug fix (backward compatible)
v1.0.0 → v1.1.0   # New feature (backward compatible)
v1.0.0 → v2.0.0   # Breaking change (not backward compatible)
```

**Pre-release versions:**
```
v1.0.0-alpha.1    # Alpha release
v1.0.0-beta.1     # Beta release
v1.0.0-rc.1       # Release candidate
```

**When to Increment:**
- **PATCH**: Bug fixes only
- **MINOR**: New features, backward compatible
- **MAJOR**: Breaking changes, API changes, schema changes

### Version Tagging Strategy

**Git Tags:**
```bash
# Create tag
git tag -a v1.0.0 -m "Release version 1.0.0"

# Push tag to remote
git push origin v1.0.0

# List tags
git tag -l

# Delete tag (if mistake)
git tag -d v1.0.0
git push origin --delete v1.0.0
```

**Tag Triggers Deployment:**
```yaml
# GitHub Actions example
on:
  push:
    tags:
      - 'v*.*.*'  # Triggers on version tags
```

### Changelog Management

**Keep CHANGELOG.md:**
```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/).

## [Unreleased]
### Added
- New todo filtering by date range

### Fixed
- Todo deletion race condition

## [1.1.0] - 2025-12-31
### Added
- User authentication with JWT
- Password reset functionality

### Changed
- Updated UI with new design system

### Fixed
- Fixed todo status update bug

## [1.0.0] - 2025-01-01
### Added
- Initial release
- Basic todo CRUD operations
- Todo status management
```

**Update on Each Release:**
1. Move "Unreleased" items to new version
2. Add release date
3. Link version to GitHub release
4. Commit changelog with release

### Release Checklist

**Before Creating Release:**
- [ ] All tests pass (unit, integration, E2E)
- [ ] Code reviewed and approved
- [ ] CHANGELOG.md updated
- [ ] Version number incremented (package.json, setup.py)
- [ ] Documentation updated
- [ ] Database migrations tested (up and down)
- [ ] Staging deployment verified
- [ ] Security scan completed (no vulnerabilities)
- [ ] Performance benchmarks met
- [ ] Backup of production database

**Creating Release:**
- [ ] Create release branch: `release/v1.1.0`
- [ ] Final testing on release branch
- [ ] Merge to main via PR
- [ ] Tag main with version: `git tag v1.1.0`
- [ ] Push tag: `git push origin v1.1.0`
- [ ] Create GitHub release with notes
- [ ] Automated deployment triggered

**After Release:**
- [ ] Verify deployment successful
- [ ] Run smoke tests on production
- [ ] Monitor error rates
- [ ] Monitor performance metrics
- [ ] Check user feedback channels
- [ ] Merge release branch back to develop (if using Git Flow)

## Deployment Methods

### Blue-Green Deployment

**Concept:**
- Two identical environments (Blue and Green)
- Blue is currently live
- Deploy to Green
- Switch traffic from Blue to Green
- Keep Blue for instant rollback

**Benefits:**
- Zero downtime
- Instant rollback (switch back to Blue)
- Full testing before switch

**Drawbacks:**
- Requires double infrastructure (expensive)
- Database migrations tricky (shared or separate?)

**When to Use:**
- High-traffic applications
- Zero-downtime requirement
- Budget allows double infrastructure

### Rolling Deployment

**Concept:**
- Update instances one at a time
- Keep some instances running old version
- Gradually replace all instances
- Load balancer routes to healthy instances

**Benefits:**
- No downtime
- No extra infrastructure
- Gradual rollout

**Drawbacks:**
- Slower rollout
- Two versions running simultaneously
- Database migrations must be compatible with both

**When to Use:**
- Multiple server instances
- Standard cloud deployments
- Most web applications

### Canary Deployment

**Concept:**
- Deploy to small subset of users first (5-10%)
- Monitor for errors or issues
- Gradually increase to 25%, 50%, 100%
- Rollback if issues detected

**Benefits:**
- Catch issues early (limited user impact)
- Gradual validation
- Easy rollback before full deployment

**Drawbacks:**
- Requires traffic routing capability
- More complex setup
- Longer deployment time

**When to Use:**
- High-risk changes
- Large user base
- Critical production applications

### Feature Flags (Gradual Rollout)

**Concept:**
- Deploy code with features disabled
- Enable features via configuration
- Control feature access per user/percentage
- No redeployment to enable/disable

**Benefits:**
- Deploy anytime, enable when ready
- A/B testing capabilities
- Instant disable if issues
- No rollback needed

**Drawbacks:**
- Code complexity (if/else flags)
- Technical debt (remove old flags)
- Requires feature flag service

**When to Use:**
- Large features (risky to deploy all at once)
- A/B testing requirements
- Gradual user rollout needed

**Recommendation for Todo App:**
- Start: Rolling deployment (simplest)
- Later: Add feature flags (for major features)
- If budget allows: Blue-green (zero downtime)

## Rollback and Recovery

### When to Rollback

**Immediate Rollback:**
- Critical bug affecting all users
- Data corruption or loss
- Security vulnerability introduced
- Application completely broken
- Database connection failures

**Monitor and Decide:**
- Increased error rates (> 5%)
- Performance degradation (> 50% slower)
- User complaints about specific feature
- Partial functionality broken

**Do Not Rollback:**
- Minor UI issues (can fix forward)
- Single user reports (may be user error)
- Non-critical features broken
- Issues already identified and fixing

### Rollback Strategies

**Application Rollback:**
```bash
# Method 1: Redeploy previous version
git checkout v1.0.0
./deploy.sh production

# Method 2: Use platform rollback
# Render: Rollback in dashboard
# Railway: Redeploy previous deployment
# AWS: Redeploy previous version

# Method 3: Switch DNS/Load balancer (Blue-Green)
# Point traffic back to previous environment
```

**Database Rollback (Careful!):**
```bash
# Only if migration reversible
alembic downgrade -1

# If irreversible
# 1. Stop application
# 2. Restore from backup
# 3. Deploy previous application version
# 4. Resume application
```

**Rollback Checklist:**
- [ ] Identify issue severity
- [ ] Decide: rollback or fix forward
- [ ] Notify team of rollback
- [ ] Stop ongoing deployments
- [ ] Execute rollback procedure
- [ ] Verify rollback successful
- [ ] Run smoke tests
- [ ] Monitor error rates
- [ ] Notify users (if needed)
- [ ] Document issue and rollback
- [ ] Plan fix for next deployment

### Data Migration Considerations

**Safe Migration (No Rollback Issues):**
```sql
-- Adding nullable column (safe)
ALTER TABLE todos ADD COLUMN priority VARCHAR(20);

-- Adding index (safe)
CREATE INDEX idx_todos_priority ON todos(priority);

-- Adding table (safe, old code ignores it)
CREATE TABLE todo_tags (...);
```

**Risky Migration (Rollback Issues):**
```sql
-- Removing column (old code will break)
ALTER TABLE todos DROP COLUMN description;

-- Renaming column (old code will break)
ALTER TABLE todos RENAME COLUMN status TO state;

-- Adding NOT NULL constraint (inserts will fail)
ALTER TABLE todos ALTER COLUMN priority SET NOT NULL;
```

**Multi-Step Migration for Breaking Changes:**
```sql
-- Step 1: Deploy with dual reads (old and new column)
ALTER TABLE todos ADD COLUMN state VARCHAR(20);
UPDATE todos SET state = status;
-- Deploy code that reads from status, writes to both

-- Step 2: After verification, switch to new column
-- Deploy code that reads from state, writes to both

-- Step 3: Remove old column
ALTER TABLE todos DROP COLUMN status;
-- Deploy code that only uses state
```

### Recovery Procedures

**Database Backup and Restore:**
```bash
# Backup (automated, before deployment)
pg_dump -h $DB_HOST -U $DB_USER $DB_NAME > backup_$(date +%Y%m%d_%H%M%S).sql

# Restore (if needed)
psql -h $DB_HOST -U $DB_USER $DB_NAME < backup_20251231_120000.sql
```

**Health Check Endpoints:**
```python
# Backend health check
@router.get("/health")
def health_check():
    try:
        # Check database connection
        db.execute("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}
```

## CI/CD Integration

### Pipeline Stages

**Full CI/CD Pipeline:**
```
Code Push → Build → Test → Deploy to Staging → Test → Deploy to Production
```

**Detailed Stages:**

**1. Code Quality (On Every PR):**
```yaml
- Checkout code
- Install dependencies
- Run linter (ESLint, Ruff)
- Run type checker (TypeScript, mypy)
- Run security scan (npm audit, safety)
- Report results
```

**2. Build (On Every PR):**
```yaml
- Checkout code
- Install dependencies
- Build frontend (npm run build)
- Build backend (package Python app)
- Cache build artifacts
```

**3. Test (On Every PR):**
```yaml
- Checkout code
- Install dependencies
- Run unit tests
- Run integration tests
- Generate coverage report
- Require 80% coverage
```

**4. Deploy to Staging (On Merge to Main):**
```yaml
- Checkout code
- Build application
- Run database migrations (staging)
- Deploy backend to staging
- Deploy frontend to staging
- Run smoke tests
- Notify team
```

**5. Deploy to Production (On Git Tag):**
```yaml
- Checkout code
- Run full test suite
- Backup production database
- Build application
- Run database migrations (production)
- Deploy backend to production
- Deploy frontend to production
- Run smoke tests
- Monitor for errors
- Notify team
- Create GitHub release
```

### GitHub Actions Example

```yaml
# .github/workflows/deploy-production.yml
name: Deploy to Production

on:
  push:
    tags:
      - 'v*.*.*'

jobs:
  deploy:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Backup Database
        run: ./scripts/backup-database.sh
        env:
          DATABASE_URL: ${{ secrets.PROD_DATABASE_URL }}

      - name: Run Tests
        run: |
          npm install
          npm run test

      - name: Build Frontend
        run: |
          cd frontend
          npm run build

      - name: Deploy Backend
        run: ./scripts/deploy-backend.sh
        env:
          RENDER_API_KEY: ${{ secrets.RENDER_API_KEY }}

      - name: Run Database Migrations
        run: alembic upgrade head
        env:
          DATABASE_URL: ${{ secrets.PROD_DATABASE_URL }}

      - name: Deploy Frontend
        run: ./scripts/deploy-frontend.sh
        env:
          VERCEL_TOKEN: ${{ secrets.VERCEL_TOKEN }}

      - name: Smoke Tests
        run: ./scripts/smoke-tests.sh
        env:
          API_URL: https://api.example.com

      - name: Notify Team
        run: ./scripts/notify-slack.sh "Production deployment v${{ github.ref_name }} completed"
```

### Deployment Secrets Management

**GitHub Secrets:**
```
PROD_DATABASE_URL           # Production database connection
RENDER_API_KEY              # Render deployment key
VERCEL_TOKEN                # Vercel deployment token
SECRET_KEY                  # Application secret key
SLACK_WEBHOOK_URL           # Notifications
```

**Platform Environment Variables:**
```
# Render/Railway/etc. dashboard
DATABASE_URL=postgresql://...
SECRET_KEY=...
JWT_SECRET_KEY=...
CORS_ORIGINS=https://app.example.com
LOG_LEVEL=WARNING
```

**Never Commit:**
- API keys
- Database passwords
- Secret keys
- OAuth tokens
- Private keys

## Environment-Specific Configuration

### Configuration Management

**Development (.env.development):**
```env
# Local development
APP_ENV=development
DEBUG=true
LOG_LEVEL=DEBUG

DATABASE_URL=sqlite:///./todos.db
# Or: postgresql://localhost:5432/todos_dev

API_HOST=0.0.0.0
API_PORT=8000

CORS_ORIGINS=http://localhost:3000,http://localhost:5173

# No secrets needed (or use dummy values)
SECRET_KEY=dev-secret-not-for-production
JWT_SECRET_KEY=dev-jwt-secret
```

**Staging (Platform Environment Variables):**
```env
APP_ENV=staging
DEBUG=true
LOG_LEVEL=INFO

DATABASE_URL=postgresql://user:pass@staging-db:5432/todos_staging

API_HOST=0.0.0.0
API_PORT=8000

CORS_ORIGINS=https://staging.example.com

# Real secrets (from platform)
SECRET_KEY=<generated-secret>
JWT_SECRET_KEY=<generated-secret>
```

**Production (Platform Environment Variables):**
```env
APP_ENV=production
DEBUG=false
LOG_LEVEL=WARNING

DATABASE_URL=postgresql://user:pass@prod-db:5432/todos_production

API_HOST=0.0.0.0
API_PORT=8000

CORS_ORIGINS=https://app.example.com

# Real secrets (from platform, rotated regularly)
SECRET_KEY=<strong-generated-secret>
JWT_SECRET_KEY=<strong-generated-secret>

# Optional: Third-party services
SENTRY_DSN=<sentry-url>
```

### Configuration Validation

**Startup Validation:**
```python
# Validate required environment variables
def validate_config():
    required = [
        'DATABASE_URL',
        'SECRET_KEY',
        'JWT_SECRET_KEY'
    ]

    missing = [var for var in required if not os.getenv(var)]

    if missing:
        raise ConfigurationError(f"Missing required environment variables: {missing}")

    # Production-specific validation
    if os.getenv('APP_ENV') == 'production':
        if 'change-me' in os.getenv('SECRET_KEY', '').lower():
            raise ConfigurationError("Production SECRET_KEY must be changed")

        if not os.getenv('DATABASE_URL', '').startswith('postgresql'):
            raise ConfigurationError("Production must use PostgreSQL")

# Run on application startup
validate_config()
```

## Pre-Deployment Checklist

### Code Readiness
- [ ] All tests pass locally
- [ ] Code reviewed and approved
- [ ] No console.log or debug statements
- [ ] No commented-out code
- [ ] No TODO comments (or tracked in issues)
- [ ] Linter passes (no warnings)
- [ ] Type checker passes (no errors)
- [ ] Security scan passes (no high/critical vulnerabilities)

### Database Readiness
- [ ] Migrations tested locally
- [ ] Migrations tested on staging
- [ ] Migration rollback tested
- [ ] Database backup completed
- [ ] Migration is backward compatible (if possible)
- [ ] Data migration scripts tested (if needed)

### Configuration Readiness
- [ ] Environment variables documented
- [ ] Secrets rotated (if needed)
- [ ] CORS origins updated
- [ ] Rate limiting configured
- [ ] SSL certificates valid

### Infrastructure Readiness
- [ ] Monitoring configured (uptime, errors, performance)
- [ ] Alerts configured (email, Slack, PagerDuty)
- [ ] Logging configured (centralized logs)
- [ ] Backups automated (database, configs)
- [ ] Health check endpoint working

### Documentation Readiness
- [ ] CHANGELOG updated
- [ ] API documentation updated (if API changes)
- [ ] README updated (if setup changes)
- [ ] Deployment runbook updated
- [ ] Known issues documented

## Post-Deployment Verification

### Smoke Tests

**Automated Smoke Tests:**
```bash
#!/bin/bash
# scripts/smoke-tests.sh

API_URL=$1

# Health check
echo "Testing health endpoint..."
curl -f $API_URL/api/health || exit 1

# List todos (should return 200)
echo "Testing list todos..."
curl -f $API_URL/api/todos || exit 1

# Create todo (requires auth, may need token)
echo "Testing create todo..."
# Add authenticated test if applicable

echo "All smoke tests passed!"
```

**Manual Verification:**
- Visit frontend in browser
- Create a new todo
- Update a todo
- Delete a todo
- Check that data persists
- Verify no console errors

### Monitoring Checklist

**Immediately After Deployment:**
- [ ] Application is accessible (200 response)
- [ ] Health check endpoint returns healthy
- [ ] Error rate is normal (< 1%)
- [ ] Response times are normal (< 500ms)
- [ ] Database connections are stable
- [ ] No spike in 500 errors

**First Hour After Deployment:**
- [ ] Monitor error rates (compare to baseline)
- [ ] Monitor response times (compare to baseline)
- [ ] Monitor user activity (normal usage patterns)
- [ ] Check error tracking service (Sentry)
- [ ] Review application logs

**First Day After Deployment:**
- [ ] Daily summary report (errors, performance)
- [ ] User feedback review
- [ ] Database performance review
- [ ] Resource utilization review (CPU, memory, disk)

### Rollback Decision Matrix

```
| Error Rate | Response Time | Action           |
|-----------|---------------|------------------|
| < 1%      | < 500ms       | Monitor          |
| 1-5%      | 500-1000ms    | Investigate      |
| 5-10%     | 1-2s          | Prepare rollback |
| > 10%     | > 2s          | Rollback now     |
```

## Common Deployment Anti-Patterns

### 1. Deploying Without Testing

**Problem:**
- Deploy code directly to production
- No staging environment testing
- No automated tests

**Solution:**
- Always test on staging first
- Run full test suite before deployment
- Use CI/CD to enforce testing

### 2. Manual Deployments

**Problem:**
- SSH into server and run commands
- Different steps each time
- Prone to human error
- No audit trail

**Solution:**
- Automate deployments (CI/CD)
- Document deployment process
- Use deployment scripts
- Version control everything

### 3. No Rollback Plan

**Problem:**
- Deploy without knowing how to rollback
- Irreversible database migrations
- No backups before deployment

**Solution:**
- Always have rollback plan
- Test rollback procedure
- Backup database before deployment
- Keep previous versions available

### 4. Friday Afternoon Deployments

**Problem:**
- Deploy late Friday
- Issues discovered over weekend
- No one available to fix

**Solution:**
- Deploy early in week (Tuesday-Thursday)
- Deploy during business hours
- Have team available to respond
- Avoid deployments before holidays/weekends

### 5. All-or-Nothing Big Bang Deployments

**Problem:**
- Deploy months of changes at once
- High risk of breaking changes
- Hard to isolate issues

**Solution:**
- Deploy frequently (weekly or bi-weekly)
- Keep deployments small and focused
- Use feature flags for large features
- Gradual rollout (canary/blue-green)

### 6. No Monitoring or Alerts

**Problem:**
- Deploy and assume it worked
- Discover issues from users
- No visibility into errors

**Solution:**
- Set up monitoring before deployment
- Configure alerts for errors/downtime
- Monitor key metrics (response time, error rate)
- Check dashboards after deployment

### 7. Hardcoded Configuration

**Problem:**
```python
# Hardcoded production URL
API_URL = "https://api.example.com"
DATABASE_URL = "postgresql://prod-db:5432/todos"
```

**Solution:**
```python
# Use environment variables
API_URL = os.getenv('API_URL')
DATABASE_URL = os.getenv('DATABASE_URL')
```

### 8. Deploying Breaking Changes Without Migration

**Problem:**
- Remove database column
- Old code still tries to access it
- Application breaks

**Solution:**
- Multi-step deployment:
  1. Deploy code that doesn't use column
  2. Remove column in next deployment
- Or use feature flags

### 9. No Database Backups

**Problem:**
- Deploy database migration
- Migration corrupts data
- No backup to restore from

**Solution:**
- Automated daily backups (minimum)
- Backup before every deployment
- Test restore procedure
- Keep backups for 30 days

### 10. Deploying Without Documentation

**Problem:**
- No deployment runbook
- New team members can't deploy
- Deployment knowledge in one person's head

**Solution:**
- Document deployment process
- Maintain deployment runbook
- Update documentation with each change
- Share knowledge with team

## Deployment Best Practices

### General Best Practices

**DO:**
- Automate deployments (CI/CD)
- Deploy frequently (reduce risk)
- Test on staging first
- Backup before deployment
- Monitor after deployment
- Document deployment process
- Use environment variables
- Version everything (code, config, infrastructure)

**DON'T:**
- Deploy on Fridays or before holidays
- Deploy without testing
- Deploy breaking changes all at once
- Skip staging environment
- Ignore monitoring and alerts
- Hardcode configuration
- Deploy without rollback plan
- Make manual changes to production

### Deployment Timing

**Best Times:**
- Tuesday or Wednesday
- During business hours (9am-3pm)
- When team is available
- Low-traffic periods (if applicable)

**Avoid:**
- Fridays or weekends
- Late at night (no one to respond)
- Before holidays
- During high-traffic periods
- When key team members unavailable

## Explicit Non-Goals

**This skill does NOT:**
- Define specific cloud provider implementations (AWS, Azure, GCP specifics)
- Cover infrastructure as code tools (Terraform, CloudFormation)
- Define container orchestration (Kubernetes, Docker Swarm)
- Cover serverless deployment patterns (Lambda, Cloud Functions)
- Define CDN configuration (CloudFront, Cloudflare)
- Cover load balancer setup (ALB, NGINX)
- Define monitoring tool implementations (Datadog, New Relic)
- Cover cost optimization strategies

**Focus ONLY on:**
- Deployment environment strategy
- Release process and versioning
- Deployment methods (blue-green, rolling, canary)
- Rollback and recovery procedures
- CI/CD integration patterns
- Environment-specific configuration
- Pre/post-deployment checklists
- Common deployment anti-patterns

## Skill Authority

This skill defines authoritative deployment strategy and release process for the Todo application. All production deployments must comply with these standards.

**Version**: 1.0.0
**Created**: 2025-12-31
**Target**: Safe, consistent, repeatable deployments following enterprise-grade practices
