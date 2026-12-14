"""Ambil sampel data bersih untuk diunggah ke repository."""
import pandas as pd

from src import config

df = pd.read_parquet(config.DATA_DIR / "processed" / "air_quality.parquet")
(config.DATA_DIR / "sample").mkdir(parents=True, exist_ok=True)
df.groupby("city").head(48).to_csv(config.DATA_DIR / "sample" / "sample.csv", index=False)
