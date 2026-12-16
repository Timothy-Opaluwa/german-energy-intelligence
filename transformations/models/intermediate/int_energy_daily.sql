with fact_daily as (

    select
        date_id,
        energy_type_id,

        count(*) as recorded_hours,

        countif(is_complete_hour)
            as complete_hours,

        sum(observation_count)
            as recorded_quarter_hours,

        sum(valid_observation_count)
            as valid_quarter_hours,

        sum(missing_observation_count)
            as missing_quarter_hours,

        sum(observed_energy_mwh)
            as observed_daily_energy_mwh,

        sum(hourly_energy_mwh)
            as complete_hour_energy_mwh,

        max(latest_ingested_at)
            as latest_ingested_at

    from {{ ref('fct_energy_hourly') }}

    where region = 'DE'

    group by
        date_id,
        energy_type_id

),

date_bounds as (

    select
        min(hour_date_local) as first_date,
        max(hour_date_local) as last_date

    from {{ ref('fct_energy_hourly') }}

    where region = 'DE'

),

expected_series_days as (

    select
        d.date_id,
        d.calendar_date,
        d.expected_hours,

        e.energy_type_id,
        e.energy_type_name,
        e.category,
        e.is_discontinued_series

    from {{ ref('dim_date') }} as d

    cross join {{ ref('dim_energy_type') }} as e

    cross join date_bounds as b

    where d.calendar_date between
        b.first_date and b.last_date

),

daily_coverage as (

    select
        e.*,

        e.expected_hours * 4
            as expected_quarter_hours,

        coalesce(f.recorded_hours, 0)
            as recorded_hours,

        coalesce(f.complete_hours, 0)
            as complete_hours,

        coalesce(f.recorded_quarter_hours, 0)
            as recorded_quarter_hours,

        coalesce(f.valid_quarter_hours, 0)
            as valid_quarter_hours,

        coalesce(f.missing_quarter_hours, 0)
            as missing_quarter_hours,

        f.observed_daily_energy_mwh,
        f.complete_hour_energy_mwh,
        f.latest_ingested_at

    from expected_series_days as e

    left join fact_daily as f
        on e.date_id = f.date_id
        and e.energy_type_id = f.energy_type_id

)

select
    *,

    expected_hours - recorded_hours
        as absent_hours,

    expected_quarter_hours - recorded_quarter_hours
        as absent_quarter_hours,

    safe_divide(
        valid_quarter_hours,
        expected_quarter_hours
    ) as measurement_coverage_ratio,

    complete_hours = expected_hours
        as is_complete_day,

    case
        when complete_hours = expected_hours
        then complete_hour_energy_mwh
        else null
    end as daily_energy_mwh

from daily_coverage
