---
id: 004
title: Frontend-Enhancer-Skill Creation
stage: general
date: 2026-01-01
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: main
user: muhammad-tahir-hasni
command: N/A
labels: ["skills", "frontend", "react", "components", "composition", "hooks", "state-management", "reusability"]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .claude/skills/frontend-enhancer/SKILL.md
tests:
  - N/A (documentation artifact)
---

## Prompt

User requested creation of the Frontend-Enhancer-Skill (16th skill in the series):

"You are a senior Skill Creator designing reusable intelligence for a production-grade system.

Skill Name: Frontend-Enhancer-Skill

System Context: This skill is part of a full-stack Todo application intended for real-world production use. Its purpose is to ensure the frontend codebase is modular, reusable, maintainable, and follows best practices.

Responsibilities:
- Define reusable component patterns
- Suggest state management strategies (hooks, context, Redux, etc.)
- Provide guidance on component composition and props usage
- Recommend folder and module organization for scalability
- Identify frontend anti-patterns affecting maintainability
- Ensure code is clean, readable, and consistent
- Guide integration with backend APIs effectively"

Requirements included:
- Component patterns (compound components, render props, custom hooks)
- State management strategies (local, context, server state)
- Props patterns (spreading, defaults, callbacks)
- API integration (React Query, centralized service)
- Code organization (file structure, imports)
- Common anti-patterns

## Response snapshot

Successfully created comprehensive Frontend-Enhancer-Skill covering practical component patterns and reusability strategies for React applications:

**Skill Structure:**
- YAML frontmatter with clear trigger conditions
- 10 major sections with production-ready patterns
- Explicit non-goals defining boundaries and complementing existing skills
- Extensive code examples for React patterns

**Note on Relationship to Other Skills:**
This skill complements the existing Frontend Architecture Skill:
- Frontend Architecture = High-level structure (Container/Presentational, folder organization)
- Frontend-Enhancer = Practical day-to-day patterns (composition, hooks, reusability, API integration)
- UI Enhancer = Visual design (spacing, colors, typography)
- Frontend Performance = Optimization (memoization, lazy loading)

**Key Sections:**

1. **Core Principles**
   - Component Composition Over Inheritance: Favor composition, build small focused components
   - Single Responsibility Principle: Each component one job, extract logic to custom hooks
   - Explicit Over Implicit: Clear props, obvious naming, avoid magic behavior
   - Progressive Enhancement: Start simple, add complexity only when needed

2. **Component Patterns (5 major patterns)**

   a) **Compound Components** - Components that work together as a unit
   - Tabs example with Context API for shared state
   - Tabs.List, Tabs.Tab, Tabs.Panel pattern
   - Benefits: Flexible composition, clean API, shared state management

   b) **Render Props** - Share logic without sharing UI
   - TodoListLoader example with children as function
   - Multiple UIs for same data

   c) **Custom Hooks (Preferred)** - Share stateful logic
   - useForm hook example (values, errors, isSubmitting, handleChange, handleSubmit, reset)
   - useToggle hook (toggle, setTrue, setFalse)
   - useDebounce hook for search inputs
   - useLocalStorage hook for persistent state

   d) **Component Variants** - Better than many boolean props
   - Button with variant (default, primary, danger, ghost) and size (sm, md, lg)
   - Clean readable API vs multiple boolean props

   e) **Controlled vs Uncontrolled**
   - Controlled for forms with validation, complex state
   - Uncontrolled for simple forms, file inputs, performance-critical

3. **State Management Strategies (6 strategies)**

   a) **Local State (useState)** - UI state, component-specific
   b) **Derived State (useMemo)** - Computed from other state/props
   c) **Lifted State** - Common ancestor, avoid prop drilling
   d) **Context API** - Auth, theme, cross-component state
      - AuthProvider example with useAuth hook
      - Best practices: Split by domain, memoize value, custom hooks, avoid for frequent changes
   e) **Server State (React Query)** - API data, caching, refetching
      - useTodos query hook with staleTime
      - useCreateTodo mutation hook with cache invalidation
   f) **Form State (React Hook Form)** - Complex forms with validation
      - Zod schema validation
      - register, handleSubmit, formState pattern

4. **Props Patterns**

   a) **Props Spreading** - Forward HTML attributes carefully
      - Good: Forwarding onClick, disabled, type to button
      - Bad: Spreading unknown props blindly

   b) **Prop Defaults** - Default parameters, destructuring with defaults

   c) **Children Patterns**
      - Children as JSX (simple composition)
      - Children as function (render props)
      - Named slots (header, footer for complex layouts)

   d) **Callback Props Naming**
      - Convention: on<Event> (onTodoClick, onTodoDelete)
      - render<What> for render props
      - Consistency over variety

5. **API Integration Patterns**

   a) **Centralized API Service**
      - axios with interceptors (auth token, error handling)
      - Organized by resource (todos, auth)

   b) **React Query Hooks** (Recommended)
      - useTodos, useTodo, useCreateTodo, useUpdateTodo, useDeleteTodo
      - Cache invalidation, optimistic updates
      - Separation of concerns (API service + React Query hooks)

   c) **Loading and Error States**
      - Always handle: loading, error, empty, success
      - LoadingSpinner, ErrorState, EmptyState components
      - Refetch capability

   d) **Optimistic Updates**
      - onMutate: Update cache before request
      - onError: Rollback to snapshot
      - onSettled: Refetch after completion

6. **Code Organization**

   a) **Component File Structure**
      - Order: Imports → Types → Helpers → Main component (Hooks → Handlers → Render) → Sub-components → Exports
      - Clear separation of concerns within file

   b) **Feature-Based Folder Structure**
      - components/ (shared: ui, layout, feedback)
      - features/ (todos, auth with components, hooks, utils)
      - hooks/ (global custom hooks)
      - services/ (API clients)
      - contexts/ (global contexts)
      - utils/ (utility functions)

   c) **Import Organization**
      - React/external → Absolute (@/) → Relative → Styles

7. **Common Anti-Patterns (10 total)**
   1. God Components (too much responsibility)
   2. Prop Drilling Hell (5+ levels)
   3. Unnecessary State (storing derived values)
   4. Inline Functions in Render (new functions every render)
   5. Missing Keys in Lists (index as key)
   6. Mutating State Directly (not immutable updates)
   7. Not Handling Loading/Error States
   8. Mixing Concerns in Components (API + logic + rendering)
   9. Over-Abstracting Too Early (wait for 3+ uses)
   10. Not Using Fragments (unnecessary wrapper divs)

**Explicit Non-Goals:**
- UI Design and Styling (UI-Enhancer-Skill)
- High-Level Architecture (Frontend-Architecture-Skill)
- Performance Optimization (Frontend-Performance-Skill)
- Testing Patterns (Testing-QA-Skill)
- Accessibility (Accessibility-Skill)
- State Management Libraries (Redux, Zustand - use Context/React Query)
- TypeScript Patterns (consider separate skill if needed)
- Build Tools Configuration (Environment-Config-Skill)

**Code Examples Provided:**
- Compound Components: Tabs with Context API
- Render Props: TodoListLoader
- Custom Hooks: useForm, useToggle, useDebounce, useLocalStorage
- Component Variants: Button with variant and size props
- State Management: useState, useMemo, Context API (AuthProvider), React Query (useTodos, useCreateTodo)
- Form State: React Hook Form with Zod validation
- API Service: axios with interceptors
- React Query: Complete CRUD hooks with optimistic updates
- Loading/Error States: Complete state handling pattern

## Outcome

- ✅ Impact: Created practical frontend skill establishing modern React patterns for component composition, state management, and API integration
- 🧪 Tests: N/A (documentation artifact defining frontend patterns)
- 📁 Files: 1 comprehensive skill file (38KB, 900+ lines) covering complete React development patterns
- 🔁 Next prompts: Apply component patterns when building features, use custom hooks for reusability, implement React Query for API integration
- 🧠 Reflection: Essential complement to Frontend Architecture skill. While Frontend Architecture defines high-level structure, this skill provides day-to-day practical patterns developers use when writing components. The focus on composition patterns (compound components, custom hooks) and modern state management (React Query, Context API) aligns with current React best practices (2025+).

## Evaluation notes (flywheel)

- Failure modes observed: None - skill created successfully on first attempt
- Graders run and results (PASS/FAIL): N/A (documentation work)
- Prompt variant (if applicable): N/A (consistent with previous 15 skills)
- Next experiment (smallest change to try): Consider creating TypeScript-Skill if type safety becomes critical for large team, or Advanced-React-Patterns-Skill for complex scenarios (Suspense, Concurrent Rendering, Server Components)
