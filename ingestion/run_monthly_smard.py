import argparse
from pathlib import Path

import dlt

from ingestion.date_ranges import month_bounds
from ingestion.smard_resources import smard_monthly


def run_month(period):
    month_bounds(period)

    batch_name = period.replace("-", "_")

    output_dir = Path(
        "data/historical/smard"
    ).resolve()

    output_dir.mkdir(
        parents=True,
        exist_ok=True
    )

    pipeline = dlt.pipeline(
        pipeline_name=f"smard_{batch_name}",
        pipelines_dir=str(
            Path("data/dlt_state").resolve()
        ),
        destination=dlt.destinations.filesystem(
            bucket_url=output_dir.as_uri()
        ),
        dataset_name=f"smard_{batch_name}",
    )

    load_info = pipeline.run(
        smard_monthly(period),
        loader_file_format="parquet",
    )

    print(load_info)

    load_info.raise_on_failed_jobs()

    print("\nPeriod:", period)
    print("Dataset:", pipeline.dataset_name)
    print("Output directory:", output_dir)

    return output_dir / pipeline.dataset_name


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--period",
        required=True,
        help="Month in YYYY-MM format",
    )

    args = parser.parse_args()

    run_month(args.period)


if __name__ == "__main__":
    main()
