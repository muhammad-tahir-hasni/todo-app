---
name: github-integration
description: Use this skill before adding new features to the repository, when reviewing PRs or refactoring codebase, when setting up new repositories, or when introducing automated workflows or CI/CD pipelines. Defines branching strategy, pull request conventions, commit message standards, CI/CD integration points, and collaborative development practices.
---

# GitHub Integration Skill

## Core Git and GitHub Principles

### 1. Single Source of Truth
- Main branch is always deployable
- All changes through pull requests
- No direct commits to protected branches
- Tagged releases for production deployments

### 2. Atomic Commits
- One logical change per commit
- Commit compiles and tests pass
- Commit message explains why, not what
- Easy to revert if needed

### 3. Linear History (Preferred)
- Squash or rebase before merge
- Avoid merge commits when possible
- Clean, readable history
- Easy to bisect for bugs

### 4. Collaboration First
- Code review required for all changes
- Clear PR descriptions
- Respectful, constructive feedback
- Knowledge sharing through reviews

### 5. Automation
- CI/CD runs on every PR
- Automated tests before merge
- Automated deployments after merge
- Reduce manual errors

## Branching Strategy

### Branch Types

**Protected Branches:**
```
main         # Production-ready code, always deployable
develop      # Integration branch for features (optional)
```

**Temporary Branches:**
```
feature/*    # New features (feature/add-todo-tags)
fix/*        # Bug fixes (fix/todo-deletion-error)
hotfix/*     # Emergency production fixes (hotfix/security-patch)
release/*    # Release preparation (release/v1.2.0)
```

### Simplified Git Flow for Todo App

**Branch Structure:**
```
main
└── feature/add-todo-filtering
└── feature/add-user-authentication
└── fix/todo-update-race-condition
└── hotfix/security-vulnerability
```

**Recommended: GitHub Flow (Simplified)**
- Single `main` branch
- Feature branches for all changes
- Pull requests for code review
- Merge to `main` after approval
- Deploy from `main`

**Alternative: Git Flow (For Larger Projects)**
- `main` and `develop` branches
- Feature branches from `develop`
- Merge to `develop` for testing
- Release branches from `develop` to `main`

**Recommendation for Todo App: GitHub Flow (simpler, sufficient)**

### Branch Naming Conventions

**Format:** `{type}/{description-in-kebab-case}`

**Types:**
- `feature/` - New features
- `fix/` - Bug fixes
- `hotfix/` - Emergency production fixes
- `refactor/` - Code refactoring
- `docs/` - Documentation updates
- `test/` - Test additions/fixes
- `chore/` - Build, dependencies, tooling

**Examples:**
```
feature/add-todo-filtering
feature/implement-user-authentication
fix/todo-deletion-race-condition
fix/invalid-date-format
hotfix/critical-security-patch
refactor/extract-todo-service
docs/update-api-documentation
test/add-todo-integration-tests
chore/upgrade-dependencies
```

**Rules:**
- Lowercase only
- Use hyphens, not underscores or spaces
- Descriptive but concise (2-5 words)
- Include issue number if applicable: `feature/123-add-filtering`

### Branch Protection Rules

**Main Branch:**
- Require pull request before merging
- Require 1+ approvals
- Require status checks to pass (CI/CD)
- Require branches to be up to date before merging
- No direct commits allowed
- No force pushes allowed

**Development Workflow:**
1. Create feature branch from `main`
2. Develop and commit changes
3. Open pull request to `main`
4. Code review and CI/CD checks
5. Merge after approval
6. Delete feature branch

## Commit Message Conventions

### Conventional Commits Format

**Structure:**
```
<type>(<scope>): <subject>

<body>

<footer>
```

**Type (Required):**
```
feat      # New feature
fix       # Bug fix
docs      # Documentation only
style     # Formatting, missing semi-colons, etc. (no code change)
refactor  # Code change that neither fixes a bug nor adds a feature
perf      # Performance improvement
test      # Adding or updating tests
chore     # Build process, dependencies, tooling
revert    # Revert previous commit
```

**Scope (Optional):**
- `api` - Backend API changes
- `ui` - Frontend UI changes
- `db` - Database changes
- `auth` - Authentication/authorization
- `config` - Configuration changes
- `deps` - Dependency updates

**Subject (Required):**
- Imperative mood ("Add feature" not "Added feature")
- Lowercase first letter
- No period at end
- Max 50 characters
- Clear, concise description

**Examples:**
```
feat(api): add endpoint for filtering todos by status

fix(ui): resolve todo deletion race condition

docs(readme): update installation instructions

refactor(db): extract todo repository pattern

test(api): add integration tests for todo CRUD operations

chore(deps): upgrade FastAPI to v0.109.0
```

### Detailed Commit Message

**For complex changes, include body:**
```
feat(auth): implement JWT-based authentication

Add JWT token generation and validation for user authentication.
Includes password hashing with bcrypt and refresh token support.

- Create authentication service with login/register endpoints
- Add JWT middleware for protected routes
- Implement password hashing and verification
- Add refresh token rotation

Closes #42
```

**Body Guidelines:**
- Explain why the change was made
- Describe what was changed (if not obvious)
- Include breaking changes
- Reference related issues

**Footer:**
- `Closes #123` - Closes issue
- `Fixes #123` - Fixes bug
- `Refs #123` - References issue
- `BREAKING CHANGE:` - Breaking change description

### Commit Best Practices

**DO:**
- Commit often (small, logical units)
- Write clear, descriptive messages
- Test before committing
- Ensure commits build successfully
- Reference issues when applicable

**DON'T:**
- Commit broken code
- Use vague messages ("Fix bug", "Update code")
- Mix unrelated changes in one commit
- Commit commented-out code
- Commit credentials or secrets

## Pull Request Workflow

### Creating Pull Requests

**PR Title Format:**
```
<type>(<scope>): <description>
```

Same format as commit messages (often the squashed commit message).

**Examples:**
```
feat(api): add todo filtering by status and date
fix(ui): resolve todo item deletion race condition
docs: update API documentation with authentication examples
```

### PR Description Template

```markdown
## Description
Brief description of what this PR does and why.

## Changes
- List of specific changes made
- Grouped by area (frontend, backend, database)

## Testing
- [ ] Unit tests added/updated
- [ ] Integration tests added/updated
- [ ] Manual testing completed
- [ ] All tests pass locally

## Screenshots (if UI changes)
Before:
![Before screenshot]

After:
![After screenshot]

## Checklist
- [ ] Code follows project coding standards
- [ ] Self-reviewed code
- [ ] Comments added for complex logic
- [ ] Documentation updated (if needed)
- [ ] No console.log or debug statements
- [ ] Database migrations created (if schema changes)

## Related Issues
Closes #123
Refs #456

## Breaking Changes
List any breaking changes and migration steps.
```

### PR Size Guidelines

**Ideal PR:**
- 200-400 lines changed
- Reviewable in 15-30 minutes
- Single focused change

**Too Large (> 800 lines):**
- Hard to review thoroughly
- Higher chance of bugs
- Consider splitting into multiple PRs

**Too Small (< 50 lines):**
- Fine for bug fixes or small refactors
- Consider batching very small changes

### PR Labels

**Type Labels:**
```
feature         # New feature
bug             # Bug fix
documentation   # Documentation changes
refactor        # Code refactoring
enhancement     # Enhancement to existing feature
```

**Status Labels:**
```
work-in-progress  # Not ready for review (use draft PR instead)
ready-for-review  # Ready for code review
needs-changes     # Changes requested
approved          # Approved, ready to merge
```

**Priority Labels:**
```
priority-critical  # Must be addressed immediately
priority-high      # Should be addressed soon
priority-medium    # Normal priority
priority-low       # Nice to have
```

**Area Labels:**
```
frontend        # Frontend changes
backend         # Backend changes
database        # Database changes
infrastructure  # CI/CD, deployment, infrastructure
```

## Code Review Guidelines

### Reviewer Responsibilities

**What to Review:**
1. **Functionality**: Does it work as intended?
2. **Tests**: Are there adequate tests?
3. **Code Quality**: Is it readable, maintainable?
4. **Architecture**: Does it fit the project structure?
5. **Security**: Any security vulnerabilities?
6. **Performance**: Any performance concerns?
7. **Documentation**: Is it documented appropriately?

**How to Review:**
- Read PR description first
- Check tests first (what should it do?)
- Review logic and implementation
- Run code locally if needed
- Leave specific, actionable feedback
- Suggest improvements, don't demand perfection
- Approve or request changes

**Feedback Types:**
```
[Critical]    # Must fix before merge
[Suggestion]  # Nice to have, optional
[Question]    # Seeking clarification
[Nitpick]     # Minor, not blocking
[Praise]      # Positive feedback
```

**Example Comments:**
```
[Critical] This function doesn't validate input. Add validation to prevent SQL injection.

[Suggestion] Consider extracting this logic into a separate function for reusability.

[Question] Why did we choose this approach over the repository pattern?

[Nitpick] Missing space after comma on line 42.

[Praise] Great test coverage! This will help prevent regressions.
```

### Author Responsibilities

**Before Requesting Review:**
- [ ] Self-review entire PR
- [ ] Run all tests locally
- [ ] Check for console.log, debug statements
- [ ] Update documentation
- [ ] Add screenshots (if UI changes)
- [ ] Ensure CI/CD passes
- [ ] Keep PR focused and reasonable size

**Responding to Feedback:**
- Respond to all comments
- Fix critical issues
- Discuss suggestions respectfully
- Mark conversations as resolved
- Push additional commits (don't force push during review)
- Request re-review when ready

### Approval Process

**Single Approver (Small Team):**
- 1 approval required
- Any team member can approve
- Author cannot approve own PR

**Multiple Approvers (Larger Team):**
- 2 approvals required
- At least 1 from senior developer
- Author cannot approve own PR
- Area expert should review (frontend/backend)

**Merge Conditions:**
- All required approvals received
- All CI/CD checks pass
- No unresolved conversations
- Branch up to date with main
- No merge conflicts

## Merge Strategies

### Squash and Merge (Recommended)

**When to Use:** Most feature branches

**Benefits:**
- Clean linear history
- One commit per feature
- Easy to revert
- Readable git log

**How It Works:**
- All commits squashed into single commit
- Commit message from PR title
- Original commits preserved in PR

**Example:**
```
Before:
- feat: add filtering
- fix: typo
- refactor: extract function
- test: add tests
- fix: review feedback

After:
- feat(api): add todo filtering by status and date
```

### Merge Commit

**When to Use:** Rare, for preserving history

**Benefits:**
- Preserves all individual commits
- Shows when feature was merged
- Full audit trail

**Drawbacks:**
- Cluttered history
- Harder to read git log
- Merge commits add noise

**Example:**
```
*   Merge pull request #42 from feature/add-filtering
|\
| * feat: add filtering
| * fix: typo
| * test: add tests
|/
```

### Rebase and Merge

**When to Use:** Clean commits you want to preserve

**Benefits:**
- Linear history (no merge commits)
- Preserves individual commits
- Clean history

**Drawbacks:**
- Requires clean commits
- Commit messages must be good
- More complex for beginners

**Recommendation for Todo App: Squash and Merge (simplest, cleanest)**

## CI/CD Integration Points

### Pre-Commit Hooks (Local)

**Purpose:** Catch issues before commit

**Checks:**
- Linting (ESLint, Ruff/Black)
- Formatting (Prettier, Black)
- Type checking (TypeScript, mypy)
- Run unit tests
- Check for secrets/credentials

**Tools:**
- `pre-commit` framework
- Husky (JavaScript)
- Git hooks

**Example Pre-Commit Hook:**
```yaml
# .pre-commit-config.yaml
repos:
  - repo: https://github.com/pre-commit/pre-commit-hooks
    hooks:
      - id: trailing-whitespace
      - id: end-of-file-fixer
      - id: check-yaml
      - id: check-added-large-files

  - repo: https://github.com/psf/black
    hooks:
      - id: black

  - repo: https://github.com/charliermarsh/ruff-pre-commit
    hooks:
      - id: ruff
```

### Pull Request Checks (CI)

**Purpose:** Automated validation on every PR

**Required Checks:**
1. **Linting**: Code style compliance
2. **Tests**: All tests pass
3. **Build**: Project builds successfully
4. **Type Checking**: No type errors
5. **Security Scan**: No vulnerabilities
6. **Code Coverage**: Meets minimum threshold (80%)

**GitHub Actions Example:**
```yaml
# .github/workflows/pr-checks.yml
name: PR Checks

on:
  pull_request:
    branches: [ main ]

jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run linter
        run: npm run lint

  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Run tests
        run: npm run test
      - name: Upload coverage
        run: npm run coverage

  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build project
        run: npm run build
```

### Post-Merge Actions (CD)

**Purpose:** Automated deployment after merge to main

**Actions:**
1. **Build**: Create production build
2. **Test**: Run full test suite
3. **Deploy**: Deploy to staging/production
4. **Tag**: Create release tag
5. **Notify**: Send deployment notifications

**GitHub Actions Example:**
```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [ main ]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3

      - name: Build
        run: npm run build

      - name: Test
        run: npm run test

      - name: Deploy to staging
        run: ./deploy.sh staging

      - name: Deploy to production
        if: github.ref == 'refs/heads/main'
        run: ./deploy.sh production
```

### Release Workflow

**When to Create Release:**
- Major version (v1.0.0, v2.0.0)
- Minor version (v1.1.0, v1.2.0)
- Patch version (v1.0.1, v1.0.2)

**Release Process:**
1. Create release branch: `release/v1.2.0`
2. Update version numbers
3. Update CHANGELOG
4. Merge to main via PR
5. Tag main with version: `git tag v1.2.0`
6. Create GitHub release
7. Automated deployment triggered

**Semantic Versioning:**
```
MAJOR.MINOR.PATCH

MAJOR: Breaking changes (v1.0.0 → v2.0.0)
MINOR: New features, backward compatible (v1.0.0 → v1.1.0)
PATCH: Bug fixes, backward compatible (v1.0.0 → v1.0.1)
```

## Repository Structure

### Essential Files

**Root Directory:**
```
.github/              # GitHub-specific files
  workflows/          # GitHub Actions workflows
  PULL_REQUEST_TEMPLATE.md
  ISSUE_TEMPLATE/
    bug_report.md
    feature_request.md
.gitignore            # Ignored files
README.md             # Project documentation
LICENSE               # License file
CHANGELOG.md          # Version history
CONTRIBUTING.md       # Contribution guidelines
```

### .gitignore Best Practices

**Categories to Ignore:**
```gitignore
# Environment variables (secrets)
.env
.env.local
.env.*.local

# Dependencies
node_modules/
venv/
__pycache__/
*.pyc

# Build outputs
dist/
build/
*.egg-info/

# IDE files
.vscode/
.idea/
*.swp
*.swo

# OS files
.DS_Store
Thumbs.db

# Logs
*.log
logs/

# Database
*.db
*.sqlite
*.sqlite3

# Testing
.coverage
htmlcov/
.pytest_cache/
```

**Don't Ignore:**
- Lock files (`package-lock.json`, `poetry.lock`)
- Configuration templates (`.env.example`)
- Test fixtures
- Documentation

### README.md Structure

```markdown
# Todo App

Brief description of the project.

## Features
- Feature 1
- Feature 2

## Prerequisites
- Node.js 18+
- Python 3.10+
- PostgreSQL 14+

## Installation

### Backend
```bash
cd backend
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### Frontend
```bash
cd frontend
npm install
```

## Configuration
Copy `.env.example` to `.env` and configure:
- `DATABASE_URL`
- `SECRET_KEY`

## Running

### Development
```bash
# Backend
cd backend
uvicorn app.main:app --reload

# Frontend
cd frontend
npm run dev
```

## Testing
```bash
# Backend
pytest

# Frontend
npm test
```

## Deployment
See [DEPLOYMENT.md](docs/DEPLOYMENT.md)

## Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md)

## License
MIT License - see [LICENSE](LICENSE)
```

### CONTRIBUTING.md

```markdown
# Contributing to Todo App

## Getting Started
1. Fork repository
2. Clone your fork
3. Create feature branch
4. Make changes
5. Run tests
6. Commit with conventional commit format
7. Push to fork
8. Create pull request

## Development Setup
See [README.md](README.md) for installation.

## Code Standards
- Follow [coding-standards skill](skills/coding-standards/)
- Run linter before committing
- Add tests for new features
- Update documentation

## Commit Messages
Use [Conventional Commits](https://www.conventionalcommits.org/):
- `feat:` New features
- `fix:` Bug fixes
- `docs:` Documentation
- `test:` Tests

## Pull Requests
- Keep PRs focused and small (< 400 lines)
- Write clear description
- Add tests
- Update documentation
- Respond to review feedback

## Code Review
- Be respectful and constructive
- Focus on code, not person
- Suggest improvements
- Approve when ready
```

## Dependency Management

### Package Lock Files

**Always Commit:**
- `package-lock.json` (Node.js)
- `poetry.lock` (Python Poetry)
- `Pipfile.lock` (Python Pipenv)

**Benefits:**
- Reproducible builds
- Exact versions for all dependencies
- Prevents supply chain attacks
- Consistent across all environments

### Updating Dependencies

**Regular Updates:**
```bash
# Check for outdated dependencies
npm outdated
pip list --outdated

# Update minor/patch versions
npm update
poetry update

# Update major versions manually
npm install package@latest
poetry add package@latest
```

**Security Updates:**
```bash
# Check for vulnerabilities
npm audit
safety check

# Fix vulnerabilities
npm audit fix
poetry update
```

**Dependency Update Strategy:**
- Update weekly (minor/patch)
- Update monthly (major versions)
- Update immediately (security fixes)
- Test thoroughly after updates
- Create PR for dependency updates

### Monorepo Considerations

**For Todo App (Not Monorepo):**
```
todo-app/
├── frontend/         # Separate package.json
├── backend/          # Separate requirements.txt
└── README.md
```

**Each directory manages own dependencies independently.**

**If Monorepo (Lerna/Turborepo):**
- Shared dependencies in root
- Individual dependencies in packages
- Workspace configuration
- Consistent versions across packages

## Collaboration Patterns

### Issue Tracking

**Issue Templates:**
```markdown
# Bug Report
**Describe the bug**
A clear description of the bug.

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What should happen.

**Screenshots**
If applicable.

**Environment**
- OS: [e.g., macOS]
- Browser: [e.g., Chrome]
- Version: [e.g., 1.0.0]
```

**Issue Labels:**
- `bug` - Something isn't working
- `enhancement` - New feature or request
- `documentation` - Documentation improvements
- `good first issue` - Good for newcomers
- `help wanted` - Extra attention needed

### Project Boards

**Kanban Columns:**
```
Backlog → To Do → In Progress → In Review → Done
```

**Issue Lifecycle:**
1. Create issue → Backlog
2. Prioritize → To Do
3. Assign → In Progress
4. Create PR → In Review
5. Merge PR → Done

### Team Workflows

**Single Developer:**
- Create feature branch
- Develop feature
- Self-review
- Merge when ready

**Small Team (2-5):**
- Create feature branch
- Develop feature
- Open PR
- Peer review (1 approval)
- Merge after approval

**Larger Team (5+):**
- Create feature branch from develop
- Develop feature
- Open PR to develop
- Code review (2 approvals)
- Merge to develop
- Release branch to main
- Deploy from main

## Common GitHub Anti-Patterns

### 1. Committing to Main Directly

**Problem:**
```bash
# BAD: Direct commit to main
git checkout main
git commit -m "fix bug"
git push origin main
```

**Solution:**
```bash
# GOOD: Feature branch + PR
git checkout -b fix/bug-description
git commit -m "fix: resolve bug description"
git push origin fix/bug-description
# Create PR on GitHub
```

### 2. Force Pushing to Shared Branches

**Problem:**
```bash
# BAD: Force push to main or shared branch
git push --force origin main
```

**Solution:**
```bash
# GOOD: Never force push to main
# Only force push to your own feature branch if needed
git push --force-with-lease origin feature/my-branch
```

### 3. Large, Unfocused Commits

**Problem:**
```bash
# BAD: Everything in one commit
git add .
git commit -m "various changes"
```

**Solution:**
```bash
# GOOD: Focused, atomic commits
git add src/components/TodoItem.jsx
git commit -m "feat(ui): add TodoItem component"

git add src/api/todos.js
git commit -m "feat(api): add getTodos endpoint"
```

### 4. Vague Commit Messages

**Problem:**
```
fix bug
update code
changes
WIP
asdf
```

**Solution:**
```
fix(api): resolve race condition in todo deletion
refactor(db): extract todo repository pattern
docs: update API documentation with examples
```

### 5. Not Pulling Before Pushing

**Problem:**
```bash
# BAD: Push without pulling first
git push origin feature/my-branch
# Error: Updates were rejected
```

**Solution:**
```bash
# GOOD: Pull before pushing
git pull origin feature/my-branch --rebase
git push origin feature/my-branch
```

### 6. Committing Secrets

**Problem:**
```env
# Committed .env file with secrets
DATABASE_URL=postgresql://admin:password123@prod.db.com:5432/todos
SECRET_KEY=super-secret-production-key
AWS_ACCESS_KEY=AKIAIOSFODNN7EXAMPLE
```

**Solution:**
- Never commit `.env` files
- Use `.env.example` templates
- Store secrets in GitHub Secrets
- Use secret scanning tools

### 7. Giant Pull Requests

**Problem:**
```
PR with 2000+ lines changed across 50 files
```

**Solution:**
- Break into smaller PRs (200-400 lines)
- One feature per PR
- Easier to review
- Easier to revert

### 8. No Branch Protection

**Problem:**
- Anyone can push to main
- No code review required
- No CI/CD checks

**Solution:**
- Enable branch protection on main
- Require PR reviews (1+ approvals)
- Require CI/CD checks to pass
- Block force pushes

### 9. Not Deleting Merged Branches

**Problem:**
```bash
git branch -a
# 50+ stale feature branches
```

**Solution:**
- Delete branch after merge (GitHub option)
- Clean up local branches periodically:
```bash
git branch --merged | grep -v main | xargs git branch -d
```

### 10. No .gitignore

**Problem:**
```
Committing node_modules/, .env, .DS_Store, *.log
```

**Solution:**
- Create comprehensive .gitignore
- Use gitignore.io templates
- Add to .gitignore before first commit

## GitHub Best Practices Checklist

### Repository Setup
- [ ] Initialize with README
- [ ] Add .gitignore (comprehensive)
- [ ] Add LICENSE
- [ ] Add CONTRIBUTING.md
- [ ] Add PR template
- [ ] Add issue templates
- [ ] Enable branch protection on main
- [ ] Set up GitHub Actions (CI/CD)
- [ ] Configure required reviewers
- [ ] Enable security alerts

### Before Committing
- [ ] Run tests locally
- [ ] Run linter
- [ ] Self-review changes
- [ ] Check for secrets/credentials
- [ ] Write clear commit message
- [ ] Atomic, focused commit

### Before Creating PR
- [ ] Pull latest from main
- [ ] Rebase if needed
- [ ] Run full test suite
- [ ] Write PR description
- [ ] Add labels
- [ ] Request reviewers
- [ ] Link related issues

### Before Merging PR
- [ ] All reviews approved
- [ ] All CI/CD checks pass
- [ ] No merge conflicts
- [ ] Branch up to date
- [ ] No unresolved conversations

### After Merging PR
- [ ] Delete feature branch
- [ ] Close related issues
- [ ] Update project board
- [ ] Monitor deployment
- [ ] Verify in production

## Explicit Non-Goals

**This skill does NOT:**
- Define specific GitHub Actions workflows (implementation detail)
- Cover GitHub Enterprise features (focus on GitHub.com)
- Define project management methodology (Agile, Scrum, Kanban)
- Cover GitLab, Bitbucket, or other platforms
- Define deployment strategies (separate DevOps concern)
- Cover advanced Git operations (cherry-pick, submodules, subtrees)
- Define security policies (separate security concern)
- Cover GitHub Apps or integrations (implementation detail)

**Focus ONLY on:**
- Branching strategy and workflow
- Pull request and code review conventions
- Commit message standards
- CI/CD integration points
- Repository structure and management
- Collaborative development practices
- Common anti-patterns and best practices

## Skill Authority

This skill defines authoritative GitHub workflow and version control practices for the Todo application. All repository management and collaborative development must comply with these standards.

**Version**: 1.0.0
**Created**: 2025-12-31
**Target**: Clean, collaborative, maintainable Git and GitHub workflow following industry best practices
