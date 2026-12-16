# Data Sources

## SMARD

Provider: Bundesnetzagentur

Website: https://www.smard.de/

Attribution: Bundesnetzagentur | SMARD.de

Licence: Creative Commons Attribution 4.0 International

Licence URL: https://creativecommons.org/licenses/by/4.0/

Data usage: https://www.smard.de/en/datennutzung

### Dataset

German electricity generation and grid load.

Resolution: 15 minutes.

Measurement unit: MWh per interval.

Historical target: 2020-01-01 to 2025-12-31.

Incremental target: 2026 onward.

Storage timezone: UTC.

Reporting timezone: Europe/Berlin.

### Data handling

- Preserve zero values.
- Preserve missing values as null.
- Preserve source timestamps and metadata.
- Allow recent observations to be refreshed.
- Aggregate energy values by summation.
- Do not silently treat missing observations as zero.

### Limitations

Published values may be estimated or subsequently corrected.

The chart data endpoints are not treated as a guaranteed
versioned public API contract.

Wholesale electricity prices are excluded from the initial
project scope because licensing questions remain under review.

## Deutscher Wetterdienst (DWD)

Provider: Deutscher Wetterdienst

Website: https://www.dwd.de/

Open data: https://opendata.dwd.de/

### Datasets

- Hourly historical wind observations.
- Hourly recent wind observations.
- Hourly solar radiation observations.

### Source format

ZIP archives containing semicolon-separated text files
and station metadata.

### Primary measurements

- Wind speed: metres per second.
- Wind direction: degrees.
- Global solar radiation: J/cm2 per measurement interval.
- Diffuse solar radiation: J/cm2 per measurement interval.
- Sunshine duration: minutes.

### Data handling

- Convert missing-value indicators (-999) to null.
- Preserve valid zero measurements.
- Preserve original measurement timestamps.
- Preserve station identifiers and quality indicators.
- Preserve source archive information.
- Resolve overlapping historical and recent observations.
- Select geographically distributed weather stations.

### Limitations

Selected-station averages are weather proxies and do not
represent exact national weather conditions.

Solar measurement interval alignment must be established
before integration with electricity generation data.

Catalogue availability does not guarantee complete
hourly observations.

DWD data usage and attribution terms must be confirmed
before public redistribution.

## Source definition references

SMARD electricity generation and consumption:
https://www.smard.de/en

DWD hourly solar radiation documentation:
https://opendata.dwd.de/climate_environment/CDC/observations_germany/climate/hourly/solar/DESCRIPTION_obsgermany_climate_hourly_solar_en.pdf

SMARD electricity observations may include estimated values.

DWD quality codes describe the applied quality control
procedures. Preserve these codes for downstream analysis.

Solar radiation measurements must retain their original
UTC reference timestamps and local apparent solar times.

Do not assume that missing nuclear generation records
represent zero generation.

## DWD data licensing and historical ingestion

- Provider: Deutscher Wetterdienst (DWD), Climate Data Center.
- Licence: Creative Commons Attribution 4.0 International.
- Licence URL: https://creativecommons.org/licenses/by/4.0/
- Terms: https://opendata.dwd.de/climate_environment/CDC/Terms_of_use.pdf
- Attribution: Source: Deutscher Wetterdienst (DWD), CDC OpenData.
- Historical period: 2020-2025.
- Historical extraction uses UTC calendar-year boundaries.
- Historical wind archives are preferred over recent archives.
- Source observations may be revised by DWD.
- Original measurement timestamps and quality codes are preserved.
- Missing values (-999) are converted to null.
- Solar reference timestamps and local true solar times are preserved separately.
- The selected stations are geographical indicators, not a statistically representative national average.
- Data is normalized, filtered and transformed for analytical purposes.

