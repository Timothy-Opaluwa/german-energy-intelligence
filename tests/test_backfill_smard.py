from ingestion.backfill_smard import iter_months

import pytest


def test_single_month():
    assert list(
        iter_months("2020-01", "2020-01")
    ) == ["2020-01"]


def test_six_year_backfill():
    periods = list(
        iter_months("2020-01", "2025-12")
    )

    assert len(periods) == 72
    assert len(set(periods)) == 72
    assert periods[0] == "2020-01"
    assert periods[-1] == "2025-12"


def test_invalid_date_range():
    with pytest.raises(ValueError):
        list(
            iter_months("2025-01", "2020-01")
        )
