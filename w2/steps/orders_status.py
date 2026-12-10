"""Addım O2 — status dəyərlərinin unifikasiyası ('Completed' → 'completed')."""

from __future__ import annotations

import pandas as pd

from w2.cleaning import log_row
from w2.config import VALID_STATUSES


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    original = df["status"].copy()
    df["status"] = df["status"].str.strip().str.lower()
    changed = int((df["status"] != original).sum())
    unexpected = set(df["status"]) - VALID_STATUSES
    assert not unexpected, f"gözlənilməyən status: {unexpected}"
    log.append(
        log_row(
            "Sifariş: status dəyərlərinin unifikasiyası",
            len(df),
            len(df),
            changed,
            "'Completed' və 'completed' eyni statusdur; kiçik hərfə salınmasa qruplamada 2 ayrı kateqoriya olur",
        )
    )
    return df
