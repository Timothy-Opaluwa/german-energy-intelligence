import io
import zipfile

import pytest

from ingestion.dwd_client import DwdClient


def make_archive(filename, content):
    buffer = io.BytesIO()

    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(filename, content)

    return buffer.getvalue()


def test_parse_number():
    assert DwdClient.parse_number(" 2.5 ") == 2.5
    assert DwdClient.parse_number("360") == 360.0


def test_missing_values():
    assert DwdClient.parse_number("-999") is None
    assert DwdClient.parse_number("-999.0") is None
    assert DwdClient.parse_number("") is None
    assert DwdClient.parse_number(None) is None


def test_preserve_zero():
    assert DwdClient.parse_number("0.0") == 0.0


def test_parse_weather_archive():
    content = make_archive(
        "produkt_wind_sample.txt",
        "STATIONS_ID;MESS_DATUM;QN_3; F; D;eor\n"
        "11;2025010100;10;2.5;320;eor\n"
        "11;2025010101;10;-999;330;eor\n"
    )

    records = list(DwdClient.parse_archive(content))

    assert len(records) == 2
    assert records[0]["STATIONS_ID"] == "11"
    assert records[0]["MESS_DATUM"] == "2025010100"
    assert records[0]["F"] == "2.5"
    assert records[1]["F"] == "-999"


def test_archive_without_observations():
    content = make_archive(
        "metadata.txt",
        "Sample metadata"
    )

    with pytest.raises(ValueError):
        list(DwdClient.parse_archive(content))
