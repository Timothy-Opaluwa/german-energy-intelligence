from bisect import bisect_left, bisect_right

import dlt

from ingestion.smard_client import SmardClient
from ingestion.dwd_client import DwdClient
from ingestion.dwd_resources import (
    get_station,
    select_archives,
)
from ingestion.weather_normalizer import (
    normalize_wind,
    normalize_solar,
)
from ingestion.incremental_windows import (
    get_incremental_config,
)


@dlt.resource(
    name="smard_observations",
    primary_key=[
        "filter_id",
        "region",
        "timestamp_utc",
    ],
    write_disposition="replace",
    columns={
        "reported_value": {
            "data_type": "double",
            "nullable": True,
        },
    },
)
def incremental_smard(start, end):
    client = SmardClient()

    config = get_incremental_config("smard")

    excluded = set(
        config["excluded_filter_ids"]
    )

    start_ms = int(start.timestamp() * 1000)
    end_ms = int(end.timestamp() * 1000)

    for series in client.config["series"]:

        filter_id = series["filter_id"]

        if filter_id in excluded:
            continue

        chunks = client.get_available_chunks(
            filter_id
        )

        first = max(
            0,
            bisect_right(chunks, start_ms) - 1,
        )

        last = bisect_left(chunks, end_ms)

        selected = chunks[first:last]

        print(
            series["energy_type"],
            "| Chunks:",
            len(selected),
        )

        keys = set()

        for chunk_timestamp in selected:

            payload = client.get_chunk(
                filter_id,
                chunk_timestamp,
            )

            for row in client.parse_chunk(
                payload,
                series,
                chunk_timestamp,
            ):

                timestamp = row["timestamp_utc"]

                if not start <= timestamp < end:
                    continue

                key = (
                    row["filter_id"],
                    row["region"],
                    timestamp,
                )

                if key in keys:
                    raise RuntimeError(
                        f"Duplicate SMARD key: {key}"
                    )

                keys.add(key)

                if row["reported_value"] is not None:
                    row["reported_value"] = float(
                        row["reported_value"]
                    )

                yield row

        print("Observations:", len(keys))

        if not keys:
            print("WARNING: No observations in window")


def incremental_weather_rows(
    station_id,
    dataset,
    start,
    end,
):
    station = get_station(station_id)

    config = get_incremental_config(dataset)

    source_dataset = config["source_dataset"]

    client = DwdClient()

    archives = select_archives(
        client,
        source_dataset,
        station_id,
    )

    if dataset == "dwd_wind":
        normalizer = normalize_wind
        timestamp_field = "timestamp_utc"

    elif dataset == "dwd_solar":
        normalizer = normalize_solar
        timestamp_field = "measurement_timestamp_utc"

    else:
        raise ValueError(
            f"Unsupported dataset: {dataset}"
        )

    keys = set()

    start_date = start.strftime("%Y%m%d")
    end_date = end.strftime("%Y%m%d")

    for archive in archives:

        print("Downloading:", archive["filename"])

        content = client.download_archive(
            archive["source_url"]
        )

        for raw in client.parse_archive(content):

            source_date = raw["MESS_DATUM"][:8]

            if not start_date <= source_date <= end_date:
                continue

            row = normalizer(
                raw,
                archive["source_url"],
            )

            timestamp = row[timestamp_field]

            if not start <= timestamp < end:
                continue

            if row["station_id"] != station_id:
                raise RuntimeError(
                    "Unexpected station identifier"
                )

            key = (
                station_id,
                timestamp,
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

    print("Station:", station_id)
    print("Observations:", len(keys))

    if not keys:
        print("WARNING: No observations in window")


@dlt.resource(
    name="dwd_wind_observations",
    primary_key=[
        "station_id",
        "timestamp_utc",
    ],
    write_disposition="replace",
    columns={
        "source_timestamp": {"data_type": "text"},
        "wind_speed_ms": {"data_type": "double"},
        "wind_direction_degrees": {"data_type": "double"},
        "quality_code": {"data_type": "double"},
    },
)
def incremental_wind(station_id, start, end):

    yield from incremental_weather_rows(
        station_id,
        "dwd_wind",
        start,
        end,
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
def incremental_solar(station_id, start, end):

    yield from incremental_weather_rows(
        station_id,
        "dwd_solar",
        start,
        end,
    )
