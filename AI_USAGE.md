# AI istifadəsi — AI_USAGE

## Nə istifadə olundu

Kodun yazılmasında **OpenCode** mühitində **DeepSeek V4.1 Flash** modeli (AI köməkçi)
istifadə olunub. Bütün icralar, ölçmələr və rəqəmlər yerli maşında real dataset
üzərində aparılıb; heç bir rəqəm uydurulmayıb.

## AI-ın etdiyi hissələr

| Hissə | AI rolu |
|---|---|
| `w2/config.py`, `w2/cleaning.py` | struktur, sabitlər, log formatı |
| `w2/step1_profile.py` | profil hesabatı və fayla yazılması |
| `w2/steps/*` | 10 təmizləmə addımının modulları |
| `w2/step2_customers.py`, `step3_orders.py` | boru xətlərinin yığılması |
| `w2/step4_merge.py` | `validate`/`indicator` ilə birləşdirmə |
| `w2/step5_analytics.py` | pivot, median gün, top ay/şəhər |
| `w2/step6_polars.py` | Polars lazy pipeline, 3 ölçmə, `explain()` |
| `run_all.py`, `tools/capture.py` | orkestrasiya və ekran görüntüləri |
| `REPORT.md`, `DECISIONS.md`, `README.md` | AI ilə yazılıb, rəqəmlər `artifacts/*.json`-dan |

## Prompt / istiqamətləndirmə

İstifadəçi (tələbə) tapşırıq PDF-lərini verdi və "bunu həll et" dedi; tələbə ID-si
(M2026201140) tələbə tərəfindən verildi. Qalan qərarlar (hansı sətirlərin silinməsi,
outlier siyasəti, ID-nin rəqəm hissəsinin seed kimi istifadəsi) `DECISIONS.md`-də
əsaslandırılıb.

## Tələbənin məsuliyyəti

Tapşırığın qaydası: *"İzah edə bilmədiyiniz kod sizin işiniz sayılmır."* Ona görə
şifahi müdafiədən əvvəl aşağıdakıları mütləq oxuyub mənimsəmək lazımdır:

1. `w2/steps/` modullarının hər birində `apply()` funksiyası — hansı sətri niyə dəyişir.
2. `w2/step5_analytics.py`-də gəlir filtri (`status`, `amount > 0`, `is_extreme_amount`,
   `customer_matched`).
3. `w2/step6_polars.py`-də lazy plan və niyə `pivot`-un eager olduğu.
4. `DECISIONS.md`-dəki 9 qərarın hər birinin alternativi və səbəbi.

Müəllim qaydalardan birini dəyişməyi istəsə (məs. "N/A sətirləri silmə, medianla
doldur"), dəyişikliyi `w2/steps/orders_amount.py`-də etmək və yeni sətir sayını
`cleaning_log.csv`-dən göstərmək kifayətdir.
