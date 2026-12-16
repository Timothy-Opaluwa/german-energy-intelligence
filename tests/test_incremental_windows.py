from datetime import datetime, timezone

import pytest

from ingestion.incremental_windows import incremental_bounds


def test_smard_catchup_boundary():
    start, end = incremental_bounds(
        "smard", "catchup", "2026-12-16"
    )

    assert start == datetime(
        2025, 12, 31, 23, tzinfo=timezone.utc
    )

    assert end == datetime(
        2026, 12, 15, 23, tzinfo=timezone.utc
    )


def test_wind_daily_lookback():
    start, end = incremental_bounds(
        "dwd_wind", "daily", "2026-12-16"
    )

    assert (end - start).days == 14


def test_solar_daily_lookback():
    start, end = incremental_bounds(
        "dwd_solar", "daily", "2026-12-16"
    )

    assert (end - start).days == 60


def test_daily_window_respects_initial_date():
    start, end = incremental_bounds(
        "dwd_wind", "daily", "2026-01-05"
    )

    assert start == datetime(
        2026, 1, 1, tzinfo=timezone.utc
    )


def test_invalid_mode():
    with pytest.raises(ValueError):
        incremental_bounds(
            "smard", "invalid", "2026-12-16"
        )
