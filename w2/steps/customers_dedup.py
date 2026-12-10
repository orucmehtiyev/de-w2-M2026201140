"""Addım C1 — dublikat müştəri sətirlərinin silinməsi."""

from __future__ import annotations

import pandas as pd

from w2.cleaning import log_row


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    before = len(df)
    duplicated = int(df.duplicated(subset=["customer_id"]).sum())
    out = df.drop_duplicates(subset=["customer_id"], keep="first").reset_index(drop=True)
    log.append(
        log_row(
            "Müştəri: dublikat customer_id sətirlərinin silinməsi",
            before,
            len(out),
            duplicated,
            "1% ehtimalla eyni müştəri sətri iki dəfə yazılıb; hər customer_id bir sətir olmalıdır",
        )
    )
    return out
