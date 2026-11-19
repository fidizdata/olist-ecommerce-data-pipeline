"""Entry point for a complete, atomic refresh of the Olist raw schema."""

import os
import sys
from pathlib import Path

import psycopg
from dotenv import load_dotenv
from sqlalchemy import URL, create_engine
from sqlalchemy.exc import SQLAlchemyError

from .catalog import TABLES, csv_filename
from .cleaning import validate_inputs
from .database import load_table, prepare_schema, validate_counts


def database_url(root: Path) -> URL:
    """Read the local connection settings, including the required password."""
    load_dotenv(root / ".env")
    password = os.getenv("POSTGRES_PASSWORD")
    if not password:
        raise ValueError("Set POSTGRES_PASSWORD in .env or in the process environment")
    return URL.create(
        "postgresql+psycopg",
        username=os.getenv("POSTGRES_USER") or "olist",
        password=password,
        host=os.getenv("DB_HOST") or "127.0.0.1",
        port=5432,
        database=os.getenv("POSTGRES_DB") or "olist",
    )


def main() -> int:
    """Validate files, load in dependency order and commit after reconciliation."""
    root = Path.cwd()
    data_dir = root / "data" / "raw"
    try:
        validate_inputs(data_dir)
        engine = create_engine(database_url(root))
        try:
            with engine.begin() as connection:
                with connection.connection.driver_connection.cursor() as cursor:
                    prepare_schema(cursor, root / "sql" / "schema.sql")
                    counts = {}
                    for table in TABLES:
                        print(f"Loading raw.{table}", flush=True)
                        counts[table] = load_table(cursor, table, data_dir / csv_filename(table))
                    validate_counts(cursor, counts)
        finally:
            engine.dispose()
    except (OSError, ValueError, psycopg.Error, SQLAlchemyError) as error:
        print(f"Olist load failed: {error}", file=sys.stderr)
        return 1

    print("Olist load committed.", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
