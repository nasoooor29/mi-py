import sqlglot
from sqlglot import exp, parse
import sys
import os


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

    # 3. Extract CREATE TABLE and CREATE INDEX statements
    old_statements = {stmt: stmt for stmt in old_exprs}
    new_statements = {stmt: stmt for stmt in new_exprs}

    # Find differences by comparing SQL strings
    old_sql_strs = {stmt.sql(dialect=dialect) for stmt in old_exprs}
    new_sql_strs = {stmt.sql(dialect=dialect) for stmt in new_exprs}

    # Statements that exist in new but not in old (additions)
    added_strs = new_sql_strs - old_sql_strs
    # Statements that exist in old but not in new (removals)
    removed_strs = old_sql_strs - new_sql_strs

    if not added_strs and not removed_strs:
        print("-- No changes detected")
        return

    # 4. Generate Goose Migration Output
    print("-- +goose Up")
    print("-- +goose StatementBegin")
    for stmt_str in added_strs:
        print(f"{stmt_str};")
    for stmt_str in removed_strs:
        # For removals in the UP migration, we drop the table/index
        # Extract the object name
        stmt = next(s for s in old_exprs if s.sql(dialect=dialect) == stmt_str)
        if isinstance(stmt, exp.Create):
            if isinstance(stmt.this, exp.Table):
                table_name = stmt.this.name
                print(f"DROP TABLE IF EXISTS {table_name};")
            elif isinstance(stmt.this, exp.Index):
                index_name = stmt.this.name
                print(f"DROP INDEX IF EXISTS {index_name};")
    print("-- +goose StatementEnd")

    print("\n-- +goose Down")
    print("-- +goose StatementBegin")
    # For 'Down', reverse the logic
    for stmt_str in removed_strs:
        print(f"{stmt_str};")
    for stmt_str in added_strs:
        # For additions in the DOWN migration, we drop them
        stmt = next(s for s in new_exprs if s.sql(dialect=dialect) == stmt_str)
        if isinstance(stmt, exp.Create):
            if isinstance(stmt.this, exp.Table):
                table_name = stmt.this.name
                print(f"DROP TABLE IF EXISTS {table_name};")
            elif isinstance(stmt.this, exp.Index):
                index_name = stmt.this.name
                print(f"DROP INDEX IF EXISTS {index_name};")
    print("-- +goose StatementEnd")


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print("Usage: uv run main.py <old.sql> <new.sql> [dialect]")
        sys.exit(1)

    old_file = sys.argv[1]
    new_file = sys.argv[2]
    db_dialect = sys.argv[3] if len(sys.argv) > 3 else "sqlite"

    generate_diff(old_file, new_file, db_dialect)
