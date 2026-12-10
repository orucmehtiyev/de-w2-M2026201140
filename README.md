# de-w2-M2026201140 — Həftə 2 fərdi tapşırığı

Çirkli datasetin təmizlənməsi, müştərilərlə birləşdirilməsi, analitik cədvəllər və
pandas ↔ Polars müqayisəsi (AzTU, Python ilə Data Mühəndisliyi, magistratura).

**Tələbə ID:** M2026201140 → generator seed-i: `2026201140` (generator `int()` tələb edir).

## Təkrar yaratma

```bash
pip install pandas polars pyarrow
python gen_w2.py 2026201140     # xam data (repoya yüklənmir)
python run_all.py               # bütün addımlar + cleaning_log.csv
```

## Repo strukturu

```
gen_w2.py                 # fərdi dataset generatoru (dəyişdirilməyib)
run_all.py                # 1–6 addımların orkestratoru
w2/config.py              # ID, yollar, kanonik şəhərlər, hədlər
w2/cleaning.py            # cleaning_log sətirləri
w2/step1_profile.py       # tanıma: shape, info, isna, value_counts
w2/step2_customers.py     # müştəri boru xətti (C1–C4)
w2/step3_orders.py        # sifariş boru xətti (O1–O6)
w2/step4_merge.py         # validate + indicator ilə birləşdirmə
w2/step5_analytics.py     # (a) pivot, (b) median gün, (c) top ay/şəhər
w2/step6_polars.py        # Polars lazy API + 3 ölçmə + explain()
w2/steps/                 # hər təmizləmə addımı ayrı modul = ayrı commit
tools/capture.py          # ekran görüntülərinin (PNG) generasiyası
artifacts/                # profil, pivot, metrics.json, timings.json, explain
cleaning_log.csv          # addım, əvvəl_sətir, sonra_sətir, təsir_edən_sətir, səbəb
REPORT.md · DECISIONS.md · AI_USAGE.md
screenshots/              # whoami + date + ID görünən PNG-lər
```

## Təmizləmə addımları (hər biri ayrı commit)

| # | Modul | Nə edir | Təsir |
|---|---|---|---:|
| C1 | `customers_dedup` | dublikat `customer_id` silinir | 21 |
| C2 | `customers_city` | 11 şəhər yazılışı → 4 kanonik ad | 1 345 |
| C3 | `customers_phone` | 3 telefon formatı → `+994XXXXXXXXX` | 2 140 |
| C4 | `customers_email` | boş e-poçt bayrağı + regex yoxlaması | 97 |
| O1 | `orders_dedup` | tam dublikat sifarişlər silinir | 367 |
| O2 | `orders_status` | `Completed` → `completed` | 15 411 |
| O3 | `orders_amount` | `N/A` məbləğli sətirlər silinir | 184 |
| O4 | `orders_refund` | mənfi məbləğ = refund (saxlanılır) | 305 |
| O5 | `orders_extreme` | ×500 məbləğ işarələnir (saxlanılır) | 121 |
| O6 | `orders_dates` | 2027 gələcək tarixlər → `NaT` | 127 |

## Nəticələr (qısa)

- customers 2 161 → 2 140; orders 61 507 → 60 956; itim müştəri 899 (1.47 %)
- gəlir 1 355 619.68 AZN; median 1-ci→2-ci sifariş = 9 gün
- ən gəlirli ay 2026-06 (118 427.42 AZN), şəhər Bakı (374 466.47 AZN)
- Polars ~24.5× sürətli, nəticə fərqi `1.5e-11`

## Təhvil siyahısı

- [x] kod (`w2/`, `run_all.py`, `gen_w2.py`)
- [x] `cleaning_log.csv`
- [x] `REPORT.md`, `DECISIONS.md`, `AI_USAGE.md`
- [x] `screenshots/` (whoami, date, ID hər şəkildə)
- [x] ən azı 6 mənalı commit (faktiki: 20+)
- [x] xam data repoda yoxdur (`.gitignore`)

> Qeyd: PNG-lər `tools/capture.py` ilə real terminal çıxışından yaradılıb. Şifahi
> müdafiədən əvvəl istəsəniz, eyni komandaları öz terminalınızda işə salıb canlı
> ekran görüntüsü ilə əvəz edə bilərsiniz.
