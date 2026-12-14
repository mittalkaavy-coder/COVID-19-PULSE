# Power BI Dashboard Audit & Enhancement Report — COVID-19 PULSE

## 1. Inspected Files
- **Original (Preserved Untouched):** `powerbi/COVID_19_PULSE_Dashboard.pbix` (also locked in root while open in Power BI Desktop and backed up in `backups/pre_improvement_backup/COVID_19_PULSE_Dashboard.pbix`)
- **Enhanced Copy (Non-Destructive):** `powerbi/COVID_19_PULSE_Dashboard_enhanced.pbix`

## 2. Structural Inspection Findings (PBIR `Report/definition/`)

| Page | Visual ID / Title | Finding in Original `.pbix` | Action Taken in `_enhanced.pbix` |
| :--- | :--- | :--- | :--- |
| **Page 2 (`Country Comparison`)** | `8eeac221a3d41015b2f9` — *Cumulative Reported Deaths per Million* | **Confirmed Bug:** Y-axis field and `sortDefinition` both referenced `covid_cleaned.total_cases_per_million` instead of `total_deaths_per_million`. | **Fixed:** Updated Y-axis projection (`queryRef`, `nativeQueryRef`, `Property`) and `sortDefinition` to `total_deaths_per_million`. |
| **Page 2 (`Country Comparison`)** | `332d754cb2d2c34ac649` — *Cumulative Reported Cases per Million* | Correctly uses `Max(covid_cleaned.total_cases_per_million)` sorted descending. | Preserved. |
| **Page 1 (`Page 1`)** | 4 KPI Cards (`a38b0618f7da7524e5a2`, `5b60f6a150d07421d022`, `5a93ac89b504b97f9c83`, `58f7224563020cd3a684`) | Reference measures: `Total Reported Cases`, `Total Reported Deaths`, `Countries Covered`, `Average Smoothed Cases`. **Unverified DAX:** Formulas reside inside compressed `DataModel` binary. | Preserved; verification DAX formulas listed below. |
| **Page 1 (`Page 1`)** | Line Charts (`064d18be71e4c6933979`, `b97d07301d223538165d`) | Plot `Average of new_cases_smoothed` and `Average of new_deaths_smoothed` by `date` and `location`. | Preserved. |
| **Page 1 & Page 2** | Slicers | **Missing:** No `location` (Country) or `date` slicers existed on either page. | **Added:** `location` slicer (`Basic`) and `date` slicer (`Between`) on both pages. |
| **Page 1 & Page 2** | Data Limitations | **Missing:** No explanation of the `2024-08-04` cutoff, India's 8 trailing `NULL` rows, US missing daily `new_cases` after `2023-05-20`, or weekly reporting plateaus. | **Added:** `Data Limitations & Cutoff` textbox on both pages. |

## 3. Items Requiring Manual Verification in Power BI Desktop

1. **Open `powerbi/COVID_19_PULSE_Dashboard_enhanced.pbix` in Power BI Desktop** to confirm the added slicers and textboxes render cleanly without overlapping existing cards/charts (note: Page 1 header textbox `9572ff672617f24c3276` has height `442.86` in the original file).
2. **Verify the 4 KPI DAX Measures in `DataModel`** (could not be extracted from the compressed binary):
   - Confirm `Total Reported Cases` sums each country's latest cumulative total rather than summing `new_cases` (which drops 442 US days) or taking a single global `MAX` (which only shows the US total of 103.44M instead of the 5-country total of 215.04M):
     ```dax
     Total Reported Cases =
     SUMX(
         VALUES(covid_cleaned[location]),
         CALCULATE(
             MAX(covid_cleaned[total_cases]),
             covid_cleaned[date] <= DATE(2024, 8, 4)
         )
     )
     ```
   - Confirm `Total Reported Deaths` uses the same country-wise `MAX` pattern (expected 5-country total at `2024-08-04` cutoff: `2,763,611`):
     ```dax
     Total Reported Deaths =
     SUMX(
         VALUES(covid_cleaned[location]),
         CALCULATE(
             MAX(covid_cleaned[total_deaths]),
             covid_cleaned[date] <= DATE(2024, 8, 4)
         )
     )
     ```
   - Recommended additional measure for Reported Case Fatality Percentage:
     ```dax
     Reported CFR (%) =
     DIVIDE([Total Reported Deaths], [Total Reported Cases], 0)
     ```
3. **Export PDF / PNG screenshots** of both pages from Power BI Desktop into `reports/` once verified.
