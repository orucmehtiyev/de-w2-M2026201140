# Hesabat — Həftə 2: Çirkli datanın təmizlənməsi

**Tələbə ID:** M2026201140 · **Data:** 2026-12-10
**Dataset:** `orders_2026201140.csv` (61 507 sətir) + `customers_2026201140.jsonl` (2 161 sətir)
**Generator:** `python gen_w2.py 2026201140` — generator `int()` gözlədiyi üçün ID-nin rəqəm hissəsi seed kimi istifadə olunub.

---

## 1. Başlanğıc və son vəziyyət

| Cədvəl | Başlanğıc | Təmizləmədən sonra | Dəyişiklik |
|---|---:|---:|---:|
| customers | 2 161 | 2 140 | −21 (−0.97 %) |
| orders | 61 507 | 60 956 | −551 (−0.90 %) |
| birləşmiş cədvəl | — | 60 956 | sətir itkisi yoxdur (`validate="many_to_one"`) |
| gəlirə daxil edilən sifariş | — | 29 734 | tamamlanmış + müsbət + ekstremal olmayan + müştərisi tapılan |
| ümumi gəlir | — | **1 355 619.68 AZN** | yalnız tamamlanmış sifarişlər |

## 2. Atılan sətirlər və səbəbləri

| Qrup | Say | Səbəb |
|---|---:|---|
| Dublikat müştəri (`customer_id` təkrarı) | 21 | eyni müştəri iki dəfə yazılıb; `customer_id` açar olmalıdır |
| Tam dublikat sifariş | 367 | eyni `order_id` və eyni məbləğ iki dəfə; gəliri ikiqat sayırdı |
| Məbləği `N/A` olan sifariş | 184 | gəlir hesablaması üçün məbləğ məcburidir; doldurma paylanmanı əyərdi |
| **Cəmi silinən** | **572** | 21 müştəri + 551 sifariş |

Silinməyən, lakin işarələnən qruplar: 305 refund (mənfi məbləğ), 121 ekstremal (×500) məbləğ, 127 gələcək tarix, 899 müştərisi tapılmayan sifariş.

## 3. Outlier qərarı

Ekstremal məbləğlər **silinmədi**, `is_extreme_amount` bayrağı ilə işarələndi və yalnız gəlir aqreqasiyalarından çıxarıldı. Səbəb:

- bu sətirlər audit üçün dəyərlidir — silinsə data daxiletmə xətasının miqyası görünməz olar;
- winsorize/median ilə əvəzləmə real olmayan gəlir yaradır;
- generatorun `lognormal(3.5, 0.8)` paylanmasında real maksimum ~500 AZN-dir, 1000 AZN-dən böyük 121 dəyər (0.20 %) isə məhz ×500 çirklənməsidir (maksimum 150 760 AZN).

Mənfi məbləğlər də silinmədi: 305 sətir (0.50 %) qaytarma əməliyyatıdır, `is_refund` ilə işarələnib.

## 4. Altı keyfiyyət ölçüsü

| Ölçü | Tapılan problem | Say (pay) | Həll |
|---|---|---:|---|
| **Tamlıq** | boş `email`; `N/A` məbləğ | 97 (4.53 %); 184 (0.30 %) | e-poçt `email_missing` ilə işarələndi, sətir saxlanıldı; `N/A` sətirlər silindi |
| **Unikallıq** | dublikat müştəri; dublikat sifariş | 21 (0.97 %); 367 (0.60 %) | `customer_id` və tam sətir üzrə `drop_duplicates` |
| **Düzgünlük** | ×500 məbləğlər; mənfi məbləğlər | 121 (0.20 %); 305 (0.50 %) | bayraq + gəlirdən çıxarma; refund kimi saxlama |
| **Ardıcıllıq** | 11 şəhər yazılışı; 2 status registri; 3 telefon formatı | 1 345; 15 411; 2 140 | kanonik lüğət, `lower()`, `+994XXXXXXXXX` |
| **Vaxtında olma** | 15.03.2027 gələcək tarixlər | 127 (0.21 %) | `order_date = NaT`, sətir saxlanıldı |
| **Dəqiqlik** | — (defekt tapılmadı) | 0 | yoxlama: məbləğdə ≤2 onluq rəqəm, telefon `^\+994\d{9}$`, e-poçt regex, `order_id` tam ədəd |

Dəqiqlik üzrə yoxlama metodikası: `amount` sütununda onluq hissənin uzunluğu, telefon üçün regex, e-poçt üçün `ad@domen.xx` regex və `order_id`/`customer_id` üçün tam ədəd yoxlaması aparıldı — pozuntu aşkarlanmadı.

## 5. Birləşdirmə

- `orders.merge(customers, on="customer_id", how="left", validate="many_to_one", indicator=True)`
- nəticə: `both` = 60 057, `left_only` = **899 (1.47 %)**, `right_only` = 0
- 899 sifarişin `customer_id`-si müştəri cədvəlində yoxdur (generator 1..n_cust+30 aralığında ID yaradır). Onlar **silinmədi**: sifariş faktı qalır, `customer_matched=False` ilə işarələnir və şəhər üzrə gəlirə aid edilmir (şəhəri bilinmədiyi üçün "uydurma" şəhər yazmaq yanlış olardı).

## 6. Analitik nəticələr

**(a) Şəhər × ay gəliri** — tam cədvəl `artifacts/city_month_revenue.csv`-dədir (4 şəhər × 12 ay, AZN).

| Şəhər | İllik gəlir (AZN) |
|---|---:|
| Bakı | 374 466.47 |
| Gəncə | 344 036.34 |
| Lənkəran | 337 318.45 |
| Sumqayıt | 299 798.42 |

**(b)** Müştərinin 1-ci və 2-ci sifarişi arasındakı günlərin medianası: **9 gün** (bütün statuslar üzrə; dublikatlar silindikdən və tarixi qüvvədə olmayan sətirlər çıxarıldıqdan sonra; yalnız bir sifarişi olan müştərilər medianaya düşmür).

**(c)** Ən gəlirli ay: **2026-06 — 118 427.42 AZN**. Ən gəlirli şəhər: **Bakı — 374 466.47 AZN**. Ən gəlirli ay–şəhər hüceyrəsi: **Bakı / 2026-08 — 33 919.09 AZN** (ay üzrə cəm ilə hüceyrə maksimumu fərqlidir, çünki ay cəmi 4 şəhərin cəmidir).

## 7. pandas vs Polars

| Ölçmə (1 isinmə icrasından sonra) | pandas | Polars (lazy) |
|---|---:|---:|
| 1-ci icra | 0.6549 s | 0.0274 s |
| 2-ci icra | 0.6391 s | 0.0254 s |
| 3-cü icra | 0.5978 s | 0.0244 s |
| **Orta** | **0.6306 s** | **0.0257 s** |

**Sürət fərqi: Polars pandas-dan ~24.5× sürətlidir.** Nəticələr eynidir: maksimum mütləq fərq `1.46e-11` (yalnız float toplama sırası), hər iki ümumi gəlir 1 355 619.68 AZN. Optimallaşdırılmış plan `artifacts/polars_explain.txt`-dədir (predicate pushdown və sütun seçimi görünür).

Qeyd: Polars 2.x-də `pivot` sütun adlarını əvvəlcədən tələb edir; ona görə ağır hissə (təmizləmə, filtr, qruplaşdırma) lazy qalır, yalnız 48 sətirlik nəticənin geniş formaya çevrilməsi eager aparılır.

## 8. Sınanan məsləhətlər

1. **`df.sample(15, random_state=1)`** — `head()` yalnız ilk sətirləri göstərdiyi üçün faylın ortasındakı `N/A` və 2027 tarixlərini görmürdüm; təsadüfi nümunə problemləri dərhal üzə çıxardı.
2. **`df.describe(include="all")`** — bütün sütunların tip, boşluq və kateqoriya mənzərəsini bir cədvəldə verdi; `amount`-un mətn olması və 11 şəhər yazılışı buradan göründü.
3. **`lf.explain(optimized=True)`** — Polars planında CSV skanına filtrin itələndiyini (predicate pushdown) və lazımsız sütunların oxunmadığını gördüm.

## 9. Təkrar yoxlama

```bash
python gen_w2.py 2026201140
python run_all.py
```

Bütün rəqəmlər `cleaning_log.csv`, `artifacts/metrics.json` və `artifacts/timings.json` fayllarından götürülüb.
