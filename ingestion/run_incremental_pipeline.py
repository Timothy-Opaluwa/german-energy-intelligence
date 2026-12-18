
import argparse
import json
from pathlib import Path
from time import perf_counter

from ingestion.run_incremental import run_incremental
from warehouse.load_incremental import load_incremental


def build_tasks(dataset="all", exclude_station=None):

    config = json.loads(
        Path("config/weather_stations.json").read_text(
            encoding="utf-8"
        )
    )

    stations = [
        station["station_id"]
        for station in config["stations"]
    ]

    if (
        exclude_station is not None
        and exclude_station not in stations
    ):
        raise ValueError(
            f"Unknown station: {exclude_station}"
        )

    tasks = []

    if dataset in ("all", "smard"):
        tasks.append(("smard", None))

    for station in stations:

        if station == exclude_station:
            continue

        if dataset in ("all", "weather", "dwd_wind"):
            tasks.append(("dwd_wind", station))

        if dataset in ("all", "weather", "dwd_solar"):
            tasks.append(("dwd_solar", station))

    return tasks


def run_pipeline(
    mode,
    as_of=None,
    dataset="all",
    exclude_station=None,
    apply=False,
):

    tasks = build_tasks(
        dataset,
        exclude_station,
    )

    print("Mode:", mode)
    print("As of:", as_of)
    print("Total tasks:", len(tasks))

    for source, station in tasks:
        print(source, station or "DE")

    if not apply:
        print("\nDry run only. No data processed.")
        return

    started = perf_counter()

    completed = []
    skipped = []
    total_records = 0

    for index, (source, station) in enumerate(
        tasks,
        start=1,
    ):

        print("\n" + "=" * 65)
        print(f"Task {index}/{len(tasks)}")
        print("Dataset:", source)
        print("Station:", station or "DE")
        print("=" * 65)

        try:

            directory, start, end = run_incremental(
                dataset=source,
                mode=mode,
                as_of=as_of,
                station_id=station,
            )

            if directory is None:

                if source == "smard":
                    raise RuntimeError(
                        "Unexpected empty SMARD batch"
                    )

                print(
                    "Skipping empty weather batch:",
                    source,
                    station,
                )

                skipped.append((source, station))
                continue

            records = load_incremental(
                directory,
                source,
                start,
                end,
                station,
            )

            total_records += records

            completed.append(
                (source, station, records)
            )

        except Exception:

            print("\nPipeline stopped")
            print("Completed tasks:", len(completed))
            print("Skipped empty batches:", len(skipped))

            for item in completed:
                print(item)

            for skipped_source, skipped_station in skipped:
                print(
                    skipped_source,
                    skipped_station or "DE",
                    "NO DATA",
                )

            raise

    elapsed = (perf_counter() - started) / 60

    print("\n" + "=" * 65)
    print("INCREMENTAL PIPELINE SUMMARY")
    print("=" * 65)

    for source, station, records in completed:
        print(source, station or "DE", records)

    for source, station in skipped:
        print(source, station or "DE", "NO DATA")

    print("Completed tasks:", len(completed))
    print("Skipped empty batches:", len(skipped))
    print("Processed records:", total_records)
    print(f"Elapsed minutes: {elapsed:.2f}")
    print("Incremental pipeline: SUCCESS")


def main():

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--mode",
        required=True,
        choices=["catchup", "daily"],
    )

    parser.add_argument("--as-of")

    parser.add_argument(
        "--dataset",
        default="all",
        choices=[
            "all",
            "weather",
            "smard",
            "dwd_wind",
            "dwd_solar",
        ],
    )

    parser.add_argument("--exclude-station")

    parser.add_argument(
        "--apply",
        action="store_true",
    )

    args = parser.parse_args()

    run_pipeline(
        mode=args.mode,
        as_of=args.as_of,
        dataset=args.dataset,
        exclude_station=args.exclude_station,
        apply=args.apply,
    )


if __name__ == "__main__":
    main()
