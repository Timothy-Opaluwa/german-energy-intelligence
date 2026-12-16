with renewable as (

    select
        date_id,
        count(*) as source_records,
        count(distinct energy_type_id) as unique_sources,
        count(daily_energy_mwh) as available_sources,
        sum(daily_energy_mwh) as renewable_mwh

    from {{ ref('mart_renewable_performance') }}

    group by date_id

)

select
    m.date_id,
    r.source_records,
    r.unique_sources,
    r.available_sources,
    r.renewable_mwh,
    m.renewable_generation_mwh

from {{ ref('mart_daily_energy_mix') }} as m

left join renewable as r
    using (date_id)

where r.source_records is distinct from 6

    or r.unique_sources is distinct from 6

    or (
        r.available_sources = 6

        and (
            m.renewable_generation_mwh is null
            or abs(
                r.renewable_mwh
                - m.renewable_generation_mwh
            ) > 0.0001
        )
    )

    or (
        r.available_sources < 6
        and m.renewable_generation_mwh is not null
    )
