# COVID-19 PULSE

An academic end-to-end epidemiological data analytics project comparing COVID-19 trajectories across **India, United States, Brazil, United Kingdom, and South Africa** using **Python, Oracle FreeSQL (Star Schema), Power BI, and Excel**.

## 1. Project Overview & Scope

- **Data Source:** Our World in Data (OWID) COVID-19 Dataset (`owid-covid-data.csv`).
- **Source Link:** https://github.com/owid/covid-19-data
- **Dataset Snapshot:** Historical dataset snapshot used for this project; raw data is excluded from GitHub because of its large file size.
- **Comparison Period:** Common comparison cutoff is `2024-08-04`, covering five selected countries.
- **Common Comparison Cutoff:** `2024-08-04`.
  - India's OWID series includes 8 trailing rows (`2024-08-05` to `2024-08-12`) where all case/death columns are `NaN`. Filtering to `<= 2024-08-04` aligns all five countries on their last common reported observation date (`8,370` rows).
- **Missing-Value Policy:** Missing values and weekly-to-daily reporting artifacts are preserved as `NULL`/`NaN` without silent zero-imputation.

## 2. Repository Structure

```text
COVID-19 PULSE/

├── data/
│   ├── raw/                          # Original owid-covid-data.csv (git-ignored)
│   └── processed/                    # Filtered/cleaned CSVs & quality summaries
├── docs/                             # Data dictionary, schema, academic reports & viva notes
├── excel/                            # Multi-sheet KPI & reconciliation workbook (.xlsx)
├── notebooks/                        # Reproducible Jupyter analysis notebook
├── powerbi/                          # Final dashboard: COVID_19_PULSE_Final.pbix and PBIP source
├── reports/
│   ├── analysis_outputs/             # High-DPI charts (PNG) and summary CSVs
│   ├── dataset_inspection.txt
│   ├── data_quality_report.txt
│   ├── analysis_limitations.txt
│   ├── oracle_validation_log.md
│   └── powerbi_audit_report.md
├── sql/
│   ├── 01_create_schema.sql          # Star schema DDL (DIM_COUNTRY, DIM_DATE, FACT_COVID_DAILY)
│   ├── 02_analytical_queries.sql     # 7 analytical SQL queries (joins, CTEs, window functions)
│   └── 03_indexes_and_validation.sql # Country-first index & integrity validation
├── src/                              # Modular ETL, quality, analysis & validation scripts
├── tests/                            # Pytest suite for schema, ranges, security & reconciliation
├── .env.example                      # Environment variable template (no real credentials)
├── .gitignore
├── pytest.ini
└── requirements.txt
```

## 3. Setup & Reproducibility

1. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
2. **Configure Oracle FreeSQL environment variables** (optional, only for live Oracle steps):
   Copy `.env.example` to `.env` and populate `ORACLE_USER`, `ORACLE_PASSWORD`, and `ORACLE_DSN`.
3. **Run the Python pipeline:**
   ```bash
   python src/download_dataset.py
   python src/inspect_dataset.py
   python src/data_quality_check.py
   python src/covid_analysis.py
   python src/generate_excel_workbook.py
   ```
4. **Run automated tests:**

   ```bash
   pytest -v
   ```

5. **Set up and validate Oracle FreeSQL (requires configured `.env`):**
   - Execute `sql/01_create_schema.sql` in Oracle FreeSQL to create the star schema.
   - Test the database connection:
     ```bash
     python src/test_oracle_connection.py
     ```
   - Load the processed COVID-19 data:
     ```bash
     python src/load_covid_data.py
     ```
   - Execute `sql/02_analytical_queries.sql` to run the analytical queries.
   - Execute `sql/03_indexes_and_validation.sql` to create indexes and check data integrity.
   - Run the final Oracle validation:
     ```bash
     python src/run_oracle_validation.py
     ```

   **Note:** Oracle credentials must be configured locally in `.env`. Never commit `.env` to GitHub.

## 4. Key Verified Findings (Cutoff: 2024-08-04)

| Country            | Cumulative Cases | Cumulative Deaths | Cases / Million | Deaths / Million | Reported CFR (%) | Peak Smoothed Cases (Date) |
| :----------------- | ---------------: | ----------------: | --------------: | ---------------: | ---------------: | -------------------------: |
| **United States**  |      103,436,829 |         1,193,165 |      302,859.50 |         3,493.55 |            1.15% |    807,276.14 (2022-01-16) |
| **India**          |       45,041,748 |           533,623 |       31,598.86 |           374.36 |            1.18% |    391,279.57 (2021-05-09) |
| **Brazil**         |       37,511,921 |           702,116 |      178,367.94 |         3,338.54 |            1.87% |    183,289.14 (2022-01-30) |
| **United Kingdom** |       24,974,629 |           232,112 |      366,308.00 |         3,404.43 |            0.93% |    188,618.86 (2022-01-09) |
| **South Africa**   |        4,072,765 |           102,595 |       65,291.25 |         1,644.72 |            2.52% |     23,283.86 (2021-12-19) |

```

```

> **Interpretation note:** Reported Case Fatality Ratio (CFR) is calculated as cumulative reported deaths divided by cumulative reported confirmed cases, expressed as a percentage. It reflects reported data and should not be interpreted as an individual's probability of dying from COVID-19.
