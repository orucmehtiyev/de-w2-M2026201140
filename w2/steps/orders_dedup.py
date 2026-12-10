"""Addım O1 — tam dublikat sifariş sətirlərinin silinməsi."""

from __future__ import annotations

import pandas as pd

from w2.cleaning import log_row


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    before = len(df)
    duplicated = int(df.duplicated().sum())
    out = df.drop_duplicates(keep="first").reset_index(drop=True)
    log.append(
        log_row(
            "Sifariş: tam dublikat sətirlərin silinməsi",
            before,
            len(out),
            duplicated,
            "0.6% ehtimalla eyni sifariş iki dəfə yazılıb; order_id təkrarı gəliri şişirdir",
        )
    )
    return out
