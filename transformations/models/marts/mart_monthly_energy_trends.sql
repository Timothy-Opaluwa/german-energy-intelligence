with monthly_aggregation as (

    select
        date_trunc(calendar_date, month)
            as month_start_date,

        count(*) as available_days,

        countif(is_analytically_complete)
            as complete_days,

        countif(uses_structural_zero)
            as structural_zero_days,

        sum(expected_hours)
            as available_hours,

        sum(total_generation_mwh)
            as total_generation_mwh,

        sum(renewable_generation_mwh)
            as renewable_generation_mwh,

        sum(conventional_generation_mwh)
            as conventional_generation_mwh,

        sum(pumped_storage_generation_mwh)
            as pumped_storage_generation_mwh,

        sum(grid_consumption_mwh)
            as grid_consumption_mwh,

        sum(solar_generation_mwh)
            as solar_generation_mwh,

        sum(wind_onshore_generation_mwh)
            as wind_onshore_generation_mwh,

        sum(wind_offshore_generation_mwh)
            as wind_offshore_generation_mwh,

        sum(total_wind_generation_mwh)
            as total_wind_generation_mwh,

        sum(biomass_generation_mwh)
            as biomass_generation_mwh,

        sum(hydropower_generation_mwh)
            as hydropower_generation_mwh,

        sum(other_renewables_generation_mwh)
            as other_renewables_generation_mwh,

        sum(lignite_generation_mwh)
            as lignite_generation_mwh,

        sum(hard_coal_generation_mwh)
            as hard_coal_generation_mwh,

        sum(natural_gas_generation_mwh)
            as natural_gas_generation_mwh,

        sum(nuclear_generation_mwh)
            as nuclear_generation_mwh,

        sum(other_conventional_generation_mwh)
            as other_conventional_generation_mwh,

        max(latest_ingested_at)
            as latest_ingested_at

    from {{ ref('mart_daily_energy_mix') }}

    group by month_start_date

),

monthly_metrics as (

    select
        *,

        extract(year from month_start_date)
            as calendar_year,

        extract(month from month_start_date)
            as month_number,

        format_date('%Y-%m', month_start_date)
            as year_month,

        extract(
            day from last_day(month_start_date)
        ) as expected_days,

        available_days = extract(
            day from last_day(month_start_date)
        )
        and complete_days = available_days
            as is_complete_month,

        safe_divide(
            complete_days,
            extract(
                day from last_day(month_start_date)
            )
        ) as monthly_coverage_ratio,

        case
            when complete_days = available_days
            then safe_divide(
                renewable_generation_mwh,
                total_generation_mwh
            ) * 100
        end as renewable_share_pct,

        case
            when complete_days = available_days
            then safe_divide(
                total_generation_mwh,
                available_hours
            )
        end as average_generation_mw,

        case
            when complete_days = available_days
            then safe_divide(
                grid_consumption_mwh,
                available_hours
            )
        end as average_grid_load_mw

    from monthly_aggregation

),

historical_comparison as (

    select
        current_month.*,

        previous_month.total_generation_mwh
            as previous_month_generation_mwh,

        previous_month.is_complete_month
            as previous_month_is_complete,

        previous_year.total_generation_mwh
            as previous_year_generation_mwh,

        previous_year.is_complete_month
            as previous_year_is_complete,

        previous_year.renewable_share_pct
            as previous_year_renewable_share_pct,

        previous_year.solar_generation_mwh
            as previous_year_solar_generation_mwh,

        previous_year.total_wind_generation_mwh
            as previous_year_wind_generation_mwh

    from monthly_metrics as current_month

    left join monthly_metrics as previous_month
        on previous_month.month_start_date =
            date_sub(
                current_month.month_start_date,
                interval 1 month
            )

    left join monthly_metrics as previous_year
        on previous_year.month_start_date =
            date_sub(
                current_month.month_start_date,
                interval 1 year
            )

)

select
    *,

    case
        when is_complete_month
            and previous_month_is_complete

        then safe_divide(
            total_generation_mwh
                - previous_month_generation_mwh,
            previous_month_generation_mwh
        ) * 100

    end as generation_mom_change_pct,

    case
        when is_complete_month
            and previous_year_is_complete

        then safe_divide(
            total_generation_mwh
                - previous_year_generation_mwh,
            previous_year_generation_mwh
        ) * 100

    end as generation_yoy_change_pct,

    case
        when is_complete_month
            and previous_year_is_complete

        then renewable_share_pct
            - previous_year_renewable_share_pct

    end as renewable_share_yoy_change_pp,

    case
        when is_complete_month
            and previous_year_is_complete

        then safe_divide(
            solar_generation_mwh
                - previous_year_solar_generation_mwh,
            previous_year_solar_generation_mwh
        ) * 100

    end as solar_generation_yoy_change_pct,

    case
        when is_complete_month
            and previous_year_is_complete

        then safe_divide(
            total_wind_generation_mwh
                - previous_year_wind_generation_mwh,
            previous_year_wind_generation_mwh
        ) * 100

    end as wind_generation_yoy_change_pct

from historical_comparison
