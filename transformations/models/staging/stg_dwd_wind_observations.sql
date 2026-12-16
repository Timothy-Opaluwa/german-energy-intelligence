with source_data as (

    select
        station_id,
        station_name,
        station_region,
        timestamp_utc,
        source_timestamp,
        wind_speed_ms,
        wind_direction_degrees,
        quality_code,
        source_url,
        source_attribution,
        ingested_at

    from {{ source('energy_raw', 'dwd_wind_observations') }}

    where timestamp_utc >= timestamp('2020-01-01')

),

standardized as (

    select
        to_hex(
            sha256(
                to_json_string(
                    struct(station_id, timestamp_utc)
                )
            )
        ) as observation_id,

        station_id,
        station_name,
        station_region,

        timestamp_utc,

        date(timestamp_utc) as observation_date_utc,

        datetime(
            timestamp_utc,
            'Europe/Berlin'
        ) as observation_datetime_local,

        date(
            timestamp_utc,
            'Europe/Berlin'
        ) as observation_date_local,

        wind_speed_ms,

        wind_speed_ms * 3.6 as wind_speed_kmh,

        wind_direction_degrees,
        quality_code,

        wind_speed_ms is null
            as is_missing_measurement,

        coalesce(
            wind_speed_ms < 0,
            false
        ) as is_negative_measurement,

        source_timestamp,
        source_url,
        source_attribution,
        ingested_at

    from source_data

)

select *
from standardized
