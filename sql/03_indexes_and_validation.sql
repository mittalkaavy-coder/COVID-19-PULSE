-- ============================================================================
-- COVID-19 PULSE PROJECT
-- PERFORMANCE INDEX & SCHEMA VALIDATION (ORACLE SQL)
-- Note: Preserves all existing tables (DIM_COUNTRY, DIM_DATE, FACT_COVID_DAILY).
-- ============================================================================

-- 1. Additional index for country-first analytical queries
--    FACT_COVID_DAILY primary key is (DATE_KEY, COUNTRY_KEY), so queries
--    filtering or partitioning primarily by COUNTRY_KEY benefit from a
--    leading COUNTRY_KEY composite index.
CREATE INDEX IDX_FACT_COUNTRY_DATE
    ON FACT_COVID_DAILY (COUNTRY_KEY, DATE_KEY);

-- 2. Verify indexes present on COVID-19 PULSE tables
SELECT
    TABLE_NAME,
    INDEX_NAME,
    UNIQUENESS,
    STATUS
FROM USER_INDEXES
WHERE TABLE_NAME IN ('DIM_COUNTRY', 'DIM_DATE', 'FACT_COVID_DAILY')
ORDER BY TABLE_NAME, INDEX_NAME;

-- 3. Verify record counts across star schema tables
SELECT 'DIM_COUNTRY' AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM DIM_COUNTRY
UNION ALL
SELECT 'DIM_DATE' AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM DIM_DATE
UNION ALL
SELECT 'FACT_COVID_DAILY' AS TABLE_NAME, COUNT(*) AS ROW_COUNT FROM FACT_COVID_DAILY;

-- 4. Verify referential integrity (should return 0 orphan rows)
SELECT COUNT(*) AS ORPHAN_COUNTRY_ROWS
FROM FACT_COVID_DAILY f
LEFT JOIN DIM_COUNTRY c ON f.COUNTRY_KEY = c.COUNTRY_KEY
WHERE c.COUNTRY_KEY IS NULL;

SELECT COUNT(*) AS ORPHAN_DATE_ROWS
FROM FACT_COVID_DAILY f
LEFT JOIN DIM_DATE d ON f.DATE_KEY = d.DATE_KEY
WHERE d.DATE_KEY IS NULL;
