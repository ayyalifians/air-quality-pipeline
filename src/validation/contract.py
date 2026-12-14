"""Kontrak data + karantina baris tidak valid beserta alasannya."""
import logging

import pandas as pd

from src import config

log = logging.getLogger(__name__)

REQUIRED = ["city", "observed_at", *config.POLLUTANTS]
RANGES = {  # satuan ug/m3, batas kewajaran fisik (asumsi proyek)
    "pm2_5": (0, 1000), "pm10": (0, 2000), "carbon_monoxide": (0, 50000),
    "nitrogen_dioxide": (0, 2000), "sulphur_dioxide": (0, 2000), "ozone": (0, 1000),
}


def validate(df, max_invalid_ratio=None):
    """Kembalikan (valid, ditolak). Gagal keras bila skema salah."""
    missing = set(REQUIRED) - set(df.columns)
    if missing:
        raise ValueError(f"Skema tidak sesuai, kolom hilang: {sorted(missing)}")
    df = df.copy()
    reason = pd.Series("", index=df.index)

    def flag(mask, text):
        reason.loc[mask] += text + ";"

    flag(~df["city"].isin(list(config.CITIES)), "kota_tidak_dikenal")
    df["observed_at"] = pd.to_datetime(df["observed_at"], errors="coerce")
    flag(df["observed_at"].isna(), "waktu_tidak_valid")
    flag(df["pm2_5"].isna(), "pm2_5_kosong")
    for col, (low, high) in RANGES.items():
        number = pd.to_numeric(df[col], errors="coerce")
        flag(number.isna() & df[col].notna(), f"{col}_bukan_angka")
        flag((number < low) | (number > high), f"{col}_di_luar_rentang")
        df[col] = number
    bad = reason != ""
    rejected = df[bad].assign(reject_reason=reason[bad])
    if max_invalid_ratio is not None and len(df) and bad.mean() > max_invalid_ratio:
        raise ValueError(
            f"Data tidak valid {bad.mean():.1%} melebihi ambang {max_invalid_ratio:.0%}")
    return df[~bad], rejected


def read_raw():
    files = sorted((config.DATA_DIR / "raw").glob("city=*/*.parquet"))
    if not files:
        raise FileNotFoundError("Belum ada data mentah, jalankan ingestion dulu")
    parts = []
    for f in files:
        part = pd.read_parquet(f)
        missing = set(REQUIRED) - set(part.columns)
        if missing:
            raise ValueError(f"Skema tidak sesuai di {f}, kolom hilang: {sorted(missing)}")
        parts.append(part.assign(source_file=f.relative_to(config.DATA_DIR).as_posix()))
    return pd.concat(parts, ignore_index=True)


def run():
    valid, rejected = validate(read_raw())
    for name, df in (("validated", valid), ("quarantine", rejected)):
        folder = config.DATA_DIR / name
        folder.mkdir(parents=True, exist_ok=True)
        df.to_parquet(folder / "air_quality.parquet", index=False)
    log.info("Valid %s, dikarantina %s", len(valid), len(rejected))
    ratio = len(rejected) / (len(valid) + len(rejected))
    if ratio > 0.05:
        raise ValueError(f"Data tidak valid {ratio:.1%} > 5%, pipeline dihentikan")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
