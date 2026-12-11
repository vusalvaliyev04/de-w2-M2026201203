# REPORT.md — Həftə 2 (ID 2026201203)

## Sətir sayları
- orders: başlanğıc **61 601** → son **59 683** (1 918 sətir atıldı)
- customers: başlanğıc **2 222** → son **2 203**

## Atılan sətir qrupları (cleaning_log.csv)
| Addım | Atılan | Səbəb |
|---|---|---|
| Sifariş dublikatları | 398 | bütün sütunlar eyni |
| amount = N/A | 192 | tamlıq — gəlir hesablanmır |
| Mənfi məbləğ | 297 | düzgünlük |
| 2027 tarixi | 118 | vaxtında olma — gələcək tarix |
| Outlier (>1500) | 142 | dəqiqlik — ×500 səhv |
| Müştərisi yoxdur | 771 | referensial bütövlük (ayrı faylda saxlanır) |
| Müştəri dublikatları | 19 | unikallıq |

## Altı keyfiyyət ölçüsü
- **Tamlıq:** 192 `N/A` məbləğ; 97 boş email (email analitikada istifadə olunmur → saxlanıldı)
- **Unikallıq:** 398 sifariş + 19 müştəri dublikatı
- **Düzgünlük:** 297 mənfi məbləğ; 771 sifarişin customer_id-si (2204–2233) müştəri cədvəlində yoxdur
- **Ardıcıllıq:** şəhər 11 yazılışda (BAKU, baki, " Bakı ", GANJA…) → 4 şəhər; status `Completed`/`completed`; telefon 3 formatda
- **Vaxtında olma:** 118 sifariş `15.03.2027` tarixli
- **Dəqiqlik:** 142 məbləğ > 1500 (normal maksimum 819.48)

## Outlier qərarı
Normal məbləğlər ≤ 819.48, növbəti dəyər 1820.00 — arada boşluq var, ona görə hədd 1500. Bu dəyərlər real böyük alış deyil, ×500 daxiletmə səhvidir: silindi.

## Analitika (yalnız completed, 29 818 sifariş)
- Ümumi gəlir: **1 349 076.38**
- Ən çox gəlirli ay: **sentyabr (9)** — 116 094.08
- Ən çox gəlirli şəhər: **Sumqayıt** — 359 580.49
- Ən yüksək şəhər×ay xanası: **Sumqayıt, iyun** — 31 810.20
- 1-ci və 2-ci sifariş arası median: **9 gün** (2 203 müştəri)

## Maraqlı sual: müştəri dublikatı
Dublikatları silmədən birləşdirsək, 532 sifariş sətri ikiqat olur və (xam datada) gəlir ~12 645 artıq çıxır.

## pandas və Polars
- Eyni təmizləmə + 4(a) pivot Polars lazy API ilə yazıldı (`clean_polars.py`); `assert_frame_equal` ilə yoxlandı — pivotlar **eynidir**.
- İcra müddəti (3 ölçmənin ortası): **pandas 0.240 s**, **Polars 0.030 s** → Polars **~8.0 dəfə** sürətli.
- Qeyd: pandas ölçməsinə skriptin hamısı (4(b), 4(c) və jurnal yazılması) daxildir, Polars-a isə yalnız təmizləmə + 4(a). Ona görə real fərq bir qədər az ola bilər.
- `explain(optimized=True)` göstərdi ki, Polars `amount != "N/A"` filtrini birbaşa CSV oxunarkən tətbiq edir (predicate pushdown), qalan 4 filtri isə bir `FILTER` addımında birləşdirir; yalnız lazım olan sütunları oxuyur (projection pushdown). Ekran görüntüsü: `screenshots/04.png`.

## Məsləhətlərdən öyrəndiklərim
- `df.sample(15, random_state=1)` — `head()`-də görünməyən problemlər (N/A, mənfi və çox böyük məbləğlər) faylın ortasından çıxan təsadüfi sətirlərdə göründü.
- `lf.explain(optimized=True)` — Polars-ın filtrləri oxuma mərhələsinə köçürdüyünü və birləşdirdiyini gördüm; sürət fərqinin bir səbəbi budur.
