from datetime import date, datetime, time, timezone
from zoneinfo import ZoneInfo


BERLIN = ZoneInfo("Europe/Berlin")


def month_bounds(period):
    first_day = date.fromisoformat(
        f"{period}-01"
    )

    if first_day.month == 12:
        next_month = date(
            first_day.year + 1, 1, 1
        )
    else:
        next_month = date(
            first_day.year,
            first_day.month + 1,
            1
        )

    start = datetime.combine(
        first_day,
        time.min,
        tzinfo=BERLIN
    )

    end = datetime.combine(
        next_month,
        time.min,
        tzinfo=BERLIN
    )

    return (
        start.astimezone(timezone.utc),
        end.astimezone(timezone.utc)
    )
