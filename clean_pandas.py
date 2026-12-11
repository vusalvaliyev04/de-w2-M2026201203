# clean_pandas.py — Həftə 2: çirkli datanın təmizlənməsi (pandas)
import sys, unicodedata
import pandas as pd

SID = sys.argv[1] if len(sys.argv) > 1 else "2026201203"
log = []

def step(name, before, after, reason):
    """Hər addımı jurnala yazır: əvvəl/sonra sətir sayı və səbəb."""
    log.append({"addım": name, "əvvəl_sətir": before, "sonra_sətir": after,
                "təsir_edən_sətir": before - after, "səbəb": reason})

def save():
    """Jurnalı cleaning_log.csv faylına yazır və ekranda göstərir."""
    pd.DataFrame(log).to_csv("cleaning_log.csv", index=False, encoding="utf-8")
    print(pd.DataFrame(log).to_string(index=False))
    print("-" * 60)

orders = pd.read_csv(f"orders_{SID}.csv", dtype={"amount": "string"}, keep_default_na=False)
cust = pd.read_json(f"customers_{SID}.jsonl", lines=True)

# ---------- Addım 1: şəhər adlarını vahid formaya salmaq ----------
CITY_MAP = {"baki": "Bakı", "baku": "Bakı", "bakı": "Bakı",
            "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}
key = (cust["city"].map(lambda s: unicodedata.normalize("NFC", s))
       .str.strip().str.lower())
n = len(cust)
cust["city"] = key.map(CITY_MAP)
assert cust["city"].notna().all(), "Xəritədə olmayan şəhər var!"
step("cust_city_normalize", n, len(cust), "11 müxtəlif yazılış → 4 şəhər (sətir silinmir)")
print(cust["city"].value_counts())
save()

# ---------- Addım 2: telefon nömrələrini vahid formata salmaq ----------
n = len(cust)
digits = cust["phone"].str.replace(r"\D", "", regex=True)
cust["phone"] = "+994" + digits.str[-9:]
step("cust_phone_normalize", n, len(cust),
     "3 format (+994 50 / 050- / (055)) → +994XXXXXXXXX (sətir silinmir)")
print(cust["phone"].head())
save()

# ---------- Addım 3: müştəri dublikatlarını silmək ----------
n = len(cust)
cust = cust.drop_duplicates()
step("cust_drop_duplicates", n, len(cust), "eyni müştəri sətri iki dəfə yazılıb")
assert cust["customer_id"].is_unique, "Hələ də təkrarlanan customer_id var!"
save()

# ---------- Addım 4: sifariş dublikatlarını silmək ----------
n = len(orders)
orders = orders.drop_duplicates()
step("ord_drop_duplicates", n, len(orders), "bütün sütunları eyni olan təkrar sifariş sətirləri")
save()

# ---------- Addım 5: boş məbləğləri (N/A) silmək ----------
n = len(orders)
orders = orders[orders["amount"] != "N/A"].copy()
orders["amount"] = orders["amount"].astype(float)
step("ord_drop_na_amount", n, len(orders), "amount='N/A' — gəlir hesablana bilmir, doldurmuruq")
save()

# ---------- Addım 6: mənfi məbləğləri silmək ----------
n = len(orders)
orders = orders[orders["amount"] > 0]
step("ord_drop_negative", n, len(orders), "mənfi məbləğ — qaytarma işarəsi yoxdur, səhv sayılır")
save()

# ---------- Addım 7: gələcək tarixli sifarişləri silmək ----------
orders["order_date"] = pd.to_datetime(orders["order_date"], format="%d.%m.%Y")
n = len(orders)
orders = orders[orders["order_date"] <= "2026-12-31"]
step("ord_drop_future_date", n, len(orders), "2027 tarixi — gələcəkdə olan sifariş ola bilməz")
save()

# ---------- Addım 8: outlier-ləri (×500 səhv məbləğləri) silmək ----------
OUTLIER_LIMIT = 1500  # normal məbləğlər <= 819.48, səhvlər >= 1820 — arada boşluq var
n = len(orders)
orders = orders[orders["amount"] <= OUTLIER_LIMIT]
step("ord_drop_outlier", n, len(orders), f"amount>{OUTLIER_LIMIT}: ~×500 daxiletmə səhvi")
save()

# ---------- Addım 9: statusu vahid formaya salmaq ----------
n = len(orders)
orders["status"] = orders["status"].str.strip().str.lower()
step("ord_status_lower", n, len(orders), "Completed/completed → completed (sətir silinmir)")
print(orders["status"].value_counts())
save()

# ---------- Addım 10: sifarişləri müştərilərlə birləşdirmək ----------
merged = orders.merge(cust, on="customer_id", how="left",
                      validate="many_to_one", indicator=True)
print(merged["_merge"].value_counts())
orphans = merged[merged["_merge"] == "left_only"]
orphans[["order_id", "customer_id", "order_date", "status", "amount"]].to_csv(
    f"orphan_orders_{SID}.csv", index=False)
print("Müştərisi tapılmayan sifariş:", len(orphans),
      "| customer_id aralığı:", orphans["customer_id"].min(), "-", orphans["customer_id"].max())
n = len(merged)
merged = merged[merged["_merge"] == "both"].drop(columns="_merge")
step("merge_drop_orphans", n, len(merged),
     "customer_id müştəri cədvəlində yoxdur — ayrı fayla çıxarıldı, analitikadan kənarlaşdırıldı")
save()