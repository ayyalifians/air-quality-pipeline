"""Grafik pola jam/bulan, dampak cleaning, dan riwayat kesehatan data."""
import os
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src import config

OUT = Path(os.getenv("REPORT_DIR", "reports"))


def read(folder):
    return pd.read_parquet(config.DATA_DIR / folder / "air_quality.parquet")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    valid, bad, clean = read("validated"), read("quarantine"), read("processed")

    con = duckdb.connect(str(config.DB_PATH), read_only=True)
    for column, table, key in [("hour_key", "fact_air_quality", "jam"),
                               ("month", "fact_air_quality JOIN dim_date USING (date_key)",
                                "bulan")]:
        df = con.execute(
            f"SELECT {column}, AVG(pm2_5) AS pm25 FROM {table} GROUP BY 1 ORDER BY 1").df()
        df.plot.bar(x=column, y="pm25", legend=False, title=f"Rata-rata PM2.5 per {key}")
        plt.xlabel(key)
        plt.ylabel("ug/m3")
        plt.tight_layout()
        plt.savefig(OUT / f"pola_{key}.png")
        plt.close()
    con.close()

    filled = sum(int(valid[c].isna().sum() - clean[c].isna().sum()) for c in config.POLLUTANTS)
    summary = {
        "waktu": pd.Timestamp.now(tz="Asia/Jakarta").isoformat(timespec="seconds"),
        "baris_valid": len(valid),
        "baris_dikarantina": len(bad),
        "duplikat_dibuang": len(valid) - len(clean),
        "nilai_diinterpolasi": filled,
        "outlier_ditandai": int(clean["is_outlier"].sum()),
        "rata_pm25_semua": round(clean["pm2_5"].mean(), 3),
        "rata_pm25_tanpa_outlier": round(clean.loc[~clean["is_outlier"], "pm2_5"].mean(), 3),
        "data_terbaru": str(clean["observed_at"].max()),
    }
    history = OUT / "run_history.csv"
    pd.DataFrame([summary]).to_csv(history, mode="a", header=not history.exists(), index=False)
    for name, value in summary.items():
        print(f"{name}: {value}")


if __name__ == "__main__":
    main()
