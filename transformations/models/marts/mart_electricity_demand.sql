{{ config(
    materialized='table',
    partition_by={
        "field": "calendar_date",
        "data_type": "date",
        "granularity": "day"
    }
) }}

with hourly_demand as (

    select
        energy_hour_id as demand_hour_id,
        date_id,
        hour_timestamp_utc,
        hour_datetime_local,
        hour_date_local as calendar_date,
        hour_of_day_local,

        expected_observation_count,
        valid_observation_count,
        measurement_coverage_ratio,
        is_complete_hour,

        observed_energy_mwh
            as observed_consumption_mwh,

        hourly_energy_mwh
            as hourly_consumption_mwh,

        hourly_energy_mwh
            as average_hourly_load_mw,

        latest_ingested_at

    from {{ ref('fct_energy_hourly') }}

    where energy_type_id = 410
        and region = 'DE'

),

enriched as (

    select
        h.*,

        d.calendar_year,
        d.calendar_quarter,
        d.month_number,
        d.month_name,
        d.year_month,
        d.day_name,
        d.iso_day_of_week,
        d.is_weekend,
        d.season,
        d.expected_hours,

        case
            when h.hour_of_day_local between 0 and 5
                then 'Overnight'
            when h.hour_of_day_local between 6 and 9
                then 'Morning'
            when h.hour_of_day_local between 10 and 15
                then 'Midday'
            when h.hour_of_day_local between 16 and 20
                then 'Evening'
            else 'Late Evening'
        end as demand_period,

        case
            when h.hour_of_day_local between 0 and 5
                then 1
            when h.hour_of_day_local between 6 and 9
                then 2
            when h.hour_of_day_local between 10 and 15
                then 3
            when h.hour_of_day_local between 16 and 20
                then 4
            else 5
        end as demand_period_sort

    from hourly_demand as h

    left join {{ ref('dim_date') }} as d
        on h.date_id = d.date_id

)

select
    *

from enriched
