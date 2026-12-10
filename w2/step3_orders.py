"""Tapşırıq 2 (2/2) — sifariş cədvəlinin təmizlənməsi.

Addımlar ayrı modullardadır (hər biri ayrı commit):
    O1 orders_dedup    — tam dublikat sətirlər
    O2 orders_status   — 'Completed' → 'completed'
    O3 orders_amount   — 'N/A' məbləğli sətirlər silinir
    O4 orders_refund   — mənfi məbləğlər refund kimi saxlanılır
    O5 orders_extreme  — ×500 məbləğlər işarələnir, gəlirə daxil edilmir
    O6 orders_dates    — 2027 gələcək tarixlər NaT edilir
"""

from __future__ import annotations

import pandas as pd

from w2.config import ORDERS_CLEAN, RAW_ORDERS, VALID_STATUSES, ensure_dirs
from w2.steps import (
    orders_amount,
    orders_dates,
    orders_dedup,
    orders_extreme,
    orders_refund,
    orders_status,
)

STEPS = (
    orders_dedup,
    orders_status,
    orders_amount,
    orders_refund,
    orders_extreme,
    orders_dates,
)


def clean_orders() -> tuple[pd.DataFrame, list[dict[str, object]]]:
    ensure_dirs()
    df = pd.read_csv(RAW_ORDERS, dtype={"amount": "string"})
    total_rows = len(df)
    log: list[dict[str, object]] = []

    for step in STEPS:
        df = step.apply(df, log)

    assert df["order_id"].is_unique, "order_id unikal deyil"
    assert df["amount"].notna().all(), "məbləğdə boşluq qaldı"
    assert df["status"].isin(VALID_STATUSES).all(), "status düzgün deyil"

    df.to_parquet(ORDERS_CLEAN, index=False)

    print(f"Sifariş: {total_rows} → {len(df)} sətir")
    print(f"Refund: {int(df['is_refund'].sum())}, ekstremal: {int(df['is_extreme_amount'].sum())}")
    print(f"→ {ORDERS_CLEAN}")
    return df, log


if __name__ == "__main__":
    clean_orders()
