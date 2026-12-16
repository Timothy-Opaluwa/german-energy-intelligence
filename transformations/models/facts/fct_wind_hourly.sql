{{
    config(
        materialized='table',
        partition_by={
            "field": "hour_date_local",
            "data_type": "date",
            "granularity": "day"
        },
        cluster_by=["station_id"]
    )
}}

select
    wind_hour_id,

    cast(
        format_date('%Y%m%d', hour_date_local)
        as int64
    ) as date_id,

    station_id,

    hour_timestamp_utc,
    hour_date_utc,
    hour_datetime_local,
    hour_date_local,

    wind_speed_ms,
    wind_speed_kmh,
    wind_direction_degrees,

    quality_code,

    is_valid_measurement,
    is_missing_measurement,
    is_negative_measurement,

    latest_ingested_at

from {{ ref('int_wind_hourly') }}
