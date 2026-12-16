select
    date_id,
    energy_type_id,
    count(*) as record_count

from {{ ref('int_energy_daily') }}

group by date_id, energy_type_id

having count(*) > 1
