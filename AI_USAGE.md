# AI_USAGE.md

Bu tapşırıqda Claude (Anthropic) süni intellekt köməkçisindən istifadə etdim:

* Kod: `clean_pandas.py` və `clean_polars.py` üçün ilkin variant.
* Sənədlər: `REPORT.md` və `DECISIONS.md` üçün qaralama. Bütün rəqəmləri öz ekran çıxışlarımla tutuşdurub yoxladım, hər qərarı və səbəbini oxuyub öyrəndim.

Özüm etdiklərim:
* Datanı öz ID-mlə (2026201203) yaratdım, Jupyter-də tanımanı özüm etdim və nəticələrə baxaraq 3 şübhəli məqamı yazdım.
* Təmizləməni addım-addım işlətdim, hər addımın nəticəsini yoxlayıb ayrıca commit etdim (15-dən çox commit).
* Müştəri cədvəlini birləşdirmədən əvvəl təmizlədim, birləşdirməni validate və indicator ilə yoxladım, 771 müştərisiz sifarişi ayrıca fayla çıxardım.
* Polars-da çıxan tip xətasını aşkar edib düzəltdim, nəticələrin pandas ilə eyni olduğunu yoxladım.
* Bütün ekran görüntülərini (whoami, tarix, ID ilə) çəkdim.

Bütün rəqəmlər mənim datamdandır. Kodun hər sətrini və hər qərarın səbəbini izah edə bilirəm.