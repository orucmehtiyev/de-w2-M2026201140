"""Tapşırıq 2 (1/2) — müştəri cədvəlinin təmizlənməsi.

Addımlar ayrı modullardadır (hər biri ayrı commit):
    C1 customers_dedup  — dublikat customer_id
    C2 customers_city   — 11 şəhər yazılışı → 4 kanonik ad
    C3 customers_phone  — 3 telefon formatı → +994XXXXXXXXX
    C4 customers_email  — boş e-poçt bayrağı + format yoxlaması
"""

from __future__ import annotations

import pandas as pd

from w2.config import CANONICAL_CITIES, CUSTOMERS_CLEAN, PHONE_PREFIX, RAW_CUSTOMERS, ensure_dirs
from w2.steps import customers_city, customers_dedup, customers_email, customers_phone

STEPS = (customers_dedup, customers_city, customers_phone, customers_email)


def clean_customers() -> tuple[pd.DataFrame, list[dict[str, object]]]:
    ensure_dirs()
    df = pd.read_json(RAW_CUSTOMERS, lines=True)
    log: list[dict[str, object]] = []

    for step in STEPS:
        df = step.apply(df, log)

    assert set(df["city"]) <= set(CANONICAL_CITIES), "kanonik olmayan şəhər qaldı"
    assert df["customer_id"].is_unique, "customer_id unikal deyil"
    assert df["phone"].str.startswith(PHONE_PREFIX).all(), "telefon formatı səhvdir"

    df.to_parquet(CUSTOMERS_CLEAN, index=False)

    print(f"Müştəri: {len(pd.read_json(RAW_CUSTOMERS, lines=True))} → {len(df)} sətir")
    print(f"Düzəlişlər: {[row['təsir_edən_sətir'] for row in log]}")
    print(df["city"].value_counts().to_string())
    print(f"→ {CUSTOMERS_CLEAN}")
    return df, log


if __name__ == "__main__":
    clean_customers()
