"""Database schema export and management module."""

import subprocess
import tempfile
from pathlib import Path


def export_schema_from_db(db_path):
    """Export schema from SQLite database.

    Args:
        db_path: Path to SQLite database file

    Returns:
        Schema SQL as string

    Raises:
        FileNotFoundError: If database file not found
        RuntimeError: If sqlite3 command fails
    """
    db_path = Path(db_path)
    if not db_path.exists():
        raise FileNotFoundError(f"Database file not found: {db_path}")

    try:
        result = subprocess.run(
            ["sqlite3", str(db_path), ".schema"],
            capture_output=True,
            text=True,
            check=True,
        )
        return result.stdout
    except subprocess.CalledProcessError as e:
        raise RuntimeError(f"Failed to export schema from database: {e.stderr}")
    except FileNotFoundError:
        raise RuntimeError("sqlite3 command not found. Please install sqlite3.")


def export_schema_to_file(db_path, output_path):
    """Export database schema to a file.

    Args:
        db_path: Path to SQLite database file
        output_path: Path where to save the schema file

    Returns:
        Path to created schema file
    """
    schema = export_schema_from_db(db_path)
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(schema)
    return output_path


def get_temp_schema_file(db_path):
    """Create a temporary file with the database schema.

    Args:
        db_path: Path to SQLite database file

    Returns:
        Path to temporary schema file
    """
    schema = export_schema_from_db(db_path)
    temp_file = tempfile.NamedTemporaryFile(mode="w", suffix=".sql", delete=False)
    temp_file.write(schema)
    temp_file.close()
    return Path(temp_file.name)
