with energy_quality as (

    select
        date_id,
        calendar_date,

        'SMARD' as source_system,
        'Electricity' as dataset_name,

        count(*) as expected_entities,

        countif(is_complete_day)
            as eligible_entities,

        sum(expected_quarter_hours)
            as expected_observations,

        sum(recorded_quarter_hours)
            as recorded_observations,

        sum(valid_quarter_hours)
            as valid_observations

    from {{ ref('int_energy_daily') }}

    where not is_discontinued_series

    group by date_id, calendar_date

),

wind_quality as (

    select
        date_id,
        calendar_date,

        'DWD' as source_system,
        'Wind' as dataset_name,

        count(*) as expected_entities,

        countif(is_wind_eligible)
            as eligible_entities,

        sum(expected_hours)
            as expected_observations,

        sum(wind_recorded_hours)
            as recorded_observations,

        sum(wind_valid_hours)
            as valid_observations

    from {{ ref('int_weather_daily') }}

    group by date_id, calendar_date

),

solar_quality as (

    select
        date_id,
        calendar_date,

        'DWD' as source_system,
        'Solar' as dataset_name,

        count(*) as expected_entities,

        countif(is_solar_eligible)
            as eligible_entities,

        sum(expected_hours)
            as expected_observations,

        sum(solar_recorded_observations)
            as recorded_observations,

        sum(solar_valid_observations)
            as valid_observations

    from {{ ref('int_weather_daily') }}

    group by date_id, calendar_date

),

combined as (

    select * from energy_quality

    union all

    select * from wind_quality

    union all

    select * from solar_quality

),

metrics as (

    select
        *,

        recorded_observations - valid_observations
            as missing_measurements,

        greatest(
            expected_observations - recorded_observations,
            0
        ) as observation_count_shortfall,

        greatest(
            recorded_observations - expected_observations,
            0
        ) as excess_observations,

        safe_divide(
            valid_observations,
            expected_observations
        ) as measurement_coverage_ratio,

        safe_divide(
            valid_observations,
            recorded_observations
        ) as measurement_validity_ratio,

        safe_divide(
            eligible_entities,
            expected_entities
        ) as entity_eligibility_ratio

    from combined

)

select
    *,

    to_hex(
        sha256(
            to_json_string(
                struct(date_id, dataset_name)
            )
        )
    ) as quality_day_id,

    case
        when recorded_observations = 0
            then 'Unavailable'
        when eligible_entities = expected_entities
            then 'Complete Eligibility'
        when eligible_entities = 0
            then 'Insufficient'
        else 'Partial Eligibility'
    end as quality_status

from metrics
