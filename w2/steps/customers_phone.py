"""Addım C3 — telefon nömrələrinin vahid formata salınması."""

from __future__ import annotations

import re

import pandas as pd

from w2.cleaning import log_row
from w2.config import PHONE_PREFIX


def normalize_phone(value: object) -> str | None:
    """'+994 50 1234567', '050-1234567', '(055) 1234567' → '+994XXXXXXXXX'."""
    digits = re.sub(r"\D", "", str(value))
    last9 = digits[-9:]
    if len(last9) != 9:
        return None
    return PHONE_PREFIX + last9


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    original = df["phone"].copy()
    df["phone"] = df["phone"].map(normalize_phone)
    changed = int((df["phone"] != original).sum())
    log.append(
        log_row(
            "Müştəri: telefon formatının vahidləşdirilməsi",
            len(df),
            len(df),
            changed,
            "+994 50 / 050- / (055) formatları '+994XXXXXXXXX' formasına salındı",
        )
    )
    return df
