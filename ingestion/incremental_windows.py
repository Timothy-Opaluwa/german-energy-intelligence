import json
from datetime import date, datetime, time, timedelta, timezone
from pathlib import Path
from zoneinfo import ZoneInfo


def get_incremental_config(dataset):
    config = json.loads(
        Path("config/incremental.json").read_text(
            encoding="utf-8"
        )
    )

    if dataset not in config:
        raise ValueError(f"Unknown dataset: {dataset}")

    return config[dataset]


def incremental_bounds(dataset, mode, as_of=None):
    config = get_incremental_config(dataset)

    tz = ZoneInfo(config["timezone"])

    if as_of is None:
        as_of = datetime.now(tz).date()

    if isinstance(as_of, str):
        as_of = date.fromisoformat(as_of)

    initial_date = date.fromisoformat(
        config["start_date"]
    )

    if mode == "catchup":
        start_date = initial_date

    elif mode == "daily":
        start_date = max(
            initial_date,
            as_of - timedelta(
                days=config["lookback_days"]
            )
        )

    else:
        raise ValueError(f"Unknown mode: {mode}")

    if start_date >= as_of:
        raise ValueError("Invalid incremental date range")

    start = datetime.combine(
        start_date,
        time.min,
        tzinfo=tz,
    )

    end = datetime.combine(
        as_of,
        time.min,
        tzinfo=tz,
    )

    return (
        start.astimezone(timezone.utc),
        end.astimezone(timezone.utc),
    )
