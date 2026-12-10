"""Tapşırıq 5 — eyni təmizləmə + 4(a) pivotunun Polars lazy API ilə icrası.

Nəticə pandas ilə eyni olmalıdır; 3 ölçmənin ortası və `explain(optimized=True)`
çıxışı `artifacts/` altına yazılır.
"""

from __future__ import annotations

import json
import time

import pandas as pd
import polars as pl

from w2.config import (
    ARTIFACTS,
    AS_OF,
    CITY_MAP,
    EXTREME_AMOUNT,
    PHONE_PREFIX,
    RAW_CUSTOMERS,
    RAW_ORDERS,
    ensure_dirs,
)
from w2.steps.customers_city import normalize_city
from w2.steps.customers_phone import normalize_phone
from w2.step5_analytics import city_month_pivot, revenue_orders

RUNS = 3
TOLERANCE = 1e-6


# --------------------------------------------------------------------------- #
# Polars lazy pipeline
# --------------------------------------------------------------------------- #
def customers_lf() -> pl.LazyFrame:
    return (
        pl.scan_ndjson(RAW_CUSTOMERS)
        .unique(subset=["customer_id"], keep="first", maintain_order=True)
        .with_columns(
            pl.col("city")
            .str.strip_chars()
            .str.to_lowercase()
            .replace_strict(CITY_MAP, default=None)
            .alias("city"),
            pl.concat_str(
                [pl.lit(PHONE_PREFIX), pl.col("phone").str.replace_all(r"\D", "").str.slice(-9)],
                separator="",
            ).alias("phone"),
            pl.col("email").is_null().alias("email_missing"),
        )
    )


def merged_lf() -> pl.LazyFrame:
    orders = (
        pl.scan_csv(RAW_ORDERS, schema_overrides={"amount": pl.String})
        .unique(maintain_order=True)
        .with_columns(
            pl.col("status").str.strip_chars().str.to_lowercase(),
            pl.col("amount").cast(pl.Float64, strict=False),
        )
        .drop_nulls("amount")
        .with_columns(
            pl.col("order_date")
            .str.strptime(pl.Date, format="%d.%m.%Y", strict=False)
            .alias("order_date")
        )
        .with_columns(
            (pl.col("order_date").is_null() | (pl.col("order_date") > pl.date(2026, 12, 31))).alias(
                "is_future_date"
            )
        )
        .with_columns(
            pl.when(pl.col("is_future_date"))
            .then(None)
            .otherwise(pl.col("order_date"))
            .alias("order_date")
        )
        .with_columns(
            pl.col("order_date").dt.strftime("%Y-%m").alias("order_month"),
            (pl.col("amount") < 0).alias("is_refund"),
            (pl.col("amount") > EXTREME_AMOUNT).alias("is_extreme_amount"),
        )
    )
    customers = customers_lf().select("customer_id", "city", "phone", "email", "email_missing")
    return orders.join(customers, on="customer_id", how="left").with_columns(
        pl.col("city").is_not_null().alias("customer_matched")
    )


def polars_pipeline() -> tuple[pl.DataFrame, pl.LazyFrame]:
    """Lazy planı qurur, kolleksiya edir və planı da qaytarır.

    Qeyd: Polars 2.x-də `pivot` sütun adlarını əvvəlcədən tələb etdiyi üçün ağır
    hissə (təmizləmə + filtr + qruplaşdırma) lazy qalır, yalnız 48 sətirlik
    nəticənin geniş formaya çevrilməsi eager `pivot` ilə aparılır.
    """
    lf = merged_lf()
    grouped = (
        lf.filter(
            pl.col("status").eq("completed")
            & pl.col("amount").gt(0)
            & ~pl.col("is_extreme_amount")
            & pl.col("order_date").is_not_null()
            & pl.col("customer_matched")
        )
        .group_by(["city", "order_month"])
        .agg(pl.col("amount").sum())
    )
    pivot = grouped.collect().pivot(
        on="order_month", index="city", values="amount", aggregate_function="sum"
    )
    return pivot.fill_null(0.0).sort("city"), lf


# --------------------------------------------------------------------------- #
# Pandas ekvivalenti (müqayisə və ölçmə üçün, fayla yazmadan)
# --------------------------------------------------------------------------- #
def pandas_pipeline() -> pd.DataFrame:
    customers = pd.read_json(RAW_CUSTOMERS, lines=True).drop_duplicates("customer_id")
    customers["city"] = customers["city"].map(normalize_city)
    customers["phone"] = customers["phone"].map(normalize_phone)

    orders = pd.read_csv(RAW_ORDERS, dtype={"amount": "string"}).drop_duplicates()
    orders["status"] = orders["status"].str.strip().str.lower()
    orders["amount"] = pd.to_numeric(orders["amount"], errors="coerce")
    orders = orders.dropna(subset=["amount"])
    dates = pd.to_datetime(orders["order_date"], format="%d.%m.%Y", errors="coerce")
    orders["is_future_date"] = dates.isna() | (dates > pd.Timestamp(AS_OF))
    orders["order_date"] = dates.mask(orders["is_future_date"])
    orders["order_month"] = orders["order_date"].dt.strftime("%Y-%m")
    orders["is_refund"] = orders["amount"] < 0
    orders["is_extreme_amount"] = orders["amount"] > EXTREME_AMOUNT

    merged = orders.merge(
        customers, on="customer_id", how="left", validate="many_to_one", indicator=True
    ).rename(columns={"_merge": "merge_indicator"})
    merged["customer_matched"] = merged["merge_indicator"].eq("both")
    return city_month_pivot(revenue_orders(merged))


def timeit(func, runs: int = RUNS) -> tuple[list[float], object]:
    times: list[float] = []
    result = None
    for _ in range(runs):
        start = time.perf_counter()
        result = func()
        times.append(time.perf_counter() - start)
    return times, result


def align(pivot: pd.DataFrame, columns: list[str]) -> pd.DataFrame:
    return pivot.reindex(index=sorted(pivot.index), columns=columns).fillna(0.0)


def compare(pandas_pivot: pd.DataFrame, polars_pivot: pl.DataFrame) -> dict[str, object]:
    pl_df = polars_pivot.to_pandas().set_index("city")
    columns = sorted(set(pandas_pivot.columns) | set(pl_df.columns))
    left = align(pandas_pivot, columns)
    right = align(pl_df, columns)
    diff = (left - right).abs().to_numpy().max()
    return {
        "columns": columns,
        "max_abs_diff": float(diff),
        "equal": bool(diff <= TOLERANCE),
        "pandas_total": round(float(left.to_numpy().sum()), 2),
        "polars_total": round(float(right.to_numpy().sum()), 2),
    }


def main() -> dict[str, object]:
    ensure_dirs()
    pl_pivot, lf = polars_pipeline()
    pl_pivot.write_csv(ARTIFACTS / "polars_city_month_revenue.csv")

    explain = lf.explain(optimized=True)
    (ARTIFACTS / "polars_explain.txt").write_text(explain, encoding="utf-8")

    pandas_pivot = pandas_pipeline()
    check = compare(pandas_pivot, pl_pivot)

    # İsinmə: fayl keşi və kitabxana ilk-yükləmə effektini ölçməyə daxil etmirik.
    pandas_pipeline()
    polars_pipeline()

    pandas_times, _ = timeit(pandas_pipeline)
    polars_times, _ = timeit(lambda: polars_pipeline()[0])
    pandas_mean = sum(pandas_times) / len(pandas_times)
    polars_mean = sum(polars_times) / len(polars_times)

    timings = {
        "runs": RUNS,
        "pandas_seconds": [round(t, 4) for t in pandas_times],
        "polars_seconds": [round(t, 4) for t in polars_times],
        "pandas_mean_seconds": round(pandas_mean, 4),
        "polars_mean_seconds": round(polars_mean, 4),
        "speedup_pandas_over_polars": round(pandas_mean / polars_mean, 2),
        "comparison": check,
    }
    (ARTIFACTS / "timings.json").write_text(
        json.dumps(timings, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print("Polars lazy plan (optimized):")
    print(explain)
    print(f"\npandas vs Polars: max |fərq| = {check['max_abs_diff']:.2e} → bərabər: {check['equal']}")
    print(f"pandas:  {pandas_mean:.4f} s (3 ölçmə ortası)")
    print(f"Polars:  {polars_mean:.4f} s (3 ölçmə ortası)")
    print(f"Sürət fərqi: pandas {timings['speedup_pandas_over_polars']}× yavaşdır")
    if not check["equal"]:
        raise AssertionError("pandas və Polars nəticələri üst-üstə düşmür")
    return timings


if __name__ == "__main__":
    main()
