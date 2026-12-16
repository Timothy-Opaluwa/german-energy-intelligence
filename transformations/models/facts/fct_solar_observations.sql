{{
    config(
        materialized='table',
        partition_by={
            "field": "measurement_date_local",
            "data_type": "date",
            "granularity": "day"
        },
        cluster_by=["station_id"]
    )
}}

select
    solar_observation_id,

    cast(
        format_date('%Y%m%d', measurement_date_local)
        as int64
    ) as date_id,

    station_id,

    measurement_timestamp_utc,
    measurement_date_utc,
    measurement_datetime_local,
    measurement_date_local,

    source_solar_time,

    global_radiation_j_cm2,
    diffuse_radiation_j_cm2,
    longwave_radiation_j_cm2,

    global_radiation_kwh_m2,
    diffuse_radiation_kwh_m2,

    sunshine_duration_minutes,
    solar_zenith_degrees,

    quality_code,

    is_valid_measurement,
    is_missing_measurement,
    is_negative_measurement,

    latest_ingested_at

from {{ ref('int_solar_observations') }}
