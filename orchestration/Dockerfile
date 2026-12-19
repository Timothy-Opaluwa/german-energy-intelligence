
FROM apache/airflow:3.1.0-python3.12

USER root

RUN mkdir -p /opt/venvs \
    && chown -R airflow:0 /opt/venvs \
    && chmod -R g+rwX /opt/venvs

USER airflow

COPY --chown=airflow:0 requirements.txt /tmp/requirements-pipeline.txt
COPY --chown=airflow:0 requirements-dbt.txt /tmp/requirements-dbt.txt

RUN python -m venv /opt/venvs/pipeline \
    && /opt/venvs/pipeline/bin/pip install --no-cache-dir \
        -r /tmp/requirements-pipeline.txt \
    && /opt/venvs/pipeline/bin/pip check

RUN python -m venv /opt/venvs/dbt \
    && /opt/venvs/dbt/bin/pip install --no-cache-dir \
        -r /tmp/requirements-dbt.txt \
    && /opt/venvs/dbt/bin/pip check
