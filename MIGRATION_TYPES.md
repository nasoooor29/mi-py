# Migration Types & Naming Conventions

SQL Differ supports multiple migration tools and naming conventions for different database workflows.

## Supported Migration Types

### 1. Goose (Default)

Popular Go-based migration tool using SQL comment markers.

```sql
-- +goose Up
-- +goose StatementBegin
ALTER TABLE users ADD COLUMN email TEXT;
-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
ALTER TABLE users DROP COLUMN email;
-- +goose StatementEnd
```

**CLI:**
```bash
sql-differ migrate db.db schema.sql migration.sql --type goose
```

### 2. Plain SQL

Simple SQL format with section comments.

```sql
-- === UP ===
ALTER TABLE users ADD COLUMN email TEXT;

-- === DOWN ===
ALTER TABLE users DROP COLUMN email;
```

**CLI:**
```bash
sql-differ migrate db.db schema.sql migration.sql --type plain
```

### 3. Flyway

Java-based migration tool using filename versioning.

```sql
ALTER TABLE users ADD COLUMN email TEXT;
```

File naming: `V001_description.sql`, `V002_description.sql`, etc.

**CLI:**
```bash
sql-differ migrate db.db schema.sql migrations/ \
  --type flyway --prefix numbering --name "add_email"
```

## Filename Prefix Types

### 1. None (Default)

No prefix added to the migration filename.

```bash
--prefix none
```

Examples: `schema_changes.sql`, `add_users.sql`

### 2. Numbering

Auto-detects the highest numbered migration and increments.

```bash
--prefix numbering
```

Features:
- Scans directory for existing numbered files
- Auto-detects both `001_name.sql` and `V001_name.sql` formats
- Returns next sequential number (zero-padded to 3 digits)

Examples:
```
001_add_users.sql
002_add_posts.sql
V001_add_users.sql
V002_add_posts.sql
```

### 3. Timestamp

Uses Unix timestamp for unique, chronologically ordered filenames.

```bash
--prefix timestamp
```

Examples:
```
1765962594_schema_changes.sql
1765962600_add_users.sql
```

## CLI Options

```
--type [goose|plain|flyway]
    Migration type (default: goose)

--prefix [none|numbering|timestamp]
    Filename prefix type (default: none)

--name TEXT
    Migration description (default: schema_changes)
```

## Usage Examples

### Goose with Sequential Numbering
```bash
sql-differ migrate db.db schema.sql migrations/ \
  --type goose --prefix numbering --name "add_authentication"
```
Output: `migrations/001_add_authentication.sql`

### Flyway Migrations
```bash
sql-differ migrate db.db schema.sql migrations/ \
  --type flyway --prefix numbering --name "create_users_table"
```
Output: `migrations/V001_create_users_table.sql`

### Goose with Timestamps
```bash
sql-differ migrate db.db schema.sql migrations/ \
  --type goose --prefix timestamp --name "schema_update"
```
Output: `migrations/1765962594_schema_update.sql`

### Plain SQL (No Prefix)
```bash
sql-differ migrate db.db schema.sql migration.sql --type plain
```
Output: `migration.sql`

## Best Practices

### Flyway Projects
Use sequential numbering:
```bash
sql-differ migrate db.db schema.sql migrations/ \
  --type flyway --prefix numbering
```

### Goose Projects
Choose based on your team:
```bash
# Small team: Sequential
sql-differ migrate db.db schema.sql migrations/ \
  --type goose --prefix numbering

# Distributed team: Timestamp
sql-differ migrate db.db schema.sql migrations/ \
  --type goose --prefix timestamp
```

### Custom Workflows
Use plain SQL for maximum flexibility:
```bash
sql-differ migrate db.db schema.sql scripts/ \
  --type plain --prefix numbering
```
