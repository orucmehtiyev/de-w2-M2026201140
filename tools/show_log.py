"""`cleaning_log.csv`-ni geniş cədvəl kimi çap edir (ekran görüntüsü üçün)."""

import pandas as pd

pd.set_option("display.width", 400)
pd.set_option("display.max_colwidth", 200)
print(pd.read_csv("cleaning_log.csv").to_string(index=False))
