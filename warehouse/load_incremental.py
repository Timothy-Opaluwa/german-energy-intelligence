import argparse
import json
from pathlib import Path
from uuid import uuid4

from google.cloud import bigquery
from google.cloud import storage

from ingestion.incremental_windows import (
    incremental_bounds,
)

from ingestion.validate_incremental import (
    DATASETS,
    validate_incremental,
)


def load_incremental(
    directory,
    dataset,
    start,
    end,
    station_id=None,
):
    directory = Path(directory).resolve()

    spec = DATASETS[dataset]

    expected_rows = validate_incremental(
        directory,
        dataset,
        start,
        end,
        station_id,
    )

    config = json.loads(
        Path("config/cloud.json").read_text(
            encoding="utf-8"
        )
    )

    project = config["project_id"]
    location = config["location"]
    raw_dataset = config["raw_dataset"]

    storage_client = storage.Client(
        project=project
    )

    bq_client = bigquery.Client(
        project=project,
        location=location,
    )

    bucket = storage_client.bucket(
        config["bucket_name"]
    )

    table_name = spec["table"]
    timestamp_field = spec["timestamp"]
    keys = spec["keys"]

    batch_name = directory.parent.name

    target = (
        f"{project}.{raw_dataset}.{table_name}"
    )

    staging = (
        f"{project}.{raw_dataset}."
        f"stg_inc_{uuid4().hex[:12]}"
    )

    target_table = bq_client.get_table(target)

    columns = [
        field.name
        for field in target_table.schema
    ]

    files = sorted(directory.glob("*.parquet"))

    uris = []

    print("\nUploading incremental bronze files")

    for index, path in enumerate(files):

        object_name = (
            f"bronze/incremental/{table_name}/"
            f"batch={batch_name}/"
            f"part-{index:04d}.parquet"
        )

        blob = bucket.blob(object_name)

        blob.upload_from_filename(str(path))
        blob.reload()

        if blob.size != path.stat().st_size:
            raise RuntimeError(
                "Uploaded file size mismatch"
            )

        uri = (
            f"gs://{bucket.name}/{object_name}"
        )

        uris.append(uri)

        print("Uploaded:", uri)

    load_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=(
            bigquery.WriteDisposition.WRITE_TRUNCATE
        ),
        schema=target_table.schema,
    )

    print("\nLoading staging table:", staging)

    load_job = bq_client.load_table_from_uri(
        uris,
        staging,
        job_config=load_config,
        location=location,
    )

    load_job.result()

    staging_table = bq_client.get_table(staging)

    staging_rows = staging_table.num_rows

    print("Expected rows:", expected_rows)
    print("Staging rows:", staging_rows)

    if staging_rows != expected_rows:
        raise RuntimeError(
            "Staging row count mismatch"
        )

    join_condition = " AND ".join(
        f"T.`{key}` = S.`{key}`"
        for key in keys
    )

    update_columns = [
        column
        for column in columns
        if column not in keys
    ]

    update_clause = ",\n".join(
        f"T.`{column}` = S.`{column}`"
        for column in update_columns
    )

    insert_columns = ", ".join(
        f"`{column}`"
        for column in columns
    )

    insert_values = ", ".join(
        f"S.`{column}`"
        for column in columns
    )

    key_struct = ", ".join(
        f"`{key}`"
        for key in keys
    )

    sql = f"""
    BEGIN TRANSACTION;

    ASSERT (
        SELECT COUNT(*)
        FROM `{staging}`
        WHERE `{timestamp_field}` >= @start
          AND `{timestamp_field}` < @end
    ) = @expected_rows
    AS 'Invalid staging timestamp boundaries';

    ASSERT (
        SELECT COUNT(
            DISTINCT TO_JSON_STRING(
                STRUCT({key_struct})
            )
        )
        FROM `{staging}`
    ) = @expected_rows
    AS 'Duplicate staging business keys';

    MERGE `{target}` AS T
    USING `{staging}` AS S

    ON {join_condition}
       AND T.`{timestamp_field}` >= @start
       AND T.`{timestamp_field}` < @end

    WHEN MATCHED
        AND (
            T.ingested_at IS NULL
            OR S.ingested_at >= T.ingested_at
        )
    THEN UPDATE SET
        {update_clause}

    WHEN NOT MATCHED THEN
        INSERT ({insert_columns})
        VALUES ({insert_values});

    ASSERT (
        SELECT COUNT(*)
        FROM `{target}` AS T
        INNER JOIN `{staging}` AS S
            ON {join_condition}
        WHERE T.`{timestamp_field}` >= @start
          AND T.`{timestamp_field}` < @end
    ) = @expected_rows
    AS 'Warehouse reconciliation failed';

    COMMIT TRANSACTION;
    """

    query_config = bigquery.QueryJobConfig(
        maximum_bytes_billed=1073741824,
        query_parameters=[
            bigquery.ScalarQueryParameter(
                "start", "TIMESTAMP", start
            ),
            bigquery.ScalarQueryParameter(
                "end", "TIMESTAMP", end
            ),
            bigquery.ScalarQueryParameter(
                "expected_rows",
                "INT64",
                expected_rows,
            ),
        ],
    )

    print("\nExecuting transactional MERGE")

    query_job = bq_client.query(
        sql,
        job_config=query_config,
        location=location,
    )

    query_job.result()

    verify_sql = f"""
    SELECT
        COUNT(*) AS matched_rows,
        COUNT(
            DISTINCT TO_JSON_STRING(
                STRUCT(
                    {", ".join(
                        f"T.`{key}`"
                        for key in keys
                    )}
                )
            )
        ) AS unique_keys
    FROM `{target}` AS T
    INNER JOIN `{staging}` AS S
        ON {join_condition}
    WHERE T.`{timestamp_field}` >= @start
      AND T.`{timestamp_field}` < @end
    """

    verify_config = bigquery.QueryJobConfig(
        maximum_bytes_billed=1073741824,
        query_parameters=[
            bigquery.ScalarQueryParameter(
                "start", "TIMESTAMP", start
            ),
            bigquery.ScalarQueryParameter(
                "end", "TIMESTAMP", end
            ),
        ],
    )

    result = next(
        iter(
            bq_client.query(
                verify_sql,
                job_config=verify_config,
                location=location,
            ).result()
        )
    )

    print("\nWarehouse reconciliation")
    print("Expected keys:", expected_rows)
    print("Matched rows:", result.matched_rows)
    print("Unique keys:", result.unique_keys)

    if (
        result.matched_rows != expected_rows
        or result.unique_keys != expected_rows
    ):
        raise RuntimeError(
            "Warehouse verification failed"
        )

    bq_client.delete_table(
        staging,
        not_found_ok=True,
    )

    print("Staging table removed")
    print("Incremental publication: PASS")

    return expected_rows


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        required=True,
        choices=list(DATASETS),
    )

    parser.add_argument(
        "--mode",
        required=True,
        choices=["daily", "catchup"],
    )

    parser.add_argument(
        "--batch",
        required=True,
    )

    parser.add_argument("--as-of")
    parser.add_argument("--station")

    args = parser.parse_args()

    start, end = incremental_bounds(
        args.dataset,
        args.mode,
        args.as_of,
    )

    directory = (
        Path("data/incremental")
        / args.batch
        / DATASETS[args.dataset]["table"]
    )

    load_incremental(
        directory,
        args.dataset,
        start,
        end,
        args.station,
    )


if __name__ == "__main__":
    main()
