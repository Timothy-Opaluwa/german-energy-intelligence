
# German Energy Market Intelligence

### An End-to-End Cloud Data Engineering and Analytics Platform

An automated data engineering platform that integrates German electricity generation, electricity demand and weather observations into a centralized cloud data warehouse for reliable energy market analytics.

The project demonstrates the complete data engineering lifecycle, from raw data extraction and cloud infrastructure provisioning to incremental ingestion, dimensional modelling, automated data quality testing, workflow orchestration and business intelligence.

---

## Project at a Glance

| Metric | Achievement |
|---|---|
| Raw observations processed | More than 4.5 million |
| Historical reporting period | 2020–2026 |
| Electricity data series | 13 |
| Weather stations | 12 |
| dbt models | 20 |
| Python tests passed | 47 |
| dbt tests passed | 80 |
| Total automated tests passed | 127 |
| Analytical marts | 6 |
| Power BI dashboard pages | 4 |
| Pipeline orchestration | Apache Airflow |
| Scheduled execution | Daily at 08:00 Europe/Berlin |
| Cloud platform | Google Cloud Platform |

Validation snapshot: December 19, 2026.

The latest reporting year is partial, and weather data availability varies by source.

---

## Business Objectives

The platform was developed to answer important questions about the German electricity market:

- How has Germany's electricity generation mix evolved?
- What proportion of electricity generation comes from renewable sources?
- How do wind and solar generation vary across seasons?
- How does electricity demand change throughout the day?
- How do weekday and weekend consumption patterns differ?
- What relationships exist between weather conditions and renewable electricity generation?
- How reliable and complete are the underlying source observations?

The platform also provides a dedicated data quality reporting layer to distinguish analytical insights from limitations in source data availability.

---

## System Architecture

![German Energy Market Intelligence Architecture](docs/architecture.svg)

The platform follows a layered cloud data architecture.

| Layer | Responsibility |
|---|---|
| Source | SMARD electricity data and DWD weather observations |
| Ingestion | Python, dlt, extraction, normalization and validation |
| Bronze | Google Cloud Storage with Parquet files |
| Raw warehouse | BigQuery source-aligned tables |
| Silver | dbt staging, intermediate models, dimensions and facts |
| Gold | Business-oriented analytical marts |
| Consumption | Power BI dashboards |
| Orchestration | Apache Airflow |
| Infrastructure | Terraform |
| Continuous integration | GitHub Actions |

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.12 | Data extraction, processing and validation |
| SQL | Data transformation and analytical modelling |
| dlt | Structured data ingestion |
| Apache Parquet | Columnar data storage |
| Google Cloud Storage | Bronze data lake |
| Google BigQuery | Cloud data warehouse |
| dbt | SQL transformations, documentation and testing |
| Apache Airflow | Workflow orchestration and scheduling |
| Docker | Containerized execution environment |
| PostgreSQL | Airflow metadata database |
| Terraform | Infrastructure as Code |
| Power BI | Business intelligence and visualization |
| pytest | Automated Python testing |
| GitHub Actions | Continuous integration |
| Git | Version control |

---

## Data Sources

### SMARD — German Electricity Market Data

Provider: Bundesnetzagentur.

Website: https://www.smard.de/

The platform ingests electricity generation and grid load observations at 15-minute resolution.

The selected electricity series include:

- Solar generation
- Onshore wind generation
- Offshore wind generation
- Biomass
- Hydropower
- Other renewable generation
- Lignite
- Hard coal
- Natural gas
- Nuclear generation
- Other conventional generation
- Pumped storage generation
- Grid load

Electricity measurements are expressed in MWh per observation interval.

Attribution: Bundesnetzagentur | SMARD.de.

### DWD — German Weather Observations

Provider: Deutscher Wetterdienst, Climate Data Center.

Website: https://opendata.dwd.de/

The platform integrates wind and solar radiation observations from 12 geographically distributed weather stations across Germany.

Weather measurements include:

- Wind speed
- Wind direction
- Global solar radiation
- Diffuse solar radiation
- Sunshine duration
- Source quality indicators

The original source timestamps, station identifiers and quality metadata are preserved.

The selected weather stations provide geographical weather proxies rather than an exact national weather average.

Detailed source definitions, licensing references and attribution requirements are available in [Data Source Documentation](docs/data_sources.md).

---

## Data Ingestion

### Historical Backfill

The initial historical ingestion covers the period from 2020 through 2025.

Electricity data is processed in monthly batches, while historical weather observations are processed by station.

The ingestion workflow performs:

1. Source data discovery and extraction.
2. Schema normalization.
3. Timestamp and measurement conversion.
4. Structural data validation.
5. Parquet file generation.
6. Upload to Google Cloud Storage.
7. Loading into BigQuery staging tables.
8. Publication into raw warehouse tables.
9. Record count and uniqueness reconciliation.

Historical processing is divided into manageable batches to support controlled execution and recovery.

### Incremental Ingestion

Incremental ingestion extends the warehouse from 2026 onward.

The pipeline uses configurable rolling lookback windows to accommodate delayed observations and source revisions.

| Dataset | Daily lookback window |
|---|---|
| SMARD electricity | 14 days |
| DWD wind | 14 days |
| DWD solar radiation | 60 days |

The longer solar lookback window accommodates differences in source publication frequency.

Incremental batches are validated before publication.

BigQuery MERGE operations update existing records and insert new records using source-specific business keys.

The pipeline supports replaying overlapping windows without intentionally creating duplicate business keys.

Empty weather batches are skipped when no observations are available. Unexpected empty electricity batches and extraction or loading failures cause the pipeline to fail.

The pipeline supports two operational modes:

- Catch-up mode for loading observations from the configured incremental starting date.
- Daily mode for refreshing recent observations within rolling lookback windows.

---

## Cloud Infrastructure

Google Cloud infrastructure is managed using Terraform.

The provisioned resources include:

- Google Cloud Storage bucket.
- BigQuery raw dataset.
- BigQuery analytics dataset.

The infrastructure is deployed in the europe-west3 region.

The project uses partitioned and clustered BigQuery tables to support efficient analytical queries and controlled data processing.

Partitioning and clustering are selected according to observation dates, electricity series and weather station identifiers.

Cloud authentication uses Google Application Default Credentials.

Credential files and environment-specific secrets are excluded from version control.

---

## Data Warehouse and Dimensional Modelling

The analytical warehouse is organized into staging, intermediate, dimensional, fact and mart layers.

### Staging Layer

The staging models standardize raw electricity and weather observations.

| Model | Responsibility |
|---|---|
| stg_smard_observations | Standardized electricity observations |
| stg_dwd_wind_observations | Standardized wind observations |
| stg_dwd_solar_observations | Standardized solar radiation observations |

### Intermediate Layer

The intermediate models implement reusable transformation logic, measurement aggregation, completeness calculations and analytical eligibility rules.

| Model | Responsibility |
|---|---|
| int_energy_hourly | Hourly electricity aggregation |
| int_energy_daily | Daily electricity aggregation |
| int_wind_hourly | Normalized hourly wind observations |
| int_solar_observations | Normalized solar observations |
| int_weather_daily | Station-level daily weather metrics |

### Dimension Tables

| Dimension | Responsibility |
|---|---|
| dim_date | Calendar, reporting periods and daylight-saving information |
| dim_energy_type | Electricity series and generation classifications |
| dim_weather_station | Weather station identifiers and geographical metadata |

### Fact Tables

| Fact table | Grain |
|---|---|
| fct_energy_hourly | Electricity series, region and UTC hour |
| fct_wind_hourly | Weather station and UTC observation hour |
| fct_solar_observations | Weather station and original UTC observation timestamp |

The fact tables preserve measurement validity, completeness indicators and source ingestion metadata.

---

## Analytical Data Marts

The Gold layer contains six business-oriented analytical marts.

| Data mart | Analytical purpose |
|---|---|
| mart_daily_energy_mix | Daily generation mix, consumption and renewable share |
| mart_monthly_energy_trends | Monthly energy trends and period comparisons |
| mart_renewable_performance | Renewable generation by source |
| mart_electricity_demand | Hourly demand and consumption patterns |
| mart_weather_energy_relationship | Daily weather and renewable generation relationships |
| mart_data_quality | Source coverage, measurement validity and analytical eligibility |

The marts provide reporting-ready datasets for Power BI.

---

## Important Engineering Decisions

### Timezone and Daylight-Saving Handling

Source timestamps are preserved in UTC.

Electricity reporting uses the Europe/Berlin timezone.

The date dimension accounts for daylight-saving transitions, including reporting days containing 23 or 25 hours.

Repeated local hours during autumn daylight-saving transitions are distinguished using UTC timestamps.

### Missing Values Versus Zero Measurements

Missing observations are preserved as null rather than automatically converted to zero.

Valid zero measurements are retained.

The transformation layer distinguishes observed energy from analytically complete energy totals.

Incomplete reporting periods are identified through explicit completeness indicators.

### Discontinued Nuclear Generation Reporting

Germany's nuclear generation series requires special analytical treatment following the shutdown of its final nuclear power plants in April 2023.

The analytical layer applies a date-based structural-zero rule for discontinued nuclear generation reporting.

This rule is separate from the original source observations and does not imply that missing measurements generally represent zero.

### Solar Observation Alignment

Solar observations retain their original UTC reference timestamps and local apparent solar times.

The platform does not force solar measurements onto an artificial hourly timestamp grid.

Weather and electricity relationships are evaluated at daily analytical grain to reduce problems associated with different observation intervals.

Nominal solar coverage can occasionally exceed 100% because original observation timestamps do not always align exactly with civil-hour boundaries.

### Weather Eligibility

Weather analysis uses explicit station-level and daily eligibility rules.

A station-day requires at least 90% nominal measurement coverage to qualify for the corresponding weather analysis.

Daily weather indicators require at least nine eligible stations out of the selected twelve.

These thresholds are project-specific analytical decisions rather than official national weather reporting standards.

### Incremental Processing and Source Revisions

Rolling lookback windows allow recent observations to be refreshed when source providers publish delayed or revised measurements.

The pipeline uses validation, staging tables, transactional publication and reconciliation to support reliable incremental processing.

Source revisions outside the configured lookback windows may require controlled historical replay.

---

## Data Quality and Automated Testing

Data quality is implemented across the ingestion and transformation layers.

### Python Testing

47 automated pytest tests validate areas including:

- Historical backfill planning.
- Source discovery and archive parsing.
- Timestamp conversion.
- Daylight-saving boundaries.
- Missing-value handling.
- Weather normalization.
- Incremental processing windows.
- Duplicate business keys.
- Incremental batch validation.
- Empty weather batch handling.
- Pipeline failure propagation.

### dbt Testing

80 dbt tests validate the analytical warehouse.

The tests cover:

- Primary key uniqueness.
- Required values.
- Referential integrity.
- Accepted categorical values.
- Measurement validity.
- Energy aggregation consistency.
- Daily and monthly completeness.
- Renewable generation reconciliation.
- Weather analytical eligibility.
- Data quality metric consistency.

### Test Results

| Test suite | Passed |
|---|---:|
| Python | 47 |
| dbt | 80 |
| Total | 127 |

All 127 tests passed in the documented validation runs.

### Data Quality Monitoring

The data quality mart distinguishes:

- Expected observations.
- Recorded observations.
- Valid observations.
- Measurement coverage.
- Measurement validity.
- Analytical eligibility.
- Missing and unavailable source data.

The platform does not assume that a successful pipeline execution guarantees complete source data.

---

## Workflow Orchestration

Apache Airflow coordinates daily incremental ingestion and analytical transformations.

The orchestration environment is containerized using Docker and Docker Compose.

The Airflow deployment uses:

- LocalExecutor.
- PostgreSQL metadata database.
- Airflow API server.
- Airflow scheduler.
- Airflow DAG processor.

The DAG executes the following tasks sequentially:

1. ingest_smard
2. ingest_dwd_wind
3. ingest_dwd_solar
4. dbt_build
5. analytics_ready

The pipeline is scheduled to execute daily at 08:00 Europe/Berlin.

Task retries, execution timeouts and concurrency restrictions are configured.

The dbt build executes analytical models and their associated tests before the pipeline reaches its final readiness task.

### Successful Scheduled Execution

![Successful Airflow DAG Run](orchestration/screenshots/airflow_successful_dag_run.png)

A complete scheduled execution was successfully validated on December 19, 2026.

The documented execution completed all five DAG tasks, built 20 dbt models and passed 80 dbt tests.

The Airflow environment is intended for local development and portfolio demonstration rather than production deployment.

---

## Power BI Dashboards

The project includes four Power BI dashboard pages built from the analytical warehouse.

The screenshots below demonstrate the completed reporting layer.

### 1. Executive Overview

Provides a high-level view of Germany's electricity market, including total generation, consumption, renewable generation and electricity generation mix.

![Executive Overview](dashboards/screenshots/executive_overview.png)

### 2. Renewable Energy Performance

Analyzes renewable generation by source, seasonal wind and solar performance and the evolution of renewable electricity generation.

![Renewable Energy Performance](dashboards/screenshots/renewable_energy_performance.png)

### 3. Electricity Demand and Weather

Analyzes electricity demand patterns, weekday and weekend consumption and relationships between weather observations and renewable generation.

![Electricity Demand and Weather](dashboards/screenshots/electricity_demand_weather.png)

### 4. Data Quality and Reliability

Monitors source coverage, measurement validity, analytical eligibility and differences in data availability across electricity and weather datasets.

![Data Quality and Reliability](dashboards/screenshots/data_quality_reliability.png)

---

## Selected Analytical Insights

### Germany's Renewable Electricity Transition

The selected SMARD electricity generation series show an increasing renewable generation share over the reporting period.

| Year | Renewable generation share |
|---|---:|
| 2020 | 46.32% |
| 2021 | 41.93% |
| 2022 | 46.66% |
| 2023 | 55.47% |
| 2024 | 58.54% |
| 2025 | 58.86% |
| 2026 | Approximately 59.10% |

The 2026 figure represents a partial reporting year and should not be interpreted as a completed annual result.

### Electricity Market Overview — 2025

| Metric | Value |
|---|---:|
| Total electricity generation | 437.90 TWh |
| Electricity consumption | 465.82 TWh |
| Renewable generation | 257.76 TWh |
| Renewable generation share | 58.86% |
| Wind generation | 132.96 TWh |
| Solar generation | 73.78 TWh |
| Average electricity demand | 53.18 GW |
| Peak hourly average demand | 75.64 GW |

These figures reflect the selected electricity series and analytical definitions used by the project.

### Weather and Renewable Generation

Daily weather indicators show strong positive relationships between:

- Wind speed and onshore wind generation.
- Solar radiation and solar electricity generation.

The relationships are descriptive rather than causal.

Installed generation capacity, seasonal effects, curtailment and other factors may also influence electricity generation.

### Data Availability

Electricity, wind and solar observations have different publication patterns.

The platform preserves these differences and exposes them through data quality metrics rather than concealing unavailable observations.

---

## Repository Structure

```text
german-energy-intelligence/
|
|-- .github/workflows/
|   `-- ci.yml
|
|-- config/
|   |-- cloud.json
|   |-- incremental.json
|   |-- settings.json
|   `-- weather_stations.json
|
|-- dashboards/
|   `-- screenshots/
|
|-- docs/
|   |-- architecture.svg
|   `-- data_sources.md
|
|-- infrastructure/
|   |-- main.tf
|   |-- variables.tf
|   |-- outputs.tf
|   |-- versions.tf
|   `-- terraform.tfvars.example
|
|-- ingestion/
|   |-- Source clients
|   |-- dlt resources
|   |-- Historical backfill scripts
|   |-- Incremental ingestion scripts
|   `-- Validation utilities
|
|-- orchestration/
|   |-- dags/
|   |-- screenshots/
|   |-- Dockerfile
|   |-- docker-compose.yaml
|   `-- .env.example
|
|-- tests/
|
|-- transformations/
|   |-- models/
|   |   |-- staging/
|   |   |-- intermediate/
|   |   |-- dimensions/
|   |   |-- facts/
|   |   `-- marts/
|   |-- tests/
|   `-- dbt_project.yml
|
|-- warehouse/
|   |-- Table creation SQL
|   `-- Warehouse loading scripts
|
|-- requirements.txt
|-- requirements-dbt.txt
|-- .dockerignore
|-- .gitignore
`-- README.md
```

The repository structure above is a simplified representation of the tracked project files.

---

## Getting Started

### Prerequisites

- Python 3.12
- Git
- Google Cloud account with billing enabled
- Google Cloud CLI
- Terraform
- Docker and Docker Compose
- Power BI Desktop for dashboard development

A Google Cloud project and appropriate permissions are required for cloud execution.

### 1. Clone the Repository

```bash
git clone https://github.com/Timothy-Opaluwa/german-energy-intelligence.git
cd german-energy-intelligence
```

### 2. Create the Python Environment

Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

### 3. Configure Google Cloud

Authenticate using Application Default Credentials:

```bash
gcloud auth application-default login
```

Enable the required Google Cloud APIs and configure the project, region, bucket and dataset names.

Review and update:

```text
config/cloud.json
```

The project-specific configuration must match the Google Cloud resources provisioned for your environment.

### 4. Provision Cloud Infrastructure

```powershell
cd infrastructure
Copy-Item terraform.tfvars.example terraform.tfvars
```

Update terraform.tfvars with your own environment-specific values.

```bash
terraform init
terraform plan
terraform apply
```

Review the Terraform plan before applying changes.

Return to the project root after provisioning.

### 5. Create Raw Warehouse Tables

The raw table definitions are located in:

```text
warehouse/create_smard_table.sql
warehouse/create_dwd_tables.sql
```

Review the project and dataset references before executing these SQL files in BigQuery.

### 6. Historical Data Ingestion

Inspect the available command-line arguments:

```bash
python -m ingestion.backfill_smard --help
python -m ingestion.backfill_dwd --help
```

Configure and execute the historical backfill using the required date ranges and weather stations.

Historical ingestion should be executed in controlled batches.

### 7. Incremental Data Ingestion

Preview the incremental catch-up plan:

```bash
python -m ingestion.run_incremental_pipeline --mode catchup --dataset all
```

Execute the catch-up pipeline:

```bash
python -m ingestion.run_incremental_pipeline --mode catchup --dataset all --apply
```

Preview daily incremental processing:

```bash
python -m ingestion.run_incremental_pipeline --mode daily --dataset all
```

Execute daily incremental processing:

```bash
python -m ingestion.run_incremental_pipeline --mode daily --dataset all --apply
```

The pipeline uses dry-run planning unless the apply flag is supplied.

### 8. Configure dbt

Create a separate Python environment for dbt.

Windows PowerShell:

```powershell
python -m venv .venv-dbt
.\.venv-dbt\Scripts\Activate.ps1
python -m pip install -r requirements-dbt.txt
```

Create a profiles.yml file in your local dbt configuration directory.

Example:

```yaml
german_energy_intelligence:
  target: dev
  outputs:
    dev:
      type: bigquery
      method: oauth
      project: your-gcp-project-id
      dataset: german_energy_analytics
      location: europe-west3
      threads: 4
      priority: interactive
      job_execution_timeout_seconds: 300
      job_retries: 1
      maximum_bytes_billed: 1073741824
```

Verify the connection:

```bash
dbt debug --project-dir transformations
```

Build the analytical warehouse:

```bash
dbt --no-partial-parse build --project-dir transformations
```

### 9. Run Python Tests

From the project root:

```powershell
.\.venv\Scripts\python.exe -m pytest tests -v
```

Explicitly targeting the tests directory prevents pytest from traversing Docker-generated Airflow runtime logs.

### 10. Start Airflow

Create the local environment configuration:

```powershell
Copy-Item orchestration\.env.example orchestration\.env
```

Populate the environment file with your own:

- Google Cloud project and bucket.
- Absolute project directory path.
- Application Default Credentials file path.
- dbt profile file path.
- Database password.
- Valid Fernet key.
- Random authentication secrets.

Never commit the populated environment file.

Build the Airflow image from the repository root:

```bash
docker build -t german-energy-airflow:1.0 -f orchestration/Dockerfile .
```

Initialize the Airflow database and runtime permissions:

```bash
docker compose --env-file orchestration/.env -f orchestration/docker-compose.yaml run --rm airflow-init
```

Start the services:

```bash
docker compose --env-file orchestration/.env -f orchestration/docker-compose.yaml up -d postgres airflow-api-server airflow-scheduler airflow-dag-processor
```

Check container status:

```bash
docker compose --env-file orchestration/.env -f orchestration/docker-compose.yaml ps
```

Access the Airflow interface:

http://localhost:8080

Use the locally generated Airflow administrator credentials.

The DAG is paused by default on creation. Enable it only after verifying the configuration and understanding the cloud processing costs.

To stop the local services without deleting persistent volumes:

```bash
docker compose --env-file orchestration/.env -f orchestration/docker-compose.yaml stop
```

### 11. Business Intelligence

Connect Power BI Desktop to the BigQuery analytics dataset.

Use the analytical marts and relevant dimensions to develop the reporting model.

The repository includes screenshots of the four completed dashboard pages. The original Power BI project file is not distributed.

---

## Continuous Integration

GitHub Actions is configured to execute the Python test suite on:

- Pushes to the main branch.
- Pull requests targeting the main branch.
- Manual workflow execution.

The workflow creates a clean Ubuntu environment, installs the pinned Python dependencies and executes the 47 automated Python tests.

The CI workflow does not require Google Cloud credentials.

Live cloud ingestion and dbt warehouse testing are handled separately through the pipeline execution environment.

Workflow configuration:

[GitHub Actions CI](.github/workflows/ci.yml)

---

## Security and Cost Management

The project incorporates several practical security and cost management measures:

- Application Default Credentials for cloud authentication.
- Exclusion of local credentials and secrets from Git.
- Read-only credential mounts inside Airflow containers.
- Localhost-only Airflow API server exposure.
- Restricted GitHub Actions repository permissions.
- Partitioned and clustered warehouse tables.
- Configured BigQuery query billing limits.
- Controlled historical processing batches.
- Explicit apply flags for ingestion execution.
- Configurable incremental lookback windows.

Cloud execution may incur charges.

Query-level billing limits do not constitute an overall cloud spending limit.

Review Google Cloud billing settings and stop unnecessary scheduled workloads when the platform is not in use.

---

## Known Limitations

- Source observations may be delayed, estimated or revised.
- The latest reporting year is incomplete.
- Selected weather stations are geographical proxies rather than a nationally representative weather sample.
- Weather correlations do not establish causation.
- Source revisions outside the incremental lookback windows may require historical replay.
- Solar observations do not always align exactly with civil-hour boundaries.
- Wholesale electricity prices are excluded from the project scope.
- The Airflow environment is designed for local development and demonstration.
- Power BI screenshots are included instead of the original PBIX file.
- The GitHub Actions workflow validates Python tests rather than executing live cloud workloads.
- A complete fresh-environment reproduction has not yet been independently validated.

---

## Data Attribution

Electricity data:

Bundesnetzagentur | SMARD.de

https://www.smard.de/

Weather data:

Deutscher Wetterdienst (DWD), CDC OpenData.

https://opendata.dwd.de/

Source data is normalized, filtered, aggregated and transformed for analytical purposes.

See [Data Source Documentation](docs/data_sources.md) for licensing references and additional attribution details.

---

## Author

**Timothy Opaluwa**

Data Engineer

Focus areas:

- Cloud Data Engineering
- ETL and ELT Pipelines
- Data Warehousing
- Dimensional Modelling
- Workflow Orchestration
- Infrastructure as Code
- Data Quality and Testing
- Business Intelligence

GitHub: https://github.com/Timothy-Opaluwa

LinkedIn: https://www.linkedin.com/in/timothyopaluwa/

---

*German Energy Market Intelligence demonstrates the design and implementation of a complete cloud data engineering platform using publicly available electricity and weather observations.*
