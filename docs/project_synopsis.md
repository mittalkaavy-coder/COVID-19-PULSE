# Project Synopsis — COVID-19 PULSE

## 1. Title
**COVID-19 PULSE: Multi-Platform Epidemiological Data Warehousing and Comparative Analytics Across Five Nations**

## 2. Background & Problem Statement
Public health reporting datasets such as Our World in Data (OWID) span hundreds of regions and columns, contain reporting transitions (daily to weekly batching), and exhibit country-specific gaps in incremental fields. Evaluating pandemic burden across nations requires normalizing raw counts by population, preserving missingness transparently, enforcing a consistent cross-country cutoff date, and reconciling metrics across ETL, SQL warehouse, BI, and spreadsheet layers.

## 3. Objectives
1. Collect, filter, and audit OWID COVID-19 historical data for **India, United States, Brazil, United Kingdom, and South Africa**.
2. Preserve raw reporting integrity (no arbitrary deletion or silent zero-imputation of missing observations).
3. Model and load a normalized **Oracle FreeSQL Star Schema** (`DIM_COUNTRY`, `DIM_DATE`, `FACT_COVID_DAILY`).
4. Implement **seven analytical SQL queries** covering KPIs, per-million rankings, wave peaks, annual/monthly progressions, milestones, and data quality audits.
5. Build reproducible **Python visualizations**, an interactive **Power BI dashboard**, an **Excel validation workbook**, and an **automated test suite** reconciling totals across tools.

## 4. Methodology & Technology Stack
- **Python (`pandas`, `matplotlib`, `seaborn`, `oracledb`, `pytest`):** Ingestion, data-quality profiling, statistical summaries, high-DPI charts, and automated validation tests.
- **Oracle FreeSQL:** Star-schema DDL, batch ETL loading, indexing, and window-function SQL analytics.
- **Power BI:** Two-page interactive visual dashboard (`Page 1` trend overview and `Country Comparison` per-million breakdown).
- **Microsoft Excel:** Cross-tool KPI reconciliation workbook (`COVID_19_PULSE_Validation.xlsx`) with live formulas.

## 5. Scope & Cutoff
Analysis covers `2020-01-05` through the common comparison cutoff **`2024-08-04`** (8,370 aligned rows; India's 8 trailing `NaN` rows from `2024-08-05` to `2024-08-12` are preserved in storage and excluded from cutoff KPIs).
