import json
from pathlib import Path

from ingestion.dwd_client import DwdClient
from ingestion.select_dwd_stations import get_archive_ids


def main():
    config = json.loads(
        Path("config/weather_stations.json").read_text(
            encoding="utf-8"
        )
    )

    client = DwdClient()

    datasets = [
        "wind_historical",
        "wind_recent",
        "solar"
    ]

    available = {
        dataset: get_archive_ids(
            client.discover_archives(dataset)
        )
        for dataset in datasets
    }

    failures = []

    for station in config["stations"]:
        station_id = station["station_id"]

        missing = [
            dataset for dataset in datasets
            if station_id not in available[dataset]
        ]

        status = "PASS" if not missing else "FAIL"

        print(
            f"{station_id} | "
            f"{station['name']:<28} | "
            f"{status}"
        )

        if missing:
            failures.append((station_id, missing))

    print("\nSelected stations:", len(config["stations"]))
    print("Archive availability failures:", len(failures))

    if failures:
        raise RuntimeError(f"Missing archives: {failures}")


if __name__ == "__main__":
    main()
