CREATE TABLE IF NOT EXISTS
    `stellar-polymer-513812-r1.german_energy_raw.dwd_wind_observations`
(
    station_id STRING NOT NULL,
    timestamp_utc TIMESTAMP NOT NULL,
    source_timestamp STRING,
    wind_speed_ms FLOAT64,
    wind_direction_degrees FLOAT64,
    quality_code FLOAT64,
    source_url STRING,
    ingested_at TIMESTAMP,
    station_name STRING,
    station_region STRING,
    source_attribution STRING,
    _dlt_load_id STRING,
    _dlt_id STRING
)
PARTITION BY DATE(timestamp_utc)
CLUSTER BY station_id
OPTIONS (
    description = 'Historical and incremental DWD hourly wind observations',
    require_partition_filter = TRUE
);

CREATE TABLE IF NOT EXISTS
    `stellar-polymer-513812-r1.german_energy_raw.dwd_solar_observations`
(
    station_id STRING NOT NULL,
    measurement_timestamp_utc TIMESTAMP NOT NULL,
    source_timestamp STRING,
    source_solar_time STRING,
    global_radiation_j_cm2 FLOAT64,
    diffuse_radiation_j_cm2 FLOAT64,
    longwave_radiation_j_cm2 FLOAT64,
    sunshine_duration_minutes FLOAT64,
    solar_zenith_degrees FLOAT64,
    quality_code FLOAT64,
    source_url STRING,
    ingested_at TIMESTAMP,
    station_name STRING,
    station_region STRING,
    source_attribution STRING,
    _dlt_load_id STRING,
    _dlt_id STRING
)
PARTITION BY DATE(measurement_timestamp_utc)
CLUSTER BY station_id
OPTIONS (
    description = 'Historical and incremental DWD hourly solar observations',
    require_partition_filter = TRUE
);
