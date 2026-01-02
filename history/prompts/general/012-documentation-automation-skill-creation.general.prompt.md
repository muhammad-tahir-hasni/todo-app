---
id: 012
title: Documentation-Automation-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "documentation", "automation", "api-docs", "readme", "changelog", "onboarding", "openapi", "typedoc"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/documentation-automation/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Documentation-Automation-Skill (24th skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Documentation-Automation-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to provide reusable intelligence for generating and maintaining documentation automatically.

Responsibilities:
- Auto-generate API documentation based on backend and frontend endpoints
- Create consistent README files for modules, services, and subagents
- Maintain changelogs and version history
- Provide guidance for developer onboarding and workflow guides
- Ensure documentation integrates with code changes and updates
- Document anti-patterns in maintaining documentation

Triggers:
- Use this skill when adding new features or services
- Use this skill when updating APIs or workflows
- Use this skill to standardize documentation across modules
- Use this skill when onboarding new developers

Constraints:
- Follow concise skill design principles
- Use SKILL.md only (no actual markdown generation scripts unless deterministic helpers required)
- Avoid writing business logic
- Do NOT replace human review of critical docs
- Focus on reusable intelligence for documentation automation

Deliverables:
- A complete skill folder structure
- SKILL.md with YAML frontmatter (name, description only)
- Optional references for documentation standards, templates, and best practices
- No scripts unless deterministic documentation helpers are required
- No assets

SKILL.md Requirements:
- Frontmatter description must clearly explain when this skill should be applied
- Body must include:
  - Documentation automation patterns
  - API doc generation conventions
  - README and changelog guidelines
  - Developer onboarding best practices
  - Common documentation anti-patterns
  - Explicit non-goals

Now design this skill professionally following modern enterprise-grade documentation standards.
Return the full skill folder structure and contents."

## Response snapshot

Successfully created comprehensive Documentation-Automation-Skill covering automated documentation generation and maintenance patterns:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions for documentation automation
- 10 major sections with production-ready documentation patterns
- Explicit non-goals defining boundaries (not content writing, not user-facing help)
- Complete automation patterns from API docs to changelogs to onboarding guides

**Note on Relationship to Other Skills:**
This skill provides DOCUMENTATION automation for all other skills:
- Feature-Generator, Backend-Enhancer, Frontend-Enhancer = What to build
- Documentation-Automation = How to document what you build (auto-generate from code)
- CI-CD-Automation = How to automate deployment (includes docs deployment)

**Key Sections:**

1. **Core Principles**

   a) **Documentation as Code:**
      - Source of truth in code (comments, type annotations, schemas)
      - Version controlled (all docs in git, reviewed in PRs)
      - Automated generation (generate from code, don't duplicate)
      - Tested (validate links, code examples, consistency)

   b) **Single Source of Truth:**
      - Each piece of information exists in one place
      - Example: Database schema in models.py → auto-generate database.md, API.md, README.md

   c) **Automation Over Manual Updates:**
      - Pre-commit: Generate docs before commit
      - CI/CD: Build and deploy docs on merge
      - Release: Generate changelog and migration guides
      - Nightly: Update coverage reports, check dead links

   d) **Progressive Disclosure:**
      - Quick Start (5 min), Tutorial (30 min), How-To Guides (10 min), Reference (lookup), Deep Dives (60+ min)

2. **API Documentation Patterns**

   **FastAPI Automatic Documentation:**
   - OpenAPI spec auto-generated from route decorators, Pydantic models, docstrings, type annotations
   - Swagger UI at /docs (interactive testing)
   - ReDoc at /redoc (clean documentation)
   - OpenAPI JSON at /openapi.json (machine-readable)

   **Complete Endpoint Documentation:**
   ```python
   @router.post(
       "/todos",
       response_model=TodoResponse,
       status_code=201,
       summary="Create a new todo",
       tags=["Todos"],
       responses={
           201: {"description": "Todo created successfully"},
           401: {"description": "Not authenticated"},
           422: {"description": "Validation error"},
       }
   )
   async def create_todo(todo_data: TodoCreate, current_user: User = Depends(get_current_user)):
       """
       Create a new todo for the authenticated user.

       Includes: description, authentication note, example request/response
       """
   ```

   **TypeDoc for Frontend:**
   - JSDoc comments with @param, @returns, @throws, @example
   - Generate with: `npx typedoc src/api/todoApi.ts --out docs/api`

   **Best Practices:**
   - Document all public APIs
   - Include examples (request, response, code)
   - Document errors (400, 401, 403, 404, 422, 500)

3. **README Patterns**

   **Module/Service README Structure:**
   - Overview (2-3 sentences)
   - Installation (commands)
   - Quick Start (minimal example)
   - API Reference (methods, parameters, returns)
   - Configuration (options table)
   - Architecture (diagram)
   - Development (tests, lint, build)
   - Troubleshooting (common issues)
   - Contributing, License

   **Root README.md (Project Overview):**
   - Features (bulleted list with checkmarks)
   - Tech Stack (frontend, backend, devops)
   - Quick Start (prerequisites, Docker setup)
   - Documentation (links to detailed guides)
   - Project Structure (directory tree)
   - Contributing (PR workflow)
   - License, Support

   **Auto-Generate README Sections:**
   - Extract from package.json (name, description, scripts)
   - Badges (CI status, coverage, license)

4. **Changelog Patterns**

   **Conventional Commits:**
   - Format: `<type>(<scope>): <subject>`
   - Types: feat, fix, docs, style, refactor, perf, test, chore
   - Examples:
     - `feat(tasks): add task priority field`
     - `fix(auth): prevent token expiration edge case`
     - `docs(api): update authentication examples`

   **Auto-Generate Changelog:**
   - Use conventional-changelog: `npx conventional-changelog -p angular -i CHANGELOG.md -s`
   - Generates CHANGELOG.md with Features, Bug Fixes, Breaking Changes sections
   - Links to commit hashes

   **Semantic Versioning:**
   - MAJOR.MINOR.PATCH
   - MAJOR: Breaking changes (1.0.0 → 2.0.0)
   - MINOR: New features (1.0.0 → 1.1.0)
   - PATCH: Bug fixes (1.0.0 → 1.0.1)
   - Auto-bump with semantic-release

5. **Code Documentation Patterns**

   **Python Docstrings (Google Style):**
   ```python
   def create_todo(user_id, title, description=None, priority='medium'):
       """
       Create a new todo for a user.

       Args:
           user_id: UUID of the todo owner
           title: Todo title (1-500 characters)
           description: Optional description
           priority: Task priority (low, medium, high, urgent)

       Returns:
           Todo: The created todo with generated ID

       Raises:
           ValidationError: If title is empty
           DatabaseError: If database write fails

       Example:
           >>> todo = create_todo(user_id=UUID('...'), title='Buy groceries')
           >>> print(todo.id)

       Note:
           This commits to database immediately.
       """
   ```

   **TypeScript JSDoc:**
   ```typescript
   /**
    * Custom React hook for managing todo list state.
    *
    * @param filters - Optional filters for todos
    * @returns Object with todos, loading state, CRUD operations
    *
    * @example
    * ```tsx
    * const { todos, isLoading, createTodo } = useTodos({ status: 'pending' });
    * ```
    *
    * @remarks
    * Uses React Query for caching and automatic refetching.
    */
   ```

   **Inline Comments (Explain WHY, not WHAT):**
   - Good: `# Use exponential decay to prioritize tasks with approaching due dates`
   - Bad: `# Calculate exponential of negative days divided by 7`

6. **Developer Onboarding Documentation**

   **Getting Started Guide:**
   - Prerequisites (Docker, Git, Node.js, Python)
   - Setup (15 minutes):
     1. Clone repository
     2. Environment configuration (.env)
     3. Start services (docker-compose up)
     4. Run migrations
     5. Create admin user
     6. Access application
   - Verify Setup (run tests)
   - Next Steps (architecture, code standards, first contribution)
   - Troubleshooting (common issues)

   **Architecture Documentation:**
   - Auto-generate diagrams with `diagrams` library:
     ```python
     from diagrams import Diagram, Cluster
     from diagrams.programming.framework import React, FastAPI

     with Diagram("Todo App Architecture"):
         user >> react >> api >> db
     ```

7. **Documentation Testing**

   **Link Checking:**
   ```bash
   # markdown-link-check
   find docs -name '*.md' -exec markdown-link-check {} \;

   # CI/CD integration
   - uses: gaurav-nelson/github-action-markdown-link-check@v1
   ```

   **Code Example Validation:**
   ```python
   # Run doctest examples
   import doctest
   results = doctest.testmod(todo_service, verbose=True)
   assert results.failed == 0
   ```

   **Documentation Coverage:**
   ```bash
   # interrogate (Python docstring coverage)
   interrogate -v --fail-under=80 app/
   # Coverage: 66.7% (2/3 functions documented)
   # FAILED: Below threshold 80%
   ```

8. **Documentation Versioning**

   **Version-Specific Documentation:**
   ```
   docs/
   ├── current/         # Latest version (symlink to v2/)
   ├── v1/              # Version 1.x docs
   │   └── migration-to-v2.md
   └── v2/              # Version 2.x docs
       └── whats-new.md
   ```

   **Version Selector (MkDocs):**
   ```yaml
   # mkdocs.yml
   extra:
     version:
       provider: mike
       default: stable

   # Deploy: mike deploy 2.0 latest --update-aliases
   ```

   **Deprecation Notices:**
   ```python
   def old_create_todo(title):
       """
       .. deprecated:: 2.0.0
          Use :func:`create_todo_v2` instead.
          Will be removed in v3.0.0.
       """
       warnings.warn("old_create_todo is deprecated", DeprecationWarning)
   ```

9. **Common Documentation Anti-Patterns (10 total)**

   1. **Stale Documentation**
      - Bad: Code changed 3 months ago, docs never updated
      - Good: Auto-generate from code (always current)

   2. **Documentation Without Examples**
      - Bad: "The API uses JWT tokens for authentication"
      - Good: Include curl examples with actual requests/responses

   3. **README Overload**
      - Bad: 5000-line README with everything
      - Good: 500-line README with links to detailed docs

   4. **No Visual Aids**
      - Bad: Text-only explanation of complex architecture
      - Good: Diagrams (architecture, sequence, flow)

   5. **Inconsistent Terminology**
      - Bad: "tasks" (API), "todos" (frontend), "items" (DB)
      - Good: "todos" everywhere (consistent terminology)

   6. **No Troubleshooting Section**
      - Bad: Installation instructions only
      - Good: Troubleshooting with common issues and solutions

   7. **Missing Migration Guides**
      - Bad: Breaking change announced, no migration guide
      - Good: Detailed migration guide (v1 → v2) with time estimate

   8. **Documentation Not in Version Control**
      - Bad: Docs in Confluence wiki (separate from code)
      - Good: Docs in GitHub (docs/ folder, versioned with code)

   9. **Copy-Paste Documentation**
      - Bad: Same installation instructions in 3 files
      - Good: One source (docs/setup.md), others link to it

   10. **No Documentation CI/CD**
       - Bad: Docs updated manually, no validation
       - Good: CI/CD pipeline (link check, spell check, build docs, deploy)

**Explicit Non-Goals:**
- Content Writing (writing style, grammar, tone) - Focus on automation and structure
- Design System Documentation (component libraries, Storybook) - Separate concern
- User-Facing Help Content (end-user FAQs, tutorials) - This is developer docs
- Video Tutorials (screencasts, walkthroughs) - Focus on text documentation
- Localization/Translation (multi-language docs) - i18n not covered
- Documentation Hosting (ReadTheDocs, GitHub Pages) - Focus on generation
- Legal/Compliance Docs (privacy policies, ToS, licenses) - Separate concern
- Marketing Content (landing pages, blog posts) - Not developer documentation
- API Client SDK Generation (auto-generate client libraries) - Focus on docs
- Diagram Tool Selection (Mermaid vs PlantUML) - Focus on patterns

**Code Examples Provided:**
- FastAPI OpenAPI: Complete endpoint documentation with Pydantic schemas, docstrings, examples
- TypeDoc: JSDoc comments with @param, @returns, @example
- README templates: Module README (9 sections), Root README (project overview)
- Conventional commits: feat/fix/docs examples with scope and body
- Changelog generation: conventional-changelog command and output
- Python docstrings: Google style with Args, Returns, Raises, Example, Note
- TypeScript JSDoc: @param, @returns, @example, @remarks
- Getting Started Guide: Prerequisites, 6-step setup, verification, troubleshooting
- Architecture diagrams: diagrams library code
- Link checking: markdown-link-check with CI/CD
- Code example validation: doctest
- Documentation coverage: interrogate
- Version-specific docs: Directory structure and MkDocs config
- Deprecation notices: warnings.warn with docstring
- All 10 anti-patterns with BAD/GOOD examples

## Outcome

- ✅ Impact: Created comprehensive documentation automation skill ensuring docs stay synchronized with code through automated generation from source code, comments, and version control
- 🧪 Tests: N/A (documentation artifact defining documentation patterns)
- 📁 Files: 1 comprehensive skill file (48KB, 1200+ lines) covering complete documentation automation stack
- 🔁 Next prompts: Set up FastAPI auto-docs, generate TypeDoc, implement conventional commits, auto-generate changelogs, create onboarding guide
- 🧠 Reflection: Critical skill for maintaining documentation quality at scale. The emphasis on "documentation as code" (version controlled, reviewed, tested, automated) ensures docs never drift from implementation. Auto-generation from OpenAPI/Swagger, TypeDoc, conventional commits, and docstrings eliminates manual duplication. The 10 anti-patterns (stale docs, no examples, README overload, no visual aids) prevent common documentation failures. This skill complements all other skills by providing the "how to document" layer.

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 23 skills)
- Next experiment (smallest change to try): The 24-skill library now includes comprehensive documentation automation. Consider creating Accessibility-Automation-Skill if automated accessibility testing and WCAG compliance checking become critical, or Contract-Testing-Skill if API contract validation between frontend/backend needs formalization.
