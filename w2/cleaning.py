"""Təmizləmə jurnalı üçün köməkçi funksiyalar."""

from __future__ import annotations

import csv
from pathlib import Path

LOG_COLUMNS = ["addım", "əvvəl_sətir", "sonra_sətir", "təsir_edən_sətir", "səbəb"]


def log_row(step: str, before: int, after: int, affected: int, reason: str) -> dict[str, object]:
    """Bir təmizləmə addımını jurnal sətri kimi qaytarır."""
    return {
        "addım": step,
        "əvvəl_sətir": int(before),
        "sonra_sətir": int(after),
        "təsir_edən_sətir": int(affected),
        "səbəb": reason,
    }


def write_log(rows: list[dict[str, object]], path: Path) -> None:
    """Jurnal sətirlərini `cleaning_log.csv` faylına yazır (UTF-8, BOM-suz)."""
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=LOG_COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
