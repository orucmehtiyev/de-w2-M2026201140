"""Addım O3 — məbləği 'N/A' olan sətirlərin silinməsi.

Məbləğ gəlir hesablamasının əsasıdır; orta/median ilə doldurma paylanmanı əyir
və tamamlanmış sifarişlərin gəlirini süni şəkildə dəyişir.
"""

from __future__ import annotations

import pandas as pd

from w2.cleaning import log_row


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    df["amount"] = pd.to_numeric(df["amount"], errors="coerce")
    na_amount = int(df["amount"].isna().sum())
    before = len(df)
    out = df.loc[df["amount"].notna()].reset_index(drop=True)
    log.append(
        log_row(
            "Sifariş: məbləği 'N/A' olan sətirlərin silinməsi",
            before,
            len(out),
            na_amount,
            "məbləğ gəlir hesablamasının əsasıdır; orta ilə doldurma paylanmanı əyir, ona görə sətir çıxarılır",
        )
    )
    return out
