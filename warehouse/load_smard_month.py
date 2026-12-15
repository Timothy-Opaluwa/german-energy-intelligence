import argparse
import json
from pathlib import Path

import pyarrow.parquet as pq

from google.cloud import bigquery
from google.cloud import storage

from ingestion.date_ranges import month_bounds
from ingestion.validate_monthly_smard import validate_month


def load_month(period):
    start, end = month_bounds(period)

    validate_month(period)

    config = json.loads(
        Path("config/cloud.json").read_text(
            encoding="utf-8"
        )
    )

    project = config["project_id"]
    location = config["location"]
    bucket_name = config["bucket_name"]
    dataset = config["raw_dataset"]

    batch_name = period.replace("-", "_")

    directory = Path(
        f"data/historical/smard/"
        f"smard_{batch_name}/"
        "smard_observations"
    )

    files = sorted(directory.glob("*.parquet"))

    expected_rows = sum(
        pq.ParquetFile(path).metadata.num_rows
        for path in files
    )

    storage_client = storage.Client(
        project=project
    )

    bucket = storage_client.bucket(bucket_name)

    source_uris = []

    for index, path in enumerate(files):
        object_name = (
            f"bronze/smard/period={period}/"
            f"part-{index:04d}.parquet"
        )

        blob = bucket.blob(object_name)

        blob.upload_from_filename(str(path))
        blob.reload()

        if blob.size != path.stat().st_size:
            raise RuntimeError(
                "Uploaded file size mismatch"
            )

        uri = f"gs://{bucket_name}/{object_name}"

        source_uris.append(uri)

        print("Uploaded:", uri)

    client = bigquery.Client(
        project=project,
        location=location,
    )

    staging_table = (
        f"{project}.{dataset}."
        f"stg_smard_{batch_name}"
    )

    target_table = (
        f"{project}.{dataset}."
        "smard_observations"
    )

    load_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=(
            bigquery.WriteDisposition.WRITE_TRUNCATE
        ),
    )

    load_job = client.load_table_from_uri(
        source_uris,
        staging_table,
        job_config=load_config,
        location=location,
    )

    load_job.result()

    staging = client.get_table(staging_table)

    print("Expected rows:", expected_rows)
    print("Staging rows:", staging.num_rows)

    if staging.num_rows != expected_rows:
        raise RuntimeError(
            "Staging row count mismatch"
        )

    parameters = [
        bigquery.ScalarQueryParameter(
            "start", "TIMESTAMP", start
        ),
        bigquery.ScalarQueryParameter(
            "end", "TIMESTAMP", end
        ),
    ]

    query_config = bigquery.QueryJobConfig(
        query_parameters=parameters,
        maximum_bytes_billed=1073741824,
    )

    merge_sql = f"""
    MERGE `{target_table}` AS T
    USING `{staging_table}` AS S

    ON T.filter_id = S.filter_id
       AND T.region = S.region
       AND T.timestamp_utc = S.timestamp_utc
       AND T.timestamp_utc >= @start
       AND T.timestamp_utc < @end

    WHEN MATCHED THEN
        UPDATE SET
            energy_type = S.energy_type,
            metric = S.metric,
            category = S.category,
            resolution = S.resolution,
            reported_value = S.reported_value,
            unit = S.unit,
            source_chunk_timestamp =
                S.source_chunk_timestamp,
            source_url = S.source_url,
            source_attribution =
                S.source_attribution,
            ingested_at = S.ingested_at,
            _dlt_load_id = S._dlt_load_id,
            _dlt_id = S._dlt_id

    WHEN NOT MATCHED THEN
        INSERT (
            timestamp_utc,
            filter_id,
            energy_type,
            metric,
            category,
            region,
            resolution,
            reported_value,
            unit,
            source_chunk_timestamp,
            source_url,
            source_attribution,
            ingested_at,
            _dlt_load_id,
            _dlt_id
        )
        VALUES (
            S.timestamp_utc,
            S.filter_id,
            S.energy_type,
            S.metric,
            S.category,
            S.region,
            S.resolution,
            S.reported_value,
            S.unit,
            S.source_chunk_timestamp,
            S.source_url,
            S.source_attribution,
            S.ingested_at,
            S._dlt_load_id,
            S._dlt_id
        )
    """

    merge_job = client.query(
        merge_sql,
        job_config=query_config,
        location=location,
    )

    merge_job.result()

    print(
        "Affected rows:",
        merge_job.num_dml_affected_rows
    )

    verification_sql = f"""
    SELECT
        COUNT(*) AS total_rows,
        COUNT(DISTINCT TO_JSON_STRING(STRUCT(
            filter_id,
            region,
            timestamp_utc
        ))) AS unique_keys
    FROM `{target_table}`
    WHERE timestamp_utc >= @start
      AND timestamp_utc < @end
    """

    result = next(iter(
        client.query(
            verification_sql,
            job_config=query_config,
            location=location,
        ).result()
    ))

    print("Warehouse rows:", result.total_rows)
    print("Unique keys:", result.unique_keys)

    if (
        result.total_rows != expected_rows
        or result.unique_keys != expected_rows
    ):
        raise RuntimeError(
            "Warehouse reconciliation failed"
        )

    client.delete_table(
        staging_table,
        not_found_ok=True,
    )

    print("Staging table removed")
    print("Period:", period)
    print("Warehouse publication: PASS")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--period",
        required=True,
    )

    args = parser.parse_args()

    load_month(args.period)


if __name__ == "__main__":
    main()
