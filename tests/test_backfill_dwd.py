import pytest

from ingestion.backfill_dwd import select_stations


def test_all_stations():
    stations = select_stations()

    ids = [
        station["station_id"]
        for station in stations
    ]

    assert len(ids) == 12
    assert len(set(ids)) == 12


def test_exclude_completed_station():
    stations = select_stations(
        exclude=["00183"]
    )

    ids = [
        station["station_id"]
        for station in stations
    ]

    assert len(ids) == 11
    assert "00183" not in ids


def test_single_station():
    stations = select_stations(
        station_id="05404"
    )

    assert len(stations) == 1
    assert stations[0]["station_id"] == "05404"


def test_invalid_station():
    with pytest.raises(ValueError):
        select_stations(station_id="99999")
