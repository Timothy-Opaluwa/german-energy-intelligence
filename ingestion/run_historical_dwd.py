import argparse
from pathlib import Path

import dlt

from ingestion.dwd_resources import (
    get_station,
    historical_wind,
    historical_solar,
)


def run_station(station_id):
    station = get_station(station_id)

    output_dir = Path(
        "data/historical/dwd"
    ).resolve()

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    dataset_name = f"dwd_{station_id}"

    pipeline = dlt.pipeline(
        pipeline_name=dataset_name,
        pipelines_dir=str(
            Path("data/dlt_state").resolve()
        ),
        destination=dlt.destinations.filesystem(
            bucket_url=output_dir.as_uri()
        ),
        dataset_name=dataset_name,
    )

    print("Station:", station["name"])
    print("Station ID:", station_id)

    load_info = pipeline.run(
        [
            historical_wind(station_id),
            historical_solar(station_id),
        ],
        loader_file_format="parquet",
    )

    print(load_info)

    load_info.raise_on_failed_jobs()

    print("Dataset:", dataset_name)
    print("Output:", output_dir / dataset_name)
    print("Weather extraction: SUCCESS")

    return output_dir / dataset_name


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--station",
        required=True,
    )

    args = parser.parse_args()

    run_station(args.station)


if __name__ == "__main__":
    main()
