with renewable_daily as (

    select
        date_id,
        calendar_date,
        energy_type_id,
        energy_type_name,
        expected_hours,
        recorded_hours,
        complete_hours,
        expected_quarter_hours,
        valid_quarter_hours,
        measurement_coverage_ratio,
        is_complete_day,
        observed_daily_energy_mwh,
        daily_energy_mwh,
        latest_ingested_at

    from {{ ref('int_energy_daily') }}

    where category = 'renewable'

),

enriched as (

    select
        r.*,

        d.calendar_year,
        d.calendar_quarter,
        d.month_number,
        d.month_name,
        d.year_month,
        d.season,

        m.renewable_generation_mwh
            as total_renewable_generation_mwh,

        m.total_generation_mwh

    from renewable_daily as r

    left join {{ ref('dim_date') }} as d
        on r.date_id = d.date_id

    left join {{ ref('mart_daily_energy_mix') }} as m
        on r.date_id = m.date_id

)

select
    *,

    to_hex(
        sha256(
            to_json_string(
                struct(date_id, energy_type_id)
            )
        )
    ) as renewable_day_id,

    safe_divide(
        daily_energy_mwh,
        expected_hours
    ) as average_generation_mw,

    safe_divide(
        daily_energy_mwh,
        total_renewable_generation_mwh
    ) * 100 as share_of_renewables_pct,

    safe_divide(
        daily_energy_mwh,
        total_generation_mwh
    ) * 100 as share_of_total_generation_pct

from enriched
