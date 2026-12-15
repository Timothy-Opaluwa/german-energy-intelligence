from datetime import datetime, timezone

import pytest

from ingestion.smard_client import SmardClient


@pytest.fixture
def client():
    return SmardClient()


def test_timestamp_conversion(client):
    result = client.timestamp_to_utc(0)

    assert result == datetime(
        1970, 1, 1, tzinfo=timezone.utc
    )


def test_chunk_url(client):
    result = client.get_chunk_url(
        4068, 1796598000000
    )

    assert result == (
        "https://www.smard.de/app/chart_data/"
        "4068/DE/"
        "4068_DE_quarterhour_1796598000000.json"
    )


def test_chunk_discovery(client, monkeypatch):
    monkeypatch.setattr(
        client,
        "_get_json",
        lambda url: {"timestamps": [3000, 1000, 3000, 2000]}
    )

    assert client.get_available_chunks(4068) == [
        1000, 2000, 3000
    ]


def test_parse_chunk_metadata(client):
    series = client.config["series"][0]

    payload = {
        "series": [[1796598000000, 12.5]]
    }

    records = list(
        client.parse_chunk(
            payload, series, 1796598000000
        )
    )

    record = records[0]

    assert len(records) == 1
    assert record["filter_id"] == 4068
    assert record["energy_type"] == "solar"
    assert record["category"] == "renewable"
    assert record["reported_value"] == 12.5
    assert record["unit"] == "MWh"
    assert record["timestamp_utc"].tzinfo == timezone.utc


def test_preserve_zero_and_null(client):
    series = client.config["series"][0]

    payload = {
        "series": [
            [1796598000000, 0.0],
            [1796598900000, None]
        ]
    }

    records = list(
        client.parse_chunk(
            payload, series, 1796598000000
        )
    )

    assert records[0]["reported_value"] == 0.0
    assert records[1]["reported_value"] is None


def test_invalid_observation(client):
    series = client.config["series"][0]

    payload = {
        "series": [[1796598000000]]
    }

    with pytest.raises(ValueError):
        list(
            client.parse_chunk(
                payload, series, 1796598000000
            )
        )
