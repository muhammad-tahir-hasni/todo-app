---
name: accessibility
description: Use this skill when building or reviewing frontend components, before production release, when UI changes impact interaction patterns, or when addressing accessibility feedback. Ensures baseline accessibility standards for keyboard navigation, screen readers, and visual accessibility without altering business logic.
---

# Accessibility Skill

## Core Principles (POUR)

### Perceivable
- Information and UI components must be presentable in ways users can perceive
- Text alternatives for non-text content
- Sufficient color contrast
- Content adaptable to different presentations

### Operable
- UI components and navigation must be operable via multiple methods
- All functionality available via keyboard
- Sufficient time to read and use content
- Content does not cause seizures or physical reactions

### Understandable
- Information and UI operation must be understandable
- Readable and predictable
- Input assistance provided
- Clear error identification and correction

### Robust
- Content must be robust enough for assistive technologies
- Valid, semantic HTML
- Proper ARIA usage
- Compatible with current and future tools

## Keyboard Navigation Rules

### Fundamental Requirements

**1. Full Keyboard Accessibility**
- Every interactive element must be reachable via keyboard
- No keyboard traps (user can navigate away from any element)
- Logical tab order follows visual flow (top to bottom, left to right)

**2. Standard Keyboard Shortcuts**
```
Tab              → Move to next focusable element
Shift + Tab      → Move to previous focusable element
Enter            → Activate buttons, links, submit forms
Space            → Activate buttons, checkboxes, toggle controls
Escape           → Close modals, cancel operations, clear selections
Arrow Keys       → Navigate within composite widgets (lists, menus, tabs)
Home / End       → Jump to first/last item in lists
```

### Focus Management

**1. Visible Focus Indicators**
```css
/* Always provide visible focus */
:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

/* Remove outline only when not keyboard-focused */
:focus:not(:focus-visible) {
  outline: none;
}

/* Custom focus for specific elements */
.button:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
  box-shadow: 0 0 0 4px rgba(59, 130, 246, 0.2);
}
```

**2. Focus Order**
```html
<!-- GOOD: Logical tab order -->
<form>
  <input name="title" />        <!-- Tab 1 -->
  <textarea name="desc" />      <!-- Tab 2 -->
  <button type="submit">Add</button>  <!-- Tab 3 -->
  <button type="button">Cancel</button> <!-- Tab 4 -->
</form>

<!-- BAD: Illogical order (avoid tabindex > 0) -->
<form>
  <input tabindex="3" />
  <textarea tabindex="1" />
  <button tabindex="2" />
</form>
```

**3. Focus Traps (Modals)**
```javascript
// When modal opens, trap focus inside
function trapFocusInModal(modalElement) {
  const focusableElements = modalElement.querySelectorAll(
    'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
  );
  const firstElement = focusableElements[0];
  const lastElement = focusableElements[focusableElements.length - 1];

  modalElement.addEventListener('keydown', (e) => {
    if (e.key !== 'Tab') return;

    if (e.shiftKey) { // Shift + Tab
      if (document.activeElement === firstElement) {
        e.preventDefault();
        lastElement.focus();
      }
    } else { // Tab
      if (document.activeElement === lastElement) {
        e.preventDefault();
        firstElement.focus();
      }
    }
  });
}
```

**4. Skip Links**
```html
<!-- Allow keyboard users to skip navigation -->
<a href="#main-content" class="skip-link">
  Skip to main content
</a>

<nav><!-- Navigation --></nav>

<main id="main-content">
  <!-- Main content -->
</main>
```

```css
.skip-link {
  position: absolute;
  top: -100px;
  left: 0;
  background: var(--color-primary-500);
  color: white;
  padding: 8px 16px;
  text-decoration: none;
  z-index: 100;
}

.skip-link:focus {
  top: 0;
}
```

### Interactive Element Accessibility

**Buttons:**
```html
<!-- GOOD: Semantic button -->
<button type="button" onClick={handleClick}>
  Delete
</button>

<!-- BAD: Div as button -->
<div onClick={handleClick}>Delete</div>

<!-- BAD: Link as button -->
<a href="#" onClick={handleClick}>Delete</a>
```

**Links vs Buttons:**
```html
<!-- Use <a> for navigation -->
<a href="/todos/123">View Todo</a>

<!-- Use <button> for actions -->
<button type="button" onClick={deleteTodo}>Delete</button>
```

**Icon-Only Buttons:**
```html
<!-- GOOD: Accessible label -->
<button aria-label="Delete todo">
  <TrashIcon />
</button>

<!-- ALSO GOOD: Visually hidden text -->
<button>
  <TrashIcon />
  <span class="visually-hidden">Delete todo</span>
</button>

<!-- BAD: No accessible name -->
<button>
  <TrashIcon />
</button>
```

## Semantic HTML Guidelines

### Document Structure

**1. Landmark Regions**
```html
<!DOCTYPE html>
<html lang="en">
<head>
  <title>Todo App - Manage Your Tasks</title>
  <meta name="description" content="Simple todo list application">
</head>
<body>
  <!-- Banner landmark -->
  <header>
    <nav aria-label="Main navigation">
      <!-- Navigation links -->
    </nav>
  </header>

  <!-- Main landmark (only one per page) -->
  <main>
    <h1>My Todos</h1>
    <!-- Main content -->
  </main>

  <!-- Complementary landmark (optional) -->
  <aside aria-label="Todo statistics">
    <!-- Sidebar content -->
  </aside>

  <!-- Contentinfo landmark -->
  <footer>
    <!-- Footer content -->
  </footer>
</body>
</html>
```

**2. Heading Hierarchy**
```html
<!-- GOOD: Logical heading structure -->
<main>
  <h1>Todo App</h1>                  <!-- Page title -->

  <section aria-labelledby="add-heading">
    <h2 id="add-heading">Add New Todo</h2>
    <!-- Form -->
  </section>

  <section aria-labelledby="list-heading">
    <h2 id="list-heading">Your Todos</h2>

    <article>
      <h3>Pending Tasks</h3>
      <!-- Pending todos -->
    </article>

    <article>
      <h3>Completed Tasks</h3>
      <!-- Completed todos -->
    </article>
  </section>
</main>

<!-- BAD: Skipping heading levels -->
<main>
  <h1>Todo App</h1>
  <h4>Add New Todo</h4>  <!-- Skipped h2, h3 -->
</main>

<!-- BAD: Multiple h1 elements -->
<main>
  <h1>Todo App</h1>
  <h1>Your Todos</h1>    <!-- Only one h1 per page -->
</main>
```

### Lists and Structure

**1. Semantic Lists**
```html
<!-- GOOD: Todo list as unordered list -->
<ul aria-label="Todo items">
  <li>
    <input type="checkbox" id="todo-1" />
    <label for="todo-1">Buy groceries</label>
  </li>
  <li>
    <input type="checkbox" id="todo-2" />
    <label for="todo-2">Call dentist</label>
  </li>
</ul>

<!-- BAD: Divs instead of list -->
<div class="todo-list">
  <div class="todo-item">Buy groceries</div>
  <div class="todo-item">Call dentist</div>
</div>
```

**2. Proper Element Usage**
```html
<!-- GOOD: Semantic HTML -->
<article>
  <h2>Buy Groceries</h2>
  <p>Get milk, eggs, and bread</p>
  <time datetime="2025-12-31">Due: Dec 31, 2025</time>
  <button>Mark Complete</button>
</article>

<!-- BAD: Generic divs -->
<div>
  <div class="title">Buy Groceries</div>
  <div class="description">Get milk, eggs, and bread</div>
  <div>Due: Dec 31, 2025</div>
  <div onclick="complete()">Mark Complete</div>
</div>
```

## ARIA Usage Patterns

### When to Use ARIA

**First Rule of ARIA: Don't Use ARIA**
- Use semantic HTML first
- Only add ARIA when HTML semantics are insufficient
- Never use ARIA to fix invalid HTML

**Valid ARIA Use Cases:**
- Custom interactive widgets not available in HTML
- Dynamic content that needs announcement
- Providing additional context not visible on screen
- Describing relationships between elements

### ARIA Attributes

**1. Labeling**
```html
<!-- aria-label: Direct label -->
<button aria-label="Delete todo">
  <TrashIcon />
</button>

<!-- aria-labelledby: Reference visible text -->
<section aria-labelledby="section-heading">
  <h2 id="section-heading">Pending Todos</h2>
  <!-- Content -->
</section>

<!-- aria-describedby: Additional description -->
<input
  type="text"
  id="todo-title"
  aria-describedby="title-help"
/>
<span id="title-help">Maximum 200 characters</span>
```

**2. States and Properties**
```html
<!-- aria-expanded: Collapsible content -->
<button
  aria-expanded="false"
  aria-controls="todo-details"
  onClick={toggleDetails}
>
  Show Details
</button>
<div id="todo-details" hidden>
  <!-- Details -->
</div>

<!-- aria-pressed: Toggle button -->
<button
  role="button"
  aria-pressed={isFilterActive}
  onClick={toggleFilter}
>
  Show Completed Only
</button>

<!-- aria-checked: Custom checkbox (avoid if possible) -->
<div
  role="checkbox"
  aria-checked={isComplete}
  tabIndex="0"
  onClick={toggle}
  onKeyPress={handleKeyPress}
>
  {isComplete ? '☑' : '☐'} Task
</div>

<!-- BETTER: Use native HTML -->
<input
  type="checkbox"
  checked={isComplete}
  onChange={toggle}
/>
```

**3. Live Regions**
```html
<!-- Announcements for dynamic updates -->
<div
  role="status"
  aria-live="polite"
  aria-atomic="true"
  class="visually-hidden"
>
  {message}
  <!-- "Todo added successfully" -->
  <!-- "Todo deleted" -->
</div>

<!-- For urgent messages -->
<div
  role="alert"
  aria-live="assertive"
  aria-atomic="true"
>
  {errorMessage}
  <!-- "Failed to save todo. Please try again." -->
</div>
```

### ARIA Anti-Patterns

```html
<!-- BAD: Redundant ARIA -->
<button role="button">Click me</button>
<!-- button already has role="button" -->

<!-- BAD: ARIA on non-interactive elements -->
<div aria-label="Click here" onClick={handler}>
  <!-- Use <button> instead -->
</div>

<!-- BAD: Missing keyboard support -->
<div role="button" onClick={handler}>
  <!-- Works with mouse but not keyboard -->
</div>

<!-- GOOD: Proper implementation -->
<div
  role="button"
  tabIndex="0"
  onClick={handler}
  onKeyPress={(e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      handler();
    }
  }}
>
  Custom Button
</div>

<!-- BETTER: Use native HTML -->
<button onClick={handler}>
  Native Button
</button>
```

## Screen Reader Compatibility

### Screen Reader Announcements

**1. Meaningful Page Titles**
```html
<!-- GOOD: Specific page title -->
<title>My Todos - Todo App</title>

<!-- BAD: Generic title -->
<title>Todo App</title>

<!-- Update title dynamically -->
useEffect(() => {
  document.title = `${todoCount} Todos - Todo App`;
}, [todoCount]);
```

**2. Visually Hidden Text**
```css
/* Hide visually but keep for screen readers */
.visually-hidden {
  position: absolute;
  width: 1px;
  height: 1px;
  padding: 0;
  margin: -1px;
  overflow: hidden;
  clip: rect(0, 0, 0, 0);
  white-space: nowrap;
  border-width: 0;
}
```

```html
<!-- Use for additional context -->
<button>
  <TrashIcon aria-hidden="true" />
  <span class="visually-hidden">Delete todo: Buy groceries</span>
</button>

<!-- Status indicators -->
<span class="status-badge success">
  Complete
  <span class="visually-hidden">, task completed on Dec 25</span>
</span>
```

**3. Form Announcements**
```html
<!-- Proper form structure -->
<form>
  <div>
    <label for="todo-title">
      Todo Title
      <span aria-label="required">*</span>
    </label>
    <input
      type="text"
      id="todo-title"
      required
      aria-required="true"
      aria-invalid={hasError}
      aria-describedby={hasError ? "title-error" : "title-help"}
    />
    <span id="title-help">Enter a brief title for your task</span>
    {hasError && (
      <span id="title-error" role="alert">
        Title is required
      </span>
    )}
  </div>

  <button type="submit">Add Todo</button>
</form>
```

**4. Dynamic Content Updates**
```javascript
// Announce status changes
function TodoItem({ todo, onComplete }) {
  const [announcement, setAnnouncement] = useState('');

  const handleComplete = async () => {
    await onComplete(todo.id);
    setAnnouncement(`Todo "${todo.title}" marked as complete`);
    setTimeout(() => setAnnouncement(''), 3000);
  };

  return (
    <>
      <div>
        {/* Todo item UI */}
        <button onClick={handleComplete}>Complete</button>
      </div>

      {/* Screen reader announcement */}
      <div role="status" aria-live="polite" className="visually-hidden">
        {announcement}
      </div>
    </>
  );
}
```

### Loading and Error States

```html
<!-- Loading state -->
<div
  role="status"
  aria-live="polite"
  aria-busy="true"
  aria-label="Loading todos"
>
  <Spinner />
  <span class="visually-hidden">Loading your todos...</span>
</div>

<!-- Error state -->
<div role="alert" aria-live="assertive">
  <ErrorIcon aria-hidden="true" />
  <span>Failed to load todos. Please try again.</span>
</div>

<!-- Empty state -->
<div role="status">
  <EmptyIcon aria-hidden="true" />
  <p>No todos yet. Add your first task to get started!</p>
</div>
```

## Visual Accessibility

### Color Contrast

**WCAG Level AA Requirements:**
- Normal text (< 18px): 4.5:1 contrast ratio
- Large text (≥ 18px or 14px bold): 3:1 contrast ratio
- UI components: 3:1 contrast ratio

**Passing Combinations:**
```css
/* Text on backgrounds */
--color-gray-900 (#111827) on white: 16.5:1 ✓
--color-gray-700 (#374151) on white: 10.7:1 ✓
--color-gray-600 (#4B5563) on white: 7.2:1 ✓

/* Avoid */
--color-gray-400 (#9CA3AF) on white: 2.9:1 ✗

/* Status colors with sufficient contrast */
--color-success (#10B981) on white: 3.2:1 ✓ (large text only)
--color-error (#EF4444) on white: 4.3:1 ✓ (all text)

/* For small text, use darker shades */
--color-success-dark (#059669) on white: 4.9:1 ✓ (all text)
```

**Testing Contrast:**
```javascript
// Use browser DevTools or online checkers:
// - Chrome DevTools: Lighthouse audit
// - https://webaim.org/resources/contrastchecker/
// - https://contrast-ratio.com/
```

### Color Independence

**Don't rely on color alone to convey information:**

```html
<!-- BAD: Color only -->
<span style="color: red;">High priority</span>
<span style="color: green;">Completed</span>

<!-- GOOD: Color + icon + text -->
<span class="priority-high">
  <AlertIcon aria-hidden="true" />
  High priority
</span>

<span class="status-completed">
  <CheckIcon aria-hidden="true" />
  Completed
</span>

<!-- GOOD: Color + pattern -->
<div class="status-badge completed">
  ✓ Completed
</div>
```

### Focus Visibility

**Always visible focus indicators:**
```css
/* Ensure 3:1 contrast ratio for focus indicators */
:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}

/* For dark backgrounds */
.dark-theme :focus-visible {
  outline-color: var(--color-primary-300);
}

/* Ensure focus visible on all interactive elements */
button:focus-visible,
a:focus-visible,
input:focus-visible,
select:focus-visible,
textarea:focus-visible,
[tabindex]:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}
```

### Text Sizing and Readability

```css
/* Use relative units for text sizing */
body {
  font-size: 16px; /* Base size */
  line-height: 1.5; /* Minimum 1.5 for body text */
}

/* Allow text scaling up to 200% */
html {
  font-size: 100%; /* Respect user's browser settings */
}

/* Use rem for component sizing */
.button {
  font-size: 1rem;    /* 16px at default */
  padding: 0.75rem 1.5rem;
}

/* Avoid fixed heights for text containers */
.todo-item {
  min-height: 44px;   /* Minimum touch target */
  /* No max-height that would clip text */
}
```

### Motion and Animation

```css
/* Respect prefers-reduced-motion */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
    scroll-behavior: auto !important;
  }
}

/* Avoid auto-playing animations */
/* User-initiated animations are OK */
.modal-enter {
  animation: slide-in 200ms ease-out;
}

/* No infinite animations without pause control */
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.5; }
}

/* If using infinite animations, provide pause control */
<button onClick={toggleAnimation} aria-label="Pause animation">
  {isPaused ? 'Play' : 'Pause'}
</button>
```

## Form Accessibility

### Labels and Instructions

```html
<!-- GOOD: Explicit label association -->
<label for="todo-title">Todo Title</label>
<input type="text" id="todo-title" name="title" />

<!-- GOOD: Wrapped label -->
<label>
  Todo Title
  <input type="text" name="title" />
</label>

<!-- BAD: No label -->
<input type="text" placeholder="Todo title" />

<!-- BAD: aria-label only (not visible to all users) -->
<input type="text" aria-label="Todo title" />
```

### Required Fields

```html
<!-- Indicate required fields -->
<label for="title">
  Todo Title
  <span aria-label="required">*</span>
</label>
<input
  type="text"
  id="title"
  required
  aria-required="true"
/>

<!-- Instructions at top of form -->
<p id="form-instructions">
  Fields marked with * are required.
</p>
<form aria-describedby="form-instructions">
  <!-- Form fields -->
</form>
```

### Validation and Error Messages

```html
<!-- Associate errors with fields -->
<label for="title">Todo Title</label>
<input
  type="text"
  id="title"
  aria-invalid={hasError}
  aria-describedby={hasError ? "title-error" : null}
/>
{hasError && (
  <span id="title-error" role="alert">
    Title must be at least 3 characters
  </span>
)}

<!-- Form-level error summary -->
{formErrors.length > 0 && (
  <div role="alert" aria-labelledby="error-summary-heading">
    <h2 id="error-summary-heading">Please correct the following errors:</h2>
    <ul>
      {formErrors.map(error => (
        <li key={error.field}>
          <a href={`#${error.field}`}>{error.message}</a>
        </li>
      ))}
    </ul>
  </div>
)}
```

### Input Types and Autocomplete

```html
<!-- Use appropriate input types -->
<input type="email" autocomplete="email" />
<input type="tel" autocomplete="tel" />
<input type="date" />
<input type="number" inputmode="numeric" />

<!-- Autocomplete for common fields -->
<input
  type="text"
  name="name"
  autocomplete="name"
/>

<!-- Help text and constraints -->
<label for="description">Description</label>
<textarea
  id="description"
  maxlength="500"
  aria-describedby="description-help description-count"
/>
<span id="description-help">Optional details about this task</span>
<span id="description-count">{charCount}/500 characters</span>
```

## Interactive Components

### Modals and Dialogs

```html
<!-- Accessible modal -->
<div
  role="dialog"
  aria-modal="true"
  aria-labelledby="modal-title"
  aria-describedby="modal-description"
>
  <h2 id="modal-title">Delete Todo</h2>
  <p id="modal-description">
    Are you sure you want to delete "Buy groceries"? This cannot be undone.
  </p>

  <div>
    <button onClick={confirmDelete}>Delete</button>
    <button onClick={closeModal}>Cancel</button>
  </div>
</div>
```

```javascript
// Modal accessibility requirements
function Modal({ isOpen, onClose, title, children }) {
  const modalRef = useRef();
  const previousFocusRef = useRef();

  useEffect(() => {
    if (isOpen) {
      // Store current focus
      previousFocusRef.current = document.activeElement;

      // Focus first element in modal
      const firstFocusable = modalRef.current.querySelector(
        'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
      );
      firstFocusable?.focus();

      // Trap focus (see Focus Management section)
      trapFocusInModal(modalRef.current);
    } else {
      // Restore focus when modal closes
      previousFocusRef.current?.focus();
    }
  }, [isOpen]);

  // Close on Escape
  useEffect(() => {
    const handleEscape = (e) => {
      if (e.key === 'Escape') onClose();
    };

    if (isOpen) {
      document.addEventListener('keydown', handleEscape);
      return () => document.removeEventListener('keydown', handleEscape);
    }
  }, [isOpen, onClose]);

  if (!isOpen) return null;

  return (
    <div className="modal-overlay" onClick={onClose}>
      <div
        ref={modalRef}
        role="dialog"
        aria-modal="true"
        aria-labelledby="modal-title"
        onClick={(e) => e.stopPropagation()}
      >
        <h2 id="modal-title">{title}</h2>
        {children}
      </div>
    </div>
  );
}
```

### Custom Dropdowns and Comboboxes

```html
<!-- Use native select when possible -->
<label for="filter">Filter by status</label>
<select id="filter" onChange={handleFilterChange}>
  <option value="all">All Todos</option>
  <option value="pending">Pending</option>
  <option value="completed">Completed</option>
</select>

<!-- Custom dropdown (if absolutely necessary) -->
<div class="dropdown">
  <button
    id="filter-button"
    aria-haspopup="listbox"
    aria-expanded={isOpen}
    onClick={toggle}
  >
    {selectedOption}
  </button>

  {isOpen && (
    <ul
      role="listbox"
      aria-labelledby="filter-button"
    >
      <li role="option" aria-selected={selected === 'all'}>
        All Todos
      </li>
      <li role="option" aria-selected={selected === 'pending'}>
        Pending
      </li>
      <li role="option" aria-selected={selected === 'completed'}>
        Completed
      </li>
    </ul>
  )}
</div>
```

### Tooltips

```html
<!-- Simple tooltip with aria-describedby -->
<button aria-describedby="tooltip-1">
  <InfoIcon />
</button>
<div
  id="tooltip-1"
  role="tooltip"
  class="tooltip"
>
  Additional information about this action
</div>

<!-- Important information should not be tooltip-only -->
<!-- Include in visible text or provide alternative access -->
```

## Testing Accessibility

### Manual Testing Checklist

**Keyboard Testing:**
- [ ] Tab through all interactive elements
- [ ] Verify focus indicators are visible
- [ ] Test all keyboard shortcuts (Enter, Space, Escape, Arrows)
- [ ] Ensure no keyboard traps
- [ ] Verify tab order is logical

**Screen Reader Testing:**
- [ ] Test with at least one screen reader (NVDA, JAWS, VoiceOver)
- [ ] Verify all images have alt text
- [ ] Ensure form inputs have labels
- [ ] Check heading structure (h1-h6)
- [ ] Verify ARIA labels are announced correctly
- [ ] Test dynamic content updates are announced

**Visual Testing:**
- [ ] Verify color contrast (4.5:1 for normal text)
- [ ] Test with 200% zoom
- [ ] Check focus indicators are visible
- [ ] Verify content doesn't rely on color alone
- [ ] Test with reduced motion preference

**Form Testing:**
- [ ] All inputs have labels
- [ ] Required fields are indicated
- [ ] Validation errors are clearly communicated
- [ ] Error messages are associated with fields
- [ ] Forms can be submitted with keyboard

### Automated Testing Tools

**Browser Extensions:**
- axe DevTools (Chrome, Firefox)
- WAVE (Web Accessibility Evaluation Tool)
- Lighthouse (Chrome DevTools)

**Testing Libraries:**
```javascript
// jest-axe for automated accessibility testing
import { axe, toHaveNoViolations } from 'jest-axe';
expect.extend(toHaveNoViolations);

test('TodoList has no accessibility violations', async () => {
  const { container } = render(<TodoList todos={mockTodos} />);
  const results = await axe(container);
  expect(results).toHaveNoViolations();
});

// Testing Library queries (preferred for accessibility)
import { render, screen } from '@testing-library/react';

test('Todo title is accessible', () => {
  render(<TodoItem todo={mockTodo} />);

  // Preferred: Use accessible queries
  const checkbox = screen.getByRole('checkbox', { name: /buy groceries/i });
  const deleteButton = screen.getByRole('button', { name: /delete/i });

  // Avoid: Non-accessible queries
  // const checkbox = screen.getByTestId('todo-checkbox');
});
```

## Common Accessibility Anti-Patterns

### 1. Div/Span as Interactive Elements
```html
<!-- BAD: Non-semantic interactive elements -->
<div onClick={handleClick}>Click me</div>
<span onClick={handleDelete}>Delete</span>

<!-- GOOD: Semantic elements -->
<button onClick={handleClick}>Click me</button>
<button onClick={handleDelete}>Delete</button>
```

### 2. Placeholder as Label
```html
<!-- BAD: Placeholder as only label -->
<input type="text" placeholder="Enter todo title" />

<!-- GOOD: Proper label + placeholder -->
<label for="title">Todo Title</label>
<input
  type="text"
  id="title"
  placeholder="e.g., Buy groceries"
/>
```

### 3. Missing Alt Text
```html
<!-- BAD: No alt text -->
<img src="completed-icon.png" />

<!-- GOOD: Descriptive alt -->
<img src="completed-icon.png" alt="Completed" />

<!-- GOOD: Decorative images -->
<img src="decorative-pattern.png" alt="" role="presentation" />
```

### 4. Low Contrast Text
```css
/* BAD: Insufficient contrast */
.muted-text {
  color: #999; /* 2.8:1 on white background */
}

/* GOOD: Sufficient contrast */
.muted-text {
  color: #6B7280; /* 4.6:1 on white background */
}
```

### 5. Click Handlers on Non-Interactive Elements
```javascript
// BAD: Only handles mouse clicks
<div onClick={handleClick}>Action</div>

// GOOD: Handles keyboard and mouse
<div
  role="button"
  tabIndex="0"
  onClick={handleClick}
  onKeyPress={(e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleClick();
    }
  }}
>
  Action
</div>

// BETTER: Use semantic HTML
<button onClick={handleClick}>Action</button>
```

### 6. Removing Focus Outlines
```css
/* BAD: Removes focus indicators entirely */
*:focus {
  outline: none;
}

/* GOOD: Custom focus styles */
:focus-visible {
  outline: 2px solid var(--color-primary-500);
  outline-offset: 2px;
}
```

### 7. Auto-Playing Media
```html
<!-- BAD: Auto-playing video -->
<video autoplay src="demo.mp4"></video>

<!-- GOOD: User-initiated playback -->
<video controls src="demo.mp4"></video>
```

## Todo App Specific Guidelines

### Todo List Items

```html
<ul aria-label="Todo items">
  <li>
    <input
      type="checkbox"
      id="todo-{id}"
      checked={todo.completed}
      onChange={handleToggle}
      aria-describedby="todo-{id}-description"
    />
    <label for="todo-{id}">
      {todo.title}
    </label>
    {todo.description && (
      <p id="todo-{id}-description" class="description">
        {todo.description}
      </p>
    )}
    <button
      aria-label={`Delete todo: ${todo.title}`}
      onClick={() => handleDelete(todo.id)}
    >
      <TrashIcon aria-hidden="true" />
    </button>
  </li>
</ul>
```

### Add Todo Form

```html
<form onSubmit={handleSubmit} aria-labelledby="form-heading">
  <h2 id="form-heading">Add New Todo</h2>

  <div>
    <label for="title">
      Title
      <span aria-label="required">*</span>
    </label>
    <input
      type="text"
      id="title"
      required
      aria-required="true"
      aria-invalid={errors.title ? 'true' : 'false'}
      aria-describedby="title-help title-error"
      maxLength={200}
    />
    <span id="title-help">Brief description of your task</span>
    {errors.title && (
      <span id="title-error" role="alert">
        {errors.title}
      </span>
    )}
  </div>

  <div>
    <label for="description">Description (optional)</label>
    <textarea
      id="description"
      aria-describedby="description-help"
      maxLength={2000}
    />
    <span id="description-help">Additional details (optional)</span>
  </div>

  <div>
    <button type="submit">Add Todo</button>
    <button type="button" onClick={handleCancel}>Cancel</button>
  </div>
</form>
```

### Filter Controls

```html
<fieldset>
  <legend>Filter todos by status</legend>

  <input
    type="radio"
    id="filter-all"
    name="filter"
    value="all"
    checked={filter === 'all'}
    onChange={handleFilterChange}
  />
  <label for="filter-all">All ({counts.all})</label>

  <input
    type="radio"
    id="filter-pending"
    name="filter"
    value="pending"
    checked={filter === 'pending'}
    onChange={handleFilterChange}
  />
  <label for="filter-pending">Pending ({counts.pending})</label>

  <input
    type="radio"
    id="filter-completed"
    name="filter"
    value="completed"
    checked={filter === 'completed'}
    onChange={handleFilterChange}
  />
  <label for="filter-completed">Completed ({counts.completed})</label>
</fieldset>
```

### Status Announcements

```javascript
function TodoList() {
  const [announcement, setAnnouncement] = useState('');

  const handleComplete = async (id) => {
    await todoService.complete(id);
    setAnnouncement('Todo marked as complete');
    setTimeout(() => setAnnouncement(''), 3000);
  };

  const handleDelete = async (id) => {
    await todoService.delete(id);
    setAnnouncement('Todo deleted');
    setTimeout(() => setAnnouncement(''), 3000);
  };

  return (
    <>
      <div role="status" aria-live="polite" className="visually-hidden">
        {announcement}
      </div>

      <ul>
        {/* Todo items */}
      </ul>
    </>
  );
}
```

## Explicit Non-Goals

**This skill does NOT:**
- Require full WCAG 2.1 AAA compliance (AA is sufficient)
- Mandate specific accessibility testing tools or services
- Require formal accessibility audits or certifications
- Cover accessibility of backend APIs or server-side rendering
- Define mobile app accessibility (native iOS/Android)
- Require support for very old assistive technologies
- Mandate specific screen reader testing combinations
- Cover advanced ARIA patterns not needed for Todo app

**Focus ONLY on:**
- Baseline accessibility for web application
- Keyboard navigation and focus management
- Semantic HTML and ARIA usage
- Screen reader compatibility
- Visual accessibility (contrast, sizing, motion)
- Form accessibility
- Common interactive patterns for Todo app
- Practical, high-impact improvements

## Accessibility Implementation Checklist

### Before Shipping Any Component
- [ ] All interactive elements keyboard accessible
- [ ] Focus indicators visible on all focusable elements
- [ ] Color contrast meets 4.5:1 ratio (normal text)
- [ ] Semantic HTML used where possible
- [ ] Form inputs have associated labels
- [ ] Icons have accessible labels (aria-label or visually-hidden text)
- [ ] Dynamic content updates announced to screen readers
- [ ] Heading hierarchy is logical (h1 → h2 → h3)
- [ ] No keyboard traps
- [ ] Reduced motion preference respected

### Before Production Release
- [ ] Manual keyboard testing completed
- [ ] Screen reader testing (at least one reader)
- [ ] Automated testing (Lighthouse/axe) passes
- [ ] Color contrast verified
- [ ] 200% zoom tested
- [ ] All forms tested with keyboard and screen reader
- [ ] Error messages clearly communicated
- [ ] Loading and empty states accessible

## Skill Authority

This skill defines baseline accessibility requirements for the Todo application. All frontend components must meet these standards.

**Version**: 1.0.0
**Created**: 2025-12-31
**Target**: WCAG 2.1 Level AA compliance for core functionality
