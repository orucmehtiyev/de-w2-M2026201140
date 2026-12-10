"""Bütün addımları sıra ilə icra edir və `cleaning_log.csv`-ni yığır."""

from __future__ import annotations

import pandas as pd

from w2 import step1_profile, step2_customers, step3_orders, step4_merge, step5_analytics, step6_polars
from w2.cleaning import write_log
from w2.config import CLEANING_LOG, ensure_dirs


def main() -> None:
    ensure_dirs()
    step1_profile.profile()
    _, customers_log = step2_customers.clean_customers()
    _, orders_log = step3_orders.clean_orders()
    _, merge_log = step4_merge.merge_orders()
    step5_analytics.run_analytics()
    step6_polars.main()

    log = customers_log + orders_log + merge_log
    write_log(log, CLEANING_LOG)

    print("\ncleaning_log.csv:")
    print(pd.DataFrame(log).to_string(index=False))


if __name__ == "__main__":
    main()
