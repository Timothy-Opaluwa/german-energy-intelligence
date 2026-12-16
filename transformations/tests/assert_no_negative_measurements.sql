select
    'smard' as dataset,
    observation_id,
    energy_mwh as measurement_value

from {{ ref('stg_smard_observations') }}

where is_negative_measurement

union all

select
    'dwd_wind',
    observation_id,
    wind_speed_ms

from {{ ref('stg_dwd_wind_observations') }}

where is_negative_measurement

union all

select
    'dwd_solar',
    observation_id,
    global_radiation_j_cm2

from {{ ref('stg_dwd_solar_observations') }}

where is_negative_measurement
