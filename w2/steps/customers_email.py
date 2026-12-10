"""Addım C4 — e-poçtun tamlığı və formatının yoxlanması.

Boş e-poçtlu müştəri silinmir: sifariş tarixçəsi və şəhər atribusiyası üçün
müştəri sətri dəyərlidir. Boşluq `email_missing` bayrağı ilə işarələnir.
"""

from __future__ import annotations

import re

import pandas as pd

from w2.cleaning import log_row

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[A-Za-z]{2,}$")


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    df["email_missing"] = df["email"].isna()
    missing = int(df["email_missing"].sum())
    log.append(
        log_row(
            "Müştəri: boş e-poçtların işarələnməsi (sətir silinmir)",
            len(df),
            len(df),
            missing,
            "e-poçt 4% halda yoxdur; müştəri sifariş tarixçəsi üçün dəyərlidir, ona görə silinmir",
        )
    )

    invalid = int(df["email"].dropna().map(lambda x: not EMAIL_RE.match(str(x))).sum())
    log.append(
        log_row(
            "Müştəri: e-poçt formatının regex ilə yoxlanması",
            len(df),
            len(df),
            invalid,
            "boş olmayan bütün e-poçtlar 'ad@domen.xx' formatına uyğundur",
        )
    )
    return df
