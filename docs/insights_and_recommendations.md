# Analytical Insights and Recommendations — COVID-19 PULSE

All findings below are strictly derived from the cleaned OWID dataset (`data/processed/covid_cleaned.csv`) evaluated at the common cutoff **`2024-08-04`**.

## 1. Key Analytical Insights

1. **Absolute Totals vs. Population-Normalized Burden Diverge Sharply:**
   - **India** recorded the second-highest cumulative reported cases (`45,041,748`), yet had the **lowest** reported cases per million (`31,598.86`) and **lowest** reported deaths per million (`374.36`) among the five nations.
   - **United Kingdom** recorded fewer total cases (`24,974,629`) than India, Brazil, or the US, but experienced the **highest reported case rate per million** (`366,308.00`) alongside the **lowest reported CFR** (`0.93%`), reflecting higher case ascertainment/testing intensity relative to recorded mortality.
2. **Mortality Concentration Across High-Burden Nations:**
   - **United States** (`3,493.55` deaths/M), **United Kingdom** (`3,404.43` deaths/M), and **Brazil** (`3,338.54` deaths/M) experienced remarkably similar cumulative per-capita reported mortality burdens despite differing healthcare structures and case rates.
   - **South Africa** had the smallest absolute totals (`4,072,765` cases; `102,595` deaths) but the **highest reported CFR (`2.52%`)**, followed by **Brazil (`1.87%`)**.
3. **Decoupling of Peak Case Waves and Peak Death Waves:**
   - In **USA, UK, Brazil, and South Africa**, peak 7-day smoothed mortality occurred in **early-to-mid 2021** (pre-Omicron / Delta or earlier variants), whereas peak 7-day smoothed case counts occurred during the **December 2021 – January 2022 Omicron wave** (`807,276.14` smoothed cases/day in the US on `2022-01-16`).
   - **India** was the notable exception: both its peak smoothed cases (`391,279.57` on `2021-05-09`) and peak smoothed deaths (`4,140.29` on `2021-05-23`, the highest single-country smoothed death peak in this cohort) occurred within two weeks of each other during the **May 2021 Delta wave**.

## 2. Methodological & Engineering Recommendations

1. **Always Aggregate Cumulative Columns via Country-Wise `MAX`, Never `SUM(new_cases)`:** Because the US daily `new_cases` column is `NaN` for 442 days starting `2023-05-21`, summing `new_cases` undercounts total US cases. SQL, Python, Power BI DAX, and Excel must use `MAX(total_cases)` per country up to the common cutoff (`2024-08-04`).
2. **Enforce Common Date Cutoffs in Multi-Country Comparisons:** Exclude India's 8 trailing `NaN` rows (`2024-08-05` to `2024-08-12`) when computing cross-country snapshot rankings or "latest date" cards.
3. **Pair Raw Counts with Per-Million & CFR Metrics:** Presenting raw totals alongside per-million rates and CFR prevents population-size bias when comparing India (`1.42B`) against the UK (`67.5M`) or South Africa (`59.9M`).
4. **Verify Live Oracle & Power BI Desktop Before Final Submission:** Run `src/run_oracle_validation.py` with local `.env` credentials and inspect `powerbi/COVID_19_PULSE_Dashboard_enhanced.pbix` in Power BI Desktop to export PDF snapshots.
