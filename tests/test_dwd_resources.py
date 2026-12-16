import pytest

from ingestion.dwd_resources import (
    get_station,
    select_archives,
)


def test_known_station():
    station = get_station("00183")

    assert station["name"] == "Arkona"
    assert station["region"] == "north"


def test_station_identifier_preserved():
    station = get_station("00183")

    assert station["station_id"] == "00183"


def test_unknown_station():
    with pytest.raises(ValueError):
        get_station("99999")


class FakeDwdClient:

    def discover_archives(self, dataset):
        return [
            {
                "filename": "stundenwerte_FF_00183_hist.zip",
                "source_url": "https://example.com/arkona.zip",
            },
            {
                "filename": "stundenwerte_FF_01975_hist.zip",
                "source_url": "https://example.com/hamburg.zip",
            },
        ]


def test_select_station_archive():
    archives = select_archives(
        FakeDwdClient(),
        "wind_historical",
        "00183",
    )

    assert len(archives) == 1
    assert "_00183_" in archives[0]["filename"]


def test_missing_station_archive():
    with pytest.raises(RuntimeError):
        select_archives(
            FakeDwdClient(),
            "wind_historical",
            "99999",
        )
