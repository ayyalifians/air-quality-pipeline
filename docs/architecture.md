# Arsitektur

```mermaid
flowchart LR
  A[Open-Meteo API] --> B[Ingestion] --> C[(Raw Parquet)] --> D{Validasi}
  D -- tidak valid --> Q[(Quarantine)]
  D -- valid --> E[Transformasi] --> F[(DuckDB Star Schema)] --> G[Analisis dan Model]
  H[Airflow DAG] -. mengatur .-> B & D & E & F & G
  H -. gagal .-> I[Log dan Webhook]
```

## Lineage
API Open-Meteo -> `data/raw/city=<kota>/<tanggal>.parquet` -> kolom `source_file` dan `ingested_at`
di `fact_air_quality` -> query `sql/analytics.sql` -> grafik dan `reports/metrics.json`.
Setiap baris fakta dapat ditelusuri ke file mentah asalnya.

## Monitoring dan alerting
Gagal -> retry 2 kali (Airflow) -> `on_failure_callback` -> `data/alerts.log` dan webhook.
Ringkasan kesehatan data per run: `reports/run_history.csv` (`scripts/extra_report.py`).
