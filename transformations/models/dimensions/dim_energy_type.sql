with energy_types as (

    select distinct
        filter_id,
        energy_type,
        metric,
        category

    from {{ ref('stg_smard_observations') }}

),

final as (

    select
        filter_id as energy_type_id,

        energy_type,

        case energy_type
            when 'solar' then 'Solar'
            when 'wind_onshore' then 'Onshore Wind'
            when 'wind_offshore' then 'Offshore Wind'
            when 'biomass' then 'Biomass'
            when 'hydropower' then 'Hydropower'
            when 'other_renewables' then 'Other Renewables'
            when 'lignite' then 'Lignite'
            when 'hard_coal' then 'Hard Coal'
            when 'natural_gas' then 'Natural Gas'
            when 'nuclear' then 'Nuclear'
            when 'pumped_storage' then 'Pumped Storage'
            when 'other_conventional' then 'Other Conventional'
            when 'grid_load' then 'Grid Load'
            else initcap(replace(energy_type, '_', ' '))
        end as energy_type_name,

        metric,
        category,

        initcap(category) as category_name,

        category = 'renewable'
            as is_renewable,

        category = 'conventional'
            as is_conventional,

        category = 'storage'
            as is_storage,

        metric = 'generation'
            as is_generation,

        metric = 'consumption'
            as is_consumption,

        filter_id = 1224
            as is_discontinued_series

    from energy_types

)

select *
from final
