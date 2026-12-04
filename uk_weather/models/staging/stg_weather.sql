-- one row per city per day, cleaned and typed
with source as (

    select * from {{ source('bronze', 'raw_weather') }}

),

renamed as (

    select
        city,
        to_date(weather_date)                    as weather_date,
        temperature_2m_max                       as temp_max_c,
        temperature_2m_min                       as temp_min_c,
        temperature_2m_max - temperature_2m_min  as temp_range_c,
        precipitation_sum                        as precipitation_mm,
        wind_speed_10m_max                       as wind_max_kmh,
        loaded_at
    from source

)

select *
from renamed
qualify row_number() over (
    partition by city, weather_date
    order by loaded_at desc
) = 1