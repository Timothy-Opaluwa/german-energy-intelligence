import json
import re
from pathlib import Path

import dlt

from ingestion.dwd_client import DwdClient
from ingestion.weather_normalizer import (
    normalize_wind,
    normalize_solar,
)


def get_station(station_id):
    config = json.loads(
        Path("config/weather_stations.json").read_text(
            encoding="utf-8"
        )
    )

    for station in config["stations"]:
        if station["station_id"] == station_id:
            return station

    raise ValueError(f"Unknown station: {station_id}")


def select_archives(client, dataset, station_id):
    archives = client.discover_archives(dataset)

    selected = [
        archive
        for archive in archives
        if re.search(
            rf"_{station_id}_",
            archive["filename"],
        )
    ]

    if not selected:
        raise RuntimeError(
            f"No {dataset} archives for {station_id}"
        )

    return selected


def historical_rows(station_id, dataset):
    station = get_station(station_id)
    client = DwdClient()

    config = json.loads(
        Path("config/weather_stations.json").read_text(
            encoding="utf-8"
        )
    )

    start = config["historical_start"].replace("-", "")
    end = config["historical_end"].replace("-", "")

    archives = select_archives(
        client, dataset, station_id
    )

    normalizer = (
        normalize_wind
        if dataset == "wind_historical"
        else normalize_solar
    )

    timestamp_field = (
        "timestamp_utc"
        if dataset == "wind_historical"
        else "measurement_timestamp_utc"
    )

    keys = set()

    for archive in archives:
        print("Downloading:", archive["filename"])

        content = client.download_archive(
            archive["source_url"]
        )

        for raw in client.parse_archive(content):
            source_date = raw["MESS_DATUM"][:8]

            if not start <= source_date <= end:
                continue

            row = normalizer(
                raw,
                archive["source_url"],
            )

            if row["station_id"] != station_id:
                raise RuntimeError(
                    "Unexpected station identifier"
                )

            key = (
                row["station_id"],
                row[timestamp_field],
            )

            if key in keys:
                raise RuntimeError(
                    f"Duplicate weather key: {key}"
                )

            keys.add(key)

            row["station_name"] = station["name"]
            row["station_region"] = station["region"]
            row["source_attribution"] = (
                "Deutscher Wetterdienst (DWD)"
            )

            yield row

    if not keys:
        raise RuntimeError(
            f"No historical observations for {station_id}"
        )


@dlt.resource(
    name="dwd_wind_observations",
    primary_key=["station_id", "timestamp_utc"],
    write_disposition="replace",
    columns={
        "source_timestamp": {"data_type": "text"},
        "wind_speed_ms": {"data_type": "double"},
        "wind_direction_degrees": {"data_type": "double"},
        "quality_code": {"data_type": "double"},
    },
)
def historical_wind(station_id):
    yield from historical_rows(
        station_id, "wind_historical"
    )


@dlt.resource(
    name="dwd_solar_observations",
    primary_key=[
        "station_id",
        "measurement_timestamp_utc",
    ],
    write_disposition="replace",
    columns={
        "source_timestamp": {"data_type": "text"},
        "source_solar_time": {"data_type": "text"},
        "global_radiation_j_cm2": {"data_type": "double"},
        "diffuse_radiation_j_cm2": {"data_type": "double"},
        "longwave_radiation_j_cm2": {"data_type": "double"},
        "sunshine_duration_minutes": {"data_type": "double"},
        "solar_zenith_degrees": {"data_type": "double"},
        "quality_code": {"data_type": "double"},
    },
)
def historical_solar(station_id):
    yield from historical_rows(
        station_id, "solar"
    )
