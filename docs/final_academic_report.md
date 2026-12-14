# Final Academic Report — COVID-19 PULSE

## 1. Executive Summary
**COVID-19 PULSE** analyzes the multi-year trajectory of COVID-19 across five major countries—**India, United States, Brazil, United Kingdom, and South Africa**—from `2020-01-05` through a standardized cross-country cutoff of **`2024-08-04`**. By integrating Python ETL/analytics, an Oracle FreeSQL star schema, Power BI visualization, and Excel KPI reconciliation, the project demonstrates how population-normalized metrics, peak wave timing, and Case Fatality Percentage (CFR) reveal substantially different epidemiological patterns than raw case counts alone.

## 2. Data Pipeline & Quality Engineering
1. **Extraction & Filtering:** From the raw OWID global file (`429,435` rows), `src/inspect_dataset.py` extracted `8,378` rows across 15 columns for the 5 target nations.
2. **Quality Audit (`src/data_quality_check.py`):**
   - `0` duplicate `(iso_code, date)` records.
   - `0` missing calendar dates within each country's observed interval.
   - `0` negative `new_cases` or `new_deaths` values.
   - `0` decreases in cumulative `total_cases` or `total_deaths` series.
   - `0` missing or non-positive `population` values.
3. **Identified Data Anomalies & Handling Decisions:**
   - **India's 8 Trailing Rows (`2024-08-05` to `2024-08-12`):** All epidemiological case and death metrics are `NaN` on these 8 dates. Rather than inventing values or truncating stored data, all cross-country SQL, Python, and Excel KPIs apply the common cutoff `<= 2024-08-04` (`8,370` rows).
   - **United States `new_cases` Discontinuation:** Starting `2023-05-21` through `2024-08-04`, US daily `new_cases` and `new_cases_per_million` are missing (`442` rows; `447` missing `new_cases_smoothed` including initial 5 days). Because `total_cases` and `total_deaths` remain populated through `2024-08-04`, cumulative KPIs and annual growth queries use `MAX(total_cases)` rather than `SUM(new_cases)`.
   - **Weekly-to-Daily Batch Reporting:** WHO/OWID reporting shifts create rectangular step plateaus in 7-day smoothed charts; smoothed peaks are interpreted alongside cumulative totals.

## 3. Data Warehouse Architecture (Oracle FreeSQL)
The project uses a 3-table star schema (`sql/01_create_schema.sql`):
- `DIM_COUNTRY` (`5` countries)
- `DIM_DATE` (`1,682` calendar dates)
- `FACT_COVID_DAILY` (`8,378` country-day fact records, indexed by `PK_FACT_COVID (DATE_KEY, COUNTRY_KEY)` and `IDX_FACT_COUNTRY_DATE (COUNTRY_KEY, DATE_KEY)`).

Seven analytical queries (`sql/02_analytical_queries.sql`) implement multi-table star joins, `NULLIF`-protected CFR calculations, `RANK()`, `ROW_NUMBER()`, `SUM() OVER ()`, and `LAG()` window functions. *(Note: Live Oracle execution requires local `.env` credentials; query logic was verified against an exact relational star-schema mirror in SQLite.)*

## 4. Analytical Results (Cutoff: 2024-08-04)

| Country | Population | Cumulative Cases | Cumulative Deaths | Cases / Million | Deaths / Million | Reported CFR (%) | Peak Smoothed Cases (Date) | Peak Smoothed Deaths (Date) |
| :--- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| **United States** | 338,289,856 | 103,436,829 | 1,193,165 | 302,859.50 | 3,493.55 | 1.15% | 807,276.14 (2022-01-16) | 3,330.29 (2021-01-17) |
| **India** | 1,417,173,120 | 45,041,748 | 533,623 | 31,598.86 | 374.36 | 1.18% | 391,279.57 (2021-05-09) | 4,140.29 (2021-05-23) |
| **Brazil** | 215,313,504 | 37,511,921 | 702,116 | 178,367.94 | 3,338.54 | 1.87% | 183,289.14 (2022-01-30) | 3,013.43 (2021-04-04) |
| **United Kingdom** | 67,508,936 | 24,974,629 | 232,112 | 366,308.00 | 3,404.43 | 0.93% | 188,618.86 (2022-01-09) | 1,389.00 (2021-01-24) |
| **South Africa** | 59,893,884 | 4,072,765 | 102,595 | 65,291.25 | 1,644.72 | 2.52% | 23,283.86 (2021-12-19) | 575.29 (2021-01-17) |

## 5. Cross-Tool Verification & Limitations
- **Python & SQL Reconciliation:** All 6 automated `pytest` checks pass, confirming zero duplicate keys, preserved missingness, valid ranges, dimension integrity, and exact agreement between Python `country_summary.csv` and SQL star-schema aggregations.
- **Power BI Audit:** Inspection of `COVID_19_PULSE_Dashboard.pbix` identified that the Page 2 *Cumulative Reported Deaths per Million* chart incorrectly plotted `total_cases_per_million` and lacked slicers/limitations. A non-destructive enhanced copy (`COVID_19_PULSE_Dashboard_enhanced.pbix`) was created; manual Power BI Desktop opening is still required to confirm visual layout and inspect binary `DataModel` DAX formulas.
- **Excel Validation:** `excel/COVID_19_PULSE_Validation.xlsx` consolidates country KPIs, per-million checks, peak waves, and cross-tool reconciliation formulas.
