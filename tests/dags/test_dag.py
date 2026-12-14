import pytest

pytest.importorskip("airflow")
from airflow.models import DagBag  # noqa: E402


def test_dag_loads_and_has_dependencies():
    bag = DagBag(dag_folder="dags", include_examples=False)
    assert not bag.import_errors
    dag = bag.dags["air_quality_pipeline"]
    assert len(dag.tasks) == 5
    assert dag.get_task("validate").upstream_task_ids == {"ingest"}
    assert dag.get_task("analyze").upstream_task_ids == {"load_warehouse"}
