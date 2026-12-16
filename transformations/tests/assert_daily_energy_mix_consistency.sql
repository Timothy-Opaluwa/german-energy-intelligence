select
    date_id,
    total_generation_mwh,
    renewable_generation_mwh,
    conventional_generation_mwh,
    pumped_storage_generation_mwh,
    renewable_share_pct,
    conventional_share_pct,
    pumped_storage_share_pct

from {{ ref('mart_daily_energy_mix') }}

where (
    total_generation_mwh is not null

    and (
        renewable_generation_mwh is null
        or conventional_generation_mwh is null
        or pumped_storage_generation_mwh is null
        or abs(
            total_generation_mwh
            - renewable_generation_mwh
            - conventional_generation_mwh
            - pumped_storage_generation_mwh
        ) > 0.0001
    )
)

or (
    total_generation_mwh > 0

    and (
        renewable_share_pct is null
        or conventional_share_pct is null
        or pumped_storage_share_pct is null
        or renewable_share_pct not between 0 and 100
        or conventional_share_pct not between 0 and 100
        or pumped_storage_share_pct not between 0 and 100
        or abs(
            renewable_share_pct
            + conventional_share_pct
            + pumped_storage_share_pct
            - 100
        ) > 0.000001
    )
)
