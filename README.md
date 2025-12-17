# SQL Differ - Schema Migration Generator

A command-line tool that generates SQL migrations by comparing your current database schema with your desired schema.

## Features

- Exports current SQLite database schema automatically
- Detects schema changes (added/removed columns, tables, indexes)
- Generates Goose-compatible migration files with Up and Down sections
- Creates ALTER TABLE statements instead of recreating entire tables
- Simple CLI tool - installable via pipx

## Installation

### Using pipx (Recommended)

```bash
pipx install git+ssh://git@github.com/username/sql-differ.git
```

Or with HTTPS:

```bash
pipx install git+https://github.com/username/sql-differ.git
```

### Development Installation

Clone and install in development mode:

```bash
git clone git@github.com:username/sql-differ.git
cd sql-differ
uv sync
```

Then use with `uv run`:

```bash
uv run sql-differ --help
```

## Quick Start

### 1. Create your desired schema file

Create a file with your new schema (e.g., `schema.sql`):

```sql
CREATE TABLE users (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  username TEXT NOT NULL,
  email TEXT NOT NULL UNIQUE,
  password TEXT NOT NULL,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 2. Generate the migration

```bash
sql-differ migrate /path/to/your/database.db schema.sql migrations/001_update_users.sql
```

The tool will:
1. Export your current database schema automatically
2. Compare it with your `schema.sql`
3. Generate the migration to `migrations/001_update_users.sql`

### 3. Review the migration

```bash
cat migrations/001_update_users.sql
```

Output:
```sql
-- +goose Up
-- +goose StatementBegin
ALTER TABLE users ADD COLUMN password TEXT NOT NULL;
ALTER TABLE users ADD COLUMN created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP;
-- +goose StatementEnd

-- +goose Down
-- +goose StatementBegin
ALTER TABLE users DROP COLUMN created_at;
ALTER TABLE users DROP COLUMN password;
-- +goose StatementEnd
```

## Usage

### Migrate Command

Generate a migration from your database and new schema:

```bash
sql-differ migrate <database.db> <new_schema.sql> <output_migration.sql>
```

**Arguments:**
- `database.db` - Your current SQLite database
- `new_schema.sql` - Your desired schema (you write this)
- `output_migration.sql` - Where to save the generated migration

**Examples:**

```bash
# Simple example
sql-differ migrate ./app.db ./schema.sql ./migration.sql

# With directory structure
sql-differ migrate ../../visory/visory.db ./schemas/desired.sql ./migrations/001_add_roles.sql

# Absolute paths
sql-differ migrate /home/user/project/db.sqlite /home/user/project/schema.sql /home/user/project/migrations/001_changes.sql
```

### Generate Command

Export current database schema to a file:

```bash
sql-differ generate <database.db> [output_path]
```

**Arguments:**
- `database.db` - Your SQLite database
- `output_path` - Where to save the schema (optional, defaults to `schema.sql`)

**Examples:**

```bash
# Export to default schema.sql
sql-differ generate ./app.db

# Export to custom path
sql-differ generate ./app.db ./schemas/current.sql
```

## How It Works

1. **Current Schema**: Automatically extracted from your SQLite database
2. **Desired Schema**: Provided by you - your target schema
3. **Diff**: Compares the two schemas and detects differences
4. **Migration**: Generates appropriate SQL statements (ALTER TABLE, CREATE TABLE, etc.)

## Detected Changes

The tool detects and generates migrations for:
- ✅ Added columns
- ✅ Removed columns
- ✅ New tables
- ✅ Dropped tables
- ✅ New indexes
- ✅ Dropped indexes

## Requirements

- Python 3.10+
- `sqlite3` command-line tool (usually included with Python)

## Applying Migrations

Once generated, apply the migration:

```bash
# Direct SQLite
sqlite3 ./app.db < migrations/001_changes.sql

# With Goose migration tool
goose -dir migrations sqlite3 ./app.db up
```

## Project Structure

```
sql-differ/
├── sql_differ/
│   ├── __init__.py          # Package initialization
│   ├── cli.py               # CLI commands
│   ├── diff.py              # Schema comparison logic
│   ├── formatter.py         # Migration formatting
│   └── schema.py            # Database operations
├── pyproject.toml           # Package configuration
├── README.md                # This file
└── migrate.sh               # Convenience wrapper script
```

## Convenience Wrapper

A `migrate.sh` script is included for quick access:

```bash
./migrate.sh /path/to/database.db schema.sql migrations/001_changes.sql
```

(This is equivalent to `sql-differ migrate ...`)

## Limitations

- SQLite only
- Column type/constraint modifications are not auto-detected - you'd need to drop and recreate the column
- Schema must be valid SQL
- No inline comments in schema files

## Development

### Run tests

```bash
uv run pytest
```

### Format code

```bash
uv run black sql_differ
uv run ruff check --fix sql_differ
```

### Build package

```bash
python -m build
```

## License

MIT

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## Support

For issues and questions, please visit: https://github.com/username/sql-differ/issues
