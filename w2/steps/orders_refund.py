"""Addım O4 — mənfi məbləğlərin refund kimi işarələnməsi (sətir saxlanılır)."""

from __future__ import annotations

import pandas as pd

from w2.cleaning import log_row


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    df["is_refund"] = df["amount"] < 0
    refunds = int(df["is_refund"].sum())
    log.append(
        log_row(
            "Sifariş: mənfi məbləğlərin refund kimi işarələnməsi",
            len(df),
            len(df),
            refunds,
            "mənfi məbləğ nasazlıq deyil, qaytarma əməliyyatıdır; silinsə qaytarma statistikası itər",
        )
    )
    return df
