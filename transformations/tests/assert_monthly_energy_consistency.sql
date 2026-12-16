select
    month_start_date,
    expected_days,
    available_days,
    complete_days,
    structural_zero_days,
    is_complete_month,
    monthly_coverage_ratio,
    renewable_share_pct,
    generation_mom_change_pct,
    generation_yoy_change_pct

from {{ ref('mart_monthly_energy_trends') }}

where available_days not between 1 and expected_days

    or complete_days not between 0 and available_days

    or structural_zero_days not between 0 and available_days

    or monthly_coverage_ratio not between 0 and 1

    or is_complete_month is distinct from (
        available_days = expected_days
        and complete_days = available_days
    )

    or renewable_share_pct not between 0 and 100

    or (
        not coalesce(is_complete_month, false)
        or not coalesce(previous_month_is_complete, false)
    )
    and generation_mom_change_pct is not null

    or (
        not coalesce(is_complete_month, false)
        or not coalesce(previous_year_is_complete, false)
    )
    and (
        generation_yoy_change_pct is not null
        or renewable_share_yoy_change_pp is not null
        or solar_generation_yoy_change_pct is not null
        or wind_generation_yoy_change_pct is not null
    )
