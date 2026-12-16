import pytest

from ingestion.run_incremental_pipeline import build_tasks


def test_all_incremental_tasks():

    tasks = build_tasks()

    assert len(tasks) == 25
    assert len(set(tasks)) == 25
    assert ("smard", None) in tasks


def test_remaining_weather_tasks():

    tasks = build_tasks(
        "weather",
        exclude_station="00183",
    )

    assert len(tasks) == 22

    assert all(
        station != "00183"
        for _, station in tasks
    )


def test_smard_only():

    assert build_tasks("smard") == [
        ("smard", None)
    ]


def test_unknown_station():

    with pytest.raises(ValueError):

        build_tasks(
            "weather",
            exclude_station="99999",
        )
