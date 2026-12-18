
from pathlib import Path
from unittest.mock import Mock

import pytest

import ingestion.run_incremental_pipeline as pipeline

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


def test_pipeline_loads_nonempty_batch(monkeypatch):

    directory = Path("test_batch")

    monkeypatch.setattr(
        pipeline,
        "build_tasks",
        lambda *args: [("smard", None)],
    )

    extract = Mock(
        return_value=(directory, "start", "end")
    )

    load = Mock(return_value=100)

    monkeypatch.setattr(
        pipeline, "run_incremental", extract
    )

    monkeypatch.setattr(
        pipeline, "load_incremental", load
    )

    pipeline.run_pipeline(
        mode="daily",
        apply=True,
    )

    load.assert_called_once_with(
        directory,
        "smard",
        "start",
        "end",
        None,
    )


def test_pipeline_skips_empty_weather_batches(
    monkeypatch,
    capsys,
):

    directory = Path("test_batch")

    monkeypatch.setattr(
        pipeline,
        "build_tasks",
        lambda *args: [
            ("dwd_solar", "00183"),
            ("dwd_wind", "00183"),
            ("dwd_wind", "01975"),
        ],
    )

    extract = Mock(
        side_effect=[
            (None, "start", "end"),
            (None, "start", "end"),
            (directory, "start", "end"),
        ]
    )

    load = Mock(return_value=50)

    monkeypatch.setattr(
        pipeline, "run_incremental", extract
    )

    monkeypatch.setattr(
        pipeline, "load_incremental", load
    )

    pipeline.run_pipeline(
        mode="daily",
        apply=True,
    )

    assert extract.call_count == 3

    load.assert_called_once_with(
        directory,
        "dwd_wind",
        "start",
        "end",
        "01975",
    )

    output = capsys.readouterr().out

    assert "Skipped empty batches: 2" in output
    assert "Completed tasks: 1" in output
    assert "Processed records: 50" in output
    assert "Incremental pipeline: SUCCESS" in output


def test_pipeline_rejects_empty_smard_batch(
    monkeypatch,
):

    monkeypatch.setattr(
        pipeline,
        "build_tasks",
        lambda *args: [("smard", None)],
    )

    extract = Mock(
        return_value=(None, "start", "end")
    )

    load = Mock()

    monkeypatch.setattr(
        pipeline, "run_incremental", extract
    )

    monkeypatch.setattr(
        pipeline, "load_incremental", load
    )

    with pytest.raises(
        RuntimeError,
        match="Unexpected empty SMARD batch",
    ):

        pipeline.run_pipeline(
            mode="daily",
            apply=True,
        )

    load.assert_not_called()


def test_pipeline_propagates_extraction_failure(
    monkeypatch,
):

    monkeypatch.setattr(
        pipeline,
        "build_tasks",
        lambda *args: [
            ("dwd_wind", "00183"),
            ("dwd_solar", "00183"),
        ],
    )

    extract = Mock(
        side_effect=RuntimeError("Extraction failed")
    )

    load = Mock()

    monkeypatch.setattr(
        pipeline, "run_incremental", extract
    )

    monkeypatch.setattr(
        pipeline, "load_incremental", load
    )

    with pytest.raises(
        RuntimeError,
        match="Extraction failed",
    ):

        pipeline.run_pipeline(
            mode="daily",
            apply=True,
        )

    extract.assert_called_once()
    load.assert_not_called()


def test_pipeline_propagates_loading_failure(
    monkeypatch,
):

    monkeypatch.setattr(
        pipeline,
        "build_tasks",
        lambda *args: [("smard", None)],
    )

    extract = Mock(
        return_value=(
            Path("test_batch"),
            "start",
            "end",
        )
    )

    load = Mock(
        side_effect=RuntimeError("Loading failed")
    )

    monkeypatch.setattr(
        pipeline, "run_incremental", extract
    )

    monkeypatch.setattr(
        pipeline, "load_incremental", load
    )

    with pytest.raises(
        RuntimeError,
        match="Loading failed",
    ):

        pipeline.run_pipeline(
            mode="daily",
            apply=True,
        )

    load.assert_called_once()
