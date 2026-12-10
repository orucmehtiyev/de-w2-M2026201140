"""Tapşırıq 1 — tanıma: iki faylın forması, tipləri, boşluqları və kateqoriyaları."""

from __future__ import annotations

import io
from pathlib import Path

import pandas as pd

from w2.config import ARTIFACTS, RAW_CUSTOMERS, RAW_ORDERS, ensure_dirs


class Report:
    """Konsola yazan və eyni mətni fayla saxlayan kiçik hesabat köməkçisi."""

    def __init__(self) -> None:
        self.lines: list[str] = []

    def p(self, text: object = "") -> None:
        line = str(text)
        print(line)
        self.lines.append(line)

    def save(self, path: Path) -> None:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text("\n".join(self.lines) + "\n", encoding="utf-8")


def load_raw() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Xam faylları olduğu kimi (məbləğ mətn kimi) oxuyur."""
    orders = pd.read_csv(RAW_ORDERS, dtype={"amount": "string"})
    customers = pd.read_json(RAW_CUSTOMERS, lines=True)
    return orders, customers


def profile() -> tuple[pd.DataFrame, pd.DataFrame]:
    ensure_dirs()
    rep = Report()
    orders, customers = load_raw()

    rep.p("=" * 72)
    rep.p("TAPŞIRIQ 1 — TANIMA")
    rep.p(f"ID: M2026201140 | fayllar: {RAW_ORDERS.name}, {RAW_CUSTOMERS.name}")
    rep.p("=" * 72)

    for name, df in (("orders", orders), ("customers", customers)):
        rep.p(f"\n--- {name}: shape = {df.shape} ---")
        buf = io.StringIO()
        df.info(buf=buf)
        rep.p(buf.getvalue().rstrip())
        rep.p("\nisna().sum():")
        rep.p(df.isna().sum().to_string())
        rep.p("\ndescribe(include='all') (ilk 12 sütun):")
        rep.p(df.describe(include="all").iloc[:, :12].to_string())

    rep.p("\n--- orders: status.value_counts() ---")
    rep.p(orders["status"].value_counts(dropna=False).to_string())
    rep.p("\n--- orders: məbləğin mətn olduğu üçün 5 fərqli nümunə ---")
    rep.p(orders["amount"].sample(5, random_state=1).to_list())
    rep.p("\n--- orders: tarixlərin son 4 simvolu (il) ---")
    rep.p(orders["order_date"].str[-4:].value_counts().to_string())
    rep.p("\n--- customers: city.value_counts() ---")
    rep.p(customers["city"].value_counts(dropna=False).to_string())
    rep.p("\n--- customers: email boşluğu ---")
    rep.p(customers["email"].isna().sum())
    rep.p("\n--- customers: phone nümunələri ---")
    rep.p(customers["phone"].head(5).to_list())

    rep.p("\n--- Təsadüfi 15 sifariş (head() aldadır) ---")
    rep.p(orders.sample(15, random_state=1).to_string())
    rep.p("\n--- Təsadüfi 8 müştəri ---")
    rep.p(customers.sample(8, random_state=1).to_string())

    rep.p("\n--- İlk baxışda 3 şübhəli məqam ---")
    rep.p("1) amount sütunu mətn tipindədir: 'N/A' dəyərləri var və mənfi məbləğlər mövcuddur.")
    rep.p("2) status sütununda eyni məna iki formada yazılıb: 'completed' / 'Completed'.")
    rep.p("3) city sütununda 4 şəhər üçün 11 fərqli yazılış (BAKU, baki, ' Bakı ', Gence, GANJA...).")
    rep.p("Əlavə: order_date sütununda 2027-ci il tarixləri, telefonlarda 3 fərqli format var.")

    rep.save(ARTIFACTS / "profile_report.txt")
    return orders, customers


if __name__ == "__main__":
    profile()
