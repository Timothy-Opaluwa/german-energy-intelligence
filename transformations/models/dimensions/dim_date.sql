with calendar as (

    select
        calendar_date

    from unnest(
        generate_date_array(
            date('2020-01-01'),
            date('2035-12-31')
        )
    ) as calendar_date

),

final as (

    select
        cast(
            format_date('%Y%m%d', calendar_date)
            as int64
        ) as date_id,

        calendar_date,

        extract(year from calendar_date)
            as calendar_year,

        extract(quarter from calendar_date)
            as calendar_quarter,

        extract(month from calendar_date)
            as month_number,

        format_date('%B', calendar_date)
            as month_name,

        format_date('%Y-%m', calendar_date)
            as year_month,

        date_trunc(calendar_date, month)
            as month_start_date,

        extract(isoyear from calendar_date)
            as iso_year,

        extract(isoweek from calendar_date)
            as iso_week,

        date_trunc(calendar_date, isoweek)
            as week_start_date,

        extract(day from calendar_date)
            as day_of_month,

        format_date('%A', calendar_date)
            as day_name,

        mod(
            extract(dayofweek from calendar_date) + 5,
            7
        ) + 1 as iso_day_of_week,

        extract(dayofweek from calendar_date)
            in (1, 7) as is_weekend,

        case
            when extract(month from calendar_date)
                in (12, 1, 2) then 'Winter'
            when extract(month from calendar_date)
                in (3, 4, 5) then 'Spring'
            when extract(month from calendar_date)
                in (6, 7, 8) then 'Summer'
            else 'Autumn'
        end as season,

        timestamp(
            calendar_date,
            'Europe/Berlin'
        ) as day_start_utc,

        timestamp(
            date_add(calendar_date, interval 1 day),
            'Europe/Berlin'
        ) as day_end_utc,

        timestamp_diff(
            timestamp(
                date_add(calendar_date, interval 1 day),
                'Europe/Berlin'
            ),
            timestamp(
                calendar_date,
                'Europe/Berlin'
            ),
            hour
        ) as expected_hours

    from calendar

)

select *
from final
