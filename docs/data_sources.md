
# Data Sources and Analytical Methodology

This document describes the source datasets, licensing references,
measurement definitions, ingestion policies and analytical limitations
of the German Energy Market Intelligence platform.

## 1. SMARD Electricity Market Data

### Provider and Licensing

- Provider: Bundesnetzagentur.
- Website: https://www.smard.de/
- Attribution: Bundesnetzagentur | SMARD.de.
- Licence: Creative Commons Attribution 4.0 International.
- Licence URL: https://creativecommons.org/licenses/by/4.0/
- Data usage: https://www.smard.de/en/datennutzung

### Dataset Characteristics

| Property | Definition |
|---|---|
| Geographic scope | Germany |
| Resolution | 15 minutes |
| Measurement unit | MWh per interval |
| Historical period | 2020-2025 |
| Incremental period | 2026 onward |
| Storage timezone | UTC |
| Reporting timezone | Europe/Berlin |
| Daily incremental lookback | 14 days |

### Selected Electricity Series

| Filter ID | Electricity series | Classification |
|---|---|---|
| 4068 | Solar | Renewable |
| 4067 | Onshore wind | Renewable |
| 1225 | Offshore wind | Renewable |
| 4066 | Biomass | Renewable |
| 1226 | Hydropower | Renewable |
| 1228 | Other renewables | Renewable |
| 1223 | Lignite | Conventional |
| 4069 | Hard coal | Conventional |
| 4071 | Natural gas | Conventional |
| 1224 | Nuclear | Conventional |
| 1227 | Other conventional | Conventional |
| 4070 | Pumped storage | Storage generation |
| 410 | Grid load | Consumption |

### Extraction and Processing

The ingestion layer discovers available source data chunks and
extracts observations within the requested processing window.

Historical electricity data is processed in monthly batches.

Incremental ingestion refreshes recent observations to accommodate
source corrections and delayed publication.

The following processing rules are applied:

- Preserve original observation timestamps.
- Preserve valid zero measurements.
- Preserve missing measurements as null.
- Retain source metadata and ingestion timestamps.
- Validate source-specific business keys.
- Reject duplicate business keys within validated batches.
- Aggregate interval energy measurements by summation.
- Reconcile published warehouse records.

### Electricity Aggregation

Four 15-minute observations are expected for each UTC hour.

Complete hourly energy totals require all four observations
to contain valid measurements.

Daily energy totals are evaluated against the expected number
of hours in the Europe/Berlin reporting day.

Reporting days may contain 23, 24 or 25 hours because of
daylight-saving transitions.

Observed energy and analytically complete energy totals are
maintained separately.

Missing observations are not automatically interpreted as zero.

### Nuclear Generation

Germany's final nuclear power plants ceased operation in April 2023.

The original nuclear generation observations are preserved in
the raw warehouse.

The analytical layer applies a date-based structural-zero rule
for discontinued nuclear generation reporting after April 15, 2023.

The discontinued nuclear series is excluded from ongoing
incremental electricity ingestion.

It is also excluded from the continuing-series coverage
denominator in the electricity data quality mart.

Structural zero is an explicit analytical assumption associated
with discontinued generation reporting. It is not a general
missing-value replacement policy.

### Source Limitations

- Published electricity observations may be estimated or revised.
- Source availability may vary over time.
- The chart data endpoints are not treated as a guaranteed,
  versioned public API contract.
- Selected electricity series define the scope of project metrics.
- Grid load and generation are not assumed to be identical.
- Wholesale electricity prices are excluded from the project scope.

## 2. Deutscher Wetterdienst Weather Data

### Provider and Licensing

- Provider: Deutscher Wetterdienst (DWD).
- Data service: Climate Data Center (CDC).
- Website: https://www.dwd.de/
- Open data: https://opendata.dwd.de/
- Licence: Creative Commons Attribution 4.0 International.
- Licence URL: https://creativecommons.org/licenses/by/4.0/
- Terms of use:
  https://opendata.dwd.de/climate_environment/CDC/Terms_of_use.pdf
- Attribution: Source: Deutscher Wetterdienst (DWD), CDC OpenData.

### Dataset Characteristics

| Property | Definition |
|---|---|
| Geographic scope | Selected German weather stations |
| Number of stations | 12 |
| Historical period | 2020-2025 |
| Incremental period | 2026 onward |
| Wind resolution | Hourly |
| Solar resolution | Hourly observations |
| Historical extraction boundaries | UTC calendar years |
| Wind incremental lookback | 14 days |
| Solar incremental lookback | 60 days |
| Source format | ZIP archives containing text observations |

### Source Datasets

Hourly historical wind observations:

https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/wind/historical/

Hourly recent wind observations:

https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/wind/recent/

Hourly solar radiation observations:

https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/solar/

### Selected Weather Stations

| Station ID | Station | Region |
|---|---|---|
| 00183 | Arkona | North |
| 00662 | Braunschweig | Central |
| 01048 | Dresden | East |
| 01975 | Hamburg | North |
| 02712 | Konstanz | South |
| 03631 | Norderney | North |
| 03987 | Potsdam | East |
| 04336 | Saarbrücken | West |
| 04928 | Stuttgart | South |
| 05100 | Trier | West |
| 05404 | Weihenstephan | South |
| 05705 | Würzburg | Central |

Station identifiers are preserved as strings to retain leading zeros.

The station selection is geographically distributed but is not
a statistically representative national weather sample.

The operational station configuration is maintained in:

[Weather station configuration](../config/weather_stations.json)

### Primary Measurements

| Measurement | Source unit |
|---|---|
| Wind speed | Metres per second |
| Wind direction | Degrees |
| Global solar radiation | J/cm² per interval |
| Diffuse solar radiation | J/cm² per interval |
| Longwave radiation | J/cm² per interval |
| Sunshine duration | Minutes |
| Solar zenith angle | Degrees |
| Quality indicators | Source-defined codes |

### Extraction and Processing

DWD observations are distributed in ZIP archives containing
semicolon-separated text files.

The ingestion layer discovers relevant station archives,
extracts observation files and normalizes source measurements.

The following processing rules are applied:

- Prefer historical wind archives for historical ingestion.
- Use recent wind archives for incremental wind ingestion.
- Preserve station identifiers and station metadata.
- Preserve original measurement timestamps.
- Preserve source archive information.
- Preserve source quality indicators.
- Convert missing-value indicators such as -999 to null.
- Preserve valid zero measurements.
- Validate business keys and observation boundaries.
- Refresh overlapping observations through incremental publication.

Empty incremental weather batches may occur when no observations
are available within the requested processing window.

Such batches are skipped without publishing empty warehouse loads.

Extraction and loading errors are not treated as successful
empty batches.

### Measurement Normalization

Wind speed is preserved in metres per second.

The analytical layer also provides wind speed in kilometres
per hour where appropriate.

Conversion:

km/h = m/s × 3.6

Solar radiation is converted from J/cm² to kWh/m².

Conversion:

kWh/m² = J/cm² ÷ 360

Original source measurements remain available for traceability.

### Solar Timestamp Handling

Solar observations retain both their original UTC reference
timestamps and local apparent solar times.

The platform does not force solar measurements onto an
artificial civil-hour timestamp grid.

This avoids introducing timestamp collisions or discarding
valid source observations.

Weather and electricity relationships are evaluated at daily
reporting grain.

Solar observation counts are compared with nominal expected
hourly counts for the corresponding reporting day.

Nominal solar coverage can occasionally exceed 100%.

This reflects observation timing and count alignment limitations
and is not interpreted as evidence of additional civil hours.

### Weather Analytical Eligibility

Weather analysis applies explicit coverage thresholds.

| Eligibility level | Requirement |
|---|---|
| Station-day eligibility | At least 90% nominal valid measurement coverage |
| Daily weather indicator | At least 9 eligible stations out of 12 |

Daily weather indicators use equal-weight averages of eligible
station-level measurements.

These thresholds are project-specific analytical decisions,
not official DWD national reporting standards.

### Source Limitations

- Weather observations may be delayed or revised.
- Catalogue availability does not guarantee complete observations.
- Recent wind archives have limited historical coverage.
- Solar publication patterns differ from electricity and wind.
- Individual weather stations may contain extended data gaps.
- Source quality codes describe applied quality-control procedures.
- Project measurement validity rules do not replace DWD's
  official quality-control definitions.
- Selected-station averages are geographical weather proxies.

## 3. Incremental Refresh Policy

| Dataset | Lookback | Window timezone |
|---|---|---|
| SMARD electricity | 14 days | Europe/Berlin |
| DWD wind | 14 days | UTC |
| DWD solar | 60 days | UTC |

The incremental pipeline uses configurable rolling lookback
windows rather than a single persisted source watermark.

Recent observations can be refreshed when source providers
publish delayed or corrected measurements.

Validated batches are published using source-specific
business keys and BigQuery MERGE operations.

Source corrections outside the configured lookback windows
may require controlled historical replay.

The operational refresh configuration is maintained in:

[Incremental configuration](../config/incremental.json)

## 4. Data Quality Methodology

The analytical warehouse distinguishes the following concepts:

| Metric | Definition |
|---|---|
| Expected observations | Nominal observations expected for the reporting period |
| Recorded observations | Observations present in the warehouse |
| Valid observations | Recorded observations satisfying project measurement rules |
| Measurement coverage | Valid observations divided by expected observations |
| Measurement validity | Valid observations divided by recorded observations |
| Analytical eligibility | Entities meeting the applicable analytical requirements |
| Missing measurements | Recorded observations without valid measurements |
| Observation shortfall | Positive difference between expected and recorded counts |
| Excess observations | Positive difference between recorded and expected counts |

Observation shortfall and excess are count-based indicators.
They do not necessarily identify the exact missing or additional
measurement intervals.

Coverage and validity are separate concepts.

A dataset can contain valid measurements while still having
incomplete reporting coverage.

A successful pipeline execution does not guarantee that all
source observations are available.

Unavailable and incomplete source data remain visible in
the analytical reporting layer.

## 5. Analytical Interpretation

Electricity generation and consumption metrics are derived
from the selected SMARD electricity series.

Renewable generation share is calculated using the project's
defined renewable generation and total generation measures.

The total generation denominator includes pumped storage
generation.

Weather and renewable generation relationships are descriptive.

Correlation does not establish causation.

Potential influencing factors include:

- Installed generation capacity.
- Seasonal weather patterns.
- Geographical differences.
- Generation curtailment.
- Changes in electricity infrastructure.
- Source measurement availability.

The latest reporting year is partial and should not be
compared directly with completed annual totals without
considering reporting coverage.

## 6. Source Documentation

SMARD electricity market information:

https://www.smard.de/en

SMARD data usage:

https://www.smard.de/en/datennutzung

DWD Climate Data Center:

https://opendata.dwd.de/

DWD hourly solar radiation documentation:

https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/solar/DESCRIPTION_obsgermany_climate_hourly_solar_en.pdf

DWD terms of use:

https://opendata.dwd.de/climate_environment/CDC/Terms_of_use.pdf

Creative Commons Attribution 4.0 International:

https://creativecommons.org/licenses/by/4.0/

## 7. Data Attribution

Electricity data:

Bundesnetzagentur | SMARD.de

Weather data:

Deutscher Wetterdienst (DWD), CDC OpenData.

Source observations are extracted, normalized, filtered,
aggregated and transformed for analytical purposes.

The analytical models, coverage thresholds, visualizations
and interpretations are part of the German Energy Market
Intelligence project and are not official publications
of Bundesnetzagentur or Deutscher Wetterdienst.

---

Author: Timothy Opaluwa

Project: German Energy Market Intelligence

Documentation snapshot: December 19, 2026.
