with source_data as (

    select
        timestamp_utc,
        filter_id,
        energy_type,
        metric,
        category,
        region,
        resolution,
        reported_value,
        unit,
        source_chunk_timestamp,
        source_url,
        source_attribution,
        ingested_at

    from {{ source('energy_raw', 'smard_observations') }}

    where timestamp_utc >= timestamp('2019-12-31 23:00:00+00')

),

standardized as (

    select
        to_hex(
            sha256(
                to_json_string(
                    struct(filter_id, region, timestamp_utc)
                )
            )
        ) as observation_id,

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

        filter_id,
        energy_type,
        metric,
        category,
        region,
        resolution,

        reported_value as energy_mwh,

        unit,

        reported_value is null as is_missing_measurement,

        coalesce(
            reported_value < 0,
            false
        ) as is_negative_measurement,

        source_chunk_timestamp,
        source_url,
        source_attribution,
        ingested_at

    from source_data

)

select *
from standardized
