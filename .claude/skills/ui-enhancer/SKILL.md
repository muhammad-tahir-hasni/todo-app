---
name: ui-enhancer
description: Use this skill when UI is functional but unpolished, after core functionality is complete, when preparing for demos or production, or when refactoring for visual consistency. Improves spacing, alignment, colors, typography, and responsiveness without changing business logic or backend behavior.
---

# UI Enhancer Skill

## Core Principles

### 1. Function First, Form Second
- Never sacrifice functionality for aesthetics
- UI enhancements must not break existing features
- Test all interactions after visual changes
- Preserve keyboard navigation and screen reader compatibility

### 2. Consistency Over Novelty
- Reuse existing patterns before creating new ones
- Apply changes systematically across all similar components
- Maintain consistent spacing, colors, and typography throughout
- Users should predict behavior based on visual patterns

### 3. Progressive Enhancement
- Start with solid defaults, enhance for capable browsers
- Mobile-first responsive design
- Graceful degradation for older browsers
- Core functionality works without JavaScript

### 4. Visual Hierarchy
- Most important actions should be most prominent
- Group related elements with proximity and visual styling
- Use size, color, and weight to indicate importance
- Guide user's eye through intentional design flow

## Layout and Spacing System

### 8-Point Grid System

All spacing values must be multiples of 8px for consistency and scalability.

**Scale:**
```css
--space-1: 4px;   /* 0.5 × base (exceptional, for tight spacing) */
--space-2: 8px;   /* 1 × base (minimum spacing) */
--space-3: 12px;  /* 1.5 × base */
--space-4: 16px;  /* 2 × base (common default) */
--space-6: 24px;  /* 3 × base (section spacing) */
--space-8: 32px;  /* 4 × base (large gaps) */
--space-12: 48px; /* 6 × base (major sections) */
--space-16: 64px; /* 8 × base (page margins) */
```

**Usage Guidelines:**
- **Between elements in a group:** `space-2` (8px)
- **Between different groups:** `space-4` (16px)
- **Between sections:** `space-6` or `space-8` (24-32px)
- **Page margins:** `space-4` to `space-8` (16-32px)
- **Component padding:** `space-3` or `space-4` (12-16px)

### Layout Patterns

**Container Widths:**
```css
--container-sm: 640px;   /* Single column content */
--container-md: 768px;   /* Forms, todo lists */
--container-lg: 1024px;  /* Dashboard layouts */
--container-xl: 1280px;  /* Maximum content width */
```

**Component Spacing:**
```css
/* Card/Panel internal padding */
.card {
  padding: var(--space-6); /* 24px */
}

/* Section spacing */
.section + .section {
  margin-top: var(--space-8); /* 32px */
}

/* List item spacing */
.list-item {
  padding: var(--space-4); /* 16px */
  gap: var(--space-3);     /* 12px between icon and text */
}

/* Button spacing */
.button {
  padding: var(--space-3) var(--space-6); /* 12px 24px */
  gap: var(--space-2); /* 8px between icon and label */
}
```

## Typography System

### Type Scale (Major Third - 1.25 ratio)

```css
--font-size-xs: 12px;   /* 0.75rem - Helper text, labels */
--font-size-sm: 14px;   /* 0.875rem - Body text (small) */
--font-size-base: 16px; /* 1rem - Default body text */
--font-size-lg: 20px;   /* 1.25rem - Subheadings */
--font-size-xl: 24px;   /* 1.5rem - Card titles */
--font-size-2xl: 32px;  /* 2rem - Page titles */
--font-size-3xl: 40px;  /* 2.5rem - Hero text */
```

### Font Weights

```css
--font-weight-normal: 400;   /* Body text */
--font-weight-medium: 500;   /* Emphasis */
--font-weight-semibold: 600; /* Headings */
--font-weight-bold: 700;     /* Strong emphasis */
```

### Line Heights

```css
--line-height-tight: 1.25;  /* Headings */
--line-height-normal: 1.5;  /* Body text */
--line-height-relaxed: 1.75; /* Long-form content */
```

### Typography Application

**Headings:**
```css
h1 {
  font-size: var(--font-size-2xl);
  font-weight: var(--font-weight-bold);
  line-height: var(--line-height-tight);
  margin-bottom: var(--space-4);
}

h2 {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-tight);
  margin-bottom: var(--space-3);
}

h3 {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-normal);
  margin-bottom: var(--space-2);
}
```

**Body Text:**
```css
body {
  font-size: var(--font-size-base);
  line-height: var(--line-height-normal);
  font-weight: var(--font-weight-normal);
}

small, .text-small {
  font-size: var(--font-size-sm);
}

.text-muted {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
}
```

## Color System

### Base Palette

**Neutral Scale (UI backgrounds, text, borders):**
```css
--color-white: #FFFFFF;
--color-gray-50: #F9FAFB;
--color-gray-100: #F3F4F6;
--color-gray-200: #E5E7EB;
--color-gray-300: #D1D5DB;
--color-gray-400: #9CA3AF;
--color-gray-500: #6B7280;
--color-gray-600: #4B5563;
--color-gray-700: #374151;
--color-gray-800: #1F2937;
--color-gray-900: #111827;
--color-black: #000000;
```

**Primary Color (Brand, primary actions):**
```css
--color-primary-50: #EFF6FF;
--color-primary-100: #DBEAFE;
--color-primary-200: #BFDBFE;
--color-primary-300: #93C5FD;
--color-primary-400: #60A5FA;
--color-primary-500: #3B82F6; /* Base primary */
--color-primary-600: #2563EB;
--color-primary-700: #1D4ED8;
--color-primary-800: #1E40AF;
--color-primary-900: #1E3A8A;
```

**Semantic Colors:**
```css
/* Success (completed todos) */
--color-success: #10B981;
--color-success-bg: #D1FAE5;
--color-success-border: #6EE7B7;

/* Warning (in-progress todos) */
--color-warning: #F59E0B;
--color-warning-bg: #FEF3C7;
--color-warning-border: #FCD34D;

/* Error (validation, deletion) */
--color-error: #EF4444;
--color-error-bg: #FEE2E2;
--color-error-border: #FCA5A5;

/* Info (pending todos) */
--color-info: #3B82F6;
--color-info-bg: #DBEAFE;
--color-info-border: #93C5FD;
```

### Semantic Color Usage

**Text Colors:**
```css
--color-text-primary: var(--color-gray-900);
--color-text-secondary: var(--color-gray-600);
--color-text-tertiary: var(--color-gray-500);
--color-text-disabled: var(--color-gray-400);
--color-text-inverse: var(--color-white);
```

**Background Colors:**
```css
--color-bg-primary: var(--color-white);
--color-bg-secondary: var(--color-gray-50);
--color-bg-tertiary: var(--color-gray-100);
--color-bg-hover: var(--color-gray-100);
--color-bg-active: var(--color-gray-200);
```

**Border Colors:**
```css
--color-border-default: var(--color-gray-200);
--color-border-hover: var(--color-gray-300);
--color-border-focus: var(--color-primary-500);
--color-border-error: var(--color-error);
```

### Color Application Rules

1. **Primary color for key actions only** (Add Todo, Submit, Save)
2. **Neutral colors for UI structure** (backgrounds, text, borders)
3. **Semantic colors for status** (completed = green, in-progress = yellow, pending = blue)
4. **Consistent hover states** (darken by one shade or increase opacity)
5. **Focus states use primary color** (always visible, high contrast)

## Component-Level Guidelines

### Buttons

**Visual Hierarchy:**
```css
/* Primary Action - Most important (e.g., Add Todo) */
.button-primary {
  background: var(--color-primary-500);
  color: var(--color-white);
  border: none;
  padding: var(--space-3) var(--space-6);
  font-weight: var(--font-weight-medium);
  border-radius: 8px;
  transition: background 150ms ease;
}

.button-primary:hover {
  background: var(--color-primary-600);
}

.button-primary:active {
  background: var(--color-primary-700);
}

/* Secondary Action - Important but not primary (e.g., Cancel) */
.button-secondary {
  background: transparent;
  color: var(--color-gray-700);
  border: 1px solid var(--color-border-default);
  padding: var(--space-3) var(--space-6);
  font-weight: var(--font-weight-medium);
  border-radius: 8px;
  transition: all 150ms ease;
}

.button-secondary:hover {
  background: var(--color-bg-hover);
  border-color: var(--color-border-hover);
}

/* Tertiary/Ghost - Least prominent (e.g., Show more) */
.button-ghost {
  background: transparent;
  color: var(--color-gray-700);
  border: none;
  padding: var(--space-2) var(--space-4);
  font-weight: var(--font-weight-normal);
}

.button-ghost:hover {
  background: var(--color-bg-hover);
}

/* Destructive Action (e.g., Delete) */
.button-danger {
  background: var(--color-error);
  color: var(--color-white);
  border: none;
  padding: var(--space-3) var(--space-6);
  font-weight: var(--font-weight-medium);
  border-radius: 8px;
}

.button-danger:hover {
  background: #DC2626; /* Darker red */
}
```

**Button Sizing:**
```css
.button-sm {
  padding: var(--space-2) var(--space-4);
  font-size: var(--font-size-sm);
}

.button-md {
  padding: var(--space-3) var(--space-6);
  font-size: var(--font-size-base);
}

.button-lg {
  padding: var(--space-4) var(--space-8);
  font-size: var(--font-size-lg);
}
```

### Form Inputs

```css
.input {
  width: 100%;
  padding: var(--space-3) var(--space-4);
  font-size: var(--font-size-base);
  line-height: var(--line-height-normal);
  color: var(--color-text-primary);
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-default);
  border-radius: 8px;
  transition: all 150ms ease;
}

.input:hover {
  border-color: var(--color-border-hover);
}

.input:focus {
  outline: none;
  border-color: var(--color-border-focus);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1); /* Primary color at 10% opacity */
}

.input::placeholder {
  color: var(--color-text-tertiary);
}

.input:disabled {
  background: var(--color-bg-secondary);
  color: var(--color-text-disabled);
  cursor: not-allowed;
}

/* Error state */
.input.error {
  border-color: var(--color-error);
}

.input.error:focus {
  box-shadow: 0 0 0 3px rgba(239, 68, 68, 0.1);
}
```

**Form Labels and Helper Text:**
```css
.label {
  display: block;
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--space-2);
}

.helper-text {
  font-size: var(--font-size-xs);
  color: var(--color-text-secondary);
  margin-top: var(--space-2);
}

.error-text {
  font-size: var(--font-size-xs);
  color: var(--color-error);
  margin-top: var(--space-2);
}
```

### Cards and Containers

```css
.card {
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-default);
  border-radius: 12px;
  padding: var(--space-6);
  box-shadow: 0 1px 3px 0 rgba(0, 0, 0, 0.1),
              0 1px 2px 0 rgba(0, 0, 0, 0.06);
  transition: box-shadow 150ms ease;
}

.card:hover {
  box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1),
              0 2px 4px -1px rgba(0, 0, 0, 0.06);
}

/* Interactive card (clickable) */
.card-interactive {
  cursor: pointer;
  transition: all 150ms ease;
}

.card-interactive:hover {
  border-color: var(--color-border-hover);
  transform: translateY(-2px);
}

.card-interactive:active {
  transform: translateY(0);
}
```

### Todo List Items

```css
.todo-item {
  display: flex;
  align-items: start;
  gap: var(--space-3);
  padding: var(--space-4);
  background: var(--color-bg-primary);
  border: 1px solid var(--color-border-default);
  border-radius: 8px;
  transition: all 150ms ease;
}

.todo-item:hover {
  background: var(--color-bg-hover);
  border-color: var(--color-border-hover);
}

/* Checkbox */
.todo-checkbox {
  flex-shrink: 0;
  width: 20px;
  height: 20px;
  margin-top: 2px; /* Align with first line of text */
  cursor: pointer;
}

/* Content */
.todo-content {
  flex: 1;
  min-width: 0; /* Allow text truncation */
}

.todo-title {
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  color: var(--color-text-primary);
  margin-bottom: var(--space-1);
}

.todo-description {
  font-size: var(--font-size-sm);
  color: var(--color-text-secondary);
  line-height: var(--line-height-normal);
}

/* Completed state */
.todo-item.completed .todo-title {
  text-decoration: line-through;
  color: var(--color-text-secondary);
}

.todo-item.completed .todo-description {
  color: var(--color-text-tertiary);
}

/* Status badges */
.todo-status {
  display: inline-flex;
  align-items: center;
  padding: var(--space-1) var(--space-3);
  font-size: var(--font-size-xs);
  font-weight: var(--font-weight-medium);
  border-radius: 12px;
}

.todo-status.pending {
  background: var(--color-info-bg);
  color: var(--color-info);
}

.todo-status.in-progress {
  background: var(--color-warning-bg);
  color: var(--color-warning);
}

.todo-status.completed {
  background: var(--color-success-bg);
  color: var(--color-success);
}

/* Action buttons */
.todo-actions {
  display: flex;
  gap: var(--space-2);
  opacity: 0;
  transition: opacity 150ms ease;
}

.todo-item:hover .todo-actions {
  opacity: 1;
}

/* Always visible on touch devices */
@media (hover: none) {
  .todo-actions {
    opacity: 1;
  }
}
```

### Empty States

```css
.empty-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: var(--space-12);
  text-align: center;
}

.empty-state-icon {
  width: 64px;
  height: 64px;
  margin-bottom: var(--space-4);
  color: var(--color-gray-400);
}

.empty-state-title {
  font-size: var(--font-size-xl);
  font-weight: var(--font-weight-semibold);
  color: var(--color-text-primary);
  margin-bottom: var(--space-2);
}

.empty-state-description {
  font-size: var(--font-size-base);
  color: var(--color-text-secondary);
  max-width: 400px;
  margin-bottom: var(--space-6);
}
```

## Responsive Design

### Breakpoints

```css
--breakpoint-sm: 640px;   /* Mobile landscape, small tablets */
--breakpoint-md: 768px;   /* Tablets */
--breakpoint-lg: 1024px;  /* Desktop */
--breakpoint-xl: 1280px;  /* Large desktop */
```

### Mobile-First Approach

Start with mobile layout, progressively enhance for larger screens.

```css
/* Mobile (default) - 320px to 639px */
.container {
  padding: var(--space-4);
}

.todo-list {
  display: flex;
  flex-direction: column;
  gap: var(--space-2);
}

/* Tablet - 640px and up */
@media (min-width: 640px) {
  .container {
    padding: var(--space-6);
  }

  .todo-list {
    gap: var(--space-3);
  }
}

/* Desktop - 1024px and up */
@media (min-width: 1024px) {
  .container {
    max-width: var(--container-md);
    margin: 0 auto;
    padding: var(--space-8);
  }

  .todo-list {
    gap: var(--space-4);
  }
}
```

### Touch Target Sizes

**Minimum touch target: 44×44px (iOS/Android guidelines)**

```css
/* Buttons on touch devices */
@media (hover: none) {
  .button {
    min-height: 44px;
    min-width: 44px;
  }

  .icon-button {
    width: 44px;
    height: 44px;
  }

  .checkbox {
    width: 24px;
    height: 24px;
  }
}
```

### Responsive Typography

```css
/* Mobile */
h1 {
  font-size: var(--font-size-xl); /* 24px */
}

h2 {
  font-size: var(--font-size-lg); /* 20px */
}

/* Desktop */
@media (min-width: 768px) {
  h1 {
    font-size: var(--font-size-2xl); /* 32px */
  }

  h2 {
    font-size: var(--font-size-xl); /* 24px */
  }
}
```

## Visual Accessibility

### Color Contrast Requirements

**WCAG 2.1 Level AA:**
- Normal text (< 18px): 4.5:1 contrast ratio
- Large text (≥ 18px or 14px bold): 3:1 contrast ratio
- UI components and graphics: 3:1 contrast ratio

**Verify with tools:**
- Chrome DevTools: Lighthouse accessibility audit
- WebAIM Contrast Checker: https://webaim.org/resources/contrastchecker/

**Passing Combinations:**
```css
/* Text on backgrounds */
--color-gray-900 on --color-white: 16.5:1 ✓ (excellent)
--color-gray-700 on --color-white: 10.7:1 ✓ (excellent)
--color-gray-600 on --color-white: 7.2:1 ✓ (good)
--color-gray-500 on --color-white: 4.6:1 ✓ (passes, use for large text only)

/* Avoid */
--color-gray-400 on --color-white: 2.9:1 ✗ (fails, use for decorative only)
```

### Focus States

**Always visible, high contrast, clear outline:**

```css
/* Default focus style */
:focus {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

/* Custom focus for buttons */
.button:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

/* Custom focus for inputs */
.input:focus {
  border-color: var(--color-primary-500);
  box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
}

/* Skip to main content link (keyboard navigation) */
.skip-to-main {
  position: absolute;
  top: -100%;
  left: 0;
  background: var(--color-primary-500);
  color: var(--color-white);
  padding: var(--space-3) var(--space-6);
  z-index: 100;
}

.skip-to-main:focus {
  top: 0;
}
```

### Screen Reader Support

```html
<!-- Semantic HTML -->
<main role="main">
  <h1>My Todos</h1>

  <section aria-labelledby="pending-todos-heading">
    <h2 id="pending-todos-heading">Pending</h2>
    <!-- Todos -->
  </section>
</main>

<!-- ARIA labels for icon-only buttons -->
<button aria-label="Delete todo" class="icon-button">
  <TrashIcon />
</button>

<!-- ARIA live regions for dynamic updates -->
<div role="status" aria-live="polite" aria-atomic="true">
  Todo added successfully
</div>

<!-- Loading states -->
<div aria-busy="true" aria-label="Loading todos">
  <Spinner />
</div>
```

### Reduced Motion

```css
/* Respect user's motion preferences */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

## Animation and Transitions

### Transition Timing

```css
--transition-fast: 100ms;
--transition-base: 150ms;
--transition-slow: 300ms;
--transition-slower: 500ms;

--easing-standard: cubic-bezier(0.4, 0.0, 0.2, 1);
--easing-decelerate: cubic-bezier(0.0, 0.0, 0.2, 1);
--easing-accelerate: cubic-bezier(0.4, 0.0, 1, 1);
```

### Transition Best Practices

**DO transition:**
- `opacity` (smooth fades)
- `transform` (smooth movement, scale)
- `background-color` (hover states)
- `border-color` (focus states)
- `box-shadow` (elevation changes)

**DON'T transition:**
- `height` or `width` (use `max-height` or `transform: scale()`)
- `display` (use `opacity` with `visibility`)
- `position` (use `transform`)

**Examples:**
```css
/* Fade in/out */
.fade-enter {
  opacity: 0;
}

.fade-enter-active {
  opacity: 1;
  transition: opacity var(--transition-base) var(--easing-standard);
}

/* Slide up */
.slide-up-enter {
  opacity: 0;
  transform: translateY(8px);
}

.slide-up-enter-active {
  opacity: 1;
  transform: translateY(0);
  transition: all var(--transition-base) var(--easing-decelerate);
}

/* Scale in */
.scale-in {
  animation: scale-in var(--transition-base) var(--easing-decelerate);
}

@keyframes scale-in {
  from {
    opacity: 0;
    transform: scale(0.95);
  }
  to {
    opacity: 1;
    transform: scale(1);
  }
}
```

### Micro-interactions

```css
/* Checkbox check animation */
.checkbox:checked {
  animation: check-bounce 250ms ease-out;
}

@keyframes check-bounce {
  0% { transform: scale(1); }
  50% { transform: scale(1.2); }
  100% { transform: scale(1); }
}

/* Button press */
.button:active {
  transform: scale(0.98);
}

/* Toast notification slide in */
.toast {
  animation: toast-slide-in 300ms var(--easing-decelerate);
}

@keyframes toast-slide-in {
  from {
    transform: translateY(-100%);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}
```

## Common Todo App UI Patterns

### Add Todo Form

```
┌─────────────────────────────────────────┐
│  Add New Todo                           │
│                                         │
│  Title *                                │
│  ┌───────────────────────────────────┐ │
│  │ Buy groceries                     │ │
│  └───────────────────────────────────┘ │
│                                         │
│  Description (optional)                 │
│  ┌───────────────────────────────────┐ │
│  │ Milk, eggs, bread, fruits         │ │
│  │                                   │ │
│  └───────────────────────────────────┘ │
│                                         │
│  [ Cancel ]  [ Add Todo ◄─ Primary ]   │
└─────────────────────────────────────────┘
```

### Todo List View

```
┌─────────────────────────────────────────┐
│  My Todos                        [+ Add]│
│                                         │
│  Filter: [ All ] In Progress Completed  │
│  ────────────────────────────────────── │
│                                         │
│  ☐  Buy groceries          [Edit][Del] │
│      Milk, eggs, bread                  │
│      Status: Pending                    │
│                                         │
│  ☑  Finish project report  [Edit][Del] │
│      Complete final review              │
│      Status: Completed                  │
│                                         │
│  ☐  Call dentist           [Edit][Del] │
│      Schedule appointment               │
│      Status: In Progress                │
│                                         │
└─────────────────────────────────────────┘
```

### Loading States

```css
/* Skeleton loader for todo items */
.skeleton-todo {
  display: flex;
  gap: var(--space-3);
  padding: var(--space-4);
  border: 1px solid var(--color-border-default);
  border-radius: 8px;
}

.skeleton-checkbox {
  width: 20px;
  height: 20px;
  background: var(--color-gray-200);
  border-radius: 4px;
  animation: pulse 2s ease-in-out infinite;
}

.skeleton-content {
  flex: 1;
}

.skeleton-title {
  height: 20px;
  width: 70%;
  background: var(--color-gray-200);
  border-radius: 4px;
  margin-bottom: var(--space-2);
  animation: pulse 2s ease-in-out infinite;
}

.skeleton-description {
  height: 16px;
  width: 50%;
  background: var(--color-gray-200);
  border-radius: 4px;
  animation: pulse 2s ease-in-out infinite;
}

@keyframes pulse {
  0%, 100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}
```

### Error States

```html
<div class="error-banner">
  <svg class="error-icon">⚠️</svg>
  <div class="error-content">
    <p class="error-title">Failed to load todos</p>
    <p class="error-description">Please check your connection and try again.</p>
  </div>
  <button class="button-secondary">Retry</button>
</div>
```

```css
.error-banner {
  display: flex;
  align-items: center;
  gap: var(--space-4);
  padding: var(--space-4);
  background: var(--color-error-bg);
  border: 1px solid var(--color-error-border);
  border-radius: 8px;
}

.error-icon {
  flex-shrink: 0;
  width: 24px;
  height: 24px;
  color: var(--color-error);
}

.error-content {
  flex: 1;
}

.error-title {
  font-weight: var(--font-weight-medium);
  color: var(--color-error);
  margin-bottom: var(--space-1);
}

.error-description {
  font-size: var(--font-size-sm);
  color: var(--color-gray-700);
}
```

## Anti-Patterns to Avoid

### Visual Anti-Patterns

**DON'T:**
- Use random spacing values (e.g., `padding: 13px 17px`)
- Mix different corner radius values inconsistently
- Use more than 3 font sizes in a single view
- Use pure black (#000) on pure white (#FFF) for text (too harsh)
- Center-align paragraph text (harder to read)
- Use red/green only to convey meaning (consider colorblind users)
- Animate on page load without purpose
- Use low-contrast text for readability

**DO:**
- Stick to 8pt spacing system
- Use consistent border radius (8px or 12px throughout)
- Establish type scale and follow it
- Use gray-900 on white for body text
- Left-align paragraph text
- Combine color with icons or text labels
- Use animations purposefully for feedback
- Ensure 4.5:1 contrast ratio minimum

### Layout Anti-Patterns

**DON'T:**
- Stack buttons horizontally on mobile (hard to tap)
- Use horizontal scroll for content (frustrating UX)
- Make touch targets smaller than 44×44px
- Hide important actions in overflow menus on desktop
- Use fixed widths when percentage/max-width works
- Break layout on window resize

**DO:**
- Stack buttons vertically on mobile, horizontal on desktop
- Use vertical scroll only
- Ensure adequate touch target sizes
- Show important actions directly
- Use responsive units (rem, %, max-width)
- Test at common breakpoints (375px, 768px, 1024px, 1440px)

### Accessibility Anti-Patterns

**DON'T:**
- Use `div` with `onClick` instead of `button`
- Remove focus outlines without replacement
- Use color alone to indicate state
- Use `placeholder` as a label replacement
- Auto-play animations without user control
- Rely solely on icons without text labels

**DO:**
- Use semantic HTML (`button`, `input`, `main`, `nav`)
- Provide visible focus indicators
- Combine color with icons, text, or patterns
- Use proper `label` elements for inputs
- Respect `prefers-reduced-motion`
- Provide text labels or `aria-label` for icon buttons

## Explicit Non-Goals

**This skill does NOT:**
- Change application logic or data flow
- Add new features or business requirements
- Modify API contracts or backend behavior
- Introduce new dependencies without approval
- Change routing or navigation structure
- Add analytics or tracking
- Implement complex animations (keep simple and purposeful)
- Redesign brand identity or logo
- Change copy or content (only formatting)

**Focus ONLY on:**
- Visual refinement of existing features
- Layout consistency and spacing
- Color, typography, and component polish
- Responsive behavior improvements
- Accessibility enhancements
- Micro-interactions for better UX

## UI Enhancement Checklist

### Before Enhancement
- [ ] Existing functionality works correctly
- [ ] Component behavior is well understood
- [ ] No breaking changes planned

### During Enhancement
- [ ] Apply 8pt spacing system consistently
- [ ] Follow established color system
- [ ] Use typography scale
- [ ] Test at mobile, tablet, desktop breakpoints
- [ ] Verify contrast ratios (4.5:1 minimum)
- [ ] Add visible focus states
- [ ] Test keyboard navigation
- [ ] Add appropriate transitions (150ms default)

### After Enhancement
- [ ] Functionality still works (no regressions)
- [ ] Visual consistency across all views
- [ ] Responsive at all breakpoints
- [ ] Keyboard navigation intact
- [ ] Screen reader announces correctly
- [ ] Loading and error states polished
- [ ] Reduced motion respected

## Skill Authority

This skill provides authoritative guidance for UI enhancement in the Todo application. All visual improvements must comply with these standards while preserving existing functionality.

**Version**: 1.0.0
**Created**: 2025-12-31
**Focus**: Visual polish without functional changes
