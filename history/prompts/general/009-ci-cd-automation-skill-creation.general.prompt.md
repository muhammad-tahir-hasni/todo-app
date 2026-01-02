---
id: 009
title: CI-CD-Automation-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "ci-cd", "github-actions", "deployment", "automation", "pipelines", "rollback", "quality-gates"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/ci-cd-automation/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the CI-CD-Automation-Skill (21st skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: CI-CD-Automation-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to automate the software delivery lifecycle through well-defined CI/CD pipelines.

Responsibilities:
- Define CI/CD pipeline patterns for automated builds and deployments
- Provide complete workflow templates for GitHub Actions and GitLab CI
- Recommend quality gates and automated testing strategies in pipelines
- Ensure proper build artifact management and caching
- Guide deployment orchestration across multiple environments
- Suggest rollback strategies and versioning approaches
- Document pipeline security best practices
- Identify CI/CD anti-patterns affecting reliability and speed"

Requirements included:
- CI/CD workflow patterns (CI: Lint → Test → Build → Security, CD: Build → Deploy → E2E → Prod)
- Automated testing and linting in pipelines
- Quality gates (coverage ≥80%, 0 critical vulnerabilities, build time ≤10min)
- Build and deployment orchestration (multi-stage Docker, environment promotion)
- Rollback and versioning strategies (semantic versioning, blue-green, rolling)
- Pipeline modularity (reusable workflows, composite actions)
- Pipeline security (secrets management, least privilege)
- Anti-patterns

## Response snapshot

Successfully created comprehensive CI-CD-Automation-Skill covering complete pipeline automation patterns for continuous integration and deployment:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions
- 10 major sections with production-ready patterns
- Explicit non-goals defining boundaries
- Complete GitHub Actions workflows with all jobs and steps

**Note on Relationship to Other Skills:**
Complements existing deployment and testing skills:
- Deployment-Strategy = What to deploy (containers, environments, strategies)
- GitHub-Integration = How to collaborate (PRs, code review, branch protection)
- Testing-QA = What to test (unit, integration, E2E patterns)
- CI-CD-Automation = How to automate the entire delivery pipeline (THIS skill)

**Key Sections:**

1. **Core Principles**
   - Automate Everything: No manual steps, version control all configs, reproducible builds, self-service deployments
   - Fail Fast, Fail Clearly: Stop on first failure, clear error messages, notifications on failures, easy debugging
   - Keep Pipelines Fast: Parallel jobs, cache dependencies, incremental builds, timeout enforcement
   - Test Before Deploy: Quality gates, staging before production, automated smoke tests, rollback on failure

2. **CI/CD Workflow Patterns (3 workflows)**

   a) **Continuous Integration (CI) Workflow:**
      - Trigger: Pull request to main/develop
      - Jobs: Lint (parallel) → Test Backend (parallel) → Test Frontend (parallel) → Build (parallel) → Security Scan (parallel) → Code Quality (parallel)
      - Complete `.github/workflows/ci.yml` with 6 parallel jobs
      - Quality gates enforced before merge

   b) **Continuous Deployment (CD) Workflow:**
      - Trigger: Push to main branch
      - Jobs: Build & Push (Docker) → Deploy Staging → E2E Tests (Staging) → Deploy Production (manual approval)
      - Complete `.github/workflows/cd.yml` with environment promotion
      - Manual approval gate for production

   c) **Rollback Workflow:**
      - Trigger: Manual workflow_dispatch
      - Input: Version tag to rollback to
      - Complete `.github/workflows/rollback.yml` with health checks
      - Automatic rollback on deployment failure

3. **Automated Testing and Linting in Pipelines**

   a) **Pre-Commit Hooks:**
      - `.pre-commit-config.yaml` configuration
      - Hooks: trailing-whitespace, end-of-file-fixer, check-yaml, black, flake8, prettier, eslint
      - Local enforcement before commit

   b) **CI Pipeline Testing:**
      - Backend: pytest with coverage (≥80% threshold)
      - Frontend: Vitest with coverage (≥80% threshold)
      - E2E: Playwright tests on staging
      - Parallel execution for speed

   c) **Quality Gates Checklist:**
      - All tests passing (unit, integration, E2E)
      - Code coverage ≥80%
      - No linting errors (flake8, eslint, prettier)
      - Security vulnerabilities = 0 (critical/high)
      - Build succeeds (Docker multi-stage)
      - Build time ≤10 minutes

4. **Build and Deployment Orchestration**

   a) **Multi-Stage Docker Builds:**
      ```dockerfile
      # Stage 1: Builder
      FROM python:3.11-slim as builder
      WORKDIR /app
      COPY requirements.txt .
      RUN pip wheel --no-cache-dir --wheel-dir /app/wheels -r requirements.txt

      # Stage 2: Runtime
      FROM python:3.11-slim
      COPY --from=builder /app/wheels /wheels
      RUN pip install --no-cache /wheels/*
      ```

   b) **Artifacts and Caching:**
      - GitHub Actions cache for pip/npm dependencies
      - Docker layer caching with buildx
      - Test result artifacts (JUnit XML, coverage reports)
      - Build artifacts (dist/, wheels/, docker images)

   c) **Environment Promotion:**
      - Development → Staging → Production (sequential gates)
      - Staging requires: All tests pass
      - Production requires: Manual approval + E2E tests pass on staging
      - Environment-specific configs via GitHub Environments

5. **Rollback and Versioning Strategies**

   a) **Semantic Versioning:**
      - Format: MAJOR.MINOR.PATCH (e.g., 1.2.3)
      - Automated versioning from Git tags
      - Docker images tagged with version and 'latest'
      - Changelog generation from commits

   b) **Rollback Strategies (3 patterns):**

      **Blue-Green Deployment:**
      - Two identical environments (blue=current, green=new)
      - Deploy to green, test, then switch traffic
      - Instant rollback by switching back to blue
      - Zero downtime

      **Rolling Deployment:**
      - Gradual replacement of instances (25% → 50% → 100%)
      - Canary analysis during rollout
      - Stop and rollback on errors
      - Minimal impact on availability

      **Tag-Based Rollback:**
      - Redeploy previous version tag
      - Manual workflow_dispatch with version input
      - Health checks after rollback
      - Fastest for simple apps

   c) **Database Migration Rollback:**
      - Alembic downgrade scripts required
      - Test rollback in staging first
      - Separate DB migration job in pipeline
      - Never delete data in migrations

6. **Pipeline Modularity and Reusability**

   a) **Reusable Workflows:**
      ```yaml
      # .github/workflows/reusable-test.yml
      on:
        workflow_call:
          inputs:
            environment:
              required: true
              type: string
      ```

   b) **Composite Actions:**
      ```yaml
      # .github/actions/deploy/action.yml
      name: Deploy
      inputs:
        environment:
          required: true
        version:
          required: true
      runs:
        using: "composite"
        steps:
          - name: Deploy to ${{ inputs.environment }}
      ```

   c) **GitLab CI Templates (for comparison):**
      - `.gitlab-ci.yml` with stages, extends, includes
      - Template: `include: template: Security/SAST.gitlab-ci.yml`

7. **Pipeline Security Best Practices**

   a) **Secrets Management:**
      - GitHub Secrets for sensitive values
      - Environment-specific secrets (STAGING_DB_URL, PROD_DB_URL)
      - Rotate secrets regularly (quarterly)
      - Never log secrets (mask sensitive output)

   b) **Least Privilege Permissions:**
      - Per-job permissions (read-only by default)
      - Write permissions only when needed (packages, deployments)
      - Use GITHUB_TOKEN instead of PAT where possible
      - Restrict workflow triggers (pull_request_target carefully)

   c) **Dependency Scanning:**
      - Dependabot alerts enabled
      - Automated dependency updates (Dependabot PRs)
      - Security scanning in CI (Trivy, Snyk, Bandit)
      - Fail pipeline on critical vulnerabilities

8. **Monitoring and Notifications**

   a) **Pipeline Metrics:**
      - Build success rate (target: ≥95%)
      - Build duration (p50, p95)
      - Deployment frequency (DORA metric)
      - Mean time to recovery (MTTR)

   b) **Notifications:**
      - Slack notifications on: Pipeline failure, deployment success, rollback triggered
      - Email notifications for: Manual approval needed, security vulnerabilities found
      - GitHub status checks on PR

9. **Branch Protection and Merge Requirements**

   - Branch protection rules:
     - Require pull request reviews (≥1 approver)
     - Require status checks to pass (CI workflow)
     - Require branches to be up to date
     - No force pushes to main/develop
     - Require signed commits (optional)

   - Merge strategies:
     - Squash and merge (clean history)
     - Rebase and merge (linear history)
     - Merge commit (full history)

10. **Common CI/CD Anti-Patterns (10 total)**
   1. Manual Steps in Pipeline (clicking buttons) - Automate everything with scripts
   2. Testing in Production (no staging) - Always test in staging first
   3. No Rollback Plan (deploy and pray) - Implement automated rollback workflows
   4. Slow Pipelines (>30min builds) - Parallelize jobs, cache dependencies
   5. Flaky Tests (random failures) - Fix or quarantine flaky tests
   6. No Build Caching (rebuild everything) - Cache dependencies and Docker layers
   7. Secrets in Logs (exposing credentials) - Mask secrets, use GitHub Secrets
   8. Single Point of Failure (one runner) - Use multiple runners, cloud-hosted
   9. No Deployment Notifications (silent deployments) - Alert on all deployments
   10. Building on Every Commit (resource waste) - Build only on PR and main branches

**Explicit Non-Goals:**
- Infrastructure as Code (IaC) - Use Terraform/CloudFormation skills (separate concern)
- Container Orchestration - Kubernetes/Docker Swarm (covered in Deployment-Strategy-Skill)
- Monitoring and Alerting - Application monitoring (covered in Logging-Monitoring-Skill)
- Feature Flags - Feature toggles and A/B testing (separate skill if needed)
- Cost Optimization - Cloud cost management (infrastructure team)
- On-Premise CI/CD - Self-hosted runners and private registries (focus on cloud-native)
- Multi-Cloud Deployments - AWS + GCP + Azure orchestration (out of scope)

**Code Examples Provided:**
- CI Workflow: Complete `.github/workflows/ci.yml` with 6 parallel jobs (lint, test-backend, test-frontend, build, security, code-quality)
- CD Workflow: Complete `.github/workflows/cd.yml` with staging → production promotion and manual approval
- Rollback Workflow: Complete `.github/workflows/rollback.yml` with version input and health checks
- Pre-commit Hooks: `.pre-commit-config.yaml` with black, flake8, prettier, eslint
- Multi-Stage Docker: Dockerfile with builder and runtime stages
- Reusable Workflows: `.github/workflows/reusable-test.yml` with workflow_call
- Composite Actions: `.github/actions/deploy/action.yml` with inputs
- GitLab CI: `.gitlab-ci.yml` for comparison (stages, extends, templates)
- Secrets Management: Environment variables and GitHub Secrets usage
- Quality Gates: pytest coverage, Trivy security scan, build time limits
- Environment Promotion: Development → Staging → Production with gates
- Rollback Strategies: Blue-green, rolling, tag-based with complete examples
- Database Migrations: Alembic upgrade/downgrade in pipeline
- Branch Protection: Rules enforcement and merge strategies
- Anti-patterns: All 10 with BAD/GOOD examples

## Outcome

- ✅ Impact: Created comprehensive CI/CD skill covering complete automation pipeline patterns from commit to production with quality gates and rollback strategies
- 🧪 Tests: N/A (documentation artifact defining CI/CD practices)
- 📁 Files: 1 comprehensive skill file (42KB, 1400+ lines) covering complete CI/CD automation stack
- 🔁 Next prompts: Implement GitHub Actions workflows, set up quality gates, configure environment promotion, enable automated rollbacks
- 🧠 Reflection: Critical complement to Deployment-Strategy and GitHub-Integration skills. This skill provides the "how to automate" while Deployment-Strategy defines "what to deploy" and GitHub-Integration defines "how to collaborate." The complete GitHub Actions examples with parallel jobs, quality gates, and environment promotion align with modern DevOps practices. The emphasis on fail fast, keep pipelines fast, and automated rollback ensures reliability and speed.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 20 skills)
- Next experiment (smallest change to try): The 21-skill library is now COMPLETE with comprehensive coverage of the entire software development lifecycle. Consider creating GitOps-Skill if infrastructure automation becomes critical, or Observability-Skill if deeper integration between monitoring/tracing/logging is needed beyond the current Logging-Monitoring-Skill.
