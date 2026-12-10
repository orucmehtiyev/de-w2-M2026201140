"""Həftə 2 fərdi tapşırığı üçün konfiqurasiya.

Tələbə ID-si M2026201140-dır. Generator `sid = int(sys.argv[1])` tələb etdiyi üçün
seed kimi ID-nin rəqəm hissəsi (2026201140) istifadə olunur — bu, eyni datanı
təkrar yaratmağa imkan verir: `python gen_w2.py 2026201140`.
"""

from pathlib import Path

DISPLAY_ID = "M2026201140"
SID = "2026201140"

ROOT = Path(__file__).resolve().parents[1]
RAW_ORDERS = ROOT / f"orders_{SID}.csv"
RAW_CUSTOMERS = ROOT / f"customers_{SID}.jsonl"

DATA = ROOT / "data"
ARTIFACTS = ROOT / "artifacts"
SCREENSHOTS = ROOT / "screenshots"
CLEANING_LOG = ROOT / "cleaning_log.csv"

CUSTOMERS_CLEAN = DATA / "customers_clean.parquet"
ORDERS_CLEAN = DATA / "orders_clean.parquet"
MERGED = DATA / "merged.parquet"

# Dataset 2026-cı il üçün nəzərdə tutulub; 2026-12-31-dən sonrakı tarixlər
# (generatordakı 15.03.2027 sətirləri) gələcək tarix / xəta sayılır.
AS_OF = "2026-12-31"

# Şəhər adlarının kanonik formaları: normallaşdırılmış (strip + NFC + casefold) → kanonik
CITY_MAP = {
    "bakı": "Bakı",
    "baku": "Bakı",
    "baki": "Bakı",
    "gəncə": "Gəncə",
    "gence": "Gəncə",
    "ganja": "Gəncə",
    "sumqayıt": "Sumqayıt",
    "sumgait": "Sumqayıt",
    "lənkəran": "Lənkəran",
    "lankaran": "Lənkəran",
}

CANONICAL_CITIES = ("Bakı", "Gəncə", "Sumqayıt", "Lənkəran")
PHONE_PREFIX = "+994"

# lognormal(3.5, 0.8) paylanmasının real maksimumu ~500 AZN-dir; bundan böyük
# məbləğlər generatorun "×500" çirklənməsi kimi qiymətləndirilir.
EXTREME_AMOUNT = 1000.0

VALID_STATUSES = frozenset({"completed", "cancelled", "new"})


def ensure_dirs() -> None:
    for path in (DATA, ARTIFACTS, SCREENSHOTS):
        path.mkdir(parents=True, exist_ok=True)
