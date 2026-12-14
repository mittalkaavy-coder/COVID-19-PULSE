-- ============================================================================
-- COVID-19 PULSE PROJECT
-- ANALYTICAL QUERIES (ORACLE SQL)
-- Star Schema: DIM_COUNTRY, DIM_DATE, FACT_COVID_DAILY
-- Common Cross-Country Comparison Cutoff: 2024-08-04
-- Note: India contains 8 trailing rows (2024-08-05 to 2024-08-12) with NULL
--       case/death metrics; filtering FULL_DATE <= DATE '2024-08-04' ensures
--       strictly comparable end dates across all five countries.
-- ============================================================================


-- ----------------------------------------------------------------------------
-- QUERY 1: Country-Level Executive KPI Summary & Case Fatality Percentage
-- Cutoff: <= 2024-08-04
-- Denominator for CFR (%): Cumulative Total Deaths / Cumulative Total Cases * 100
-- ----------------------------------------------------------------------------
SELECT
    c.ISO_CODE,
    c.COUNTRY_NAME,
    c.CONTINENT,
    c.POPULATION,
    MAX(d.FULL_DATE) AS LATEST_REPORTED_DATE,
    MAX(f.TOTAL_CASES) AS CUMULATIVE_CASES,
    MAX(f.TOTAL_DEATHS) AS CUMULATIVE_DEATHS,
    ROUND(MAX(f.TOTAL_CASES_PER_MILLION), 2) AS CASES_PER_MILLION,
    ROUND(MAX(f.TOTAL_DEATHS_PER_MILLION), 2) AS DEATHS_PER_MILLION,
    ROUND(
        (MAX(f.TOTAL_DEATHS) / NULLIF(MAX(f.TOTAL_CASES), 0)) * 100,
        2
    ) AS CASE_FATALITY_PCT
FROM FACT_COVID_DAILY f
JOIN DIM_COUNTRY c
    ON f.COUNTRY_KEY = c.COUNTRY_KEY
JOIN DIM_DATE d
    ON f.DATE_KEY = d.DATE_KEY
WHERE d.FULL_DATE <= DATE '2024-08-04'
  AND f.TOTAL_CASES IS NOT NULL
GROUP BY
    c.ISO_CODE,
    c.COUNTRY_NAME,
    c.CONTINENT,
    c.POPULATION
ORDER BY CUMULATIVE_CASES DESC;


-- ----------------------------------------------------------------------------
-- QUERY 2: Per-Million Burden, Mortality Ranking, and 5-Country Share
-- Uses window functions (RANK, SUM OVER) for cross-country comparison
-- ----------------------------------------------------------------------------
WITH country_totals AS (
    SELECT
        c.COUNTRY_NAME,
        c.POPULATION,
        MAX(f.TOTAL_CASES) AS TOTAL_CASES,
        MAX(f.TOTAL_DEATHS) AS TOTAL_DEATHS,
        MAX(f.TOTAL_CASES_PER_MILLION) AS CASES_PER_MILLION,
        MAX(f.TOTAL_DEATHS_PER_MILLION) AS DEATHS_PER_MILLION
    FROM FACT_COVID_DAILY f
    JOIN DIM_COUNTRY c
        ON f.COUNTRY_KEY = c.COUNTRY_KEY
    JOIN DIM_DATE d
        ON f.DATE_KEY = d.DATE_KEY
    WHERE d.FULL_DATE <= DATE '2024-08-04'
    GROUP BY c.COUNTRY_NAME, c.POPULATION
)
SELECT
    COUNTRY_NAME,
    TOTAL_CASES,
    ROUND(
        (TOTAL_CASES / NULLIF(SUM(TOTAL_CASES) OVER (), 0)) * 100,
        2
    ) AS PCT_OF_5COUNTRY_CASES,
    TOTAL_DEATHS,
    ROUND(
        (TOTAL_DEATHS / NULLIF(SUM(TOTAL_DEATHS) OVER (), 0)) * 100,
        2
    ) AS PCT_OF_5COUNTRY_DEATHS,
    ROUND(CASES_PER_MILLION, 2) AS CASES_PER_MILLION,
    RANK() OVER (ORDER BY CASES_PER_MILLION DESC) AS CASES_PER_M_RANK,
    ROUND(DEATHS_PER_MILLION, 2) AS DEATHS_PER_MILLION,
    RANK() OVER (ORDER BY DEATHS_PER_MILLION DESC) AS DEATHS_PER_M_RANK
FROM country_totals
ORDER BY CASES_PER_M_RANK;


-- ----------------------------------------------------------------------------
-- QUERY 3: Peak 7-Day Smoothed Cases and Peak 7-Day Smoothed Deaths per Country
-- Uses ROW_NUMBER window function to isolate exact peak dates
-- ----------------------------------------------------------------------------
WITH ranked_case_peaks AS (
    SELECT
        c.COUNTRY_NAME,
        d.FULL_DATE AS PEAK_CASE_DATE,
        f.NEW_CASES_SMOOTHED AS PEAK_SMOOTHED_CASES,
        ROW_NUMBER() OVER (
            PARTITION BY c.COUNTRY_KEY
            ORDER BY f.NEW_CASES_SMOOTHED DESC, d.FULL_DATE ASC
        ) AS RN_CASE
    FROM FACT_COVID_DAILY f
    JOIN DIM_COUNTRY c
        ON f.COUNTRY_KEY = c.COUNTRY_KEY
    JOIN DIM_DATE d
        ON f.DATE_KEY = d.DATE_KEY
    WHERE d.FULL_DATE <= DATE '2024-08-04'
      AND f.NEW_CASES_SMOOTHED IS NOT NULL
),
ranked_death_peaks AS (
    SELECT
        c.COUNTRY_NAME,
        d.FULL_DATE AS PEAK_DEATH_DATE,
        f.NEW_DEATHS_SMOOTHED AS PEAK_SMOOTHED_DEATHS,
        ROW_NUMBER() OVER (
            PARTITION BY c.COUNTRY_KEY
            ORDER BY f.NEW_DEATHS_SMOOTHED DESC, d.FULL_DATE ASC
        ) AS RN_DEATH
    FROM FACT_COVID_DAILY f
    JOIN DIM_COUNTRY c
        ON f.COUNTRY_KEY = c.COUNTRY_KEY
    JOIN DIM_DATE d
        ON f.DATE_KEY = d.DATE_KEY
    WHERE d.FULL_DATE <= DATE '2024-08-04'
      AND f.NEW_DEATHS_SMOOTHED IS NOT NULL
)
SELECT
    cp.COUNTRY_NAME,
    cp.PEAK_CASE_DATE,
    ROUND(cp.PEAK_SMOOTHED_CASES, 2) AS PEAK_SMOOTHED_CASES,
    dp.PEAK_DEATH_DATE,
    ROUND(dp.PEAK_SMOOTHED_DEATHS, 2) AS PEAK_SMOOTHED_DEATHS
FROM ranked_case_peaks cp
JOIN ranked_death_peaks dp
    ON cp.COUNTRY_NAME = dp.COUNTRY_NAME
WHERE cp.RN_CASE = 1
  AND dp.RN_DEATH = 1
ORDER BY cp.PEAK_SMOOTHED_CASES DESC;


-- ----------------------------------------------------------------------------
-- QUERY 4: Yearly Progression & Incremental Annual Burden (2020-2024)
-- Uses cumulative end-of-year totals with LAG() so United States remains
-- accurate even after NEW_CASES stopped reporting on 2023-05-21.
-- ----------------------------------------------------------------------------
WITH yearly_snapshots AS (
    SELECT
        c.COUNTRY_KEY,
        c.COUNTRY_NAME,
        d.YEAR_NUMBER,
        MAX(f.TOTAL_CASES) AS YEAR_END_TOTAL_CASES,
        MAX(f.TOTAL_DEATHS) AS YEAR_END_TOTAL_DEATHS
    FROM FACT_COVID_DAILY f
    JOIN DIM_COUNTRY c
        ON f.COUNTRY_KEY = c.COUNTRY_KEY
    JOIN DIM_DATE d
        ON f.DATE_KEY = d.DATE_KEY
    WHERE d.FULL_DATE <= DATE '2024-08-04'
      AND f.TOTAL_CASES IS NOT NULL
    GROUP BY c.COUNTRY_KEY, c.COUNTRY_NAME, d.YEAR_NUMBER
)
SELECT
    COUNTRY_NAME,
    YEAR_NUMBER,
    YEAR_END_TOTAL_CASES,
    YEAR_END_TOTAL_CASES - NVL(
        LAG(YEAR_END_TOTAL_CASES) OVER (
            PARTITION BY COUNTRY_KEY
            ORDER BY YEAR_NUMBER
        ),
        0
    ) AS ANNUAL_CASES_ADDED,
    YEAR_END_TOTAL_DEATHS,
    YEAR_END_TOTAL_DEATHS - NVL(
        LAG(YEAR_END_TOTAL_DEATHS) OVER (
            PARTITION BY COUNTRY_KEY
            ORDER BY YEAR_NUMBER
        ),
        0
    ) AS ANNUAL_DEATHS_ADDED
FROM yearly_snapshots
ORDER BY COUNTRY_NAME, YEAR_NUMBER;


-- ----------------------------------------------------------------------------
-- QUERY 5: Monthly Trend & Month-over-Month Change in Cumulative Cases
-- ----------------------------------------------------------------------------
WITH monthly_snapshots AS (
    SELECT
        c.COUNTRY_KEY,
        c.COUNTRY_NAME,
        d.YEAR_NUMBER,
        d.MONTH_NUMBER,
        MAX(d.MONTH_NAME) AS MONTH_NAME,
        MAX(f.TOTAL_CASES) AS MONTH_END_CASES,
        MAX(f.TOTAL_DEATHS) AS MONTH_END_DEATHS,
        ROUND(AVG(f.NEW_CASES_SMOOTHED), 2) AS AVG_DAILY_SMOOTHED_CASES
    FROM FACT_COVID_DAILY f
    JOIN DIM_COUNTRY c
        ON f.COUNTRY_KEY = c.COUNTRY_KEY
    JOIN DIM_DATE d
        ON f.DATE_KEY = d.DATE_KEY
    WHERE d.FULL_DATE <= DATE '2024-08-04'
    GROUP BY c.COUNTRY_KEY, c.COUNTRY_NAME, d.YEAR_NUMBER, d.MONTH_NUMBER
)
SELECT
    COUNTRY_NAME,
    YEAR_NUMBER,
    MONTH_NUMBER,
    MONTH_NAME,
    MONTH_END_CASES,
    MONTH_END_CASES - NVL(
        LAG(MONTH_END_CASES) OVER (
            PARTITION BY COUNTRY_KEY
            ORDER BY YEAR_NUMBER, MONTH_NUMBER
        ),
        0
    ) AS MONTHLY_CASES_ADDED,
    MONTH_END_DEATHS,
    AVG_DAILY_SMOOTHED_CASES
FROM monthly_snapshots
ORDER BY COUNTRY_NAME, YEAR_NUMBER, MONTH_NUMBER;


-- ----------------------------------------------------------------------------
-- QUERY 6: Pandemic Milestone Dates (First Reported Case & First Reported Death)
-- ----------------------------------------------------------------------------
WITH milestones AS (
    SELECT
        c.COUNTRY_NAME,
        MIN(CASE WHEN f.TOTAL_CASES > 0 THEN d.FULL_DATE END) AS FIRST_CASE_DATE,
        MIN(CASE WHEN f.TOTAL_DEATHS > 0 THEN d.FULL_DATE END) AS FIRST_DEATH_DATE,
        MIN(CASE WHEN f.TOTAL_CASES >= 1000000 THEN d.FULL_DATE END) AS DATE_REACHED_1M_CASES,
        MAX(CASE WHEN d.FULL_DATE <= DATE '2024-08-04' THEN f.TOTAL_CASES END) AS CASES_AT_CUTOFF,
        MAX(CASE WHEN d.FULL_DATE <= DATE '2024-08-04' THEN f.TOTAL_DEATHS END) AS DEATHS_AT_CUTOFF
    FROM FACT_COVID_DAILY f
    JOIN DIM_COUNTRY c
        ON f.COUNTRY_KEY = c.COUNTRY_KEY
    JOIN DIM_DATE d
        ON f.DATE_KEY = d.DATE_KEY
    GROUP BY c.COUNTRY_NAME
)
SELECT
    COUNTRY_NAME,
    FIRST_CASE_DATE,
    FIRST_DEATH_DATE,
    DATE_REACHED_1M_CASES,
    FIRST_DEATH_DATE - FIRST_CASE_DATE AS DAYS_FROM_FIRST_CASE_TO_DEATH,
    CASES_AT_CUTOFF,
    DEATHS_AT_CUTOFF
FROM milestones
ORDER BY FIRST_CASE_DATE;


-- ----------------------------------------------------------------------------
-- QUERY 7: Data Completeness & Trailing Date Audit in Oracle Star Schema
-- Verifies missing NEW_CASES / NEW_DEATHS and India's 8 trailing NULL rows
-- ----------------------------------------------------------------------------
SELECT
    c.COUNTRY_NAME,
    COUNT(*) AS TOTAL_FACT_ROWS,
    MIN(d.FULL_DATE) AS START_DATE,
    MAX(d.FULL_DATE) AS END_DATE,
    SUM(CASE WHEN d.FULL_DATE > DATE '2024-08-04' THEN 1 ELSE 0 END) AS POST_CUTOFF_ROWS,
    SUM(CASE WHEN f.TOTAL_CASES IS NULL THEN 1 ELSE 0 END) AS NULL_TOTAL_CASES,
    SUM(CASE WHEN f.NEW_CASES IS NULL THEN 1 ELSE 0 END) AS NULL_NEW_CASES,
    SUM(CASE WHEN f.NEW_CASES_SMOOTHED IS NULL THEN 1 ELSE 0 END) AS NULL_NEW_CASES_SMOOTHED,
    SUM(CASE WHEN f.TOTAL_DEATHS IS NULL THEN 1 ELSE 0 END) AS NULL_TOTAL_DEATHS,
    SUM(CASE WHEN f.NEW_DEATHS IS NULL THEN 1 ELSE 0 END) AS NULL_NEW_DEATHS
FROM FACT_COVID_DAILY f
JOIN DIM_COUNTRY c
    ON f.COUNTRY_KEY = c.COUNTRY_KEY
JOIN DIM_DATE d
    ON f.DATE_KEY = d.DATE_KEY
GROUP BY c.COUNTRY_NAME
ORDER BY c.COUNTRY_NAME;
