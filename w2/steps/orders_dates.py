"""Addım O6 — tarixlərin tarix tipinə çevrilməsi və gələcək tarixlərin NaT edilməsi.

Dataset 2026-cı il üçündür; 15.03.2027 kimi tarixlər gələcək/xəta sayılır.
Sətir silinmir, yalnız ay üzrə analizdən çıxarılır (order_date = NaT).
"""

from __future__ import annotations

import pandas as pd

from w2.cleaning import log_row
from w2.config import AS_OF


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    parsed = pd.to_datetime(df["order_date"], format="%d.%m.%Y", errors="coerce")
    future = parsed > pd.Timestamp(AS_OF)
    df["is_future_date"] = future | parsed.isna()
    df["order_date"] = parsed.mask(future)
    df["order_month"] = df["order_date"].dt.strftime("%Y-%m")
    log.append(
        log_row(
            "Sifariş: tarixlərin tarix tipinə çevrilməsi və gələcək tarixlərin NaT edilməsi",
            len(df),
            len(df),
            int(df["is_future_date"].sum()),
            f"2027-ci il tarixləri datasetin 2026 arayış tarixindən ({AS_OF}) sonradır; sətir silinmir, ay üzrə analizdən çıxır",
        )
    )
    return df
