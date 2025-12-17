"""Migration file formatting module."""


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
