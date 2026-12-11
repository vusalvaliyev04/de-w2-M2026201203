# clean_polars.py — təmizləmə + 4(a) pivot, Polars lazy API; pandas ilə müqayisə və vaxt
import sys, io, time, runpy, contextlib
import polars as pl
import pandas as pd

SID = sys.argv[1] if len(sys.argv) > 1 else "2026201203"
OUTLIER_LIMIT = 1500
CITY_MAP = {"baki": "Bakı", "baku": "Bakı", "bakı": "Bakı",
            "gəncə": "Gəncə", "gence": "Gəncə", "ganja": "Gəncə",
            "sumqayıt": "Sumqayıt", "sumgait": "Sumqayıt",
            "lənkəran": "Lənkəran", "lankaran": "Lənkəran"}


def build_plan():
    cust = (pl.scan_ndjson(f"customers_{SID}.jsonl")
            .with_columns(pl.col("city").str.strip_chars().str.to_lowercase()
                          .replace_strict(CITY_MAP))
            .unique(maintain_order=True))
    orders = (pl.scan_csv(f"orders_{SID}.csv", schema_overrides={"amount": pl.Utf8})
              .unique(maintain_order=True)
              .filter(pl.col("amount") != "N/A")
              .with_columns(pl.col("amount").cast(pl.Float64),
                            pl.col("order_date").str.to_date("%d.%m.%Y"),
                            pl.col("status").str.strip_chars().str.to_lowercase())
              .filter(pl.col("amount") > 0)
              .filter(pl.col("order_date") <= pl.date(2026, 12, 31))
              .filter(pl.col("amount") <= OUTLIER_LIMIT))
    return (orders.join(cust, on="customer_id", how="inner", validate="m:1")
            .filter(pl.col("status") == "completed")
            .with_columns(pl.col("order_date").dt.month().alias("month"))
            .group_by("city", "month")
            .agg(pl.col("amount").sum().round(2).alias("revenue"))
            .sort("city", "month"))


def polars_pivot():
    return build_plan().collect().pivot(on="month", index="city", values="revenue")


def pandas_run():
    with contextlib.redirect_stdout(io.StringIO()):   # pandas skriptinin çapını gizlədir
        return runpy.run_path("clean_pandas.py")


print("=== Polars optimallaşdırılmış plan (explain) ===")
print(build_plan().explain(optimized=True))

# 1) Nəticələr eynidirmi?
pl_pv = polars_pivot().to_pandas().set_index("city")
pl_pv.columns = pl_pv.columns.astype(int)
pl_pv = pl_pv.sort_index()[sorted(pl_pv.columns)]
pd_pv = pandas_run()["pivot"]
pd_pv.columns.name = None
pd_pv.columns = pd_pv.columns.astype(int)
pd.testing.assert_frame_equal(pd_pv, pl_pv, check_dtype=False, atol=0.01)
print("\npandas və Polars pivotları EYNİDİR ✔")

# 2) Vaxt: hər biri 3 dəfə, orta
def bench(fn, k=3):
    ts = []
    for _ in range(k):
        t = time.perf_counter(); fn(); ts.append(time.perf_counter() - t)
    return sum(ts) / k, ts

pd_mean, pd_ts = bench(pandas_run)
pl_mean, pl_ts = bench(polars_pivot)
print(f"pandas: orta {pd_mean:.3f} s  {[round(x, 3) for x in pd_ts]}")
print(f"Polars: orta {pl_mean:.3f} s  {[round(x, 3) for x in pl_ts]}")
print(f"Polars {pd_mean / pl_mean:.1f} dəfə sürətlidir")