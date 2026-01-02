---
name: database-design
description: Use this skill when designing new database schemas, refactoring existing tables or relations, creating efficient maintainable queries, or when multiple services share the same database. Defines table structures, naming conventions, relationships, indexing strategies, migrations, and query optimization for consistent, scalable database design.
---

# Database Design Skill

## Core Database Design Principles

### 1. Normalization
- **3NF (Third Normal Form)** as baseline
- Eliminate redundant data
- Separate concerns into distinct tables
- Denormalize only when performance requires it (document why)

### 2. Data Integrity
- Use database constraints (NOT NULL, UNIQUE, CHECK, FK)
- Enforce referential integrity at database level
- Don't rely solely on application-level validation
- Prevent invalid data from entering database

### 3. Consistency
- Consistent naming conventions across all tables
- Consistent data types for same concepts
- Consistent use of timestamps
- Consistent approach to soft deletes, audit trails

### 4. Scalability
- Design for growth (millions of records)
- Consider query patterns when designing indexes
- Avoid expensive operations (full table scans)
- Plan for horizontal scaling if needed

### 5. Maintainability
- Self-documenting schema (clear names)
- Version controlled migrations
- Document complex relationships
- Keep schema simple and predictable

## Naming Conventions

### Table Names

**Rules:**
- Plural nouns (`todos`, `users`, `comments`)
- Lowercase with underscores (`todo_items`, `user_settings`)
- No prefixes or suffixes unless necessary (`tbl_`, `_table`)
- Descriptive and unambiguous

**Examples:**
```
todos               ✓ (Good)
todo_items          ✓ (Good - clarifies if needed)
user_preferences    ✓ (Good)

todo                ✗ (Singular)
TodoItems           ✗ (Mixed case)
tbl_todos           ✗ (Unnecessary prefix)
```

### Column Names

**Rules:**
- Lowercase with underscores (`user_id`, `created_at`)
- Descriptive and clear (`title` not `t`, `description` not `desc`)
- Avoid reserved words (`user`, `order`, `select`)
- Consistent suffixes (`_id` for foreign keys, `_at` for timestamps)

**Examples:**
```
id                  ✓ (Primary key)
title               ✓ (Clear)
description         ✓ (Clear)
status              ✓ (Clear)
user_id             ✓ (Foreign key)
created_at          ✓ (Timestamp)
is_completed        ✓ (Boolean)

t                   ✗ (Unclear)
desc                ✗ (Reserved word)
userId              ✗ (Camel case)
created             ✗ (Ambiguous type)
```

### Foreign Key Names

**Format:** `{referencing_table}_{referenced_table}_fk`

**Examples:**
```
todos_users_fk              # Foreign key from todos to users
comments_todos_fk           # Foreign key from comments to todos
user_settings_users_fk      # Foreign key from user_settings to users
```

### Index Names

**Format:** `idx_{table}_{columns}`

**Examples:**
```
idx_todos_user_id           # Index on todos.user_id
idx_todos_status            # Index on todos.status
idx_todos_user_id_status    # Composite index
idx_todos_created_at        # Index on todos.created_at
```

### Unique Constraint Names

**Format:** `uq_{table}_{columns}`

**Examples:**
```
uq_users_email              # Unique constraint on users.email
uq_todos_user_id_title      # Composite unique on user_id + title
```

## Data Types and Column Design

### Primary Keys

**Recommended: Auto-incrementing integer**
```
id INTEGER PRIMARY KEY AUTOINCREMENT     (SQLite)
id SERIAL PRIMARY KEY                    (PostgreSQL)
id BIGSERIAL PRIMARY KEY                 (PostgreSQL - large tables)
```

**Alternative: UUID**
```
id UUID PRIMARY KEY DEFAULT gen_random_uuid()    (PostgreSQL)
```

**Choice Considerations:**
- **Integer**: Smaller size, sequential, predictable, better performance
- **UUID**: Distributed systems, no collisions, harder to enumerate, larger size

**For Todo App: Use auto-incrementing integer (simpler, sufficient for single-database app)**

### Common Data Types

**Strings:**
```
VARCHAR(N)          # Variable-length string with max length
TEXT                # Unlimited length (use for descriptions)
CHAR(N)             # Fixed-length (rarely needed)
```

**Integers:**
```
INTEGER             # Standard integer (-2B to 2B)
BIGINT              # Large integer (-9 quintillion to 9 quintillion)
SMALLINT            # Small integer (-32K to 32K)
```

**Decimals:**
```
DECIMAL(10,2)       # Fixed precision (for money)
NUMERIC(10,2)       # Same as DECIMAL
FLOAT               # Approximate (avoid for money)
```

**Booleans:**
```
BOOLEAN             # True/False
```

**Timestamps:**
```
TIMESTAMP           # Date and time
TIMESTAMPTZ         # Timestamp with timezone (PostgreSQL - recommended)
DATE                # Date only
```

**JSON:**
```
JSON                # JSON data (PostgreSQL, SQLite 3.38+)
JSONB               # Binary JSON (PostgreSQL - faster, indexable)
```

### Data Type Best Practices

**Strings:**
- Use `VARCHAR(N)` with explicit length for bounded fields
- Use `TEXT` for unbounded fields (descriptions, notes)
- Always specify maximum length for validation

**Timestamps:**
- Always store in UTC
- Use `TIMESTAMPTZ` in PostgreSQL (includes timezone)
- Use consistent timezone across all timestamps

**Booleans:**
- Use `BOOLEAN` type (not INTEGER 0/1)
- Default to meaningful value (`is_active` defaults to `TRUE`)

**Enums:**
- Option 1: Use database enum type (PostgreSQL)
- Option 2: Use `VARCHAR` with `CHECK` constraint
- Option 3: Separate reference table (most flexible)

**For Todo App: Use VARCHAR with CHECK constraint (portable, simple)**

## Table Structure Patterns

### Standard Table Template

```sql
CREATE TABLE todos (
    -- Primary key
    id SERIAL PRIMARY KEY,

    -- Foreign keys
    user_id INTEGER NOT NULL,

    -- Data fields
    title VARCHAR(200) NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'pending',

    -- Timestamps (always include)
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Soft delete (optional)
    deleted_at TIMESTAMPTZ,

    -- Constraints
    CONSTRAINT todos_users_fk FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    CONSTRAINT status_check CHECK (status IN ('pending', 'in_progress', 'completed'))
);
```

### Required Fields for All Tables

**Primary Key:**
```
id SERIAL PRIMARY KEY
```

**Timestamps:**
```
created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
```

**Benefits:**
- Track when records created
- Track when records last modified
- Audit trail
- Debugging and troubleshooting

### Optional Standard Fields

**Soft Delete:**
```
deleted_at TIMESTAMPTZ
```
- NULL = active record
- Timestamp = deleted record
- Exclude from queries: `WHERE deleted_at IS NULL`

**Version/Optimistic Locking:**
```
version INTEGER NOT NULL DEFAULT 1
```
- Increment on each update
- Prevent concurrent modification conflicts

**Audit Fields:**
```
created_by INTEGER
updated_by INTEGER
```
- Track who created/modified record
- Foreign key to users table

## Relationships and Foreign Keys

### One-to-Many (1:N)

**Example: Users → Todos**
```
One user has many todos
One todo belongs to one user
```

**Implementation:**
```sql
-- Users table (parent)
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Todos table (child)
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,  -- Foreign key to users
    title VARCHAR(200) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT todos_users_fk FOREIGN KEY (user_id)
        REFERENCES users(id)
        ON DELETE CASCADE    -- Delete todos when user deleted
        ON UPDATE CASCADE    -- Update FK when user ID changes (rare)
);

-- Index on foreign key (critical for performance)
CREATE INDEX idx_todos_user_id ON todos(user_id);
```

### Many-to-Many (N:M)

**Example: Todos ↔ Tags**
```
One todo can have many tags
One tag can be on many todos
```

**Implementation:**
```sql
-- Todos table
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Tags table
CREATE TABLE tags (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Junction/Join table
CREATE TABLE todo_tags (
    todo_id INTEGER NOT NULL,
    tag_id INTEGER NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    -- Composite primary key
    PRIMARY KEY (todo_id, tag_id),

    -- Foreign keys
    CONSTRAINT todo_tags_todos_fk FOREIGN KEY (todo_id)
        REFERENCES todos(id) ON DELETE CASCADE,
    CONSTRAINT todo_tags_tags_fk FOREIGN KEY (tag_id)
        REFERENCES tags(id) ON DELETE CASCADE
);

-- Indexes on foreign keys
CREATE INDEX idx_todo_tags_todo_id ON todo_tags(todo_id);
CREATE INDEX idx_todo_tags_tag_id ON todo_tags(tag_id);
```

### One-to-One (1:1)

**Example: Users ↔ User Settings**
```
One user has one user_settings
One user_settings belongs to one user
```

**Implementation:**
```sql
-- Users table
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- User settings table
CREATE TABLE user_settings (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL UNIQUE,  -- UNIQUE makes it 1:1
    theme VARCHAR(20) NOT NULL DEFAULT 'light',
    notifications_enabled BOOLEAN NOT NULL DEFAULT TRUE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT user_settings_users_fk FOREIGN KEY (user_id)
        REFERENCES users(id) ON DELETE CASCADE
);

-- Index on foreign key (also enforces uniqueness)
CREATE UNIQUE INDEX idx_user_settings_user_id ON user_settings(user_id);
```

### Foreign Key Rules

**ON DELETE Options:**
- `CASCADE`: Delete child records when parent deleted
- `SET NULL`: Set FK to NULL when parent deleted (FK must be nullable)
- `RESTRICT`: Prevent parent deletion if children exist (default)
- `NO ACTION`: Same as RESTRICT

**ON UPDATE Options:**
- `CASCADE`: Update FK when parent key changes (rarely needed)
- `RESTRICT`: Prevent parent key changes if children exist
- `NO ACTION`: Same as RESTRICT

**Recommendation for Todo App:**
- Use `CASCADE` for dependent children (todos when user deleted)
- Use `RESTRICT` when deletion shouldn't be allowed

### Self-Referencing Relationships

**Example: Todos with Sub-todos**
```sql
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    parent_id INTEGER,  -- Self-reference (nullable)
    title VARCHAR(200) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT todos_parent_fk FOREIGN KEY (parent_id)
        REFERENCES todos(id) ON DELETE CASCADE
);

-- Index on parent_id for queries
CREATE INDEX idx_todos_parent_id ON todos(parent_id);
```

## Indexing Strategies

### When to Create Indexes

**Always Index:**
- Primary keys (automatic)
- Foreign keys (manual - critical for joins)
- Columns in `WHERE` clauses (frequently filtered)
- Columns in `ORDER BY` clauses (frequently sorted)
- Unique constraints (automatic)

**Consider Indexing:**
- Columns in `JOIN` conditions
- Columns in `GROUP BY` clauses
- Columns with high selectivity (many unique values)

**Don't Index:**
- Small tables (< 1000 rows)
- Columns with low selectivity (few unique values)
- Columns rarely used in queries
- Columns that change frequently (write-heavy)

### Index Types

**Single Column Index:**
```sql
CREATE INDEX idx_todos_status ON todos(status);
```
- Speeds up queries filtering by status
- Use for commonly filtered columns

**Composite Index (Multiple Columns):**
```sql
CREATE INDEX idx_todos_user_id_status ON todos(user_id, status);
```
- Speeds up queries filtering by user_id AND status
- Column order matters (most selective first)
- Can be used for queries on prefix (user_id only)

**Unique Index:**
```sql
CREATE UNIQUE INDEX idx_users_email ON users(email);
```
- Enforces uniqueness
- Also speeds up lookups

**Partial Index (PostgreSQL):**
```sql
CREATE INDEX idx_todos_active ON todos(user_id, status)
    WHERE deleted_at IS NULL;
```
- Index only subset of rows
- Smaller, faster for common queries
- SQLite doesn't support partial indexes

### Index Best Practices

**Column Order in Composite Indexes:**
1. Equality filters first (`user_id = ?`)
2. Range filters next (`created_at > ?`)
3. Sort columns last (`ORDER BY created_at`)

**Example:**
```sql
-- Query: WHERE user_id = ? AND created_at > ? ORDER BY created_at
CREATE INDEX idx_todos_user_id_created_at ON todos(user_id, created_at);
```

**Index Trade-offs:**
- **Pros**: Faster SELECT queries, faster sorts
- **Cons**: Slower INSERT/UPDATE/DELETE, more storage
- **Rule**: Only create indexes that provide measurable benefit

**Measure Before Optimizing:**
- Use `EXPLAIN` to analyze query plans
- Identify slow queries (> 100ms)
- Add indexes for proven bottlenecks
- Don't over-index (diminishing returns)

### Todo App Recommended Indexes

```sql
-- todos table
CREATE INDEX idx_todos_user_id ON todos(user_id);
CREATE INDEX idx_todos_status ON todos(status);
CREATE INDEX idx_todos_created_at ON todos(created_at);
CREATE INDEX idx_todos_user_id_status ON todos(user_id, status);

-- Partial index for active todos (PostgreSQL)
CREATE INDEX idx_todos_active ON todos(user_id, status)
    WHERE deleted_at IS NULL;
```

## Database Constraints

### NOT NULL Constraints

**Purpose:** Prevent NULL values in columns

**Usage:**
```sql
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,        -- Required
    description TEXT,                    -- Optional (NULL allowed)
    status VARCHAR(20) NOT NULL,         -- Required with default
    created_at TIMESTAMPTZ NOT NULL      -- Always required
);
```

**Rules:**
- All foreign keys should be NOT NULL (unless relationship is optional)
- All timestamps should be NOT NULL
- Required business fields should be NOT NULL
- Optional fields can be NULL

### UNIQUE Constraints

**Purpose:** Ensure column or combination is unique

**Single Column:**
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL UNIQUE  -- Email must be unique
);
```

**Multiple Columns (Composite Unique):**
```sql
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    title VARCHAR(200) NOT NULL,

    -- User can't have duplicate todo titles
    CONSTRAINT uq_todos_user_id_title UNIQUE (user_id, title)
);
```

### CHECK Constraints

**Purpose:** Validate data against business rules

**Enum Values:**
```sql
CREATE TABLE todos (
    status VARCHAR(20) NOT NULL,
    CONSTRAINT status_check CHECK (status IN ('pending', 'in_progress', 'completed'))
);
```

**Range Validation:**
```sql
CREATE TABLE products (
    price DECIMAL(10,2) NOT NULL,
    quantity INTEGER NOT NULL,
    CONSTRAINT price_positive CHECK (price > 0),
    CONSTRAINT quantity_nonnegative CHECK (quantity >= 0)
);
```

**Cross-Column Validation:**
```sql
CREATE TABLE events (
    start_date DATE NOT NULL,
    end_date DATE NOT NULL,
    CONSTRAINT dates_valid CHECK (end_date >= start_date)
);
```

### DEFAULT Values

**Purpose:** Provide sensible defaults

**Examples:**
```sql
CREATE TABLE todos (
    status VARCHAR(20) NOT NULL DEFAULT 'pending',
    is_archived BOOLEAN NOT NULL DEFAULT FALSE,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);
```

**Rules:**
- Use defaults for commonly used values
- Don't use defaults to hide required fields
- Document defaults in schema comments

## Migration Strategies

### Migration Principles

**1. Forward-Only Migrations**
- Each migration moves forward in time
- Never modify existing migrations
- Create new migration to fix issues

**2. Idempotent Migrations**
- Safe to run multiple times
- Use `IF NOT EXISTS` for creation
- Use `IF EXISTS` for deletion
- Check before altering

**3. Reversible Migrations**
- Every migration has down/rollback
- Test rollback in development
- Document non-reversible changes

**4. Small, Focused Migrations**
- One logical change per migration
- Easy to review and understand
- Easy to rollback if needed

### Migration File Naming

**Format:** `{timestamp}_{description}.sql`

**Examples:**
```
20250101_create_users_table.sql
20250102_create_todos_table.sql
20250103_add_status_column_to_todos.sql
20250104_create_index_on_todos_user_id.sql
```

**Timestamp Format:** `YYYYMMDD` or `YYYYMMDDHHmmss`

### Migration Types

**Creating Tables:**
```sql
-- Up migration
CREATE TABLE IF NOT EXISTS todos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL,
    created_at TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- Down migration
DROP TABLE IF EXISTS todos;
```

**Adding Columns:**
```sql
-- Up migration
ALTER TABLE todos ADD COLUMN IF NOT EXISTS description TEXT;
ALTER TABLE todos ADD COLUMN IF NOT EXISTS status VARCHAR(20) NOT NULL DEFAULT 'pending';

-- Down migration
ALTER TABLE todos DROP COLUMN IF EXISTS description;
ALTER TABLE todos DROP COLUMN IF EXISTS status;
```

**Adding Indexes:**
```sql
-- Up migration
CREATE INDEX IF NOT EXISTS idx_todos_status ON todos(status);

-- Down migration
DROP INDEX IF EXISTS idx_todos_status;
```

**Adding Foreign Keys:**
```sql
-- Up migration
ALTER TABLE todos
    ADD CONSTRAINT IF NOT EXISTS todos_users_fk
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE;

-- Down migration
ALTER TABLE todos DROP CONSTRAINT IF EXISTS todos_users_fk;
```

**Renaming Columns (risky - requires app changes):**
```sql
-- Up migration
ALTER TABLE todos RENAME COLUMN description TO details;

-- Down migration
ALTER TABLE todos RENAME COLUMN details TO description;
```

### Migration Best Practices

**1. Test Migrations Locally:**
- Run up migration
- Verify schema changes
- Run down migration
- Verify rollback works

**2. Backup Before Production:**
- Always backup database before migrations
- Test migrations on staging first
- Have rollback plan ready

**3. Zero-Downtime Migrations:**
- Add columns as nullable first
- Backfill data in background
- Make NOT NULL in later migration

**4. Large Data Migrations:**
- Break into batches
- Run outside business hours
- Monitor progress
- Have kill switch ready

## Query Efficiency Guidelines

### Avoid N+1 Queries

**Problem:**
```python
# Fetch todos (1 query)
todos = db.query(Todo).all()

# Fetch user for each todo (N queries)
for todo in todos:
    user = db.query(User).get(todo.user_id)  # N queries!
```

**Solution - Eager Loading:**
```python
# Single query with JOIN
todos = db.query(Todo).join(User).all()
```

### Use Indexes for Filtering

**Slow (No Index):**
```sql
-- Full table scan
SELECT * FROM todos WHERE status = 'pending';
```

**Fast (With Index):**
```sql
-- Index scan
CREATE INDEX idx_todos_status ON todos(status);
SELECT * FROM todos WHERE status = 'pending';
```

### Use LIMIT for Pagination

**Always Limit Results:**
```sql
-- BAD: Returns all records
SELECT * FROM todos ORDER BY created_at DESC;

-- GOOD: Returns only 20 records
SELECT * FROM todos ORDER BY created_at DESC LIMIT 20 OFFSET 0;
```

### Use Covering Indexes

**Covering Index:** Index contains all queried columns

**Example:**
```sql
-- Query only needs id and title
SELECT id, title FROM todos WHERE user_id = 123;

-- Covering index (avoids table lookup)
CREATE INDEX idx_todos_user_id_id_title ON todos(user_id, id, title);
```

### Avoid SELECT *

**Problem:**
```sql
-- Fetches all columns (wasteful)
SELECT * FROM todos WHERE id = 123;
```

**Solution:**
```sql
-- Fetch only needed columns
SELECT id, title, status FROM todos WHERE id = 123;
```

### Use Connection Pooling

**Benefits:**
- Reuse database connections
- Avoid connection overhead
- Limit concurrent connections

**Configuration:**
```
Pool Size: 5-20 (development)
Pool Size: 20-50 (production)
Max Overflow: 10
Pool Timeout: 30s
```

## Common Database Anti-Patterns

### 1. No Indexes on Foreign Keys

**Problem:**
```sql
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL
);
-- Missing: CREATE INDEX idx_todos_user_id ON todos(user_id);
```

**Impact:** Slow joins, slow queries filtering by FK

**Solution:** Always index foreign keys

### 2. Using VARCHAR Without Length

**Problem:**
```sql
CREATE TABLE todos (
    title VARCHAR  -- No maximum length!
);
```

**Impact:** No validation, potential storage issues

**Solution:** Always specify length `VARCHAR(200)`

### 3. Storing JSON as Text

**Problem:**
```sql
CREATE TABLE todos (
    metadata TEXT  -- JSON stored as text
);
```

**Impact:** Can't query, index, or validate JSON

**Solution:** Use `JSON` or `JSONB` type

### 4. No Timestamps

**Problem:**
```sql
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL
    -- Missing: created_at, updated_at
);
```

**Impact:** Can't track when records created/modified

**Solution:** Always include `created_at` and `updated_at`

### 5. Boolean as Integer

**Problem:**
```sql
CREATE TABLE todos (
    is_completed INTEGER  -- 0 = false, 1 = true
);
```

**Impact:** Unclear intent, allows invalid values (2, 3, etc.)

**Solution:** Use `BOOLEAN` type

### 6. Over-Normalization

**Problem:**
```sql
-- Separate table for title (unnecessary)
CREATE TABLE todo_titles (
    id SERIAL PRIMARY KEY,
    title VARCHAR(200) NOT NULL
);

CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    title_id INTEGER NOT NULL
);
```

**Impact:** Excessive joins, complexity for no benefit

**Solution:** Keep title in todos table

### 7. Storing Calculated Values

**Problem:**
```sql
CREATE TABLE todos (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMPTZ NOT NULL,
    age_days INTEGER  -- Calculated from created_at
);
```

**Impact:** Data duplication, inconsistency risk

**Solution:** Calculate on query or use database view

### 8. Using NULL for Different Meanings

**Problem:**
```sql
-- NULL could mean "not started" or "unknown"
CREATE TABLE todos (
    started_at TIMESTAMPTZ
);
```

**Impact:** Ambiguous, hard to query

**Solution:** Use explicit states or separate columns

### 9. No Unique Constraints

**Problem:**
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) NOT NULL
    -- Missing: UNIQUE constraint on email
);
```

**Impact:** Duplicate emails allowed

**Solution:** Add unique constraint

### 10. Premature Optimization

**Problem:**
```sql
-- Creating 20 indexes "just in case"
CREATE INDEX idx_todos_1 ON todos(col1);
CREATE INDEX idx_todos_2 ON todos(col2);
-- ... 18 more ...
```

**Impact:** Slow writes, wasted storage, no benefit

**Solution:** Add indexes based on actual query patterns

## Database Design Checklist

### Before Creating New Table

- [ ] Table name is plural and descriptive
- [ ] Primary key defined (`id SERIAL PRIMARY KEY`)
- [ ] Timestamps included (`created_at`, `updated_at`)
- [ ] Foreign keys defined with constraints
- [ ] All columns have appropriate data types
- [ ] NULL/NOT NULL specified for each column
- [ ] Unique constraints defined where needed
- [ ] Check constraints for enums/validation
- [ ] Default values for common cases
- [ ] Indexes planned for foreign keys

### Before Adding Relationships

- [ ] Relationship type clear (1:1, 1:N, N:M)
- [ ] Foreign key column named consistently (`{table}_id`)
- [ ] ON DELETE behavior defined (CASCADE, RESTRICT, etc.)
- [ ] ON UPDATE behavior defined (usually CASCADE)
- [ ] Foreign key constraint created
- [ ] Index created on foreign key
- [ ] Junction table created for N:M (if needed)

### Before Creating Index

- [ ] Query pattern identified (WHERE, JOIN, ORDER BY)
- [ ] Index will be used frequently
- [ ] Column has high selectivity (many unique values)
- [ ] Index name follows convention (`idx_{table}_{columns}`)
- [ ] Composite index column order optimized
- [ ] Table size justifies index (> 1000 rows)
- [ ] Write performance impact acceptable

### Before Migration

- [ ] Migration file named with timestamp
- [ ] Up migration written and tested
- [ ] Down migration written and tested
- [ ] Migration is idempotent (safe to rerun)
- [ ] Migration tested on copy of production data
- [ ] Backup plan ready
- [ ] Impact on running application considered
- [ ] Large migrations batched appropriately

## Explicit Non-Goals

**This skill does NOT:**
- Define specific business logic or domain rules
- Cover database administration (backups, replication, monitoring)
- Define specific ORM implementations (SQLAlchemy, Django ORM)
- Cover database security (encryption, access control, SQL injection)
- Define specific migration tool usage (Alembic, Flyway)
- Cover database performance tuning (configuration, hardware)
- Define caching strategies (separate concern)
- Cover NoSQL or alternative database patterns

**Focus ONLY on:**
- Table structure and naming conventions
- Relationships and foreign keys
- Indexing strategies for performance
- Migration patterns and versioning
- Query efficiency guidelines
- Database constraints and data integrity
- Common database design anti-patterns

## Skill Authority

This skill defines authoritative database design patterns for the Todo application. All database schema changes must comply with these standards.

**Version**: 1.0.0
**Created**: 2025-12-31
**Target**: Consistent, efficient, scalable relational database design following industry best practices
