-- fails if any city has more than one row for the same month
select city, month, count(*) as n_rows
from {{ ref('fct_weather_monthly') }}
group by city, month
having count(*) > 1
