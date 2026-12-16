select
    quality_day_id,
    dataset_name,
    expected_observations,
    recorded_observations,
    valid_observations,
    missing_measurements,
    observation_count_shortfall,
    excess_observations,
    expected_entities,
    eligible_entities

from {{ ref('mart_data_quality') }}

where expected_observations <= 0

    or recorded_observations < 0

    or valid_observations < 0

    or valid_observations > recorded_observations

    or expected_entities <= 0

    or eligible_entities not between 0 and expected_entities

    or missing_measurements is distinct from
        (recorded_observations - valid_observations)

    or expected_observations + excess_observations
        is distinct from
        recorded_observations + observation_count_shortfall

    or (
        dataset_name != 'Solar'
        and recorded_observations > expected_observations
    )

    or measurement_validity_ratio not between 0 and 1

    or entity_eligibility_ratio not between 0 and 1
