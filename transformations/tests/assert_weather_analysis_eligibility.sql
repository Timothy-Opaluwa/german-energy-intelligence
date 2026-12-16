select
    date_id,
    expected_weather_stations,
    eligible_wind_stations,
    eligible_solar_stations,
    average_wind_speed_ms,
    average_hourly_solar_radiation_kwh_m2,
    is_wind_analysis_eligible,
    is_solar_analysis_eligible

from {{ ref('mart_weather_energy_relationship') }}

where expected_weather_stations is distinct from 12

    or eligible_wind_stations is null

    or eligible_solar_stations is null

    or eligible_wind_stations not between 0 and 12

    or eligible_solar_stations not between 0 and 12

    or (
        eligible_wind_stations < 9
        and average_wind_speed_ms is not null
    )

    or (
        eligible_solar_stations < 9
        and average_hourly_solar_radiation_kwh_m2 is not null
    )

    or is_wind_analysis_eligible is distinct from (
        average_wind_speed_ms is not null
        and wind_onshore_generation_mwh is not null
    )

    or is_solar_analysis_eligible is distinct from (
        average_hourly_solar_radiation_kwh_m2 is not null
        and solar_generation_mwh is not null
    )
