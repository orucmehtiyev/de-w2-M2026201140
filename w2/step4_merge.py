"""Tapşırıq 3 — sifarişləri müştərilərlə validate + indicator ilə birləşdirmə.

Müştəri cədvəli artıq təmizdir (step2): customer_id unikaldır, şəhərlər kanonikdir.
Birləşdirmədə 30 əlavə customer_id (1..n_cust+30) səbəbindən "itim" sifarişlər var.
Onlar silinmir: sifariş faktı qalır, lakin şəhər üzrə gəlirə aid edilə bilmir.
"""

from __future__ import annotations

import pandas as pd

from w2.cleaning import log_row
from w2.config import CUSTOMERS_CLEAN, MERGED, ORDERS_CLEAN, ensure_dirs


def merge_orders() -> tuple[pd.DataFrame, list[dict[str, object]]]:
    ensure_dirs()
    customers = pd.read_parquet(CUSTOMERS_CLEAN)
    orders = pd.read_parquet(ORDERS_CLEAN)

    merged = orders.merge(
        customers,
        on="customer_id",
        how="left",
        validate="many_to_one",
        indicator=True,
    ).rename(columns={"_merge": "merge_indicator"})
    merged["customer_matched"] = merged["merge_indicator"].eq("both")

    unmatched = int((~merged["customer_matched"]).sum())
    log = [
        log_row(
            "Sifariş ↔ müştəri birləşdirməsi (validate='many_to_one', indicator=True)",
            len(orders),
            len(merged),
            unmatched,
            "sətir sayı dəyişmir; müştərisi tapılmayan sifarişlər işarələnir, şəhər gəlirində iştirak etmir",
        )
    ]

    assert len(merged) == len(orders), "birləşdirmə sətir sayını dəyişdi (many-to-many riski)"
    merged.to_parquet(MERGED, index=False)

    rate = unmatched / len(merged) * 100
    print(f"Birləşdirmə: {len(merged)} sətir, itim müştəri: {unmatched} ({rate:.2f}%)")
    print(merged["merge_indicator"].value_counts().to_string())
    print(f"→ {MERGED}")
    return merged, log


if __name__ == "__main__":
    merge_orders()
