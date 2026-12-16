with daily_series as (

    select
        *,

        case
            when energy_type_id = 1224
                and calendar_date >= date '2023-04-16'
                and not is_complete_day and coalesce(observed_daily_energy_mwh, 0) = 0
            then 0.0

            else daily_energy_mwh
        end as analytical_energy_mwh,

        energy_type_id = 1224
            and calendar_date >= date '2023-04-16'
            and not is_complete_day and coalesce(observed_daily_energy_mwh, 0) = 0
            as is_structural_zero

    from {{ ref('int_energy_daily') }}

),

daily_mix as (

    select
        date_id,
        calendar_date,
        expected_hours,

        count(*) as electricity_series_count,

        countif(is_complete_day)
            as measured_complete_series_count,

        countif(is_structural_zero)
            as structural_zero_series_count,

        countif(analytical_energy_mwh is null)
            as unavailable_series_count,

        countif(
            category in (
                'renewable',
                'conventional',
                'storage'
            )
            and analytical_energy_mwh is null
        ) as unavailable_generation_series_count,

        sum(
            if(
                category = 'renewable',
                analytical_energy_mwh,
                null
            )
        ) as renewable_generation_mwh,

        sum(
            if(
                category = 'conventional',
                analytical_energy_mwh,
                null
            )
        ) as conventional_generation_mwh,

        sum(
            if(
                category = 'storage',
                analytical_energy_mwh,
                null
            )
        ) as pumped_storage_generation_mwh,

        sum(
            if(
                category = 'consumption',
                analytical_energy_mwh,
                null
            )
        ) as grid_consumption_mwh,

        max(if(energy_type_id = 4068,
            analytical_energy_mwh, null))
            as solar_generation_mwh,

        max(if(energy_type_id = 4067,
            analytical_energy_mwh, null))
            as wind_onshore_generation_mwh,

        max(if(energy_type_id = 1225,
            analytical_energy_mwh, null))
            as wind_offshore_generation_mwh,

        max(if(energy_type_id = 4066,
            analytical_energy_mwh, null))
            as biomass_generation_mwh,

        max(if(energy_type_id = 1226,
            analytical_energy_mwh, null))
            as hydropower_generation_mwh,

        max(if(energy_type_id = 1228,
            analytical_energy_mwh, null))
            as other_renewables_generation_mwh,

        max(if(energy_type_id = 1223,
            analytical_energy_mwh, null))
            as lignite_generation_mwh,

        max(if(energy_type_id = 4069,
            analytical_energy_mwh, null))
            as hard_coal_generation_mwh,

        max(if(energy_type_id = 4071,
            analytical_energy_mwh, null))
            as natural_gas_generation_mwh,

        max(if(energy_type_id = 1224,
            analytical_energy_mwh, null))
            as nuclear_generation_mwh,

        max(if(energy_type_id = 1227,
            analytical_energy_mwh, null))
            as other_conventional_generation_mwh,

        countif(
            category = 'renewable'
            and analytical_energy_mwh is null
        ) as unavailable_renewable_series_count,

        countif(
            category = 'conventional'
            and analytical_energy_mwh is null
        ) as unavailable_conventional_series_count,

        max(latest_ingested_at)
            as latest_ingested_at

    from daily_series

    group by
        date_id,
        calendar_date,
        expected_hours

),

validated_mix as (

    select
        * replace (

            if(
                unavailable_renewable_series_count = 0,
                renewable_generation_mwh,
                null
            ) as renewable_generation_mwh,

            if(
                unavailable_conventional_series_count = 0,
                conventional_generation_mwh,
                null
            ) as conventional_generation_mwh

        )

    from daily_mix

),

generation_totals as (

    select
        *,

        wind_onshore_generation_mwh
            + wind_offshore_generation_mwh
            as total_wind_generation_mwh,

        case
            when unavailable_generation_series_count = 0

            then renewable_generation_mwh
                + conventional_generation_mwh
                + pumped_storage_generation_mwh

            else null
        end as total_generation_mwh

    from validated_mix

)

select
    *,

    safe_divide(
        renewable_generation_mwh,
        total_generation_mwh
    ) * 100 as renewable_share_pct,

    safe_divide(
        conventional_generation_mwh,
        total_generation_mwh
    ) * 100 as conventional_share_pct,

    safe_divide(
        pumped_storage_generation_mwh,
        total_generation_mwh
    ) * 100 as pumped_storage_share_pct,

    safe_divide(
        total_generation_mwh,
        expected_hours
    ) as average_generation_mw,

    safe_divide(
        grid_consumption_mwh,
        expected_hours
    ) as average_grid_load_mw,

    unavailable_series_count = 0
        as is_analytically_complete,

    structural_zero_series_count > 0
        as uses_structural_zero

from generation_totals

