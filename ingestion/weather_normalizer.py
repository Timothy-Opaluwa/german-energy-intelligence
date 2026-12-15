from datetime import datetime, timezone

from ingestion.dwd_client import DwdClient


def normalize_wind(row, source_url):
    return {
        "station_id": row["STATIONS_ID"].zfill(5),
        "timestamp_utc": datetime.strptime(
            row["MESS_DATUM"], "%Y%m%d%H"
        ).replace(tzinfo=timezone.utc),
        "source_timestamp": row["MESS_DATUM"],
        "wind_speed_ms": DwdClient.parse_number(
            row["F"]
        ),
        "wind_direction_degrees": DwdClient.parse_number(
            row["D"]
        ),
        "quality_code": DwdClient.parse_number(
            row["QN_3"]
        ),
        "source_url": source_url,
        "ingested_at": datetime.now(timezone.utc),
    }


def normalize_solar(row, source_url):
    return {
        "station_id": row["STATIONS_ID"].zfill(5),
        "measurement_timestamp_utc": datetime.strptime(
            row["MESS_DATUM"], "%Y%m%d%H:%M"
        ).replace(tzinfo=timezone.utc),
        "source_timestamp": row["MESS_DATUM"],
        "source_solar_time": row["MESS_DATUM_WOZ"],
        "global_radiation_j_cm2": DwdClient.parse_number(
            row["FG_LBERG"]
        ),
        "diffuse_radiation_j_cm2": DwdClient.parse_number(
            row["FD_LBERG"]
        ),
        "longwave_radiation_j_cm2": DwdClient.parse_number(
            row["ATMO_LBERG"]
        ),
        "sunshine_duration_minutes": DwdClient.parse_number(
            row["SD_LBERG"]
        ),
        "solar_zenith_degrees": DwdClient.parse_number(
            row["ZENIT"]
        ),
        "quality_code": DwdClient.parse_number(
            row["QN_592"]
        ),
        "source_url": source_url,
        "ingested_at": datetime.now(timezone.utc),
    }
