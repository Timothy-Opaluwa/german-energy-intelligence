import json
from pathlib import Path
from collections import Counter

import pyarrow.parquet as pq


DATASETS = {
    "smard": {
        "table": "smard_observations",
        "timestamp": "timestamp_utc",
        "value": "reported_value",
        "keys": [
            "filter_id",
            "region",
            "timestamp_utc",
        ],
    },
    "dwd_wind": {
        "table": "dwd_wind_observations",
        "timestamp": "timestamp_utc",
        "value": "wind_speed_ms",
        "keys": [
            "station_id",
            "timestamp_utc",
        ],
    },
    "dwd_solar": {
        "table": "dwd_solar_observations",
        "timestamp": "measurement_timestamp_utc",
        "value": "global_radiation_j_cm2",
        "keys": [
            "station_id",
            "measurement_timestamp_utc",
        ],
    },
}


def validate_incremental(
    directory,
    dataset,
    start,
    end,
    station_id=None,
):
    spec = DATASETS[dataset]

    directory = Path(directory)

    if directory.name != spec["table"]:
        raise ValueError("Unexpected table directory")

    files = sorted(directory.glob("*.parquet"))

    if not files:
        raise RuntimeError("No Parquet files found")

    if dataset != "smard" and station_id is None:
        raise ValueError("Station ID is required")

    settings = json.loads(
        Path("config/settings.json").read_text(
            encoding="utf-8"
        )
    )

    allowed_filters = {
        series["filter_id"]
        for series in settings["smard"]["series"]
    } - {1224}

    keys = set()
    counts = Counter()

    total = 0
    duplicates = 0
    invalid = 0
    missing = 0

    first = None
    last = None

    for path in files:

        parquet = pq.ParquetFile(path)

        for batch in parquet.iter_batches():

            for row in batch.to_pylist():

                total += 1

                timestamp = row[spec["timestamp"]]

                key = tuple(
                    row[field]
                    for field in spec["keys"]
                )

                if any(value is None for value in key):
                    invalid += 1
                    continue

                if not start <= timestamp < end:
                    invalid += 1
                    continue

                if dataset == "smard":

                    if (
                        row["filter_id"] not in allowed_filters
                        or row["region"] != "DE"
                        or timestamp.minute % 15 != 0
                        or timestamp.second != 0
                        or timestamp.microsecond != 0
                    ):
                        invalid += 1
                        continue

                    counts[row["filter_id"]] += 1

                else:

                    if row["station_id"] != station_id:
                        invalid += 1
                        continue

                    if dataset == "dwd_wind" and (
                        timestamp.minute != 0
                        or timestamp.second != 0
                        or timestamp.microsecond != 0
                    ):
                        invalid += 1
                        continue

                    counts[row["station_id"]] += 1

                if key in keys:
                    duplicates += 1

                keys.add(key)

                if row[spec["value"]] is None:
                    missing += 1

                if first is None or timestamp < first:
                    first = timestamp

                if last is None or timestamp > last:
                    last = timestamp

    print("\nIncremental validation")
    print("Dataset:", dataset)
    print("Batch:", directory.parent.name)
    print("Total records:", total)
    print("Unique keys:", len(keys))
    print("Duplicate keys:", duplicates)
    print("Invalid records:", invalid)
    print("Missing primary values:", missing)
    print("First observation:", first)
    print("Last observation:", last)
    print("Group counts:", dict(counts))

    if total == 0 or duplicates or invalid:
        raise RuntimeError(
            "Incremental structural validation failed"
        )

    if dataset == "smard":
        absent = allowed_filters - set(counts)

        if absent:
            raise RuntimeError(
                f"Missing SMARD series: {sorted(absent)}"
            )

    print("Incremental validation: PASS")

    return total
