import os
from pathlib import Path

DATA_DIR = Path(os.getenv("DATA_DIR", "data"))
DB_PATH = DATA_DIR / "warehouse.duckdb"
API_URL = "https://air-quality-api.open-meteo.com/v1/air-quality"
START_DATE = os.getenv("START_DATE", "2025-01-01")
CITIES = {
    "Jakarta": (-6.2088, 106.8456),
    "Surabaya": (-7.2575, 112.7521),
    "Bandung": (-6.9175, 107.6191),
    "Semarang": (-6.9667, 110.4167),
    "Medan": (3.5952, 98.6722),
}
POLLUTANTS = ["pm2_5", "pm10", "carbon_monoxide", "nitrogen_dioxide", "sulphur_dioxide", "ozone"]
