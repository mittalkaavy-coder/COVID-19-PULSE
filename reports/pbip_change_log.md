# PBIP / PBIR / TMDL Change Log — COVID-19 PULSE

## 1. Backup & Preserved Artifacts
- **Complete PBIP Backup:** `backups/pbip_backup_20261214/` (`33` files copied prior to any edits)
- **Original PBIX Preserved:** `powerbi/COVID_19_PULSE_Dashboard.pbix` (untouched)
- **Previous Enhanced PBIX Preserved:** `powerbi/COVID_19_PULSE_Dashboard_enhanced.pbix` (untouched)
- **Preserved Schema Versions:**
  - `.pbip`: `pbipProperties/1.0.0` (`version: "1.0"`)
  - `.Report/definition.pbir`: `definitionProperties/2.0.0` (`version: "4.0"`)
  - `report.json`: `3.4.0` | `version.json`: `1.0.0` (`2.0.0`) | `pages.json`: `1.1.0` | `page.json`: `2.1.0` | `visual.json`: `2.15.0`
  - `.SemanticModel/definition.pbism`: `semanticModel/definitionProperties/1.0.0` (`version: "4.2"`)
  - `database.tmdl`: `compatibilityLevel: 1606`

## 2. Semantic Model (TMDL) Changes
1. **`powerbi/COVID_19_PULSE_Dashboard.SemanticModel/definition/tables/covid_cleaned.tmdl`:**
   - Updated `File.Contents(...)` path from `C:\Study_Material\Prjoect\COVID Data Analyist Project\covid_cleaned.csv` to `C:\Study_Material\Prjoect\COVID Data Analyist Project\data\processed\covid_cleaned.csv`.
   - Preserved all 15 columns, data types, formatting annotations, `Variation`, and all 4 DAX measures (`Total Reported Cases`, `Average Smoothed Cases`, `Total Reported Deaths`, `Countries Covered`).
2. **`powerbi/COVID_19_PULSE_Dashboard.SemanticModel/definition/tables/smoothed_case_peaks.tmdl` (New):**
   - Added `smoothed_case_peaks` table sourced from `C:\Study_Material\Prjoect\COVID Data Analyist Project\reports\analysis_outputs\smoothed_case_peaks.csv`.
3. **`powerbi/COVID_19_PULSE_Dashboard.SemanticModel/definition/model.tmdl`:**
   - Updated `PBI_QueryOrder` to `["covid_cleaned","smoothed_case_peaks"]` and added `ref table smoothed_case_peaks`.

## 3. Report (PBIR) Changes
- **Page 1 (`353b3f1bdba1e2be51db` — `Page 1`):**
  - Added page-level cutoff filter `date <= 2024-08-04T00:00:00` in `page.json`.
  - Removed confirmed empty unused textbox `d1bd5901bc32cfa38e7e`.
  - Resized header `9572ff672617f24c3276` (`height: 90`) to eliminate overlap, aligned 4 KPI cards (`a38b0618f7da7524e5a2`, `5b60f6a150d07421d022`, `5a93ac89b504b97f9c83`, `58f7224563020cd3a684`) in one row, balanced both trend charts (`064d18be71e4c6933979` title updated to `'COVID-19 Cases Trend by Country'` and `b97d07301d223538165d`).
  - Added Country slicer (`p1slicer000000000001`), Date Range slicer (`p1slicer000000000002`), and Data Limitations textbox (`p1note00000000000003`).
- **Page 2 (`342736bcb0a0f9dbe596` — `Country Comparison`):**
  - Added page-level cutoff filter `date <= 2024-08-04T00:00:00` in `page.json`.
  - **Fixed `8eeac221a3d41015b2f9` (`Cumulative Reported Deaths per Million`):** Updated Y-axis projection and `sortDefinition` from `total_cases_per_million` to `total_deaths_per_million` (`Function: 4` Max, Descending) and added axis titles.
  - Aligned `332d754cb2d2c34ac649` (`Cumulative Reported Cases per Million`) symmetrically alongside `8eeac221a3d41015b2f9` with axis titles.
  - Added `p2table0000000000001` (Country Comparison KPI Summary), `p2table0000000000002` (Country-Wise Peak Smoothed Cases & Deaths from `smoothed_case_peaks`), `p2slicer000000000001` (Country), `p2slicer000000000002` (Date Range), and `p2note00000000000003` (Data Scope & Limitations).

## 4. Validation & Pending Desktop Verification
- **Automated Checks Passed:** `26/26` JSON syntax & `$schema` checks, `100%` TMDL field-binding verification, `0` visual overlaps on `1920×1080` canvas, `2/2` CSV paths verified on disk, `6/6` `pytest` suite passed.
- **Pending Manual Check in Power BI Desktop `2.160.1233.0`:** Open `powerbi/COVID_19_PULSE_Dashboard.pbip`, click **Apply changes** if prompted for the updated M path and newly added `smoothed_case_peaks` query, visually inspect both pages/slicers/tables, and export via **File → Save As → `COVID_19_PULSE_Final.pbix`**.
