---
id: 003
title: Testing-QA-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "testing", "qa", "unit-tests", "integration-tests", "e2e", "coverage", "ci-cd"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/testing-qa/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Testing-QA-Skill (15th skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Testing-QA-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to define consistent, maintainable, and automated testing practices.

Responsibilities:
- Define unit, integration, and end-to-end testing strategies
- Establish testing conventions and coverage goals
- Provide guidance on CI/CD integration for automated tests
- Document best practices for writing reusable test cases
- Ensure tests are maintainable and scalable across features
- Identify anti-patterns in testing and QA processes"

Requirements included:
- Testing pyramid (unit 70%, integration 20%, E2E 10%)
- AAA pattern (Arrange, Act, Assert)
- Test naming conventions
- Fixtures and factories
- Mocking and stubbing strategies
- Coverage goals (80% minimum)
- CI/CD integration
- Common anti-patterns

## Response snapshot

Successfully created comprehensive Testing-QA-Skill covering enterprise-grade testing practices for full-stack applications:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions
- 11 major sections with production-ready patterns
- Explicit non-goals defining boundaries
- Extensive code examples for Python/pytest and JavaScript/Vitest

**Key Sections:**

1. **Core Principles**
   - Testing Pyramid: Base 70% unit tests, Middle 20% integration, Top 10% E2E
   - Test Independence: Isolated, deterministic, fast feedback (<10ms unit, <100ms integration, <5s E2E)
   - Maintainability First: Self-documenting, DRY principle, refactor-friendly
   - Coverage with Purpose: 80% minimum, 100% critical paths, focus on behavior not lines

2. **Testing Strategy**
   - Unit Tests (70%): Pure functions, component rendering, service methods, utilities, validation, edge cases
   - Integration Tests (20%): API+DB, auth flows, component interactions, service+repository, state+API
   - E2E Tests (10%): Critical user journeys, happy paths, error recovery, cross-browser
   - Clear guidance on what to test vs what NOT to test in each category

3. **Test Organization**
   - Backend structure: tests/{unit,integration,e2e,fixtures}/
   - Frontend structure: co-located tests (Component.jsx + Component.test.jsx)
   - conftest.py with shared fixtures (db_session, client, auth_headers, test_user)
   - test/setup.js with MSW server configuration
   - test/utils/test-utils.jsx with custom render helpers (QueryClient, Router, Auth providers)
   - test/mocks/ for MSW handlers and server setup

4. **Test Patterns**
   - AAA Pattern: Arrange, Act, Assert with clear separation
   - Backend naming: `test_<what>_<condition>_<expected_result>`
   - Frontend naming: `should <expected_result> when <condition>`
   - Fixtures and factories for reusable test data
   - Backend: pytest fixtures with factory pattern
   - Frontend: createTodo() and createTodos() factory functions

5. **Unit Testing Best Practices**
   - Backend: Testing services, validators, utilities with pytest
   - Parametrized tests for multiple scenarios
   - Frontend: Testing components (React Testing Library), hooks (renderHook), services
   - Component tests: render, user interactions, assertions
   - Hook tests: renderHook with QueryClient wrapper, async operations
   - Service tests: API calls with MSW mocking

6. **Integration Testing Best Practices**
   - Backend: API endpoints with real database, repository layer tests
   - Testing authentication/authorization (401, 403 responses)
   - Testing cross-user access control
   - Testing error responses (404, 422)
   - Frontend: Form submission with API integration, state management + API

7. **End-to-End Testing**
   - Playwright configuration for multiple browsers
   - Critical user journeys: Login → Create → Complete → Delete
   - Screenshot/video on failure
   - Setup/teardown with beforeEach hooks
   - Error scenario testing

8. **Test Coverage**
   - Coverage goals: Overall 80%, Critical paths 100%, Services 90%, API 85%, Components 75%, Utilities 90%
   - pytest-cov configuration: --cov=app, --cov-report=html/term-missing, --cov-fail-under=80
   - Vitest coverage: provider v8, lines/functions/branches/statements all 80%
   - Coverage metrics: Lines, Functions, Branches, Statements
   - Emphasis: Behavior coverage over line coverage

9. **CI/CD Integration**
   - GitHub Actions workflow with 3 jobs: backend-tests, frontend-tests, e2e-tests
   - Backend: pytest with PostgreSQL service, coverage upload to Codecov
   - Frontend: npm test with coverage, Codecov integration
   - E2E: Playwright tests after unit/integration pass, docker-compose for services
   - Pre-commit hooks for running tests on changed files

10. **Mocking and Stubbing**
    - When to mock: External APIs, database (unit tests), time, file system, network
    - When NOT to mock: Code under test, simple transformations, internal methods
    - Backend: pytest-mock for patching, unittest.mock for time mocking
    - Frontend: MSW for API mocking, vi.fn() for function mocking
    - Override MSW handlers for specific test scenarios

11. **Test Data Management**
    - Test database strategy: Separate DB, reset before each test, transactions with rollback, minimal seeding
    - Backend: reset_database fixture with rollback
    - Frontend: MSW mocking eliminates need for real database
    - Test data builders: UserBuilder pattern (fluent API), factory functions for frontend

**Common Anti-Patterns (10 total):**
1. Testing implementation instead of behavior
2. Test interdependence (shared state, order-dependent)
3. Excessive mocking (mocking everything)
4. Flaky tests (time dependencies, race conditions)
5. Slow test suites (10+ minutes, inappropriate test types)
6. No assertions or too many assertions
7. Missing edge cases (only happy path)
8. Ignoring test failures (flaky tests accepted)
9. Not testing error paths
10. Hard-coded test data in multiple places

**Explicit Non-Goals:**
- Performance testing (load, stress, endurance with JMeter/k6)
- Security testing (penetration, vulnerability scanning, OWASP)
- Accessibility testing (covered in Accessibility-Skill)
- Visual regression testing (Percy, Chromatic)
- Mutation testing (mutmut, Stryker)
- Contract testing (Pact for microservices)
- Chaos engineering (fault injection)

**Code Examples Provided:**
- Python: conftest.py with fixtures, unit test examples, integration tests, parametrized tests, mocking
- JavaScript: test setup, test-utils.jsx, MSW handlers/server, component tests, hook tests, service tests, E2E tests
- Playwright configuration and E2E journey tests
- GitHub Actions complete workflow (backend, frontend, E2E)
- Coverage configuration for pytest-cov and Vitest

## Outcome

- ✅ Impact: Created comprehensive testing skill establishing enterprise-grade QA standards covering unit, integration, and E2E testing for full-stack applications
- 🧪 Tests: N/A (documentation artifact defining testing practices)
- 📁 Files: 1 comprehensive skill file (41KB, 1000+ lines) covering complete testing stack
- 🔁 Next prompts: Apply testing patterns when implementing features, set up CI/CD with test automation, achieve 80% coverage baseline
- 🧠 Reflection: Critical addition to the skill library. Testing is foundational for production-grade systems - this skill ensures consistent, maintainable test practices with clear guidance on what/how/when to test. The testing pyramid prevents over-reliance on slow E2E tests while maintaining comprehensive coverage.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 14 skills)
- Next experiment (smallest change to try): Consider creating Performance-Testing-Skill if load/stress testing becomes critical, or Contract-Testing-Skill if microservices architecture is adopted
