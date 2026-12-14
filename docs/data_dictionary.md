# Data Dictionary — COVID-19 PULSE

## 1. Source Dataset (`data/processed/covid_cleaned.csv`)

Filtered from Our World in Data (`owid-covid-data.csv`, 429,435 rows) to 5 countries (`IND`, `USA`, `BRA`, `GBR`, `ZAF`) totaling **8,378 rows** (`8,370` rows through the common `2024-08-04` cutoff).

| Column | Data Type | Oracle Target Table.Column | Description | Missing Count (of 8,378) |
| :--- | :--- | :--- | :--- | ---: |
| `iso_code` | String (3) | `DIM_COUNTRY.ISO_CODE` | ISO 3166-1 alpha-3 country code | 0 |
| `continent` | String | `DIM_COUNTRY.CONTINENT` | Geographic continent name | 0 |
| `location` | String | `DIM_COUNTRY.COUNTRY_NAME` | Country name | 0 |
| `date` | Date | `DIM_DATE.FULL_DATE` | Observation calendar date (`YYYY-MM-DD`) | 0 |
| `population` | Integer | `DIM_COUNTRY.POPULATION` | Country population baseline | 0 |
| `total_cases` | Float / `NUMBER(20,3)` | `FACT_COVID_DAILY.TOTAL_CASES` | Cumulative confirmed COVID-19 cases | 8 (India trailing) |
| `new_cases` | Float / `NUMBER(20,3)` | `FACT_COVID_DAILY.NEW_CASES` | Newly reported confirmed cases | 450 (442 USA, 8 India) |
| `new_cases_smoothed` | Float / `NUMBER(20,3)` | `FACT_COVID_DAILY.NEW_CASES_SMOOTHED` | 7-day rolling average of new cases | 475 |
| `total_deaths` | Float / `NUMBER(20,3)` | `FACT_COVID_DAILY.TOTAL_DEATHS` | Cumulative confirmed COVID-19 deaths | 8 (India trailing) |
| `new_deaths` | Float / `NUMBER(20,3)` | `FACT_COVID_DAILY.NEW_DEATHS` | Newly reported COVID-19 deaths | 8 (India trailing) |
| `new_deaths_smoothed` | Float / `NUMBER(20,3)` | `FACT_COVID_DAILY.NEW_DEATHS_SMOOTHED` | 7-day rolling average of new deaths | 33 |
| `total_cases_per_million` | Float / `NUMBER(20,6)` | `FACT_COVID_DAILY.TOTAL_CASES_PER_MILLION` | Cumulative cases per 1,000,000 population | 8 (India trailing) |
| `new_cases_per_million` | Float / `NUMBER(20,6)` | `FACT_COVID_DAILY.NEW_CASES_PER_MILLION` | Daily new cases per 1,000,000 population | 450 (442 USA, 8 India) |
| `total_deaths_per_million` | Float / `NUMBER(20,6)` | `FACT_COVID_DAILY.TOTAL_DEATHS_PER_MILLION` | Cumulative deaths per 1,000,000 population | 8 (India trailing) |
| `new_deaths_per_million` | Float / `NUMBER(20,6)` | `FACT_COVID_DAILY.NEW_DEATHS_PER_MILLION` | Daily new deaths per 1,000,000 population | 8 (India trailing) |

## 2. Derived Analytical Metrics

| Metric | Formula | Cutoff | Notes |
| :--- | :--- | :--- | :--- |
| **Reported Case Fatality Percentage (CFR %)** | `(Cumulative Total Deaths / Cumulative Total Cases) * 100` | `2024-08-04` | Evaluates confirmed deaths as a share of confirmed cases; affected by country testing intensity. |
| **Annual / Monthly Incremental Cases** | `Period_End_Total_Cases - Prior_Period_End_Total_Cases` | `2024-08-04` | Derived via `LAG()` on cumulative `TOTAL_CASES` so US totals remain accurate after `new_cases` stops on `2023-05-20`. |

## 3. Oracle Star Schema Tables

- **`DIM_COUNTRY`**: Surrogate key `COUNTRY_KEY` (identity PK), `ISO_CODE` (unique), `COUNTRY_NAME`, `CONTINENT`, `POPULATION` (5 rows).
- **`DIM_DATE`**: Smart integer key `DATE_KEY` (`YYYYMMDD` PK), `FULL_DATE` (unique), `DAY_NUMBER`, `MONTH_NUMBER`, `MONTH_NAME`, `QUARTER_NUMBER`, `YEAR_NUMBER` (1,682 rows).
- **`FACT_COVID_DAILY`**: Composite PK `(DATE_KEY, COUNTRY_KEY)`, foreign keys to `DIM_DATE` and `DIM_COUNTRY`, secondary composite index `IDX_FACT_COUNTRY_DATE (COUNTRY_KEY, DATE_KEY)`, 10 epidemiological measure columns (8,378 rows).
