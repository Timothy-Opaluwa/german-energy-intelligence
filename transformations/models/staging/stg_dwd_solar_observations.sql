with source_data as (

    select
        station_id,
        station_name,
        station_region,
        measurement_timestamp_utc,
        source_timestamp,
        source_solar_time,
        global_radiation_j_cm2,
        diffuse_radiation_j_cm2,
        longwave_radiation_j_cm2,
        sunshine_duration_minutes,
        solar_zenith_degrees,
        quality_code,
        source_url,
        source_attribution,
        ingested_at

    from {{ source('energy_raw', 'dwd_solar_observations') }}

    where measurement_timestamp_utc >= timestamp('2020-01-01')

),

standardized as (

    select
        to_hex(
            sha256(
                to_json_string(
                    struct(
                        station_id,
                        measurement_timestamp_utc
                    )
                )
            )
        ) as observation_id,

        station_id,
        station_name,
        station_region,

        measurement_timestamp_utc as timestamp_utc,

        date(
            measurement_timestamp_utc
        ) as observation_date_utc,

        datetime(
            measurement_timestamp_utc,
            'Europe/Berlin'
        ) as observation_datetime_local,

        date(
            measurement_timestamp_utc,
            'Europe/Berlin'
        ) as observation_date_local,

        global_radiation_j_cm2,
        diffuse_radiation_j_cm2,
        longwave_radiation_j_cm2,

        global_radiation_j_cm2 / 360.0
            as global_radiation_kwh_m2,

        diffuse_radiation_j_cm2 / 360.0
            as diffuse_radiation_kwh_m2,

        sunshine_duration_minutes,
        solar_zenith_degrees,
        quality_code,

        global_radiation_j_cm2 is null
            as is_missing_measurement,

        coalesce(
            global_radiation_j_cm2 < 0,
            false
        ) as is_negative_measurement,

        source_timestamp,
        source_solar_time,
        source_url,
        source_attribution,
        ingested_at

    from source_data

)

select *
from standardized
