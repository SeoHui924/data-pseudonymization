"""Pseudonymize synthetic tabular records with an explicit output schema."""

import re
from collections.abc import Iterable, Iterator
from datetime import date, timedelta


def normalize(value: object) -> str | None:
    """Accept 1–9 ASCII digits and keep leading zeroes."""
    text = str(value).strip()
    return text.zfill(9) if re.fullmatch(r"[0-9]{1,9}", text) else None


def mapping(pairs: Iterable[tuple]) -> dict[str, str]:
    """Enforce a one-to-one alias mapping before emitting rows."""
    forward, reverse = {}, {}
    for raw, alias in pairs:
        key = normalize(raw)
        if (
            not key
            or not isinstance(alias, str)
            or not re.fullmatch(r"STUDY-[0-9]{4}", alias)
        ):
            raise ValueError("invalid mapping")
        if forward.get(key, alias) != alias or reverse.get(alias, key) != key:
            raise ValueError("conflicting mapping")
        forward[key], reverse[alias] = alias, key
    if not forward:
        raise ValueError("empty mapping")
    return forward


def transform(
    rows: Iterable[dict], pairs: Iterable[tuple], shift_days: int = 0
) -> Iterator[dict]:
    """Yield only the four approved fields, even if validation fails."""
    if type(shift_days) is not int:
        raise ValueError("shift_days must be an integer")
    lookup = mapping(pairs)
    for index, row in enumerate(rows, 1):
        key = normalize(row.get("id"))
        alias = lookup.get(key)
        status = "mapped" if alias else ("unmapped" if key else "invalid")
        # Unmatched records retain only ordinal and status.
        day = None
        if alias:
            try:
                day = date.fromisoformat(row.get("date")) + timedelta(days=shift_days)
            except (TypeError, ValueError, OverflowError):
                alias, status = None, "invalid_date"
        yield {
            "row": index,
            "alias": alias,
            "date": day.isoformat() if day else None,
            "status": status,
        }
