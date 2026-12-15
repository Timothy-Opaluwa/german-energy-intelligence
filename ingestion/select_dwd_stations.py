import re
from pathlib import Path

from ingestion.dwd_client import DwdClient


START_DATE = "20200101"
END_DATE = "20251231"

BASE_DIR = Path("data/exploration/dwd")


def read_stations(file_path):
    with file_path.open(encoding="latin-1") as file:

        for line in file:
            parts = line.strip().split(maxsplit=6)

            if len(parts) != 7:
                continue

            if not parts[0].isdigit():
                continue

            station_id, start, end, height, lat, lon, name = parts

            yield {
                "station_id": station_id.zfill(5),
                "start_date": start,
                "end_date": end,
                "elevation": float(height),
                "latitude": float(lat),
                "longitude": float(lon),
                "description": name,
            }


def get_archive_ids(archives):
    station_ids = set()

    for archive in archives:
        match = re.match(
            r"stundenwerte_(?:FF|ST)_(\d{5})_",
            archive["filename"]
        )

        if match:
            station_ids.add(match.group(1))

    return station_ids


def main():
    client = DwdClient()

    historical = get_archive_ids(
        client.discover_archives("wind_historical")
    )

    recent = get_archive_ids(
        client.discover_archives("wind_recent")
    )

    solar = get_archive_ids(
        client.discover_archives("solar")
    )

    datasets = {
        "wind": historical & recent,
        "solar": solar,
    }

    for dataset, archive_ids in datasets.items():

        stations = list(read_stations(
            BASE_DIR / f"{dataset}_stations.txt"
        ))

        eligible = [
            station for station in stations
            if station["start_date"] <= START_DATE
            and station["end_date"] >= END_DATE
            and station["station_id"] in archive_ids
        ]

        print(f"\nDataset: {dataset}")
        print(f"Catalogue stations: {len(stations)}")
        print(f"Eligible stations: {len(eligible)}")

        print(
            f"{'ID':<8}"
            f"{'Latitude':>10}"
            f"{'Longitude':>11}"
            f"{'End date':>12}  Station"
        )

        print("-" * 100)

        for station in eligible:
            print(
                f"{station['station_id']:<8}"
                f"{station['latitude']:>10.4f}"
                f"{station['longitude']:>11.4f}"
                f"{station['end_date']:>12}  "
                f"{station['description']}"
            )


if __name__ == "__main__":
    main()
