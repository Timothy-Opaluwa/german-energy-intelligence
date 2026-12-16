from datetime import datetime, timezone

import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from ingestion.validate_incremental import (
    validate_incremental,
)


START = datetime(
    2026, 12, 2, tzinfo=timezone.utc
)

END = datetime(
    2026, 12, 3, tzinfo=timezone.utc
)


def write_batch(tmp_path, timestamps):

    directory = tmp_path / "dwd_wind_observations"

    directory.mkdir()

    table = pa.Table.from_pylist([
        {
            "station_id": "00183",
            "timestamp_utc": timestamp,
            "wind_speed_ms": 5.0,
        }
        for timestamp in timestamps
    ])

    pq.write_table(
        table,
        directory / "part-0000.parquet",
    )

    return directory


def test_valid_incremental_batch(tmp_path):

    directory = write_batch(tmp_path, [START])

    assert validate_incremental(
        directory,
        "dwd_wind",
        START,
        END,
        "00183",
    ) == 1


def test_duplicate_incremental_key(tmp_path):

    directory = write_batch(
        tmp_path,
        [START, START],
    )

    with pytest.raises(RuntimeError):

        validate_incremental(
            directory,
            "dwd_wind",
            START,
            END,
            "00183",
        )


def test_outside_incremental_window(tmp_path):

    directory = write_batch(tmp_path, [END])

    with pytest.raises(RuntimeError):

        validate_incremental(
            directory,
            "dwd_wind",
            START,
            END,
            "00183",
        )
