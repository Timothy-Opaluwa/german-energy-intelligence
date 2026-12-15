import json
from pathlib import Path

from google.cloud import bigquery
from google.cloud import storage


def main():
    config = json.loads(
        Path("config/cloud.json").read_text(
            encoding="utf-8"
        )
    )

    project_id = config["project_id"]
    location = config["location"]
    bucket_name = config["bucket_name"]
    dataset_id = config["raw_dataset"]

    files = list(
        Path("data/dlt_pilot/german_energy_pilot/"
             "smard_observations").glob("*.parquet")
    )

    if len(files) != 1:
        raise RuntimeError(
            "Expected exactly one pilot Parquet file"
        )

    local_file = files[0]

    object_name = (
        "pilot/smard_observations/"
        "solar_sample.parquet"
    )

    storage_client = storage.Client(
        project=project_id
    )

    bucket = storage_client.bucket(bucket_name)
    blob = bucket.blob(object_name)

    print("Uploading:", local_file.name)

    blob.upload_from_filename(
        str(local_file)
    )

    blob.reload()

    source_uri = (
        f"gs://{bucket_name}/{object_name}"
    )

    print("Cloud URI:", source_uri)
    print("Uploaded bytes:", blob.size)

    if blob.size != local_file.stat().st_size:
        raise RuntimeError(
            "Uploaded file size mismatch"
        )

    bq_client = bigquery.Client(
        project=project_id,
        location=location,
    )

    table_id = (
        f"{project_id}.{dataset_id}."
        "smard_observations_pilot"
    )

    job_config = bigquery.LoadJobConfig(
        source_format=bigquery.SourceFormat.PARQUET,
        write_disposition=(
            bigquery.WriteDisposition.WRITE_TRUNCATE
        ),
        time_partitioning=bigquery.TimePartitioning(
            type_=bigquery.TimePartitioningType.DAY,
            field="timestamp_utc",
        ),
        clustering_fields=[
            "filter_id",
            "region",
        ],
    )

    print("\nLoading into BigQuery:", table_id)

    job = bq_client.load_table_from_uri(
        source_uri,
        table_id,
        job_config=job_config,
        location=location,
    )

    job.result()

    table = bq_client.get_table(table_id)

    print("\nLoad job:", job.job_id)
    print("Loaded rows:", job.output_rows)
    print("Table rows:", table.num_rows)
    print("Table bytes:", table.num_bytes)
    print("Partition field:",
          table.time_partitioning.field)
    print("Clustering:", table.clustering_fields)

    if table.num_rows != 672:
        raise RuntimeError(
            "Unexpected warehouse row count"
        )

    print("\nCloud ingestion pilot: PASS")


if __name__ == "__main__":
    main()
