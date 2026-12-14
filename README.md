# Pipeline Data Kualitas Udara 5 Kota Indonesia

## Masalah
Bagaimana pola PM2.5 antar kota dan waktu, dan dapatkah rata-rata PM2.5 besok diprediksi?

## Dataset
Open-Meteo Air Quality API (data model CAMS), lihat `docs/data_dictionary.md`.

## Arsitektur dan teknologi
Lihat `docs/architecture.md`. Python, Parquet, DuckDB, Airflow, scikit-learn, Docker, GitHub Actions.

## Instalasi dan menjalankan
    copy .env.example .env
    docker compose up -d --build
    docker compose logs airflow     (cari password user admin)
Buka http://localhost:8080, aktifkan DAG `air_quality_pipeline`, klik Trigger.

## Test
    docker compose exec airflow bash -c "pip install pytest && cd /opt/airflow && python -m pytest tests -v -p no:cacheprovider"

## Menjalankan skrip tambahan
    docker compose exec airflow bash -c "cd /opt/airflow && python -m scripts.extra_report"
    docker compose exec airflow bash -c "cd /opt/airflow && python -m scripts.make_sample"

## Demo gagal
    python -m scripts.simulate_failure inject   (lalu trigger DAG)
    python -m scripts.simulate_failure fix      (lalu Clear task validate)

## Hasil
Isi setelah pipeline dijalankan: `reports/metrics.json`, `reports/run_history.csv`, grafik PNG.

## Sumber data dan atribusi
Open-Meteo Air Quality API, data model CAMS (Copernicus). Lisensi dan tanggal akses: `docs/data_dictionary.md`.

