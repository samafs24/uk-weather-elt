-- one row per city: descriptive details for filtering and grouping
select
    city,
    nation,
    latitude,
    longitude
from {{ ref('cities') }}
