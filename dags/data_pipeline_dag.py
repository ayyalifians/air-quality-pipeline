from datetime import datetime, timedelta

from airflow import DAG
from airflow.operators.python import PythonOperator

from src.analytics import forecast
from src.ingestion import open_meteo
from src.modeling import load
from src.monitoring.alerts import on_failure
from src.transformation import clean
from src.validation import contract

default_args = {
    "owner": "kelompok",
    "retries": 2,
    "retry_delay": timedelta(minutes=1),
    "on_failure_callback": on_failure,
}

with DAG(
    dag_id="air_quality_pipeline",
    start_date=datetime(2026, 12, 1),
    schedule="0 6 * * *",
    catchup=False,
    max_active_runs=1,
    default_args=default_args,
    tags=["final-project"],
) as dag:
    steps = [("ingest", open_meteo.run), ("validate", contract.run),
             ("transform", clean.run), ("load_warehouse", load.run),
             ("analyze", forecast.run)]
    tasks = [PythonOperator(task_id=name, python_callable=fn) for name, fn in steps]
    for upstream, downstream in zip(tasks, tasks[1:], strict=False):
        upstream >> downstream
