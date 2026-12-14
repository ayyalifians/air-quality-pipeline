"""EDA + model prediksi rata-rata PM2.5 harian H+1, dibaca dari warehouse."""
import json
import logging
import os
from pathlib import Path

import duckdb
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score

from src import config

log = logging.getLogger(__name__)
OUT = Path(os.getenv("REPORT_DIR", "reports"))
FEATURES = ["city_key", "pm2_5", "lag1", "lag7", "roll7", "month", "dow"]


def daily(db_path):
    con = duckdb.connect(str(db_path), read_only=True)
    try:
        return con.execute("""
            SELECT city_key, city, full_date, AVG(pm2_5) AS pm2_5, COUNT(*) AS n_hours
            FROM fact_air_quality JOIN dim_city USING (city_key) JOIN dim_date USING (date_key)
            GROUP BY ALL HAVING COUNT(*) >= 18
            ORDER BY city_key, full_date""").df()
    finally:
        con.close()


def make_features(df):
    parts = []
    for _, g in df.groupby("city_key"):
        g = g.set_index(pd.to_datetime(g["full_date"])).asfreq("D")  # hari bolong = NaN
        s = g["pm2_5"]
        g["lag1"], g["lag7"] = s.shift(1), s.shift(7)
        g["roll7"] = s.rolling(7).mean()
        g["month"], g["dow"] = g.index.month, g.index.dayofweek
        g["target"] = s.shift(-1)
        parts.append(g.dropna(subset=[*FEATURES, "target"]))
    return pd.concat(parts)


def train(data):
    cut = data.index.to_series().quantile(0.8)  # split berdasarkan waktu, bukan acak
    tr, te = data[data.index < cut], data[data.index >= cut]
    model = RandomForestRegressor(n_estimators=200, min_samples_leaf=5, random_state=42)
    model.fit(tr[FEATURES], tr["target"])

    def score(pred):
        return {"MAE": round(float(mean_absolute_error(te["target"], pred)), 3),
                "RMSE": round(float(mean_squared_error(te["target"], pred) ** 0.5), 3),
                "R2": round(float(r2_score(te["target"], pred)), 3)}

    return {"train_rows": len(tr), "test_rows": len(te),
            "baseline_persistence": score(te["pm2_5"]),
            "random_forest": score(model.predict(te[FEATURES]))}


def run():
    OUT.mkdir(parents=True, exist_ok=True)
    df = daily(config.DB_PATH)
    metrics = train(make_features(df))
    (OUT / "metrics.json").write_text(json.dumps(metrics, indent=2))
    df.groupby("city")["pm2_5"].mean().sort_values().plot.barh(title="Rata-rata PM2.5 (ug/m3)")
    plt.tight_layout()
    plt.savefig(OUT / "pm25_per_kota.png")
    plt.close()
    df.pivot(index="full_date", columns="city", values="pm2_5").rolling(7).mean().plot(
        figsize=(11, 4), title="Tren PM2.5 (rata-rata bergerak 7 hari)")
    plt.tight_layout()
    plt.savefig(OUT / "tren_pm25.png")
    plt.close()
    log.info("Metrik: %s", metrics)


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
