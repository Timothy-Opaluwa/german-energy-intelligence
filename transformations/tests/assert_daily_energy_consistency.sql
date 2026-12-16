select
    date_id,
    energy_type_id,
    expected_hours,
    recorded_hours,
    complete_hours,
    expected_quarter_hours,
    valid_quarter_hours,
    daily_energy_mwh,
    is_complete_day

from {{ ref('int_energy_daily') }}

where recorded_hours > expected_hours

    or complete_hours > recorded_hours

    or valid_quarter_hours > expected_quarter_hours

    or is_complete_day is distinct from
        (complete_hours = expected_hours)

    or (
        is_complete_day
        and daily_energy_mwh is null
    )

    or (
        not is_complete_day
        and daily_energy_mwh is not null
    )
