-- one row per city per month
with daily as (

    select * from {{ ref('stg_weather') }}

),

cities as (

    select * from {{ ref('dim_city') }}

)

select
    daily.city,
    cities.nation,
    date_trunc('month', daily.weather_date)                  as month,
    count(*)                                                 as days_recorded,
    round(avg((daily.temp_max_c + daily.temp_min_c) / 2), 1) as avg_temp_c,
    max(daily.temp_max_c)                                    as hottest_day_c,
    min(daily.temp_min_c)                                    as coldest_night_c,
    round(sum(daily.precipitation_mm), 1)                    as total_rain_mm,
    count_if(daily.precipitation_mm >= 1)                    as rainy_days,
    max(daily.wind_max_kmh)                                  as max_wind_kmh
from daily
left join cities
    on daily.city = cities.city
group by 1, 2, 3