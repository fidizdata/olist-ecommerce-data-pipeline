"""Validate, read and convert the original CSV records."""

import csv
from collections.abc import Iterator
from datetime import date, datetime
from decimal import Decimal
from itertools import batched
from pathlib import Path

from .catalog import TABLES, csv_filename

type FieldValue = str | int | bool | Decimal | date | datetime | None


def validate_inputs(data_dir: Path) -> None:
    """Report all missing files and mismatched headers before connecting."""
    problems = []
    for table, columns in TABLES.items():
        path = data_dir / csv_filename(table)
        try:
            with path.open(encoding="utf-8-sig", newline="") as source:
                header = next(csv.reader(source, strict=True), [])
        except (OSError, UnicodeError, csv.Error) as error:
            problems.append(f"{path}: {error}")
            continue
        if header != list(columns):
            problems.append(f"{path}: expected columns {list(columns)}, found {header}")

    if problems:
        raise ValueError("Invalid CSV inputs:\n" + "\n".join(problems))


def read_csv_chunks(path: Path, chunk_size: int = 50_000) -> Iterator[tuple[list[str], ...]]:
    """Read bounded batches of logical records and preserve original field text."""
    with path.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.reader(source, strict=True)
        try:
            next(reader)
            yield from batched(reader, chunk_size)
        except (StopIteration, UnicodeError, csv.Error) as error:
            raise ValueError(f"{path}, physical line {reader.line_num}: {error}") from error


def convert_value(value: str, kind: str) -> FieldValue:
    """Convert a single field while preserving nonempty source text."""
    if not value.strip():
        return None
    if kind == "integer":
        return int(value)
    if kind in {"numeric", "decimal_integer"}:
        number = Decimal(value)
        if not number.is_finite():
            raise ValueError("expected a finite number")
        if kind == "numeric":
            return number
        if number != number.to_integral_value():
            raise ValueError("expected a whole number")
        return int(number)
    if kind == "boolean":
        return {"true": True, "false": False}[value.lower()]
    if kind == "timestamp":
        stamp = datetime.fromisoformat(value)
        if stamp.tzinfo is not None:
            raise ValueError("expected a timestamp without time zone")
        return stamp
    if kind == "date":
        return date.fromisoformat(value)
    return value


def clean_chunk(
    rows: tuple[list[str], ...],
    columns: dict[str, str],
    path: Path,
    offset: int,
) -> Iterator[list[FieldValue]]:
    """Convert each record, reporting CSV record and column on failure."""
    for record, row in enumerate(rows, start=offset + 1):
        if len(row) != len(columns):
            raise ValueError(f"{path}, record {record}: expected {len(columns)} fields, found {len(row)}")
        values = []
        for (column, kind), value in zip(columns.items(), row):
            try:
                values.append(convert_value(value, kind))
            except (ArithmeticError, KeyError, ValueError) as error:
                raise ValueError(
                    f"{path}, record {record}, column {column}: invalid {kind} value {value!r}"
                ) from error
        yield values
