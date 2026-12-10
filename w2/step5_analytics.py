"""Tapşırıq 4 — analitik cədvəllər (pandas).

(a) Şəhər × ay gəlir pivotu — yalnız tamamlanmış, müsbət, ekstremal olmayan,
    tarixi qüvvədə olan və müştərisi tapılan sifarişlər.
(b) Hər müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianası.
(c) Gəlirin ən çox olduğu ay və şəhər.
"""

from __future__ import annotations

import json

import pandas as pd

from w2.config import ARTIFACTS, MERGED, ORDERS_CLEAN, RAW_ORDERS, ensure_dirs


def revenue_orders(df: pd.DataFrame) -> pd.DataFrame:
    """Gəlir hesablanan sifarişlərin filtrli alt çoxluğu."""
    mask = (
        df["status"].eq("completed")
        & df["amount"].gt(0)
        & df["is_extreme_amount"].eq(False)
        & df["order_date"].notna()
        & df["customer_matched"].eq(True)
    )
    return df.loc[mask]


def city_month_pivot(revenue: pd.DataFrame) -> pd.DataFrame:
    """Şəhər sətirlər × ay sütunları üzrə cəm gəlir."""
    pivot = revenue.pivot_table(
        index="city",
        columns="order_month",
        values="amount",
        aggfunc="sum",
        fill_value=0.0,
    )
    pivot = pivot.reindex(sorted(pivot.columns), axis=1).round(2)
    return pivot


def median_days_first_second(order_df: pd.DataFrame) -> float:
    """Müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianası."""
    valid = order_df.loc[order_df["order_date"].notna(), ["customer_id", "order_date", "order_id"]]
    valid = valid.sort_values(["customer_id", "order_date", "order_id"])
    gaps = valid.groupby("customer_id", sort=False)["order_date"].diff().dt.days
    first_gap = (
        valid.assign(gap_days=gaps)
        .dropna(subset=["gap_days"])
        .drop_duplicates("customer_id", keep="first")
    )
    return float(first_gap["gap_days"].median())


def run_analytics(merged: pd.DataFrame | None = None) -> dict[str, object]:
    ensure_dirs()
    if merged is None:
        merged = pd.read_parquet(MERGED)

    revenue = revenue_orders(merged)
    pivot = city_month_pivot(revenue)
    pivot.to_csv(ARTIFACTS / "city_month_revenue.csv", encoding="utf-8")

    median_days = median_days_first_second(merged)

    stacked = pivot.stack()
    top_city, top_month = stacked.idxmax()
    top_value = float(stacked.max())
    month_totals = pivot.sum(axis=0).sort_values(ascending=False)
    city_totals = pivot.sum(axis=1).sort_values(ascending=False)

    metrics: dict[str, object] = {
        "start_order_rows": int(len(pd.read_csv(RAW_ORDERS, usecols=["order_id"]))),
        "clean_order_rows": int(len(pd.read_parquet(ORDERS_CLEAN))),
        "merged_rows": int(len(merged)),
        "unmatched_orders": int((~merged["customer_matched"]).sum()),
        "revenue_orders": int(len(revenue)),
        "revenue_total": round(float(revenue["amount"].sum()), 2),
        "median_days_first_second": median_days,
        "top_city": str(top_city),
        "top_month": str(top_month),
        "top_cell_revenue": round(top_value, 2),
        "top_month_total": round(float(month_totals.iloc[0]), 2),
        "top_month_name": str(month_totals.index[0]),
        "top_city_total": round(float(city_totals.iloc[0]), 2),
        "top_city_name": str(city_totals.index[0]),
    }
    (ARTIFACTS / "metrics.json").write_text(
        json.dumps(metrics, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    pd.set_option("display.width", 160)
    print("(a) Şəhər × ay gəlir pivotu (AZN):")
    print(pivot.to_string())
    print(f"\n(b) 1-ci və 2-ci sifariş arasındakı günlərin medianası: {median_days:g}")
    print(f"(c) Ən gəlirli ay: {metrics['top_month_name']} ({metrics['top_month_total']:.2f} AZN)")
    print(f"    Ən gəlirli şəhər: {metrics['top_city_name']} ({metrics['top_city_total']:.2f} AZN)")
    print(f"    Ən gəlirli hüceyrə: {metrics['top_city']} / {metrics['top_month']} = {top_value:.2f} AZN")
    print(f"Gəlirə daxil edilən sifariş: {len(revenue)}, cəm: {metrics['revenue_total']} AZN")

    return metrics


if __name__ == "__main__":
    run_analytics()
