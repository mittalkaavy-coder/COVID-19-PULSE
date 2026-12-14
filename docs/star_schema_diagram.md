# Star Schema Diagram — COVID-19 PULSE

The Oracle FreeSQL analytical warehouse implements a classic star schema defined in [01_create_schema.sql](file:///c:/Study_Material/Prjoect/COVID%20Data%20Analyist%20Project/sql/01_create_schema.sql) with a country-first index added in [03_indexes_and_validation.sql](file:///c:/Study_Material/Prjoect/COVID%20Data%20Analyist%20Project/sql/03_indexes_and_validation.sql).

```mermaid
erDiagram
    DIM_COUNTRY ||--o{ FACT_COVID_DAILY : "COUNTRY_KEY (1:N)"
    DIM_DATE ||--o{ FACT_COVID_DAILY : "DATE_KEY (1:N)"

    DIM_COUNTRY {
        NUMBER COUNTRY_KEY PK "Identity PK"
        VARCHAR2 ISO_CODE UK "Unique ISO-3"
        VARCHAR2 COUNTRY_NAME
        VARCHAR2 CONTINENT
        NUMBER POPULATION
    }

    DIM_DATE {
        NUMBER DATE_KEY PK "YYYYMMDD"
        DATE FULL_DATE UK
        NUMBER DAY_NUMBER
        NUMBER MONTH_NUMBER
        VARCHAR2 MONTH_NAME
        NUMBER QUARTER_NUMBER
        NUMBER YEAR_NUMBER
    }

    FACT_COVID_DAILY {
        NUMBER DATE_KEY PK,FK
        NUMBER COUNTRY_KEY PK,FK
        NUMBER TOTAL_CASES
        NUMBER NEW_CASES
        NUMBER NEW_CASES_SMOOTHED
        NUMBER TOTAL_DEATHS
        NUMBER NEW_DEATHS
        NUMBER NEW_DEATHS_SMOOTHED
        NUMBER TOTAL_CASES_PER_MILLION
        NUMBER NEW_CASES_PER_MILLION
        NUMBER TOTAL_DEATHS_PER_MILLION
        NUMBER NEW_DEATHS_PER_MILLION
    }
```

## Indexing Strategy

| Table | Index / Constraint | Columns | Purpose |
| :--- | :--- | :--- | :--- |
| `DIM_COUNTRY` | `PK_DIM_COUNTRY` | `(COUNTRY_KEY)` | Surrogate primary key lookup |
| `DIM_COUNTRY` | `UK_COUNTRY_ISO` | `(ISO_CODE)` | Prevents duplicate country dimensions |
| `DIM_DATE` | `SYS_C*` (PK & UK) | `(DATE_KEY)`, `(FULL_DATE)` | Fast calendar slicing and date joins |
| `FACT_COVID_DAILY` | `PK_FACT_COVID` | `(DATE_KEY, COUNTRY_KEY)` | Enforces one observation per country per date |
| `FACT_COVID_DAILY` | `IDX_FACT_COUNTRY_DATE` | `(COUNTRY_KEY, DATE_KEY)` | Accelerates country-first filtering & `PARTITION BY COUNTRY_KEY` window functions |
