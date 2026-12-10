"""Addım O5 — ×500 ekstremal məbləğlərin işarələnməsi (sətir saxlanılır).

Generatorun lognormal(3.5, 0.8) paylanmasında real maksimum ~500 AZN-dir;
1000-dən böyük dəyərlər data daxiletmə xətasıdır. Sətir silinmir (audit üçün
qalır), lakin gəlir aqreqasiyalarına daxil edilmir.
"""

from __future__ import annotations

import pandas as pd

from w2.cleaning import log_row
from w2.config import EXTREME_AMOUNT


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    df["is_extreme_amount"] = df["amount"] > EXTREME_AMOUNT
    extreme = int(df["is_extreme_amount"].sum())
    log.append(
        log_row(
            "Sifariş: ekstremal (×500) məbləğlərin işarələnməsi",
            len(df),
            len(df),
            extreme,
            f"real paylanmanın maksimumu ~500 AZN-dir; {EXTREME_AMOUNT:g}-dən böyük dəyərlər data daxiletmə xətasıdır, gəlirə daxil edilmir",
        )
    )
    return df
