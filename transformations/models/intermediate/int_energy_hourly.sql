with hourly_aggregation as (

    select
        timestamp_trunc(
            timestamp_utc,
            hour
        ) as hour_timestamp_utc,

        filter_id,
        energy_type,
        metric,
        category,
        region,

        count(*) as observation_count,

        count(energy_mwh)
            as valid_observation_count,

        countif(energy_mwh is null)
            as missing_observation_count,

        sum(energy_mwh)
            as observed_energy_mwh,

        max(ingested_at)
            as latest_ingested_at

    from {{ ref('stg_smard_observations') }}

    group by
        1, 2, 3, 4, 5, 6

),

final as (

    select
        to_hex(
            sha256(
                to_json_string(
                    struct(
                        filter_id,
                        region,
                        hour_timestamp_utc
                    )
                )
            )
        ) as energy_hour_id,

        hour_timestamp_utc,

        date(hour_timestamp_utc)
            as hour_date_utc,

        datetime(
            hour_timestamp_utc,
            'Europe/Berlin'
        ) as hour_datetime_local,

        date(
            hour_timestamp_utc,
            'Europe/Berlin'
        ) as hour_date_local,

        extract(
            hour from datetime(
                hour_timestamp_utc,
                'Europe/Berlin'
            )
        ) as hour_of_day_local,

        filter_id,
        energy_type,
        metric,
        category,
        region,

        4 as expected_observation_count,

        observation_count,
        valid_observation_count,
        missing_observation_count,

        greatest(
            4 - observation_count,
            0
        ) as absent_observation_count,

        safe_divide(
            valid_observation_count,
            4
        ) as measurement_coverage_ratio,

        observation_count = 4
            and valid_observation_count = 4
            as is_complete_hour,

        observed_energy_mwh,

        case
            when observation_count = 4
                and valid_observation_count = 4
            then observed_energy_mwh
            else null
        end as hourly_energy_mwh,

        latest_ingested_at

    from hourly_aggregation

)

select *
from final
