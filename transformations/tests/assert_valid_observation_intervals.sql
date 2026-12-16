select
    'smard' as dataset,
    observation_id,
    timestamp_utc

from {{ ref('stg_smard_observations') }}

where mod(
    unix_micros(timestamp_utc),
    900000000
) != 0

union all

select
    'dwd_wind',
    observation_id,
    timestamp_utc

from {{ ref('stg_dwd_wind_observations') }}

where mod(
    unix_micros(timestamp_utc),
    3600000000
) != 0
