"""Synthetic local files only. Never export an identifier crosswalk."""

import csv
from datetime import date
from pathlib import Path
from random import SystemRandom

from openpyxl import Workbook, load_workbook

from transform import normalize, transform


def records(path: Path, encoding="utf-8-sig", header=1):
    """Read id/date columns from the first worksheet or CSV."""
    if header < 1:
        raise ValueError("Invalid header")
    if path.suffix.lower() == ".csv":
        with path.open(encoding=encoding, newline="") as stream:
            for _ in range(header - 1):
                next(stream, None)
            reader = csv.DictReader(stream, strict=True)
            columns = reader.fieldnames or []
            if any(columns.count(k) != 1 for k in ("id", "date")):
                raise ValueError("Expected id and date")
            yield from reader
    elif path.suffix.lower() == ".xlsx":
        book = load_workbook(path, read_only=True)
        try:
            rows = book.worksheets[0].iter_rows(min_row=header, values_only=True)
            columns = next(rows, ())
            if any(columns.count(k) != 1 for k in ("id", "date")):
                raise ValueError("Expected id and date")
            for values in rows:
                row = dict(zip(columns, values))
                if isinstance(row["date"], date):
                    row["date"] = row["date"].isoformat()[:10]
                yield row
        finally:
            book.close()
    else:
        raise ValueError("Use CSV or XLSX")


def generate(rows: list) -> list:
    """Assign shuffled per-run aliases to distinct valid synthetic IDs."""
    keys = sorted({key for row in rows if (key := normalize(row.get("id")))})
    if not keys or len(keys) > 9999:
        raise ValueError("Expected 1 to 9999 distinct IDs")
    SystemRandom().shuffle(keys)
    return [(key, f"STUDY-{i:04d}") for i, key in enumerate(keys, 1)]


def export(
    source: Path, dest: Path, pairs=None, header=1, encoding="utf-8-sig", shift_days=0
):
    """Write only the approved output columns. Reuse supplied pairs across runs."""
    rows = list(records(source, encoding, header))
    result = list(
        transform(rows, generate(rows) if pairs is None else pairs, shift_days)
    )
    fields = ["row", "alias", "date", "status"]
    if dest.suffix.lower() == ".csv":
        with dest.open("x", encoding="utf-8-sig", newline="") as out:
            writer = csv.DictWriter(out, fieldnames=fields)
            writer.writeheader()
            writer.writerows(result)
    elif dest.suffix.lower() == ".xlsx":
        book = Workbook()
        book.active.append(fields)
        for row in result:
            book.active.append([row[k] for k in fields])
        with dest.open("xb") as out:
            book.save(out)
        book.close()
    else:
        raise ValueError("Use CSV or XLSX")
    return len(result)
