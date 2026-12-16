select
    energy_hour_id,
    observation_count,
    valid_observation_count,
    missing_observation_count,
    absent_observation_count,
    measurement_coverage_ratio,
    is_complete_hour,
    observed_energy_mwh,
    hourly_energy_mwh

from {{ ref('int_energy_hourly') }}

where
    observation_count not between 1 and 4

    or valid_observation_count
        + missing_observation_count
        != observation_count

    or observation_count
        + absent_observation_count
        != 4

    or measurement_coverage_ratio not between 0 and 1

    or is_complete_hour is distinct from (
        observation_count = 4
        and valid_observation_count = 4
    )

    or (
        is_complete_hour
        and (
            hourly_energy_mwh is null
            or hourly_energy_mwh
                is distinct from observed_energy_mwh
        )
    )

    or (
        not is_complete_hour
        and hourly_energy_mwh is not null
    )
