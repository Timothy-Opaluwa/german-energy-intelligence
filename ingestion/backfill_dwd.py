import argparse
import json
from pathlib import Path
from time import perf_counter

from ingestion.run_historical_dwd import run_station
from warehouse.load_dwd_station import load_station


def select_stations(station_id=None, exclude=None):
    config = json.loads(
        Path("config/weather_stations.json").read_text(
            encoding="utf-8"
        )
    )

    stations = config["stations"]

    known_ids = {
        station["station_id"]
        for station in stations
    }

    excluded = set(exclude or [])

    unknown = excluded - known_ids

    if unknown:
        raise ValueError(
            f"Unknown excluded stations: {sorted(unknown)}"
        )

    if station_id is not None:
        if station_id not in known_ids:
            raise ValueError(
                f"Unknown station: {station_id}"
            )

        stations = [
            station
            for station in stations
            if station["station_id"] == station_id
        ]

    return [
        station
        for station in stations
        if station["station_id"] not in excluded
    ]


def backfill(station_id=None, exclude=None, apply=False):
    stations = select_stations(
        station_id=station_id,
        exclude=exclude,
    )

    print("Historical DWD weather backfill")
    print("Stations selected:", len(stations))

    if not stations:
        print("No stations selected")
        return

    if not apply:
        print("\nDRY RUN - no data will be written")

        for station in stations:
            print(
                station["station_id"],
                station["name"],
            )

        return

    started = perf_counter()
    completed = []

    for index, station in enumerate(stations, 1):
        current_id = station["station_id"]

        print("\n" + "=" * 65)
        print(f"Processing station {index}/{len(stations)}")
        print("Station:", station["name"])
        print("Station ID:", current_id)
        print("=" * 65)

        try:
            run_station(current_id)
            load_station(current_id)

        except Exception as error:
            print("\nFailed station:", current_id)
            print("Completed stations:", completed)
            print("Error:", error)
            raise

        completed.append(current_id)

        print("Completed:", current_id)

    elapsed = perf_counter() - started

    print("\n" + "=" * 65)
    print("Historical weather backfill: SUCCESS")
    print("Completed stations:", len(completed))
    print("Station IDs:", completed)
    print("Elapsed minutes:", round(elapsed / 60, 2))


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument("--station")

    parser.add_argument(
        "--exclude",
        nargs="+",
        default=[],
    )

    parser.add_argument(
        "--apply",
        action="store_true",
        help="Execute extraction and cloud publication",
    )

    args = parser.parse_args()

    backfill(
        station_id=args.station,
        exclude=args.exclude,
        apply=args.apply,
    )


if __name__ == "__main__":
    main()
