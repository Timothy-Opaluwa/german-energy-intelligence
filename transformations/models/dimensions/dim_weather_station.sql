with wind_stations as (

    select distinct
        station_id,
        station_name,
        station_region

    from {{ ref('int_wind_hourly') }}

),

solar_stations as (

    select distinct
        station_id,
        station_name,
        station_region

    from {{ ref('int_solar_observations') }}

),

combined as (

    select
        station_id,
        station_name,
        station_region,
        'wind' as measurement_type

    from wind_stations

    union all

    select
        station_id,
        station_name,
        station_region,
        'solar' as measurement_type

    from solar_stations

),

final as (

    select
        station_id,
        station_name,
        station_region,

        initcap(station_region)
            as station_region_name,

        'DE' as country_code,

        'Germany' as country_name,

        countif(measurement_type = 'wind') > 0
            as has_wind_observations,

        countif(measurement_type = 'solar') > 0
            as has_solar_observations

    from combined

    group by
        station_id,
        station_name,
        station_region

)

select *
from final
