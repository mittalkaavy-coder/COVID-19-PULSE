# Presentation & Viva Preparation Notes — COVID-19 PULSE

## 1. 60-Second Project Pitch
> "COVID-19 PULSE is an end-to-end epidemiological analytics pipeline built with Python, Oracle FreeSQL, Power BI, and Excel. Using Our World in Data records for India, the US, Brazil, the UK, and South Africa, I designed a star schema in Oracle, wrote seven analytical SQL queries with window functions, built reproducible Python visualizations and automated pytest checks, reconciled KPIs in Excel, and audited a two-page Power BI dashboard."

## 2. Anticipated Viva Questions & Exact Answers

1. **Why did you use `2024-08-04` as the comparison cutoff instead of `2024-08-12`?**
   - *Answer:* Four of the five countries end on `2024-08-04`. India has 8 extra rows (`2024-08-05` to `2024-08-12`), all of which have `NaN` values across case and death columns. Using `2024-08-04` aligns all five countries on their last valid common reporting date without discarding India's stored rows.

2. **Why did you NOT replace missing values (`NaN`) with `0`?**
   - *Answer:* Replacing missing observations with `0` conflates *non-reporting* with *zero infections*. For example, the US stopped reporting daily `new_cases` on `2023-05-21` (442 rows), even though cumulative `total_cases` continued updating. Preserving `NULL`/`NaN` keeps averages and missingness audits honest.

3. **How did you calculate cumulative cases/deaths in SQL and Power BI if `new_cases` has missing values for the US?**
   - *Answer:* By taking `MAX(TOTAL_CASES)` and `MAX(TOTAL_DEATHS)` per country up to `2024-08-04` (verified safe because `data_quality_check.py` confirmed 0 decreases in cumulative columns), and using `LAG()` on year-end/month-end cumulative totals for periodic growth in SQL Queries 4 and 5.

4. **Why is India's reported CFR (1.18%) close to the US (1.15%), while its cases per million (31,598.86) is nearly 10x lower?**
   - *Answer:* Reported CFR divides confirmed deaths by confirmed cases, whereas per-million metrics divide by total population (`1.417B` for India vs. `338.3M` for the US). Differences in testing coverage, demographics, and reporting ascertainment strongly influence both confirmed case rates and confirmed CFR.

5. **What is the grain of your Oracle fact table, and why did you add `IDX_FACT_COUNTRY_DATE`?**
   - *Answer:* The grain of `FACT_COVID_DAILY` is **one country per calendar day** (`PK_FACT_COVID` on `(DATE_KEY, COUNTRY_KEY)`). Because `COUNTRY_KEY` is the second column of the primary key, queries filtering or partitioning by country (`PARTITION BY COUNTRY_KEY`) benefit from a leading `(COUNTRY_KEY, DATE_KEY)` composite index.

6. **What bug did you catch and fix during your Power BI audit?**
   - *Answer:* On Page 2 (*Country Comparison*), the *Cumulative Reported Deaths per Million* bar chart was accidentally bound to `total_cases_per_million` instead of `total_deaths_per_million`. We preserved the original `.pbix` and fixed the binding, added Country/Date slicers, and added a Data Limitations textbox in `COVID_19_PULSE_Dashboard_enhanced.pbix`.

7. **How did you verify data accuracy across tools?**
   - *Answer:* Automated `pytest` tests (`tests/test_covid_pulse.py`) verify uniqueness, required fields, non-negativity, monotonic cumulatives, dimension matching, credential hygiene, and exact reconciliation between Python `country_summary.csv` and SQL star-schema aggregations—alongside formula-based reconciliation in `excel/COVID_19_PULSE_Validation.xlsx`.
