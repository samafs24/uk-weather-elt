-- UK temperatures outside -30 to 45 C are almost certainly data errors
select *
from {{ ref('stg_weather') }}
where temp_max_c > 45
   or temp_min_c < -30
   or temp_min_c > temp_max_c