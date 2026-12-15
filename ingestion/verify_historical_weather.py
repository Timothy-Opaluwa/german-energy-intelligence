import re
from collections import Counter

from ingestion.dwd_client import DwdClient
from ingestion.weather_normalizer import (
    normalize_wind,
    normalize_solar,
)


def main():
    client = DwdClient()

    datasets = {
        "wind_historical": normalize_wind,
        "solar": normalize_solar,
    }

    for dataset, normalizer in datasets.items():

        archives = client.discover_archives(dataset)

        selected = [
            archive for archive in archives
            if re.search(
                r"_(00183)_",
                archive["filename"]
            )
        ]

        if not selected:
            raise RuntimeError(
                f"No archives found for {dataset}"
            )

        counts = Counter()
        missing = Counter()
        keys = set()
        duplicates = 0
        first = None
        last = None

        for archive in selected:

            print("\nDownloading:", archive["filename"])

            content = client.download_archive(
                archive["source_url"]
            )

            for row in client.parse_archive(content):

                year = int(row["MESS_DATUM"][:4])

                if not 2020 <= year <= 2025:
                    continue

                record = normalizer(
                    row, archive["source_url"]
                )

                if dataset == "solar":
                    timestamp = record[
                        "measurement_timestamp_utc"
                    ]
                    value = record[
                        "global_radiation_j_cm2"
                    ]
                else:
                    timestamp = record["timestamp_utc"]
                    value = record["wind_speed_ms"]

                key = (
                    record["station_id"],
                    timestamp
                )

                if key in keys:
                    duplicates += 1
                    continue

                keys.add(key)
                counts[year] += 1

                if value is None:
                    missing[year] += 1

                if first is None:
                    first = record

                last = record

        print("\nDataset:", dataset)
        print("Station: 00183")

        for year in range(2020, 2026):
            print(
                f"{year}: "
                f"records={counts[year]:,}, "
                f"missing={missing[year]:,}"
            )

        print("Total records:", sum(counts.values()))
        print("Duplicate keys:", duplicates)
        print("First record:", first)
        print("Last record:", last)


if __name__ == "__main__":
    main()
