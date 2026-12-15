CREATE TABLE IF NOT EXISTS
    `stellar-polymer-513812-r1.german_energy_raw.smard_observations`
(
    timestamp_utc TIMESTAMP NOT NULL,
    filter_id INT64 NOT NULL,
    energy_type STRING,
    metric STRING,
    category STRING,
    region STRING NOT NULL,
    resolution STRING,
    reported_value FLOAT64,
    unit STRING,
    source_chunk_timestamp INT64,
    source_url STRING,
    source_attribution STRING,
    ingested_at TIMESTAMP,
    _dlt_load_id STRING,
    _dlt_id STRING
)
PARTITION BY DATE(timestamp_utc)
CLUSTER BY filter_id, region
OPTIONS (
    description = 'Historical and incremental German electricity observations from SMARD',
    require_partition_filter = TRUE
);
