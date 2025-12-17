"""Command-line interface for SQL Differ."""

import sys
from pathlib import Path

import click

from .diff import generate_diff
from .formatter import (
    format_migration,
    get_migration_filename,
    FORMATTERS,
)
from .schema import export_schema_to_file, get_temp_schema_file


@click.group()
@click.version_option()
def cli():
    """SQL Differ - Generate database migrations by comparing schemas."""
    pass


@cli.command()
@click.argument("db_path", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path(), default="schema.sql")
def generate(db_path, output_path):
    """Export database schema to a SQL file.

    \b
    DB_PATH: Path to SQLite database file
    OUTPUT_PATH: Where to save the schema (default: schema.sql)
    """
    try:
        output_file = export_schema_to_file(db_path, output_path)
        click.echo(f"✓ Schema exported to: {output_file}")
    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


@cli.command()
@click.argument("db_path", type=click.Path(exists=True))
@click.argument("new_schema", type=click.Path(exists=True))
@click.argument("output_path", type=click.Path())
@click.option(
    "--type",
    type=click.Choice(list(FORMATTERS.keys())),
    default="goose",
    help="Migration type (default: goose)",
)
@click.option(
    "--prefix",
    type=click.Choice(["none", "numbering", "timestamp"]),
    default="none",
    help="Filename prefix type (default: none)",
)
@click.option(
    "--name",
    default="schema_changes",
    help="Migration name/description (default: schema_changes)",
)
def migrate(db_path, new_schema, output_path, type, prefix, name):
    """Generate migration from database and new schema.

    \b
    DB_PATH: Path to SQLite database file (current state)
    NEW_SCHEMA: Path to desired schema SQL file
    OUTPUT_PATH: Where to save the migration file

    \b
    Examples:
      sql-differ migrate db.db schema.sql migration.sql
      sql-differ migrate db.db schema.sql migration.sql --type goose --prefix numbering --name add_users
      sql-differ migrate db.db schema.sql migration.sql --type flyway --prefix timestamp
    """
    try:
        # Get current schema from database
        old_schema_path = get_temp_schema_file(db_path)

        # Generate diff
        up_stmts, down_stmts = generate_diff(
            str(old_schema_path), new_schema, dialect="sqlite"
        )

        # Format as migration
        migration_content = format_migration(up_stmts, down_stmts, migration_type=type)

        # Determine output filename if needed
        output_file = Path(output_path)

        # Check if output_path is a directory or should be treated as one
        is_directory = output_file.is_dir() or output_path.endswith(("/", "\\"))

        if is_directory:
            # If it's a directory, generate filename inside it
            migrations_dir = str(output_file)
            filename = get_migration_filename(name, type, prefix, migrations_dir)
            output_file = output_file / filename
        elif prefix != "none":
            # If prefix is specified but output is a file path, apply naming
            migrations_dir = str(output_file.parent)
            filename = get_migration_filename(name, type, prefix, migrations_dir)
            output_file = output_file.parent / filename

        # Create output directory if needed
        output_file.parent.mkdir(parents=True, exist_ok=True)
        output_file.write_text(migration_content)

        click.echo(f"✓ Migration generated: {output_file}")
        click.echo(f"  Type: {type}, Prefix: {prefix}")
        click.echo("")
        click.echo("Content:")
        click.echo("---")
        click.echo(migration_content.rstrip())
        click.echo("---")

        # Clean up temp file
        old_schema_path.unlink()

    except Exception as e:
        click.echo(f"Error: {e}", err=True)
        sys.exit(1)


def main():
    """Entry point for the CLI."""
    cli()
