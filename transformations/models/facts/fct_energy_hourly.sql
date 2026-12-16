{{
    config(
        materialized='table',
        partition_by={
            "field": "hour_date_local",
            "data_type": "date",
            "granularity": "day"
        },
        cluster_by=[
            "energy_type_id",
            "region"
        ]
    )
}}

select
    energy_hour_id,

    cast(
        format_date('%Y%m%d', hour_date_local)
        as int64
    ) as date_id,

    filter_id as energy_type_id,

    region,

    hour_timestamp_utc,
    hour_date_utc,
    hour_datetime_local,
    hour_date_local,
    hour_of_day_local,

    expected_observation_count,
    observation_count,
    valid_observation_count,
    missing_observation_count,
    absent_observation_count,

    measurement_coverage_ratio,
    is_complete_hour,

    observed_energy_mwh,
    hourly_energy_mwh,

    latest_ingested_at

from {{ ref('int_energy_hourly') }}
