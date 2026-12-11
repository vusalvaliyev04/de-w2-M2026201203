# DECISIONS.md — Qərar jurnalı (ID 2026201203)

| # | Problem (sayı) | Qərar | Rədd edilən alternativ | Səbəb |
|---|---|---|---|---|
| 1 | `amount = "N/A"` (192 sətir) | Sətri silmək | Median (~33) ilə doldurmaq | Gəlir hesabatında uydurma məbləğ olardı; 192 sətir datanın ~0.3%-dir |
| 2 | Mənfi məbləğ (297 sətir) | Silmək | `abs()` ilə müsbətə çevirmək | Qaytarma olduğunu göstərən status yoxdur; işarəni təxmin etmək olmaz |
| 3 | `amount > 1500` (142 sətir, ~×500) | Silmək | Saxlamaq / 500-ə bölmək | Normal məbləğlər ≤ 819.48, sonrakı dəyər 1820 — aydın boşluq var; 142 sətir gəliri təhrif edir. 500-ə bölmək fərziyyədir |
| 4 | Müştərisi olmayan sifariş (771 sətir) | Ayrı fayla (`orphan_orders_<ID>.csv`) çıxarmaq, analitikadan kənarlaşdırmaq | Şəhəri "Naməlum" kimi saxlamaq | Tapşırıq şəhər üzrə gəlir istəyir; şəhərsiz sətir pivotda süni sətir yaradır, amma silinmir — ayrıca saxlanır |
| 5 | Müştəri dublikatları (19 sətir) | Birləşdirmədən ƏVVƏL silmək | Birləşdirmədən sonra silmək | Dublikatla birləşdirmə 532 sifariş sətrini ikiqat edir; `validate="many_to_one"` xəta verir |
| 6 | 2027 tarixi (118 sətir) | Silmək | Ili 2026-ya düzəltmək | Düzgün tarixi bilmirik; düzəliş təxmin olardı |
