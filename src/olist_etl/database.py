"""Load the CSVs with PostgreSQL COPY and reconcile the destination counts."""

import csv
import io
import json
from pathlib import Path

from pandas import DataFrame
from psycopg import Cursor, sql

from .catalog import TABLES
from .cleaning import clean_chunk, read_csv_chunks

type Counts = dict[str, tuple[int, int]]


def prepare_schema(cursor: Cursor, schema_path: Path) -> None:
    """Serialize pipeline runs and refresh only the managed raw tables."""
    cursor.execute("SELECT pg_advisory_xact_lock(hashtext('olist-etl:raw'))")
    cursor.execute(schema_path.read_text(encoding="utf-8"))
    tables = sql.SQL(", ").join(sql.Identifier("raw", table) for table in TABLES)
    cursor.execute(sql.SQL("TRUNCATE {}").format(tables))


def load_table(cursor: Cursor, table: str, path: Path) -> tuple[int, int]:
    """Copy bounded buffers and remove exact duplicates across the entire CSV."""
    columns = TABLES[table]
    names = sql.SQL(", ").join(map(sql.Identifier, columns))
    target = sql.Identifier("raw", table)
    cursor.execute(
        sql.SQL(
            'CREATE TEMP TABLE olist_stage ON COMMIT DROP AS '
            'SELECT {}, NULL::text COLLATE "C" AS source_record FROM {} WITH NO DATA'
        ).format(names, target)
    )
    copy_command = sql.SQL(
        "COPY pg_temp.olist_stage ({}, source_record) FROM STDIN WITH (FORMAT CSV)"
    ).format(names)

    original = 0
    with cursor.copy(copy_command) as copy:
        for rows in read_csv_chunks(path):
            with io.StringIO(newline="") as buffer:
                writer = csv.writer(buffer, quoting=csv.QUOTE_NOTNULL)
                cleaned = clean_chunk(rows, columns, path, original)
                for source, values in zip(rows, cleaned, strict=True):
                    # Preserve original field equality even if conversion makes two rows equal.
                    writer.writerow([*values, json.dumps(source, ensure_ascii=False)])
                copy.write(buffer.getvalue())
            original += len(rows)

    cursor.execute("SELECT count(DISTINCT source_record) FROM pg_temp.olist_stage")
    (expected,) = cursor.fetchone()
    cursor.execute(
        sql.SQL(
            "INSERT INTO {} ({}) "
            "SELECT DISTINCT ON (source_record) {} FROM pg_temp.olist_stage "
            "ORDER BY source_record"
        ).format(target, names, names)
    )
    cursor.execute("DROP TABLE pg_temp.olist_stage")
    return original, expected


def validate_counts(cursor: Cursor, counts: Counts) -> None:
    """Display and verify source counts, removed duplicates and destination counts."""
    records = []
    for table, (original, expected) in counts.items():
        cursor.execute(sql.SQL("SELECT count(*) FROM {}").format(sql.Identifier("raw", table)))
        (loaded,) = cursor.fetchone()
        records.append((table, original, original - expected, expected, loaded, loaded - expected))

    summary = DataFrame(
        records, columns=["table", "csv_rows", "duplicates", "expected", "loaded", "difference"]
    )
    print(summary.to_string(index=False), flush=True)
    if (summary["difference"] != 0).any():
        raise ValueError("PostgreSQL row counts differ from the deduplicated CSV counts")
