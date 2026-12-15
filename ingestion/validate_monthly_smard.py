import argparse
import json
from collections import Counter
from pathlib import Path

import pyarrow.parquet as pq

from ingestion.date_ranges import month_bounds


def validate_month(period):
    start, end = month_bounds(period)

    expected_per_series = int(
        (end - start).total_seconds() / 900
    )

    batch_name = period.replace("-", "_")

    directory = Path(
        f"data/historical/smard/"
        f"smard_{batch_name}/"
        "smard_observations"
    )

    files = sorted(
        directory.glob("*.parquet")
    )

    if not files:
        raise RuntimeError(
            "No monthly Parquet files found"
        )

    config = json.loads(
        Path("config/settings.json").read_text(
            encoding="utf-8"
        )
    )

    series = config["smard"]["series"]

    counts = Counter()
    missing = Counter()
    keys = set()

    duplicates = 0
    outside_period = 0
    invalid_keys = 0
    off_grid = 0
    total = 0

    valid_ids = {
        item["filter_id"]
        for item in series
    }

    for path in files:
        parquet_file = pq.ParquetFile(path)

        for batch in parquet_file.iter_batches():
            for row in batch.to_pylist():
                total += 1

                filter_id = row["filter_id"]
                timestamp = row["timestamp_utc"]
                region = row["region"]

                if (
                    filter_id not in valid_ids
                    or region != config["smard"]["region"]
                    or timestamp is None
                ):
                    invalid_keys += 1
                    continue

                counts[filter_id] += 1

                key = (
                    filter_id,
                    region,
                    timestamp,
                )

                if key in keys:
                    duplicates += 1

                keys.add(key)

                if not start <= timestamp < end:
                    outside_period += 1

                if (
                    timestamp.minute % 15 != 0
                    or timestamp.second != 0
                    or timestamp.microsecond != 0
                ):
                    off_grid += 1

                if row["reported_value"] is None:
                    missing[filter_id] += 1

    print("\nMonthly verification:", period)
    print("Expected rows per series:",
          expected_per_series)

    print("-" * 75)

    for item in series:
        filter_id = item["filter_id"]
        count = counts[filter_id]

        coverage = (
            count / expected_per_series * 100
        )

        print(
            f"{item['energy_type']:22} "
            f"rows={count:5} "
            f"nulls={missing[filter_id]:5} "
            f"coverage={coverage:6.2f}%"
        )

    print("\nTotal records:", total)
    print("Unique keys:", len(keys))
    print("Duplicate keys:", duplicates)
    print("Outside period:", outside_period)
    print("Invalid keys:", invalid_keys)
    print("Off-grid timestamps:", off_grid)
    print("Parquet files:", len(files))

    print(
        "Total file bytes:",
        sum(path.stat().st_size for path in files)
    )

    if (
        total == 0
        or duplicates
        or outside_period
        or invalid_keys
        or off_grid
    ):
        raise RuntimeError(
            "Monthly data validation failed"
        )

    incomplete_series = []

    for item in series:
        filter_id = item["filter_id"]

        if filter_id == 1224 and period >= "2024-02":
            continue

        if counts[filter_id] != expected_per_series:
            incomplete_series.append(
                item["energy_type"]
            )

    if incomplete_series:
        raise RuntimeError(
            "Unexpected incomplete series: "
            + ", ".join(incomplete_series)
        )

    print("\nMonthly structural validation: PASS")
    print("Required series coverage: PASS")


def main():
    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--period",
        required=True,
    )

    args = parser.parse_args()

    validate_month(args.period)


if __name__ == "__main__":
    main()
