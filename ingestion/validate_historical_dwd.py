import argparse
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

import pyarrow.parquet as pq

from ingestion.dwd_resources import get_station


def validate_station(station_id):
    get_station(station_id)

    root = Path(
        f"data/historical/dwd/dwd_{station_id}"
    )

    start = datetime(
        2020, 1, 1, tzinfo=timezone.utc
    )

    end = datetime(
        2026, 1, 1, tzinfo=timezone.utc
    )

    datasets = [
        (
            "dwd_wind_observations",
            "timestamp_utc",
            "wind_speed_ms",
        ),
        (
            "dwd_solar_observations",
            "measurement_timestamp_utc",
            "global_radiation_j_cm2",
        ),
    ]

    expected = int(
        (end - start).total_seconds() / 3600
    )

    for dataset, timestamp_field, value_field in datasets:
        files = sorted(
            (root / dataset).glob("*.parquet")
        )

        if not files:
            raise RuntimeError(
                f"No Parquet files: {dataset}"
            )

        keys = set()
        yearly = Counter()
        missing_yearly = Counter()
        minutes = Counter()

        total = 0
        duplicates = 0
        missing = 0
        invalid = 0

        for path in files:
            parquet = pq.ParquetFile(path)

            for batch in parquet.iter_batches():
                for row in batch.to_pylist():
                    total += 1

                    timestamp = row[timestamp_field]

                    if (
                        timestamp is None
                        or row["station_id"] != station_id
                        or not start <= timestamp < end
                    ):
                        invalid += 1
                        continue

                    key = (station_id, timestamp)

                    if key in keys:
                        duplicates += 1

                    keys.add(key)

                    yearly[timestamp.year] += 1
                    minutes[timestamp.minute] += 1

                    if row[value_field] is None:
                        missing += 1
                        missing_yearly[timestamp.year] += 1

        print("\nDataset:", dataset)
        print("Station:", station_id)
        print("-" * 60)

        for year in range(2020, 2026):
            print(
                year,
                "records:", yearly[year],
                "missing:", missing_yearly[year],
            )

        print("\nExpected hourly records:", expected)
        print("Total records:", total)
        print("Unique keys:", len(keys))
        print("Duplicates:", duplicates)
        print("Invalid records:", invalid)
        print("Missing primary values:", missing)
        print("Timestamp minute distribution:", dict(sorted(minutes.items())))
        print("Parquet files:", len(files))

        print(
            "Record coverage (%):",
            round(len(keys) / expected * 100, 4),
        )

        print(
            "Valid measurement coverage (%):",
            round((len(keys) - missing) / expected * 100, 4),
        )

        if total == 0 or duplicates or invalid:
            raise RuntimeError(
                f"Validation failed: {dataset}"
            )

        if any(
            yearly[year] == 0
            for year in range(2020, 2026)
        ):
            raise RuntimeError(
                f"Missing historical year: {dataset}"
            )

        print("Structural validation: PASS")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--station",
        required=True,
    )

    args = parser.parse_args()

    validate_station(args.station)


if __name__ == "__main__":
    main()
