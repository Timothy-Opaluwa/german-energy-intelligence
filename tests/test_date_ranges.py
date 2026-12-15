from ingestion.date_ranges import month_bounds


def test_january_bounds():
    start, end = month_bounds("2020-01")

    assert start.isoformat() == (
        "2019-12-31T23:00:00+00:00"
    )

    assert end.isoformat() == (
        "2020-01-31T23:00:00+00:00"
    )


def test_leap_year_february():
    start, end = month_bounds("2020-02")

    assert (end - start).total_seconds() == (
        29 * 24 * 3600
    )


def test_spring_daylight_saving():
    start, end = month_bounds("2020-03")

    assert (end - start).total_seconds() == (
        (31 * 24 - 1) * 3600
    )


def test_autumn_daylight_saving():
    start, end = month_bounds("2020-10")

    assert (end - start).total_seconds() == (
        (31 * 24 + 1) * 3600
    )


def test_december_year_boundary():
    _, end = month_bounds("2025-12")

    assert end.isoformat() == (
        "2025-12-31T23:00:00+00:00"
    )
