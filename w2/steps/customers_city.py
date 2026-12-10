"""Addım C2 — şəhər adlarının kanonik formaya gətirilməsi.

'Bakı', 'BAKU', 'baki', ' Bakı ' eyni şəhərdir; normallaşdırma NFC + strip +
casefold + lüğət ilə aparılır.
"""

from __future__ import annotations

import unicodedata

import pandas as pd

from w2.cleaning import log_row
from w2.config import CITY_MAP


def normalize_city(value: object) -> str:
    text = unicodedata.normalize("NFC", str(value)).strip()
    return CITY_MAP.get(text.casefold(), text)


def apply(df: pd.DataFrame, log: list[dict[str, object]]) -> pd.DataFrame:
    original = df["city"].copy()
    df["city"] = df["city"].map(normalize_city)
    changed = int((df["city"] != original).sum())
    log.append(
        log_row(
            "Müştəri: şəhər adlarının normallaşdırılması",
            len(df),
            len(df),
            changed,
            "eyni şəhərin 11 yazılışı (BAKU, baki, ' Bakı ', Gence, GANJA...) 4 kanonik ada gətirildi",
        )
    )
    return df
