"""Cleaning: duplikasi, missing value, flag outlier, fitur waktu."""
import logging

import pandas as pd

from src import config

log = logging.getLogger(__name__)


def clean(df):
    df = df.drop_duplicates(["city", "observed_at"], keep="last")
    df = df.sort_values(["city", "observed_at"]).reset_index(drop=True)
    df["city"] = df["city"].str.strip().str.title()
    for col in config.POLLUTANTS:
        # interpolasi hanya celah pendek (maks 3 jam), per kota
        df[col] = df.groupby("city")[col].transform(
            lambda s: s.interpolate(limit=3, limit_area="inside"))
    q = df.groupby("city")["pm2_5"]
    q1, q3 = q.transform("quantile", 0.25), q.transform("quantile", 0.75)
    # outlier hanya ditandai, tidak dihapus: bisa jadi episode polusi nyata
    df["is_outlier"] = df["pm2_5"] > q3 + 1.5 * (q3 - q1)
    df["date_key"] = df["observed_at"].dt.strftime("%Y%m%d").astype(int)
    df["hour_key"] = df["observed_at"].dt.hour
    return df


def run():
    df = clean(pd.read_parquet(config.DATA_DIR / "validated" / "air_quality.parquet"))
    folder = config.DATA_DIR / "processed"
    folder.mkdir(parents=True, exist_ok=True)
    df.to_parquet(folder / "air_quality.parquet", index=False)
    log.info("Hasil transformasi: %s baris, outlier %s", len(df), int(df["is_outlier"].sum()))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
