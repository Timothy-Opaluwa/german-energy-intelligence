with daily_weather as (

    select
        date_id,

        count(*) as expected_weather_stations,

        countif(is_wind_eligible)
            as eligible_wind_stations,

        countif(is_solar_eligible)
            as eligible_solar_stations,

        avg(
            if(
                is_wind_eligible,
                average_wind_speed_ms,
                null
            )
        ) as average_wind_speed_ms,

        avg(
            if(
                is_solar_eligible,
                average_hourly_solar_radiation_kwh_m2,
                null
            )
        ) as average_hourly_solar_radiation_kwh_m2,

        avg(wind_coverage_ratio)
            as average_wind_coverage_ratio,

        avg(solar_coverage_ratio)
            as average_solar_coverage_ratio

    from {{ ref('int_weather_daily') }}

    group by date_id

),

combined as (

    select
        m.date_id,
        m.calendar_date,
        m.expected_hours,

        d.calendar_year,
        d.month_number,
        d.year_month,
        d.season,

        m.solar_generation_mwh,
        m.wind_onshore_generation_mwh,
        m.wind_offshore_generation_mwh,
        m.total_wind_generation_mwh,
        m.renewable_generation_mwh,
        m.total_generation_mwh,
        m.renewable_share_pct,

        w.expected_weather_stations,
        w.eligible_wind_stations,
        w.eligible_solar_stations,

        w.average_wind_coverage_ratio,
        w.average_solar_coverage_ratio,

        case
            when w.eligible_wind_stations >= 9
            then w.average_wind_speed_ms
        end as average_wind_speed_ms,

        case
            when w.eligible_solar_stations >= 9
            then w.average_hourly_solar_radiation_kwh_m2
        end as average_hourly_solar_radiation_kwh_m2

    from {{ ref('mart_daily_energy_mix') }} as m

    left join daily_weather as w
        on m.date_id = w.date_id

    left join {{ ref('dim_date') }} as d
        on m.date_id = d.date_id

)

select
    *,

    average_wind_speed_ms * 3.6
        as average_wind_speed_kmh,

    safe_divide(
        wind_onshore_generation_mwh,
        expected_hours
    ) as average_onshore_generation_mw,

    safe_divide(
        solar_generation_mwh,
        expected_hours
    ) as average_solar_generation_mw,

    average_wind_speed_ms is not null
        and wind_onshore_generation_mwh is not null
        as is_wind_analysis_eligible,

    average_hourly_solar_radiation_kwh_m2 is not null
        and solar_generation_mwh is not null
        as is_solar_analysis_eligible

from combined
