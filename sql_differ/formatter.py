"""Migration file formatting module."""

import time
from pathlib import Path


def format_goose_migration(up_stmts, down_stmts):
    """Format migration statements as a Goose-compatible migration file.

    Args:
        up_stmts: List of SQL statements for the up migration
        down_stmts: List of SQL statements for the down migration

    Returns:
        Formatted migration file content as string
    """
    if not up_stmts and not down_stmts:
        return "-- No changes detected\n"

    lines = []

    # Up migration
    lines.append("-- +goose Up")
    lines.append("-- +goose StatementBegin")
    for stmt in up_stmts:
        lines.append(f"{stmt};")
    lines.append("-- +goose StatementEnd")

    # Down migration
    lines.append("")
    lines.append("-- +goose Down")
    lines.append("-- +goose StatementBegin")
    for stmt in down_stmts:
        lines.append(f"{stmt};")
    lines.append("-- +goose StatementEnd")

    return "\n".join(lines) + "\n"


def format_plain_sql_migration(up_stmts, down_stmts):
    """Format migration statements as plain SQL with comments.

    Args:
        up_stmts: List of SQL statements for the up migration
        down_stmts: List of SQL statements for the down migration

    Returns:
        Formatted migration file content as string
    """
    if not up_stmts and not down_stmts:
        return "-- No changes detected\n"

    lines = []

    # Up migration
    lines.append("-- === UP ===")
    for stmt in up_stmts:
        lines.append(f"{stmt};")

    # Down migration
    lines.append("")
    lines.append("-- === DOWN ===")
    for stmt in down_stmts:
        lines.append(f"{stmt};")

    return "\n".join(lines) + "\n"


def format_flyway_migration(up_stmts, down_stmts):
    """Format migration statements as Flyway-compatible migration file.

    Flyway uses naming convention: V<version>__<description>.sql for up
    and U<version>__<description>.sql for down (undo migrations)

    Args:
        up_stmts: List of SQL statements for the up migration
        down_stmts: List of SQL statements for the down migration

    Returns:
        Formatted migration file content as string
    """
    if not up_stmts and not down_stmts:
        return "-- No changes detected\n"

    lines = []

    # Flyway only uses the provided content
    for stmt in up_stmts:
        lines.append(f"{stmt};")

    return "\n".join(lines) + "\n"


def get_next_migration_number(migrations_dir):
    """Auto-detect the next migration number from directory.

    Args:
        migrations_dir: Path to migrations directory

    Returns:
        Next migration number (int)
    """
    migrations_dir = Path(migrations_dir)
    if not migrations_dir.exists():
        return 1

    max_num = 0
    for file in migrations_dir.glob("*.sql"):
        filename = file.name
        # Handle Flyway format (V001_name.sql)
        if filename.startswith("V"):
            filename = filename[1:]  # Remove V prefix

        # Extract leading number from filename
        parts = filename.split("_")
        if parts[0].isdigit():
            num = int(parts[0])
            max_num = max(max_num, num)

    return max_num + 1


def get_migration_filename(name, migration_type, prefix_type, migrations_dir=None):
    """Generate migration filename based on naming convention.

    Args:
        name: Migration name/description
        migration_type: Type of migration (goose, flyway, plain)
        prefix_type: Prefix type (none, numbering, timestamp)
        migrations_dir: Path to migrations directory (for numbering)

    Returns:
        Migration filename (without directory)
    """
    # Generate prefix
    prefix = ""
    if prefix_type == "timestamp":
        prefix = f"{int(time.time())}_"
    elif prefix_type == "numbering":
        if migrations_dir:
            next_num = get_next_migration_number(migrations_dir)
        else:
            next_num = 1
        prefix = f"{next_num:03d}_"

    # Clean name - replace spaces and special chars with underscores
    clean_name = "".join(c if c.isalnum() else "_" for c in name.lower())
    clean_name = "_".join(filter(None, clean_name.split("_")))

    # Extension and filename variations
    if migration_type == "flyway":
        return f"V{prefix}{clean_name}.sql"
    else:  # goose, plain
        return f"{prefix}{clean_name}.sql"


FORMATTERS = {
    "goose": format_goose_migration,
    "plain": format_plain_sql_migration,
    "flyway": format_flyway_migration,
}


def format_migration(up_stmts, down_stmts, migration_type="goose"):
    """Format migration with specified type.

    Args:
        up_stmts: List of SQL statements for up migration
        down_stmts: List of SQL statements for down migration
        migration_type: Type of migration (goose, plain, flyway)

    Returns:
        Formatted migration content

    Raises:
        ValueError: If migration_type is not supported
    """
    if migration_type not in FORMATTERS:
        raise ValueError(
            f"Unknown migration type: {migration_type}. "
            f"Supported types: {', '.join(FORMATTERS.keys())}"
        )

    return FORMATTERS[migration_type](up_stmts, down_stmts)
