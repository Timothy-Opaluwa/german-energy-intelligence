
from datetime import timedelta

import pendulum

from airflow.sdk import DAG
from airflow.providers.standard.operators.bash import (
    BashOperator,
)
from airflow.providers.standard.operators.empty import (
    EmptyOperator,
)


PROJECT_ROOT = "/opt/project"

PIPELINE_PYTHON = "/opt/venvs/pipeline/bin/python"

DBT_EXECUTABLE = "/opt/venvs/dbt/bin/dbt"

AS_OF = (
    "{{ data_interval_end"
    ".in_timezone('Europe/Berlin')"
    ".to_date_string() }}"
)


default_args = {
    "owner": "data-engineering",
    "retries": 2,
    "retry_delay": timedelta(minutes=5),
}


def ingestion_command(dataset):

    return (
        f"{PIPELINE_PYTHON} "
        "-m ingestion.run_incremental_pipeline "
        "--mode daily "
        f"--dataset {dataset} "
        f"--as-of {AS_OF} "
        "--apply"
    )


with DAG(
    dag_id="german_energy_intelligence",
    description=(
        "Daily German electricity and weather "
        "data ingestion and analytics pipeline"
    ),
    start_date=pendulum.datetime(
        2026,
        12,
        18,
        tz="Europe/Berlin",
    ),
    schedule="0 8 * * *",
    catchup=False,
    max_active_runs=1,
    max_active_tasks=1,
    default_args=default_args,
    is_paused_upon_creation=True,
    tags=[
        "energy",
        "weather",
        "gcp",
        "bigquery",
        "dbt",
    ],
) as dag:

    ingest_smard = BashOperator(
        task_id="ingest_smard",
        bash_command=ingestion_command("smard"),
        cwd=PROJECT_ROOT,
        execution_timeout=timedelta(minutes=45),
    )

    ingest_dwd_wind = BashOperator(
        task_id="ingest_dwd_wind",
        bash_command=ingestion_command("dwd_wind"),
        cwd=PROJECT_ROOT,
        execution_timeout=timedelta(hours=2),
    )

    ingest_dwd_solar = BashOperator(
        task_id="ingest_dwd_solar",
        bash_command=ingestion_command("dwd_solar"),
        cwd=PROJECT_ROOT,
        execution_timeout=timedelta(hours=2),
    )

    dbt_build = BashOperator(
        task_id="dbt_build",
        bash_command=(
            f"{DBT_EXECUTABLE} --no-partial-parse build "
            "--project-dir /opt/project/transformations "
            "--profiles-dir /opt/dbt-profile "
            "--target dev"
        ),
        cwd=PROJECT_ROOT,
        execution_timeout=timedelta(minutes=45),
    )

    analytics_ready = EmptyOperator(
        task_id="analytics_ready",
    )

    (
        ingest_smard
        >> ingest_dwd_wind
        >> ingest_dwd_solar
        >> dbt_build
        >> analytics_ready
    )
