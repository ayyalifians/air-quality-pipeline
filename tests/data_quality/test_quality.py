import duckdb
import numpy as np
import pandas as pd
import pytest

from src import config
from src.modeling.load import load
from src.transformation.clean import clean
from src.validation.contract import read_raw, validate


def sample():
    df = pd.DataFrame({"city": ["Surabaya"] * 5,
                       "observed_at": pd.date_range("2026-01-01", periods=5, freq="h")})
    for col in config.POLLUTANTS:
        df[col] = 10.0
    df["source_file"] = "uji.parquet"
    df["ingested_at"] = "2026-01-01T00:00:00+00:00"
    return df


def test_negative_value_quarantined_with_reason():
    df = sample()
    df.loc[1, "pm2_5"] = -5
    valid, rejected = validate(df)
    assert len(valid) == 4
    assert "pm2_5_di_luar_rentang" in rejected.iloc[0]["reject_reason"]


def test_missing_column_fails():
    with pytest.raises(ValueError):
        validate(sample().drop(columns="ozone"))


def test_threshold_stops_pipeline():
    df = sample()
    df["pm2_5"] = np.nan
    with pytest.raises(ValueError):
        validate(df, max_invalid_ratio=0.05)


def test_corrupt_file_is_named(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "DATA_DIR", tmp_path)
    folder = tmp_path / "raw" / "city=Surabaya"
    folder.mkdir(parents=True)
    sample().drop(columns="ozone").to_parquet(folder / "rusak.parquet")
    with pytest.raises(ValueError, match="rusak.parquet"):
        read_raw()


def test_clean_removes_duplicates():
    df = pd.concat([sample(), sample()])
    assert len(clean(df)) == 5


def test_load_is_idempotent(tmp_path):
    db = tmp_path / "t.duckdb"
    df = clean(sample())
    assert load(df, db) == 5
    assert load(df, db) == 5
    df["pm2_5"] = 99.0  # data direvisi sumber
    load(df, db)
    con = duckdb.connect(str(db))
    assert con.execute("SELECT AVG(pm2_5) FROM fact_air_quality").fetchone()[0] == 99
    con.close()
