
import argparse
from pathlib import Path
from uuid import uuid4

import dlt
import pyarrow.parquet as pq

from ingestion.dwd_resources import get_station

from ingestion.incremental_windows import (
    incremental_bounds,
)

from ingestion.incremental_resources import (
    incremental_smard,
    incremental_wind,
    incremental_solar,
)


def run_incremental(
    dataset,
    mode,
    as_of=None,
    station_id=None,
):

    start, end = incremental_bounds(
        dataset,
        mode,
        as_of,
    )

    if dataset == "smard":

        if station_id is not None:
            raise ValueError(
                "SMARD does not require a station"
            )

        resource = incremental_smard(
            start,
            end,
        )

        table_name = "smard_observations"

    elif dataset == "dwd_wind":

        get_station(station_id)

        resource = incremental_wind(
            station_id,
            start,
            end,
        )

        table_name = "dwd_wind_observations"

    elif dataset == "dwd_solar":

        get_station(station_id)

        resource = incremental_solar(
            station_id,
            start,
            end,
        )

        table_name = "dwd_solar_observations"

    else:
        raise ValueError(
            f"Unknown dataset: {dataset}"
        )

    prefixes = {
        "smard": "sm",
        "dwd_wind": "dw",
        "dwd_solar": "ds",
    }

    run_id = uuid4().hex[:8]

    batch_name = (
        f"{prefixes[dataset]}_{station_id or 'de'}_"
        f"{mode[0]}_{run_id}"
    )

    output_dir = Path(
        "data/incremental"
    ).resolve()

    output_dir.mkdir(
        parents=True,
        exist_ok=True,
    )

    pipeline = dlt.pipeline(
        pipeline_name=batch_name,
        pipelines_dir=str(
            Path("data/dlt_state").resolve()
        ),
        destination=dlt.destinations.filesystem(
            bucket_url=output_dir.as_uri(),
        ),
        dataset_name=batch_name,
    )

    print("=" * 65)
    print("Dataset:", dataset)
    print("Mode:", mode)
    print("Station:", station_id)
    print("Start:", start)
    print("End:", end)
    print("Batch:", batch_name)
    print("=" * 65)

    load_info = pipeline.run(
        resource,
        loader_file_format="parquet",
    )

    print(load_info)

    load_info.raise_on_failed_jobs()

    directory = (
        output_dir / batch_name / table_name
    )

    files = sorted(
        directory.glob("*.parquet")
    )

    rows = sum(
        pq.ParquetFile(path).metadata.num_rows
        for path in files
    )

    print("Output:", directory)
    print("Parquet files:", len(files))
    print("Total observations:", rows)

    if rows == 0:

        if dataset == "smard":
            raise RuntimeError(
                "Unexpected empty SMARD incremental batch"
            )

        print("Incremental extraction: NO DATA")

        return None, start, end

    print("Incremental extraction: SUCCESS")

    return directory, start, end


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--dataset",
        required=True,
        choices=[
            "smard",
            "dwd_wind",
            "dwd_solar",
        ],
    )

    parser.add_argument(
        "--mode",
        required=True,
        choices=["catchup", "daily"],
    )

    parser.add_argument("--as-of")
    parser.add_argument("--station")

    args = parser.parse_args()

    run_incremental(
        dataset=args.dataset,
        mode=args.mode,
        as_of=args.as_of,
        station_id=args.station,
    )


if __name__ == "__main__":
    main()
