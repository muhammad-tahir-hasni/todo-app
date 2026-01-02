---
name: ci-cd-automation
description: Use this skill when setting up CI/CD pipelines for new services, automating build/test/deploy workflows, enforcing quality gates, or optimizing deployment processes. Apply when multiple teams deploy frequently, when establishing automated testing standards, and when ensuring consistent deployment practices across environments.
---

# CI/CD Automation Skill

## Purpose

Establish production-grade CI/CD automation patterns that enable fast, reliable, and safe software delivery through automated testing, quality gates, build orchestration, and deployment workflows with proper environment promotion and rollback capabilities.

**Note:** This skill complements existing skills:
- **Deployment Strategy Skill** → What to deploy (environments, blue-green, rollback)
- **GitHub Integration Skill** → How to collaborate (branching, PRs, commits)
- **Testing & QA Skill** → What to test (test types, coverage goals)
- **CI/CD Automation Skill** → How to automate (THIS skill - pipelines, workflows, gates)

---

## Core Principles

### 1. Automate Everything
- **Build automation** - No manual builds, reproducible builds
- **Test automation** - All tests run automatically on every commit
- **Deploy automation** - No manual deployments to production
- **Quality gates** - Automated checks before merge/deploy

### 2. Fast Feedback
- **Quick builds** - Optimize for speed (<10 minutes total)
- **Parallel execution** - Run tests/lints in parallel
- **Fail fast** - Stop on first critical error
- **Clear errors** - Actionable error messages and logs

### 3. Environment Parity
- **Same artifacts** - Build once, deploy many times
- **Same process** - Identical deployment process across environments
- **Different configs** - Environment-specific configuration only
- **Test in prod-like** - Staging mirrors production

### 4. Secure by Default
- **Secrets in vault** - Never hardcode secrets in pipelines
- **Least privilege** - Minimal permissions for pipeline runners
- **Audit trails** - Log all deployments and changes
- **Signed artifacts** - Verify integrity of builds

---

## CI/CD Workflow Patterns

### 1. Continuous Integration (CI) - On Pull Request

**Purpose:** Validate code before merging to main branch.

**Workflow:**
```
PR Created → Lint → Test → Build → Security Scan → Code Quality → Approve/Reject
```

**GitHub Actions Example:**
```yaml
# .github/workflows/ci.yml
name: CI

on:
  pull_request:
    branches: [main, develop]
  push:
    branches: [main, develop]

jobs:
  # Job 1: Lint Code
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Cache dependencies
        uses: actions/cache@v3
        with:
          path: ~/.cache/pip
          key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}

      - name: Install dependencies
        run: |
          pip install flake8 black isort mypy

      - name: Run flake8
        run: flake8 . --count --select=E9,F63,F7,F82 --show-source --statistics

      - name: Run black (check)
        run: black --check .

      - name: Run isort (check)
        run: isort --check-only .

      - name: Run mypy
        run: mypy .

  # Job 2: Run Tests (Backend)
  test-backend:
    runs-on: ubuntu-latest

    services:
      postgres:
        image: postgres:15
        env:
          POSTGRES_USER: test
          POSTGRES_PASSWORD: test
          POSTGRES_DB: todo_test
        options: >-
          --health-cmd pg_isready
          --health-interval 10s
          --health-timeout 5s
          --health-retries 5
        ports:
          - 5432:5432

    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.10'

      - name: Cache dependencies
        uses: actions/cache@v3
        with:
          path: ~/.cache/pip
          key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}

      - name: Install dependencies
        run: |
          pip install -r requirements.txt
          pip install pytest pytest-cov

      - name: Run unit tests
        run: pytest tests/unit -v --cov=app --cov-report=xml

      - name: Run integration tests
        env:
          DATABASE_URL: postgresql://test:test@localhost:5432/todo_test
        run: pytest tests/integration -v

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage.xml
          flags: backend

  # Job 3: Run Tests (Frontend)
  test-frontend:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'
          cache: 'npm'

      - name: Install dependencies
        run: npm ci

      - name: Run linter
        run: npm run lint

      - name: Run unit tests
        run: npm run test:unit -- --coverage

      - name: Run integration tests
        run: npm run test:integration

      - name: Upload coverage
        uses: codecov/codecov-action@v3
        with:
          files: ./coverage/coverage-final.json
          flags: frontend

  # Job 4: Build Application
  build:
    runs-on: ubuntu-latest
    needs: [lint, test-backend, test-frontend]

    steps:
      - uses: actions/checkout@v3

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2

      - name: Build backend image
        uses: docker/build-push-action@v4
        with:
          context: ./backend
          file: ./backend/Dockerfile
          push: false
          tags: todo-backend:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

      - name: Build frontend image
        uses: docker/build-push-action@v4
        with:
          context: ./frontend
          file: ./frontend/Dockerfile
          push: false
          tags: todo-frontend:${{ github.sha }}
          cache-from: type=gha
          cache-to: type=gha,mode=max

  # Job 5: Security Scan
  security:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3

      - name: Run Bandit (Python security)
        run: |
          pip install bandit
          bandit -r . -f json -o bandit-report.json || true

      - name: Run npm audit (Node.js security)
        run: npm audit --json || true

      - name: Run Trivy (container security)
        uses: aquasecurity/trivy-action@master
        with:
          scan-type: 'fs'
          scan-ref: '.'
          format: 'sarif'
          output: 'trivy-results.sarif'

      - name: Upload Trivy results to GitHub Security
        uses: github/codeql-action/upload-sarif@v2
        with:
          sarif_file: 'trivy-results.sarif'

  # Job 6: Code Quality
  code-quality:
    runs-on: ubuntu-latest

    steps:
      - uses: actions/checkout@v3
        with:
          fetch-depth: 0  # Full history for SonarQube

      - name: SonarQube Scan
        uses: sonarsource/sonarqube-scan-action@master
        env:
          SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
          SONAR_HOST_URL: ${{ secrets.SONAR_HOST_URL }}

      - name: SonarQube Quality Gate
        uses: sonarsource/sonarqube-quality-gate-action@master
        timeout-minutes: 5
        env:
          SONAR_TOKEN: ${{ secrets.SONAR_TOKEN }}
```

### 2. Continuous Deployment (CD) - On Merge to Main

**Purpose:** Automatically deploy to staging, then production with approval.

**Workflow:**
```
Merge to Main → Build → Test → Deploy to Staging → E2E Tests → Approve → Deploy to Production
```

**GitHub Actions Example:**
```yaml
# .github/workflows/cd.yml
name: CD

on:
  push:
    branches: [main]

jobs:
  # Job 1: Build and Push Docker Images
  build-and-push:
    runs-on: ubuntu-latest

    outputs:
      version: ${{ steps.version.outputs.version }}

    steps:
      - uses: actions/checkout@v3

      - name: Generate version
        id: version
        run: |
          # Semantic version from git tags
          VERSION=$(git describe --tags --always --abbrev=0 || echo "v0.1.0")
          echo "version=${VERSION}" >> $GITHUB_OUTPUT

      - name: Set up Docker Buildx
        uses: docker/setup-buildx-action@v2

      - name: Login to Docker Hub
        uses: docker/login-action@v2
        with:
          username: ${{ secrets.DOCKER_USERNAME }}
          password: ${{ secrets.DOCKER_PASSWORD }}

      - name: Build and push backend
        uses: docker/build-push-action@v4
        with:
          context: ./backend
          push: true
          tags: |
            myorg/todo-backend:${{ steps.version.outputs.version }}
            myorg/todo-backend:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max

      - name: Build and push frontend
        uses: docker/build-push-action@v4
        with:
          context: ./frontend
          push: true
          tags: |
            myorg/todo-frontend:${{ steps.version.outputs.version }}
            myorg/todo-frontend:latest
          cache-from: type=gha
          cache-to: type=gha,mode=max

  # Job 2: Deploy to Staging
  deploy-staging:
    runs-on: ubuntu-latest
    needs: build-and-push
    environment:
      name: staging
      url: https://staging.todoapp.com

    steps:
      - uses: actions/checkout@v3

      - name: Deploy to Render (Staging)
        env:
          RENDER_API_KEY: ${{ secrets.RENDER_API_KEY }}
          RENDER_SERVICE_ID: ${{ secrets.RENDER_STAGING_SERVICE_ID }}
        run: |
          curl -X POST "https://api.render.com/v1/services/${RENDER_SERVICE_ID}/deploys" \
            -H "Authorization: Bearer ${RENDER_API_KEY}" \
            -H "Content-Type: application/json" \
            -d '{
              "clearCache": false,
              "imageUrl": "myorg/todo-backend:${{ needs.build-and-push.outputs.version }}"
            }'

      - name: Wait for deployment
        run: sleep 60  # Wait for service to start

      - name: Smoke test staging
        run: |
          curl --fail https://staging.todoapp.com/health || exit 1

  # Job 3: E2E Tests on Staging
  e2e-staging:
    runs-on: ubuntu-latest
    needs: deploy-staging

    steps:
      - uses: actions/checkout@v3

      - name: Set up Node.js
        uses: actions/setup-node@v3
        with:
          node-version: '18'

      - name: Install Playwright
        run: npx playwright install --with-deps

      - name: Run E2E tests
        env:
          BASE_URL: https://staging.todoapp.com
        run: npm run test:e2e

      - name: Upload test results
        if: always()
        uses: actions/upload-artifact@v3
        with:
          name: playwright-report
          path: playwright-report/

  # Job 4: Deploy to Production (Manual Approval)
  deploy-production:
    runs-on: ubuntu-latest
    needs: [build-and-push, e2e-staging]
    environment:
      name: production
      url: https://todoapp.com

    steps:
      - uses: actions/checkout@v3

      - name: Deploy to Render (Production)
        env:
          RENDER_API_KEY: ${{ secrets.RENDER_API_KEY }}
          RENDER_SERVICE_ID: ${{ secrets.RENDER_PROD_SERVICE_ID }}
        run: |
          curl -X POST "https://api.render.com/v1/services/${RENDER_SERVICE_ID}/deploys" \
            -H "Authorization: Bearer ${RENDER_API_KEY}" \
            -H "Content-Type: application/json" \
            -d '{
              "clearCache": false,
              "imageUrl": "myorg/todo-backend:${{ needs.build-and-push.outputs.version }}"
            }'

      - name: Wait for deployment
        run: sleep 60

      - name: Smoke test production
        run: |
          curl --fail https://todoapp.com/health || exit 1

      - name: Create GitHub Release
        uses: actions/create-release@v1
        env:
          GITHUB_TOKEN: ${{ secrets.GITHUB_TOKEN }}
        with:
          tag_name: ${{ needs.build-and-push.outputs.version }}
          release_name: Release ${{ needs.build-and-push.outputs.version }}
          body: |
            Automated release from main branch
            - Backend: myorg/todo-backend:${{ needs.build-and-push.outputs.version }}
            - Frontend: myorg/todo-frontend:${{ needs.build-and-push.outputs.version }}
          draft: false
          prerelease: false

      - name: Notify Slack
        uses: slackapi/slack-github-action@v1
        with:
          payload: |
            {
              "text": "✅ Deployed ${{ needs.build-and-push.outputs.version }} to production",
              "blocks": [
                {
                  "type": "section",
                  "text": {
                    "type": "mrkdwn",
                    "text": "*Deployment Successful*\n• Version: ${{ needs.build-and-push.outputs.version }}\n• Environment: Production\n• URL: https://todoapp.com"
                  }
                }
              ]
            }
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK_URL }}
```

### 3. Rollback Workflow

**Purpose:** Quickly revert to previous version if production issues occur.

**GitHub Actions Example:**
```yaml
# .github/workflows/rollback.yml
name: Rollback

on:
  workflow_dispatch:
    inputs:
      version:
        description: 'Version to rollback to'
        required: true
      environment:
        description: 'Environment to rollback'
        required: true
        type: choice
        options:
          - staging
          - production

jobs:
  rollback:
    runs-on: ubuntu-latest
    environment: ${{ github.event.inputs.environment }}

    steps:
      - uses: actions/checkout@v3

      - name: Rollback deployment
        env:
          RENDER_API_KEY: ${{ secrets.RENDER_API_KEY }}
          RENDER_SERVICE_ID: ${{ github.event.inputs.environment == 'production' && secrets.RENDER_PROD_SERVICE_ID || secrets.RENDER_STAGING_SERVICE_ID }}
        run: |
          curl -X POST "https://api.render.com/v1/services/${RENDER_SERVICE_ID}/deploys" \
            -H "Authorization: Bearer ${RENDER_API_KEY}" \
            -H "Content-Type: application/json" \
            -d '{
              "clearCache": false,
              "imageUrl": "myorg/todo-backend:${{ github.event.inputs.version }}"
            }'

      - name: Verify rollback
        run: |
          sleep 30
          if [ "${{ github.event.inputs.environment }}" == "production" ]; then
            curl --fail https://todoapp.com/health
          else
            curl --fail https://staging.todoapp.com/health
          fi

      - name: Notify rollback
        uses: slackapi/slack-github-action@v1
        with:
          payload: |
            {
              "text": "⚠️ Rollback to ${{ github.event.inputs.version }} on ${{ github.event.inputs.environment }}"
            }
        env:
          SLACK_WEBHOOK_URL: ${{ secrets.SLACK_WEBHOOK_URL }}
```

---

## Automated Testing & Linting

### 1. Pre-commit Hooks

**Purpose:** Catch issues before commit.

**Configuration (.pre-commit-config.yaml):**
```yaml
repos:
  # Python linting
  - repo: https://github.com/psf/black
    rev: 23.11.0
    hooks:
      - id: black
        language_version: python3.10

  - repo: https://github.com/pycqa/isort
    rev: 5.12.0
    hooks:
      - id: isort

  - repo: https://github.com/pycqa/flake8
    rev: 6.1.0
    hooks:
      - id: flake8
        args: [--max-line-length=100]

  # JavaScript/TypeScript linting
  - repo: https://github.com/pre-commit/mirrors-eslint
    rev: v8.54.0
    hooks:
      - id: eslint
        files: \.(js|jsx|ts|tsx)$
        types: [file]

  # Security checks
  - repo: https://github.com/PyCQA/bandit
    rev: 1.7.5
    hooks:
      - id: bandit
        args: ['-ll']

  # Secrets detection
  - repo: https://github.com/Yelp/detect-secrets
    rev: v1.4.0
    hooks:
      - id: detect-secrets
        args: ['--baseline', '.secrets.baseline']

  # General checks
  - repo: https://github.com/pre-commit/pre-commit-hooks
    rev: v4.5.0
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files
        args: ['--maxkb=500']
```

### 2. Quality Gates

**Definition:** Automated checks that must pass before code can be merged/deployed.

**Quality Gate Checklist:**
```yaml
# Required checks before merge
quality_gates:
  # Code Quality
  - test_coverage_backend: '>= 80%'
  - test_coverage_frontend: '>= 80%'
  - code_duplication: '<= 3%'
  - code_smells: '<= 10'
  - technical_debt: '<= 1 day'

  # Security
  - critical_vulnerabilities: '0'
  - high_vulnerabilities: '0'
  - medium_vulnerabilities: '<= 5'

  # Performance
  - build_time: '<= 10 minutes'
  - test_time: '<= 5 minutes'

  # Compliance
  - all_tests_passed: 'true'
  - linting_passed: 'true'
  - type_check_passed: 'true'
  - security_scan_passed: 'true'
```

**Enforce in GitHub:**
```yaml
# Branch protection rules (configure in GitHub repo settings)
branch_protection:
  main:
    required_status_checks:
      - lint
      - test-backend
      - test-frontend
      - build
      - security
      - code-quality
    require_pull_request_reviews: true
    required_approving_review_count: 2
    require_code_owner_reviews: true
    dismiss_stale_reviews: true
    require_linear_history: true
    allow_force_pushes: false
    allow_deletions: false
```

---

## Build & Deployment Orchestration

### 1. Multi-Stage Builds (Docker)

**Backend Dockerfile:**
```dockerfile
# Stage 1: Build
FROM python:3.10-slim AS builder

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    && rm -rf /var/lib/apt/lists/*

# Install Python dependencies
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.10-slim

WORKDIR /app

# Copy installed dependencies from builder
COPY --from=builder /root/.local /root/.local

# Copy application code
COPY . .

# Ensure scripts are in PATH
ENV PATH=/root/.local/bin:$PATH

# Non-root user
RUN useradd -m -u 1000 appuser && chown -R appuser:appuser /app
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
  CMD python -c "import requests; requests.get('http://localhost:8000/health')"

# Run application
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Frontend Dockerfile:**
```dockerfile
# Stage 1: Build
FROM node:18-alpine AS builder

WORKDIR /app

# Install dependencies
COPY package*.json ./
RUN npm ci --only=production

# Copy source and build
COPY . .
RUN npm run build

# Stage 2: Runtime (nginx)
FROM nginx:alpine

# Copy built assets
COPY --from=builder /app/dist /usr/share/nginx/html

# Copy nginx configuration
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=10s --retries=3 \
  CMD wget --quiet --tries=1 --spider http://localhost:80/health || exit 1

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
```

### 2. Artifacts and Caching

**GitHub Actions Artifacts:**
```yaml
# Upload artifacts
- name: Upload build artifacts
  uses: actions/upload-artifact@v3
  with:
    name: backend-dist
    path: ./dist
    retention-days: 7

# Download artifacts in later job
- name: Download build artifacts
  uses: actions/download-artifact@v3
  with:
    name: backend-dist
    path: ./dist
```

**Docker Layer Caching:**
```yaml
- name: Build with cache
  uses: docker/build-push-action@v4
  with:
    context: .
    push: true
    tags: myorg/app:latest
    cache-from: type=gha  # GitHub Actions cache
    cache-to: type=gha,mode=max
```

**Dependency Caching:**
```yaml
# Python dependencies
- name: Cache pip
  uses: actions/cache@v3
  with:
    path: ~/.cache/pip
    key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
    restore-keys: |
      ${{ runner.os }}-pip-

# Node.js dependencies
- name: Setup Node.js
  uses: actions/setup-node@v3
  with:
    node-version: '18'
    cache: 'npm'  # Automatic caching
```

### 3. Environment Promotion

**Strategy:**
```
Development (local) → Staging (auto-deploy) → Production (manual approval)
```

**Environment Configuration:**
```yaml
# .github/workflows/deploy.yml
jobs:
  deploy:
    strategy:
      matrix:
        environment: [staging, production]
    runs-on: ubuntu-latest
    environment:
      name: ${{ matrix.environment }}
      url: ${{ matrix.environment == 'production' && 'https://todoapp.com' || 'https://staging.todoapp.com' }}

    steps:
      - name: Deploy to ${{ matrix.environment }}
        env:
          DATABASE_URL: ${{ secrets.DATABASE_URL }}
          SECRET_KEY: ${{ secrets.SECRET_KEY }}
          ENVIRONMENT: ${{ matrix.environment }}
        run: |
          # Deployment script
          ./deploy.sh
```

---

## Rollback and Versioning Strategies

### 1. Semantic Versioning

**Format:** `MAJOR.MINOR.PATCH`

**Auto-generate from Git:**
```yaml
- name: Generate version
  id: version
  run: |
    # Get latest tag
    LATEST_TAG=$(git describe --tags --abbrev=0 2>/dev/null || echo "v0.0.0")

    # Remove 'v' prefix
    VERSION=${LATEST_TAG#v}

    # Increment patch version
    IFS='.' read -ra VERSION_PARTS <<< "$VERSION"
    MAJOR=${VERSION_PARTS[0]}
    MINOR=${VERSION_PARTS[1]}
    PATCH=$((VERSION_PARTS[2] + 1))

    NEW_VERSION="v${MAJOR}.${MINOR}.${PATCH}"

    echo "version=${NEW_VERSION}" >> $GITHUB_OUTPUT

- name: Tag release
  run: |
    git tag ${{ steps.version.outputs.version }}
    git push origin ${{ steps.version.outputs.version }}
```

### 2. Rollback Strategies

**Strategy 1: Blue-Green Deployment**
```yaml
# Keep both versions running, switch traffic
- name: Deploy new version (green)
  run: |
    # Deploy to green environment
    deploy_to_green $NEW_VERSION

- name: Health check green
  run: |
    curl --fail https://green.todoapp.com/health

- name: Switch traffic to green
  run: |
    # Update load balancer to point to green
    switch_traffic_to_green

- name: Monitor metrics
  run: |
    # Monitor error rates, latency
    if [ $ERROR_RATE -gt 5 ]; then
      # Rollback: Switch traffic back to blue
      switch_traffic_to_blue
      exit 1
    fi

- name: Decommission blue (old version)
  run: |
    # After successful deployment, remove blue
    decommission_blue
```

**Strategy 2: Rolling Deployment**
```yaml
# Gradually replace instances
- name: Rolling update
  run: |
    # Update 25% of instances at a time
    for batch in 1 2 3 4; do
      update_instances_batch $batch
      sleep 30  # Wait for stabilization
      check_health || rollback_batch $batch
    done
```

**Strategy 3: Tag-Based Rollback**
```yaml
# Redeploy previous version tag
- name: Rollback to version
  run: |
    PREVIOUS_VERSION=$(git describe --tags --abbrev=0 HEAD~1)
    docker pull myorg/app:$PREVIOUS_VERSION
    deploy $PREVIOUS_VERSION
```

### 3. Database Migration Rollback

**Forward-only migrations (recommended):**
```yaml
# Good: Additive changes only
- name: Run migrations
  run: |
    alembic upgrade head  # Forward only, no rollback

# If rollback needed: Write compensating migration
- name: Compensating migration
  run: |
    # Create new migration that undoes previous changes
    alembic revision -m "rollback_feature_x"
    alembic upgrade head
```

---

## Pipeline Modularity and Reusability

### 1. Reusable Workflows

**Shared workflow (.github/workflows/reusable-test.yml):**
```yaml
name: Reusable Test Workflow

on:
  workflow_call:
    inputs:
      python-version:
        required: true
        type: string
      test-path:
        required: true
        type: string

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: ${{ inputs.python-version }}

      - name: Run tests
        run: pytest ${{ inputs.test-path }} -v
```

**Use in main workflow:**
```yaml
# .github/workflows/ci.yml
name: CI

on: [push, pull_request]

jobs:
  test-unit:
    uses: ./.github/workflows/reusable-test.yml
    with:
      python-version: '3.10'
      test-path: 'tests/unit'

  test-integration:
    uses: ./.github/workflows/reusable-test.yml
    with:
      python-version: '3.10'
      test-path: 'tests/integration'
```

### 2. Composite Actions

**Custom action (.github/actions/deploy/action.yml):**
```yaml
name: 'Deploy to Environment'
description: 'Reusable deployment action'

inputs:
  environment:
    description: 'Target environment'
    required: true
  version:
    description: 'Version to deploy'
    required: true
  api-key:
    description: 'API key for deployment'
    required: true

runs:
  using: 'composite'
  steps:
    - name: Deploy
      shell: bash
      env:
        API_KEY: ${{ inputs.api-key }}
      run: |
        echo "Deploying ${{ inputs.version }} to ${{ inputs.environment }}"
        # Deployment logic here

    - name: Health check
      shell: bash
      run: |
        sleep 30
        curl --fail https://${{ inputs.environment }}.todoapp.com/health
```

**Use in workflow:**
```yaml
- name: Deploy to staging
  uses: ./.github/actions/deploy
  with:
    environment: 'staging'
    version: ${{ steps.version.outputs.version }}
    api-key: ${{ secrets.STAGING_API_KEY }}
```

### 3. Pipeline Templates (GitLab CI example)

```yaml
# .gitlab/ci-templates/test.yml
.test-template:
  image: python:3.10
  before_script:
    - pip install -r requirements.txt
  script:
    - pytest $TEST_PATH -v
  coverage: '/TOTAL.*\s+(\d+%)$/'

# .gitlab-ci.yml
include:
  - local: '.gitlab/ci-templates/test.yml'

test:unit:
  extends: .test-template
  variables:
    TEST_PATH: 'tests/unit'

test:integration:
  extends: .test-template
  variables:
    TEST_PATH: 'tests/integration'
```

---

## Pipeline Security

### 1. Secrets Management

**GitHub Secrets:**
```yaml
# Access secrets
- name: Deploy
  env:
    DATABASE_URL: ${{ secrets.DATABASE_URL }}
    API_KEY: ${{ secrets.API_KEY }}
  run: |
    # Secrets available as environment variables
    ./deploy.sh
```

**Best Practices:**
- ✅ Use GitHub Secrets (encrypted at rest)
- ✅ Rotate secrets regularly (every 90 days)
- ✅ Use different secrets per environment
- ✅ Limit secret access (environment-specific)
- ❌ Never echo secrets in logs
- ❌ Never commit secrets to repository

### 2. Pipeline Permissions

**Least Privilege:**
```yaml
# Limit permissions per job
jobs:
  build:
    runs-on: ubuntu-latest
    permissions:
      contents: read  # Read code
      packages: write  # Push to registry
      id-token: write  # OIDC token

  deploy:
    runs-on: ubuntu-latest
    permissions:
      contents: read
      deployments: write
```

### 3. Dependency Scanning

**GitHub Dependabot:**
```yaml
# .github/dependabot.yml
version: 2
updates:
  # Python dependencies
  - package-ecosystem: "pip"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10

  # Node.js dependencies
  - package-ecosystem: "npm"
    directory: "/"
    schedule:
      interval: "weekly"
    open-pull-requests-limit: 10

  # Docker dependencies
  - package-ecosystem: "docker"
    directory: "/"
    schedule:
      interval: "weekly"

  # GitHub Actions
  - package-ecosystem: "github-actions"
    directory: "/"
    schedule:
      interval: "weekly"
```

---

## Common CI/CD Anti-Patterns

### 1. **Manual Steps in Pipeline**
**Problem:** Human intervention required to deploy
**Solution:** Fully automate all steps
```yaml
# BAD: Manual approval in middle of pipeline
deploy:
  script: |
    echo "Waiting for manual approval..."  # Don't do this!

# GOOD: Use environment protection rules
deploy:
  environment:
    name: production  # GitHub handles approval
```

### 2. **Testing in Production**
**Problem:** No staging environment, deploy directly to prod
**Solution:** Always test in prod-like staging first
```yaml
# GOOD: Multi-stage deployment
deploy-staging → test-staging → approve → deploy-production
```

### 3. **No Rollback Plan**
**Problem:** Can't quickly revert bad deployments
**Solution:** Implement automated rollback
```yaml
# GOOD: Keep previous versions, quick rollback
- name: Rollback on failure
  if: failure()
  run: |
    PREVIOUS_VERSION=$(get_previous_version)
    deploy $PREVIOUS_VERSION
```

### 4. **Slow Pipelines**
**Problem:** 30+ minute pipelines discourage frequent commits
**Solution:** Optimize for speed
```yaml
# GOOD: Parallel jobs, caching, incremental builds
jobs:
  test-unit:  # Runs in parallel
  test-integration:  # Runs in parallel
  lint:  # Runs in parallel

- uses: actions/cache@v3  # Cache dependencies
```

### 5. **Flaky Tests in CI**
**Problem:** Tests fail randomly, developers ignore failures
**Solution:** Fix or quarantine flaky tests
```yaml
# BAD: Retry failed tests (hides flakiness)
- run: pytest || pytest  # DON'T!

# GOOD: Mark flaky tests, fix them
@pytest.mark.flaky(reruns=0)  # No retries, force fix
```

### 6. **No Build Caching**
**Problem:** Rebuild everything from scratch every time
**Solution:** Cache dependencies and build layers
```yaml
# GOOD: Cache everything possible
- uses: actions/cache@v3
  with:
    path: ~/.cache/pip
    key: ${{ runner.os }}-pip-${{ hashFiles('**/requirements.txt') }}
```

### 7. **Secrets in Logs**
**Problem:** Accidentally logging secrets
**Solution:** Mask secrets, audit logs
```yaml
# GOOD: Secrets are automatically masked
- name: Deploy
  env:
    API_KEY: ${{ secrets.API_KEY }}  # Automatically masked in logs
```

### 8. **Single Point of Failure**
**Problem:** One failed test blocks entire pipeline
**Solution:** Parallel execution, continue on non-critical failures
```yaml
# GOOD: Continue on non-critical failures
test-optional:
  continue-on-error: true  # Don't block pipeline
```

### 9. **No Deployment Notifications**
**Problem:** Team doesn't know what's deployed
**Solution:** Notify on every deployment
```yaml
# GOOD: Slack notification
- uses: slackapi/slack-github-action@v1
  with:
    payload: |
      {
        "text": "✅ Deployed ${{ github.sha }} to production"
      }
```

### 10. **Building on Every Commit**
**Problem:** Wasting resources on work-in-progress commits
**Solution:** Only build on PR and main branch
```yaml
# GOOD: Selective triggers
on:
  push:
    branches: [main]  # Only main
  pull_request:  # Only PRs
```

---

## Explicit Non-Goals

This skill does NOT cover:

1. **Infrastructure as Code (IaC)**
   - Terraform, CloudFormation, Pulumi
   - Kubernetes manifests, Helm charts
   (Create separate IaC skill if needed)

2. **Container Orchestration**
   - Kubernetes deployment strategies
   - Service mesh configuration
   (Out of scope for simple Todo app)

3. **Advanced Deployment Strategies**
   - Canary deployments (gradual traffic shift)
   - Feature flags integration
   (Covered partially in Deployment-Strategy-Skill)

4. **Performance Testing in CI**
   - Load testing, stress testing
   - Performance regression detection
   (Use dedicated performance testing tools)

5. **Multi-Cloud Deployments**
   - Deploying to AWS + GCP + Azure simultaneously
   - Cloud-agnostic abstractions
   (Single cloud is sufficient for Todo app)

6. **GitOps**
   - ArgoCD, Flux CD
   - Git as source of truth for cluster state
   (Advanced topic, not needed for simple deployment)

7. **Pipeline as Code Tools**
   - Jenkins Pipeline DSL
   - CircleCI, Travis CI specific patterns
   (Focus on GitHub Actions for Todo app)

---

## Skill Authority

- **Version:** 1.0.0
- **Created:** 2026-01-01
- **Target:** Full-stack Todo application (production-grade)
- **Scope:** CI/CD workflow patterns, automated testing/linting, build orchestration, deployment automation, rollback strategies, pipeline modularity, security
- **Audience:** DevOps engineers setting up pipelines, Developers implementing CI/CD, Teams automating deployments, Platform teams establishing standards
