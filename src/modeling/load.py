"""Muat data bersih ke Star Schema DuckDB secara idempotent (upsert)."""
import logging
from pathlib import Path

import duckdb
import pandas as pd

from src import config

log = logging.getLogger(__name__)
SQL = Path(__file__).resolve().parents[2] / "sql" / "star_schema.sql"


def load(df, db_path):
    cities = pd.DataFrame(
        [(i, c, lat, lon) for i, (c, (lat, lon)) in enumerate(config.CITIES.items(), 1)],
        columns=["city_key", "city", "latitude", "longitude"])
    con = duckdb.connect(str(db_path))
    try:
        con.execute(SQL.read_text())
        con.register("stg", df)
        con.register("cities", cities)
        con.execute("BEGIN")
        con.execute("INSERT OR IGNORE INTO dim_city SELECT * FROM cities")
        con.execute("""
            INSERT OR IGNORE INTO dim_date
            SELECT DISTINCT date_key, CAST(observed_at AS DATE), year(observed_at),
                   month(observed_at), day(observed_at), dayname(observed_at),
                   isodow(observed_at) IN (6, 7)
            FROM stg""")
        con.execute("""
            INSERT OR IGNORE INTO dim_time
            SELECT h, CASE WHEN h < 6 THEN 'dini_hari' WHEN h < 12 THEN 'pagi'
                           WHEN h < 18 THEN 'siang_sore' ELSE 'malam' END
            FROM range(24) t(h)""")
        con.execute("""
            INSERT OR REPLACE INTO fact_air_quality
            SELECT c.city_key, s.date_key, s.hour_key, s.pm2_5, s.pm10, s.carbon_monoxide,
                   s.nitrogen_dioxide, s.sulphur_dioxide, s.ozone, s.is_outlier,
                   s.source_file, s.ingested_at
            FROM stg s JOIN dim_city c USING (city)""")
        con.execute("COMMIT")
        return con.execute("SELECT COUNT(*) FROM fact_air_quality").fetchone()[0]
    finally:
        con.close()


def run():
    df = pd.read_parquet(config.DATA_DIR / "processed" / "air_quality.parquet")
    log.info("Isi fact_air_quality: %s baris", load(df, config.DB_PATH))


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
