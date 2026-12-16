import argparse
import json
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq

from google.cloud import bigquery
from google.cloud import storage

from ingestion.validate_historical_dwd import (
    validate_station,
)


DATASETS = {
    "dwd_wind_observations": "timestamp_utc",
    "dwd_solar_observations": "measurement_timestamp_utc",
}


def load_station(station_id):
    validate_station(station_id)

    config = json.loads(
        Path("config/cloud.json").read_text(
            encoding="utf-8"
        )
    )

    weather_config = json.loads(
        Path("config/weather_stations.json").read_text(
            encoding="utf-8"
        )
    )

    project = config["project_id"]
    location = config["location"]
    dataset = config["raw_dataset"]

    storage_client = storage.Client(project=project)

    bucket = storage_client.bucket(
        config["bucket_name"]
    )

    client = bigquery.Client(
        project=project,
        location=location,
    )

    root = Path(
        f"data/historical/dwd/dwd_{station_id}"
    )

    start = datetime.fromisoformat(
        weather_config["historical_start"]
    ).replace(tzinfo=timezone.utc)

    from datetime import timedelta

    end = datetime.fromisoformat(
        weather_config["historical_end"]
    ).replace(tzinfo=timezone.utc) + timedelta(days=1)

    for table_name, timestamp_field in DATASETS.items():

        print("\n" + "=" * 65)
        print("Publishing:", table_name)
        print("Station:", station_id)

        files = sorted(
            (root / table_name).glob("*.parquet")
        )

        expected_rows = sum(
            pq.ParquetFile(path).metadata.num_rows
            for path in files
        )

        source_uris = []

        for index, path in enumerate(files):

            object_name = (
                f"bronze/dwd/{table_name}/"
                f"station={station_id}/"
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

            source_uris.append(uri)

            print("Uploaded:", uri)

        target_table = (
            f"{project}.{dataset}.{table_name}"
        )

        staging_table = (
            f"{project}.{dataset}."
            f"stg_{table_name}_{station_id}"
        )

        target = client.get_table(target_table)

        columns = ", ".join(
            f"`{field.name}`"
            for field in target.schema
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
                "station_id", "STRING", station_id
            ),
            bigquery.ScalarQueryParameter(
                "start", "TIMESTAMP", start
            ),
            bigquery.ScalarQueryParameter(
                "end", "TIMESTAMP", end
            ),
            bigquery.ScalarQueryParameter(
                "expected_rows", "INT64", expected_rows
            ),
        ]

        query_config = bigquery.QueryJobConfig(
            query_parameters=parameters,
            maximum_bytes_billed=1073741824,
        )

        sql = f"""
        BEGIN TRANSACTION;

        ASSERT (
            SELECT COUNT(*)
            FROM `{staging_table}`
            WHERE station_id = @station_id
              AND {timestamp_field} >= @start
              AND {timestamp_field} < @end
        ) = @expected_rows
        AS 'Invalid staging observations';

        ASSERT (
            SELECT COUNT(DISTINCT {timestamp_field})
            FROM `{staging_table}`
        ) = @expected_rows
        AS 'Duplicate staging timestamps';

        DELETE FROM `{target_table}`
        WHERE station_id = @station_id
          AND {timestamp_field} >= @start
          AND {timestamp_field} < @end;

        INSERT INTO `{target_table}` ({columns})
        SELECT {columns}
        FROM `{staging_table}`;

        ASSERT (
            SELECT COUNT(*)
            FROM `{target_table}`
            WHERE station_id = @station_id
              AND {timestamp_field} >= @start
              AND {timestamp_field} < @end
        ) = @expected_rows
        AS 'Warehouse row count mismatch';

        COMMIT TRANSACTION;
        """

        client.query(
            sql,
            job_config=query_config,
            location=location,
        ).result()

        verification_sql = f"""
        SELECT
            COUNT(*) AS total_rows,
            COUNT(DISTINCT {timestamp_field}) AS unique_keys
        FROM `{target_table}`
        WHERE station_id = @station_id
          AND {timestamp_field} >= @start
          AND {timestamp_field} < @end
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
        print("Warehouse publication: PASS")

    print("\nStation:", station_id)
    print("Weather publication: SUCCESS")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--station",
        required=True,
    )

    args = parser.parse_args()

    load_station(args.station)


if __name__ == "__main__":
    main()
