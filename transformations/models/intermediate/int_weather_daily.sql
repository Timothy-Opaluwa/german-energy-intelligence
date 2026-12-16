with wind_daily as (

    select
        date_id,
        station_id,

        count(*) as wind_recorded_hours,

        countif(is_valid_measurement)
            as wind_valid_hours,

        avg(
            if(
                is_valid_measurement,
                wind_speed_ms,
                null
            )
        ) as average_wind_speed_ms,

        max(
            if(
                is_valid_measurement,
                wind_speed_ms,
                null
            )
        ) as maximum_hourly_wind_speed_ms

    from {{ ref('fct_wind_hourly') }}

    group by date_id, station_id

),

solar_daily as (

    select
        date_id,
        station_id,

        count(*) as solar_recorded_observations,

        countif(is_valid_measurement)
            as solar_valid_observations,

        sum(
            if(
                is_valid_measurement,
                global_radiation_kwh_m2,
                null
            )
        ) as observed_solar_radiation_kwh_m2,

        avg(
            if(
                is_valid_measurement,
                global_radiation_kwh_m2,
                null
            )
        ) as average_hourly_solar_radiation_kwh_m2

    from {{ ref('fct_solar_observations') }}

    group by date_id, station_id

),

expected_station_days as (

    select
        d.date_id,
        d.calendar_date,
        d.expected_hours,

        s.station_id,
        s.station_name,
        s.station_region

    from {{ ref('mart_daily_energy_mix') }} as m

    join {{ ref('dim_date') }} as d
        on m.date_id = d.date_id

    cross join {{ ref('dim_weather_station') }} as s

),

combined as (

    select
        e.*,

        coalesce(w.wind_recorded_hours, 0)
            as wind_recorded_hours,

        coalesce(w.wind_valid_hours, 0)
            as wind_valid_hours,

        coalesce(s.solar_recorded_observations, 0)
            as solar_recorded_observations,

        coalesce(s.solar_valid_observations, 0)
            as solar_valid_observations,

        w.average_wind_speed_ms,
        w.maximum_hourly_wind_speed_ms,

        s.observed_solar_radiation_kwh_m2,
        s.average_hourly_solar_radiation_kwh_m2

    from expected_station_days as e

    left join wind_daily as w
        on e.date_id = w.date_id
        and e.station_id = w.station_id

    left join solar_daily as s
        on e.date_id = s.date_id
        and e.station_id = s.station_id

),

coverage as (

    select
        *,

        safe_divide(
            wind_valid_hours,
            expected_hours
        ) as wind_coverage_ratio,

        safe_divide(
            solar_valid_observations,
            expected_hours
        ) as solar_coverage_ratio

    from combined

)

select
    *,

    to_hex(
        sha256(
            to_json_string(
                struct(date_id, station_id)
            )
        )
    ) as weather_station_day_id,

    wind_coverage_ratio >= 0.90
        as is_wind_eligible,

    solar_coverage_ratio >= 0.90
        as is_solar_eligible

from coverage
