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
