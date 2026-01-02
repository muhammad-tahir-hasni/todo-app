---
id: 010
title: Subagent-Orchestrator-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "orchestration", "coordination", "multi-agent", "workflow", "dependencies", "task-delegation"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/subagent-orchestrator/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Subagent-Orchestrator-Skill (22nd skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Subagent-Orchestrator-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to coordinate multiple subagents responsible for frontend, backend, UI/UX, testing, notifications, analytics, deployment, and security.

Responsibilities:
- Manage task delegation to relevant subagents
- Ensure smooth inter-agent communication and data flow
- Maintain task dependencies and execution order
- Monitor subagent outputs for consistency and reliability
- Provide guidance for error handling between agents
- Document anti-patterns in agent orchestration

Triggers:
- Use this skill when multiple subagents are performing related tasks
- Use this skill when a complex feature requires collaboration between layers
- Use this skill to automate repetitive workflows across subagents
- Use this skill when scaling the system with additional subagents

Constraints:
- Follow concise skill design principles
- Use SKILL.md only (no real-time orchestration engine tutorials)
- Avoid hardcoding subagent logic
- Do NOT replace actual subagent functionality
- Focus on reusable intelligence for coordination and orchestration

Deliverables:
- A complete skill folder structure
- SKILL.md with YAML frontmatter (name, description only)
- Optional references for orchestration patterns and dependency management
- No scripts unless deterministic orchestration helpers are required
- No assets

SKILL.md Requirements:
- Frontmatter description must clearly explain when this skill should be applied
- Body must include:
  - Task delegation patterns
  - Inter-agent communication guidelines
  - Dependency and execution order management
  - Error handling and fallback strategies
  - Common orchestration anti-patterns
  - Explicit non-goals

Now design this skill professionally following modern enterprise-grade subagent orchestration standards.
Return the full skill folder structure and contents."

## Response snapshot

Successfully created comprehensive Subagent-Orchestrator-Skill covering patterns for coordinating multiple specialized agents in complex, multi-layer workflows:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions for multi-agent scenarios
- 10 major sections with production-ready orchestration patterns
- Explicit non-goals defining boundaries (not an AI framework, not agent implementation)
- Extensive examples for simple features (3 agents), complex features (6 agents), and debugging workflows

**Note on Relationship to Other Skills:**
This is a META-SKILL that coordinates all other skills:
- Frontend-Enhancer, Backend-Enhancer, Testing-QA, etc. = What each agent does (domain expertise)
- Subagent-Orchestrator = How to coordinate multiple agents for complex features (THIS skill)
- CI-CD-Automation = How to automate the delivery pipeline (complements orchestration)

**Key Sections:**

1. **Core Principles**
   - Single Responsibility per Agent: Each agent has clear, focused domain expertise
   - Explicit Dependencies Over Implicit Assumptions: Always declare what each agent needs before starting
   - Fail Fast with Clear Handoffs: Report blockers immediately, hand off to orchestrator
   - Parallel Execution When Possible: Run independent tasks concurrently to maximize throughput

2. **Task Delegation Patterns (4 patterns)**

   a) **Feature Decomposition:**
      - Break down user-facing feature into domain-specific tasks
      - Example: "Add todo due date reminders" → Backend (Celery), Frontend (DatePicker), Notification (Email/Push), Testing (E2E), Deployment (Celery worker)
      - Execution phases: Parallel design → Sequential implementation → Testing → Deployment

   b) **Layered Architecture Delegation:**
      - Delegate following application layers (bottom-up)
      - Data Layer (Database) → Business Logic (Backend) → API (Backend) → Presentation (Frontend) → Testing → Deployment
      - Each layer builds on previous layer's outputs

   c) **Cross-Cutting Concerns Delegation:**
      - Concerns affecting all layers require coordination
      - Example: "Add request logging" → Backend (middleware), Frontend (correlation ID), Monitoring (ELK), Security (mask PII), Testing (verify logs)
      - Define shared contract first, then all agents implement

   d) **Agent Specialization by Stack:**
      - Python/FastAPI Agent, React/TypeScript Agent, Database Agent, DevOps Agent, Security Agent, Analytics Agent
      - Example: "Optimize todo loading" → Database (indexes), Backend (pagination), Frontend (infinite scroll), DevOps (Redis cache), Analytics (track load times), Testing (load test)

3. **Inter-Agent Communication**

   a) **Input/Output Contracts:**
      - Each agent declares inputs required and outputs produced
      - Example: Backend API Agent needs database schema, produces API endpoints + response schema + OpenAPI docs
      - Consumers: Frontend (response schema), Testing (endpoints + errors), Documentation (OpenAPI)

   b) **Shared Context Format:**
      - Standardized JSON format for passing context between agents
      - Contains: feature name, phase, database schema, API endpoints, frontend components, dependencies
      - Single source of truth for all agents

   c) **Handoff Protocol:**
      - Backend → Frontend handoff includes: API endpoint, response schema, error handling, rate limits
      - Frontend confirms receipt and starts integration with validated schema

   d) **Communication Anti-Patterns:**
      - ❌ No clear outputs (rework required)
      - ❌ Assumptions without validation (integration breaks)
      - ❌ Over-communication/micromanaging (trust agent expertise)

4. **Dependency and Execution Order Management**

   a) **Dependency Graph (DAG):**
      - Example: Authentication feature
      - Database Schema → Backend Auth API → (Frontend Login + Session Management) → Integration Tests → E2E Tests → Deployment
      - Translate DAG to execution phases with parallel opportunities

   b) **Execution Strategies (3 strategies):**

      **Sequential (Waterfall):**
      - Use when strict dependencies exist
      - DB → Backend → Frontend → Testing (each depends on previous)

      **Parallel (Fan-Out/Fan-In):**
      - Use for independent tasks
      - Start Backend + Frontend + Documentation in parallel
      - Wait for all to complete (fan-in)
      - Then run Testing (depends on all)

      **Pipeline (Assembly Line):**
      - Use for repetitive workflows
      - Spec → Plan → Backend → Frontend → Testing → Deployment
      - Each stage passes output to next stage

   c) **Handling Circular Dependencies:**
      - Problem: Frontend needs API schema, Backend needs UI mockup
      - Solution: Contract-First Design (define OpenAPI spec first, both work against contract)

5. **Error Handling and Fallback Strategies**

   a) **Error Classification:**
      - Recoverable (retry): Network timeouts, flaky tests
      - Blocker (escalate): Missing dependencies, ambiguous requirements, tech debt
      - Fatal (abort): Invalid task, security vulnerabilities, breaking changes

   b) **Error Handling Patterns:**

      **Retry with Exponential Backoff:**
      - Max 3 retries with 1s, 2s, 4s wait times
      - Only for RECOVERABLE errors

      **Graceful Degradation:**
      - Example: S3 uploads not available in dev
      - Fallback: Local file uploads with /api/uploads/:filename
      - Document: "TODO: Migrate to S3 in production"

      **Checkpoint and Resume:**
      - Save checkpoints after each agent completes
      - If Frontend fails, resume from Backend checkpoint without re-running Database + Backend

   c) **Conflict Resolution:**
      - Problem: Two agents modify same file
      - Strategy 1 (Preferred): Sequential execution
      - Strategy 2: Manual merge after both complete
      - Strategy 3 (Proactive): Coordination before starting

6. **Monitoring and Validation**

   a) **Subagent Output Validation:**
      - Completeness: All required outputs provided
      - Format: Outputs match expected schema
      - Quality: Outputs meet quality standards (e.g., coverage ≥80%)
      - Security: No hardcoded secrets

   b) **Agent Performance Metrics:**
      - Success Rate (% completed without errors)
      - Average Duration (time per task type)
      - Rework Rate (% requiring changes)
      - Blocker Rate (% blocked by dependencies)

   c) **Health Checks (Daily):**
      - Agent availability (all agents invokable?)
      - Dependency integrity (contracts still valid?)
      - Context freshness (shared context up to date?)
      - Error rate (any patterns in failures?)

7. **Common Orchestration Anti-Patterns (10 total)**

   1. **Too Many Agents (Over-Segmentation)**
      - Bad: 4 separate database agents (Schema, Migration, Index, Constraint)
      - Good: 1 Database Agent handling cohesive unit

   2. **Unclear Agent Responsibilities (Overlap)**
      - Bad: Backend, Frontend, Security all add validation (conflicts)
      - Good: Clear separation by layer (client-side, server-side, security)

   3. **No Dependency Declaration (Implicit Ordering)**
      - Bad: "Build authentication" without specifying order
      - Good: Explicit dependencies (Database → Backend → Frontend → Testing)

   4. **Silent Failures (No Error Propagation)**
      - Bad: Backend fails but doesn't notify, Frontend proceeds
      - Good: Backend reports blocker immediately, Frontend waits

   5. **God Orchestrator (Micromanaging)**
      - Bad: Orchestrator specifies every implementation detail
      - Good: Orchestrator delegates goals, agents decide implementation

   6. **No Shared Context (Repeated Discovery)**
      - Bad: Each agent reads database schema independently
      - Good: Shared context with single source of truth

   7. **Ignoring Parallel Opportunities (Serial Execution)**
      - Bad: Backend (10min) → Frontend (15min) → Docs (5min) = 30min total
      - Good: All parallel = 15min total (longest task)

   8. **No Validation Between Stages**
      - Bad: Pass incomplete API schema, discover missing errors late
      - Good: Validate outputs before passing to next agent

   9. **Hardcoded Agent Logic (No Flexibility)**
      - Bad: orchestrate_feature() hardcodes backend → frontend → testing
      - Good: Agent pipeline as configurable list

   10. **No Rollback on Failure**
       - Bad: Frontend fails, but Database + Backend changes remain
       - Good: Rollback checkpoints to clean state

8. **Orchestration Workflow Examples (3 examples)**

   a) **Simple Feature: "Add todo priority field" (3 agents)**
      - Database Agent: Add priority column (5 min)
      - Backend Agent: Update schemas + filter (10 min)
      - Frontend Agent: Add dropdown + badge (15 min)
      - Total: 30 minutes (sequential)

   b) **Complex Feature: "Real-time collaborative editing" (6 agents)**
      - Architecture Agent: Design WebSocket architecture (30 min)
      - Database Agent (parallel): Add sessions table (20 min)
      - Backend Agent: Implement WebSocket + conflict resolution (60 min)
      - Frontend Agent: WebSocket client + real-time UI (45 min)
      - Testing Agent: Concurrent users tests (40 min)
      - Deployment Agent: Configure WebSocket support (30 min)
      - Total: 3.5 hours (with parallelization)

   c) **Debugging Workflow: "Todos not loading for some users" (5 agents)**
      - Monitoring Agent: Identify error patterns (10 min)
      - Database Agent: Analyze slow queries (15 min)
      - Backend Agent: Add index + pagination (20 min)
      - Testing Agent: Load test with large datasets (15 min)
      - Deployment Agent: Deploy fix + monitor (10 min)
      - Total: 70 minutes (sequential debugging)

**Explicit Non-Goals:**
- AI Agent Frameworks (LangChain, AutoGPT) - Focus on task orchestration, not AI architecture
- Implementing Subagents - See domain-specific skills (Frontend-Enhancer, Backend-Enhancer)
- Real-Time Orchestration Engines (Airflow, Temporal, Celery) - Focus on patterns, not tools
- Human-Agent Collaboration - Focus on agent-to-agent coordination
- Agent Training/Learning - Focus on deterministic orchestration
- Multi-Tenant Agent Systems - Focus on single-project coordination
- Agent Monitoring Dashboards - Focus on validation patterns
- Cross-Project Orchestration - Focus on single Todo app

**Code Examples Provided:**
- Task Delegation: Feature decomposition (due date reminders), layered delegation, cross-cutting (logging), stack specialization (performance optimization)
- Input/Output Contracts: Backend API Agent contract with inputs/outputs/consumers
- Shared Context Format: JSON schema with feature, database, API, frontend, dependencies
- Handoff Protocol: Backend → Frontend with complete API details
- Dependency Graph: Authentication DAG with execution phases
- Execution Strategies: Sequential (waterfall pseudocode), Parallel (fan-out/fan-in), Pipeline (assembly line)
- Error Handling: Retry with exponential backoff, graceful degradation (S3 fallback), checkpoint/resume
- Output Validation: Validate completeness, format, quality, security
- Agent Performance: Success rate, duration, rework rate, blocker rate dashboard
- All 10 anti-patterns with BAD/GOOD examples
- 3 complete workflow examples (simple, complex, debugging)

## Outcome

- ✅ Impact: Created meta-skill for coordinating multiple specialized agents in complex workflows, enabling efficient multi-layer feature development
- 🧪 Tests: N/A (documentation artifact defining orchestration patterns)
- 📁 Files: 1 comprehensive skill file (45KB, 1100+ lines) covering complete agent orchestration patterns
- 🔁 Next prompts: Apply orchestration patterns to multi-layer features, implement DAG-based dependencies, add checkpoint/resume for resilience
- 🧠 Reflection: This META-SKILL ties together all 21 previous skills by defining HOW to coordinate them. Critical for complex features like "real-time collaboration" or "authentication" that require Database + Backend + Frontend + Testing + Deployment agents working together. The emphasis on explicit dependencies, parallel execution, and clear handoffs ensures efficient multi-agent workflows. The 10 anti-patterns (especially "God Orchestrator" and "No Shared Context") prevent common coordination failures.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 21 skills)
- Next experiment (smallest change to try): The 22-skill library now includes the meta-layer for coordination. Consider creating Refactoring-Strategy-Skill if large-scale code improvements become frequent, or Code-Review-Skill if quality assurance patterns need formalization beyond Testing-QA-Skill.
