# Qərar jurnalı — DECISIONS

Hər qərar üçün: seçim, rədd edilən alternativ, səbəb və datasetdəki konkret təsir.

---

## 1. Məbləği `N/A` olan 184 sətir → **silindi**

- **Rədd edilən alternativ:** orta (90.72 AZN) və ya median (32.62 AZN) ilə doldurmaq.
- **Səbəb:** məbləğ gəlirin yeganə mənbəyidir; doldurma tamamlanmamış sifarişlərin gəlirini süni şəkildə artırır və paylanmanın quyruğunu dəyişir. 184 sətir ümumi həcmin 0.30 %-dir, itki kiçikdir.
- **Təsir:** 61 140 → 60 956 sətir; gəlir hesabına 0 süni dəyər daxil olmadı.

## 2. Mənfi məbləğli 305 sətir → **saxlanıldı**, `is_refund` bayrağı ilə

- **Rədd edilən alternativlər:** silmək; mütləq qiymətə çevirmək.
- **Səbəb:** mənfi məbləğ data xətası deyil, qaytarma əməliyyatıdır. Silmək qaytarma dərəcəsini gizlədir; mütləqə çevirmək isə qaytarmanı satış kimi sayır.
- **Təsir:** 305 sətir (0.50 %) gəlir filtrinə düşmür (`amount > 0`), refund statistikası üçün qalır.

## 3. ×500 ekstremal 121 sətir → **saxlanıldı və işarələndi**, gəlirdən çıxarıldı

- **Rədd edilən alternativlər:** silmək; 99-cu persentillə winsorize etmək; 500-ə bölmək.
- **Səbəb:** bu dəyərlər (maks. 150 760 AZN) generatorun `lognormal(3.5, 0.8)` paylanmasına fiziki olaraq uyğun deyil — `×500` çirklənməsidir. Silmək audit izini itirir, winsorize süni gəlir yaradır, "500-ə bölmək" isə hər sətrin həqiqətən ×500 olduğunu fərz edir. Bayraq + filtr ən şəffaf yoldur.
- **Təsir:** 121 sətir (0.20 %) `is_extreme_amount=True`; ümumi gəlirdən çıxarıldı, xam cədvəldə qaldı.

## 4. Gələcək tarixli 127 sətir → **sətir saxlanıldı, `order_date = NaT`**

- **Rədd edilən alternativlər:** sətri silmək; ili 2026-ya düzəltmək.
- **Səbəb:** 15.03.2027 tarixi datasetin 2026 arayış ili ilə ziddiyyətdir. Sətri silmək digər sütunlardakı düzgün məlumatı (məbləğ, status) itirir; ili dəyişmək isə uydurma tarix yaradır. NaT ay üzrə analizdən avtomatik çıxarır.
- **Təsir:** 127 sətir (0.21 %) aylıq pivotda iştirak etmir.

## 5. Dublikat müştərilər → **`customer_id` üzrə ilk sətir saxlanıldı**

- **Rədd edilən alternativ:** bütün sətirləri saxlamaq və birləşdirmədə `many_to_many` icazə vermək.
- **Səbəb:** dublikatlar tam eyni sətirlərdir; `many_to_many` birləşdirmə hər sifarişi iki dəfə sayaraq gəliri ~2× şişirdərdi.
- **Təsir:** 2 161 → 2 140 müştəri; `validate="many_to_one"` uğurla keçir.

## 6. Müştərisi tapılmayan 899 sifariş → **saxlanıldı, `customer_matched=False`**

- **Rədd edilən alternativlər:** `inner join` ilə atmaq; uydurma "Naməlum" müştəri yaratmaq.
- **Səbəb:** sifariş faktı realdır və ümumi gəlirdə görünməlidir; lakin şəhər atribusiyası yoxdur, ona görə şəhər × ay pivotuna daxil edilmir. Uydurma şəhər məlumatı çirkləndirərdi.
- **Təsir:** 899 sətir (1.47 %) birləşmədə `left_only`; şəhər gəlirinin cəmi 1 355 619.68 AZN yalnız atribusiyası olan sifarişləri əhatə edir.

## 7. Boş e-poçtlu 97 müştəri → **saxlanıldı**, `email_missing=True`

- **Rədd edilən alternativlər:** müştərini silmək; `user{id}@mail.az` şablonu ilə doldurmaq.
- **Səbəb:** e-poçt marketinq üçün lazımdır, amma sifariş tarixçəsi və şəhər analitikası üçün deyil. Silmək 97 müştərinin sifarişlərini "itim" edərdi; şablonla doldurma isə yalan məlumat yaradır.
- **Təsir:** tamlıq ölçüsü 97 sətirdə (4.53 %) pozulur, sətir itkisi yoxdur.

## 8. Telefonlar → **son 9 rəqəm + `+994`**

- **Rədd edilən alternativ:** yalnız `050`/`055` prefikslərini tanıyıb qalanları `NaT` etmək.
- **Səbəb:** üç format da eyni nömrəni ifadə edir (`+994 50 1234567`, `050-1234567`, `(055) 1234567`); son 9 rəqəm operator kodunu (50/55) qoruyur və beynəlxalq format yaradır.
- **Təsir:** 2 140 nömrənin hamısı `^\+994\d{9}$` regexinə uyğundur.

## 9. ID-nin seed kimi istifadəsi → **rəqəm hissəsi (2026201140)**

- **Rədd edilən alternativ:** `M2026201140` sətrini hash edib seed kimi vermək.
- **Səbəb:** generator `sid = int(sys.argv[1])` yazır və hərf qəbul etmir; müəllim datanı eyni ID ilə yenidən yaradacaqsa, `int()` işləyən yeganə forma rəqəm hissəsidir.
- **Təsir:** `n_cust = 2000 + 2026201140 % 500 = 2140`, `n_ord = 60000 + 2026201140 % 20000 = 61140` — fayllardakı sətir sayları ilə üst-üstə düşür.
