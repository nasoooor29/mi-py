import sqlglot
from sqlglot import exp, parse
import sys
import os


def get_table_name(stmt):
    """Extract table name from a CREATE TABLE statement"""
    if isinstance(stmt, exp.Create) and isinstance(stmt.this, exp.Schema):
        return stmt.this.this.name if stmt.this.this else None
    return None


def get_index_name(stmt):
    """Extract index name from a CREATE INDEX statement"""
    if isinstance(stmt, exp.Create) and isinstance(stmt.this, exp.Index):
        return stmt.this.name
    return None


def get_columns(create_table_stmt):
    """Extract column definitions from a CREATE TABLE statement"""
    if not isinstance(create_table_stmt, exp.Create):
        return {}
    if not isinstance(create_table_stmt.this, exp.Schema):
        return {}

    columns = {}
    schema = create_table_stmt.this
    if schema and schema.expressions:
        for col in schema.expressions:
            if isinstance(col, exp.ColumnDef):
                col_name = col.this.name if hasattr(col.this, "name") else str(col.this)
                col_def = col.sql(dialect="sqlite")
                columns[col_name] = col_def
    return columns


def generate_diff(old_sql_path, new_sql_path, dialect="sqlite"):
    # 1. Read files and ensure they aren't empty
    with open(old_sql_path, "r") as f:
        old_sql = f.read().strip()
    with open(new_sql_path, "r") as f:
        new_sql = f.read().strip()

    if not old_sql or not new_sql:
        print("-- Error: One of the SQL files is empty")
        return

    # 2. Parse multiple statements into a list of expressions
    old_exprs = parse(old_sql, read=dialect)
    new_exprs = parse(new_sql, read=dialect)

    # 3. Organize statements by type
    old_tables = {}
    old_indexes = {}
    old_other = []

    for stmt in old_exprs:
        table_name = get_table_name(stmt)
        if table_name:
            old_tables[table_name] = stmt
        else:
            index_name = get_index_name(stmt)
            if index_name:
                old_indexes[index_name] = stmt
            else:
                old_other.append(stmt)

    new_tables = {}
    new_indexes = {}
    new_other = []

    for stmt in new_exprs:
        table_name = get_table_name(stmt)
        if table_name:
            new_tables[table_name] = stmt
        else:
            index_name = get_index_name(stmt)
            if index_name:
                new_indexes[index_name] = stmt
            else:
                new_other.append(stmt)

    up_stmts = []
    down_stmts = []

    # 4. Compare tables
    all_table_names = set(old_tables.keys()) | set(new_tables.keys())

    for table_name in sorted(all_table_names):
        if table_name not in old_tables:
            # New table
            up_stmts.append(new_tables[table_name].sql(dialect=dialect))
            down_stmts.insert(0, f"DROP TABLE IF EXISTS {table_name}")
        elif table_name not in new_tables:
            # Dropped table
            down_stmts.append(old_tables[table_name].sql(dialect=dialect))
            up_stmts.insert(0, f"DROP TABLE IF EXISTS {table_name}")
        else:
            # Modified table - compare columns
            old_cols = get_columns(old_tables[table_name])
            new_cols = get_columns(new_tables[table_name])

            old_col_names = set(old_cols.keys())
            new_col_names = set(new_cols.keys())

            # Added columns
            for col_name in sorted(new_col_names - old_col_names):
                col_def = new_cols[col_name]
                up_stmts.append(f"ALTER TABLE {table_name} ADD COLUMN {col_def}")
                down_stmts.insert(0, f"ALTER TABLE {table_name} DROP COLUMN {col_name}")

            # Removed columns
            for col_name in sorted(old_col_names - new_col_names):
                col_def = old_cols[col_name]
                up_stmts.append(f"ALTER TABLE {table_name} DROP COLUMN {col_name}")
                down_stmts.insert(0, f"ALTER TABLE {table_name} ADD COLUMN {col_def}")

    # 5. Compare indexes
    all_index_names = set(old_indexes.keys()) | set(new_indexes.keys())

    for index_name in sorted(all_index_names):
        if index_name not in old_indexes:
            # New index
            up_stmts.append(new_indexes[index_name].sql(dialect=dialect))
            down_stmts.insert(0, f"DROP INDEX IF EXISTS {index_name}")
        elif index_name not in new_indexes:
            # Dropped index
            down_stmts.append(old_indexes[index_name].sql(dialect=dialect))
            up_stmts.insert(0, f"DROP INDEX IF EXISTS {index_name}")

    if not up_stmts and not down_stmts:
        print("-- No changes detected")
        return

    # 6. Generate Goose Migration Output
    print("-- +goose Up")
    print("-- +goose StatementBegin")
    for stmt in up_stmts:
        print(f"{stmt};")
    print("-- +goose StatementEnd")

    print("\n-- +goose Down")
    print("-- +goose StatementBegin")
    for stmt in down_stmts:
        print(f"{stmt};")
    print("-- +goose StatementEnd")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: uv run main.py <old.sql> <new.sql> [dialect]")
        sys.exit(1)

    old_file = sys.argv[1]
    new_file = sys.argv[2]
    db_dialect = sys.argv[3] if len(sys.argv) > 3 else "sqlite"

    generate_diff(old_file, new_file, db_dialect)
