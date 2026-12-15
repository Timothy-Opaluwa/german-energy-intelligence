from datetime import timezone

from ingestion.weather_normalizer import (
    normalize_wind,
    normalize_solar,
)


def test_normalize_wind():
    row = {
        "STATIONS_ID": "11",
        "MESS_DATUM": "2025010100",
        "F": "2.5",
        "D": "-999",
        "QN_3": "10",
    }

    result = normalize_wind(
        row, "https://example.com/wind.zip"
    )

    assert result["station_id"] == "00011"
    assert result["wind_speed_ms"] == 2.5
    assert result["wind_direction_degrees"] is None
    assert result["timestamp_utc"].tzinfo == timezone.utc
    assert result["quality_code"] == 10


def test_normalize_solar():
    row = {
        "STATIONS_ID": "183",
        "MESS_DATUM": "2026113022:55",
        "MESS_DATUM_WOZ": "2026120100:00",
        "FG_LBERG": "0.0",
        "FD_LBERG": "0.0",
        "ATMO_LBERG": "-999",
        "SD_LBERG": "0",
        "ZENIT": "146.60",
        "QN_592": "1",
    }

    result = normalize_solar(
        row, "https://example.com/solar.zip"
    )

    assert result["station_id"] == "00183"
    assert result["global_radiation_j_cm2"] == 0.0
    assert result["longwave_radiation_j_cm2"] is None
    assert result["measurement_timestamp_utc"].minute == 55
    assert result["source_solar_time"] == "2026120100:00"
    assert result["quality_code"] == 1
