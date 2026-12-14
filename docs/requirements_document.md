# Requirements Document — COVID-19 PULSE

## 1. Functional Requirements

| ID | Requirement | Implementation Artifact | Status |
| :--- | :--- | :--- | :--- |
| FR-1 | Download and store raw OWID CSV without modifying original file | `src/download_dataset.py`, `data/raw/owid-covid-data.csv` | Complete |
| FR-2 | Filter dataset to India, USA, Brazil, UK, South Africa across 15 core columns | `src/inspect_dataset.py`, `data/processed/covid_selected_countries.csv` | Complete |
| FR-3 | Profile missingness, duplicates, negative values, cumulative monotonicity, and calendar gaps | `src/data_quality_check.py`, `reports/data_quality_report.txt` | Complete |
| FR-4 | Preserve missing observations without silent zero-imputation | `data/processed/covid_cleaned.csv`, `tests/test_covid_pulse.py` | Complete |
| FR-5 | Design Oracle star schema and load data with foreign-key integrity | `sql/01_create_schema.sql`, `src/load_covid_data.py` | Complete (Live DB load pending local re-verification log) |
| FR-6 | Provide 7 analytical SQL queries using joins, aggregations, and window functions | `sql/02_analytical_queries.sql`, `sql/03_indexes_and_validation.sql` | Logic verified locally; live Oracle run pending `.env` |
| FR-7 | Compute country KPIs, Reported CFR (%), peak waves, and 6 charts in Python using `2024-08-04` cutoff | `src/covid_analysis.py`, `reports/analysis_outputs/*` | Complete |
| FR-8 | Provide a 2-page Power BI dashboard with corrected Deaths/M chart, slicers, and limitations note | `powerbi/COVID_19_PULSE_Dashboard.pbix` (preserved), `_enhanced.pbix` | Enhanced PBIR created; Power BI Desktop visual check pending |
| FR-9 | Provide an Excel KPI summary and Python-SQL validation workbook | `excel/COVID_19_PULSE_Validation.xlsx` | Complete |
| FR-10 | Provide an automated test suite and reproducible Jupyter notebook | `tests/test_covid_pulse.py`, `notebooks/COVID_19_PULSE_Analysis.ipynb` | Tests passing (6/6) |

## 2. Non-Functional Requirements

| Category | Requirement | Implementation |
| :--- | :--- | :--- |
| **Security** | No hardcoded usernames, passwords, or DSNs in source code | `ORACLE_USER`, `ORACLE_PASSWORD`, `ORACLE_DSN` loaded via env vars; `.env.example` & `.gitignore` added |
| **Reproducibility** | Scripts resolve paths relative to project root and document dependencies | `Path(__file__).resolve().parent.parent`, `requirements.txt` |
| **Auditability** | Pre-improvement backup retained intact; limitations documented explicitly | `backups/pre_improvement_backup/`, `reports/analysis_limitations.txt` |
| **Data Integrity** | Zero duplicate `(iso_code, date)` keys, zero orphan FKs, reconciled Python vs SQL totals | Verified via `pytest -v` |
