select
    observation_id as solar_observation_id,

    station_id,
    station_name,
    station_region,

    timestamp_utc as measurement_timestamp_utc,

    observation_date_utc as measurement_date_utc,

    observation_datetime_local
        as measurement_datetime_local,

    observation_date_local
        as measurement_date_local,

    source_solar_time,

    global_radiation_j_cm2,
    diffuse_radiation_j_cm2,
    longwave_radiation_j_cm2,

    global_radiation_kwh_m2,
    diffuse_radiation_kwh_m2,

    sunshine_duration_minutes,
    solar_zenith_degrees,

    quality_code,

    not is_missing_measurement
        and not is_negative_measurement
        as is_valid_measurement,

    is_missing_measurement,
    is_negative_measurement,

    ingested_at as latest_ingested_at

from {{ ref('stg_dwd_solar_observations') }}
