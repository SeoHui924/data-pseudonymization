"""Pseudonymize synthetic tabular records with an explicit output schema."""
from datetime import date, timedelta
import re


def normalize(value):
    text = str(value).strip()
    return text.zfill(9) if re.fullmatch(r"[0-9]{1,9}", text) else None


def mapping(pairs):
    forward, reverse = {}, {}
    for raw, alias in pairs:
        key = normalize(raw)
        if not key or not re.fullmatch(r"STUDY-[0-9]{4}", alias):
            raise ValueError("invalid mapping")
        if forward.get(key, alias) != alias or reverse.get(alias, key) != key:
            raise ValueError("conflicting mapping")
        forward[key], reverse[alias] = alias, key
    return forward


def transform(rows, pairs, shift_days=0):
    lookup = mapping(pairs)
    for index, row in enumerate(rows, 1):
        key = normalize(row["id"])
        alias = lookup.get(key)
        status = "mapped" if alias else ("unmapped" if key else "invalid")
        # Unmatched records retain only ordinal and status.
        day = date.fromisoformat(row["date"]) + timedelta(days=shift_days) if alias else None
        yield dict(row=index, alias=alias, date=day.isoformat() if day else None,
                   status=status)
