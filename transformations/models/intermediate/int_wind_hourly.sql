select
    observation_id as wind_hour_id,

    station_id,
    station_name,
    station_region,

    timestamp_utc as hour_timestamp_utc,

    observation_date_utc as hour_date_utc,

    observation_datetime_local as hour_datetime_local,

    observation_date_local as hour_date_local,

    wind_speed_ms,
    wind_speed_kmh,
    wind_direction_degrees,

    quality_code,

    not is_missing_measurement
        and not is_negative_measurement
        as is_valid_measurement,

    is_missing_measurement,
    is_negative_measurement,

    ingested_at as latest_ingested_at

from {{ ref('stg_dwd_wind_observations') }}
