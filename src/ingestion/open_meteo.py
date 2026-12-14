"""Ingestion Open-Meteo Air Quality API -> Parquet (data mentah)."""
import json
import logging
import time
from datetime import date, timedelta

import pandas as pd
import requests

from src import config

log = logging.getLogger(__name__)


def fetch(params, retries=5, timeout=30, session=requests, sleep=time.sleep):
    """GET dengan timeout, retry, exponential backoff, dan penanganan rate limit (429)."""
    for attempt in range(retries):
        try:
            r = session.get(config.API_URL, params=params, timeout=timeout)
            if r.status_code == 429 or r.status_code >= 500:
                raise requests.ConnectionError(f"HTTP {r.status_code}")
            r.raise_for_status()  # 4xx lain: salah request, tidak perlu diulang
            return r.json()
        except (requests.ConnectionError, requests.Timeout) as e:
            if attempt == retries - 1:
                raise
            wait = 2**attempt
            log.warning("Percobaan %s gagal (%s), ulangi %ss", attempt + 1, e, wait)
            sleep(wait)


def date_chunks(start, end, days=90):
    """Pecah rentang panjang menjadi potongan (pengganti pagination)."""
    while start <= end:
        stop = min(start + timedelta(days=days - 1), end)
        yield start, stop
        start = stop + timedelta(days=1)


def _watermark_file():
    return config.DATA_DIR / "state" / "watermark.json"


def read_watermarks():
    f = _watermark_file()
    return json.loads(f.read_text()) if f.exists() else {}


def start_from(last, default):
    """Mundur 2 hari dari watermark untuk menangkap data yang direvisi/terlambat."""
    return date.fromisoformat(last) - timedelta(days=2) if last else date.fromisoformat(default)


def to_frame(city, payload):
    df = pd.DataFrame(payload["hourly"]).rename(columns={"time": "observed_at"})
    df["observed_at"] = pd.to_datetime(df["observed_at"])
    df.insert(0, "city", city)
    df["ingested_at"] = pd.Timestamp.now(tz="UTC").isoformat()
    return df


def save_raw(df):
    """Satu file per kota per hari. Menimpa file lama = idempotent."""
    for (city, day), part in df.groupby(["city", df["observed_at"].dt.date]):
        folder = config.DATA_DIR / "raw" / f"city={city}"
        folder.mkdir(parents=True, exist_ok=True)
        part.to_parquet(folder / f"{day}.parquet", index=False)


def run(end=None):
    end = date.fromisoformat(end) if end else date.today() - timedelta(days=1)
    marks = read_watermarks()
    total = 0
    for city, (lat, lon) in config.CITIES.items():
        start = start_from(marks.get(city), config.START_DATE)
        for a, b in date_chunks(start, end):
            payload = fetch({
                "latitude": lat, "longitude": lon,
                "hourly": ",".join(config.POLLUTANTS),
                "start_date": a.isoformat(), "end_date": b.isoformat(),
                "timezone": "Asia/Jakarta",
            })
            df = to_frame(city, payload)
            save_raw(df)
            total += len(df)
            marks[city] = max(b.isoformat(), marks.get(city, ""))
            _watermark_file().parent.mkdir(parents=True, exist_ok=True)
            _watermark_file().write_text(json.dumps(marks, indent=2))
            time.sleep(0.5)  # sopan terhadap rate limit
    log.info("Ingestion selesai: %s baris", total)
    return total


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    run()
