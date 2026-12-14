
import pandas as pd
from pathlib import Path

# --------------------------------
# 1. FILE PATHS
# --------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "covid_selected_countries.csv"
CLEAN_FILE = PROJECT_ROOT / "data" / "processed" / "covid_cleaned.csv"
QUALITY_FILE = PROJECT_ROOT / "reports" / "data_quality_report.txt"
COUNTRY_FILE = PROJECT_ROOT / "data" / "processed" / "country_quality_summary.csv"
DUPLICATE_FILE = PROJECT_ROOT / "data" / "processed" / "duplicate_records.csv"

print("Starting data quality assessment...")

# --------------------------------
# 2. LOAD DATA
# --------------------------------

df = pd.read_csv(INPUT_FILE, low_memory=False)

df["date"] = pd.to_datetime(df["date"], errors="coerce")

numeric_columns = [
    "total_cases",
    "new_cases",
    "new_cases_smoothed",
    "total_deaths",
    "new_deaths",
    "new_deaths_smoothed",
    "population",
    "total_cases_per_million",
    "new_cases_per_million",
    "total_deaths_per_million",
    "new_deaths_per_million"
]

for col in numeric_columns:
    if col in df.columns:
        df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.sort_values(["location", "date"]).reset_index(drop=True)

# --------------------------------
# 3. OVERALL QUALITY CHECKS
# --------------------------------

report = []

report.append("COVID-19 DATA QUALITY ASSESSMENT")
report.append("=" * 60)

report.append(f"Total records: {len(df)}")
report.append(f"Total columns: {len(df.columns)}")
report.append(f"Countries: {df['location'].nunique()}")
report.append(f"Start date: {df['date'].min()}")
report.append(f"End date: {df['date'].max()}")

# Missing values
report.append("\n1. MISSING VALUE ANALYSIS")
report.append("-" * 60)

missing = df.isnull().sum()

for col, count in missing.items():
    percentage = count / len(df) * 100
    report.append(
        f"{col}: {count} missing ({percentage:.2f}%)"
    )

# Duplicate records
report.append("\n2. DUPLICATE RECORD ANALYSIS")
report.append("-" * 60)

duplicate_count = df.duplicated(
    subset=["iso_code", "date"]
).sum()

report.append(
    f"Duplicate country-date records: {duplicate_count}"
)

duplicates = df[
    df.duplicated(
        subset=["iso_code", "date"],
        keep=False
    )
]

duplicates.to_csv(DUPLICATE_FILE, index=False)

# Negative values
report.append("\n3. NEGATIVE VALUE ANALYSIS")
report.append("-" * 60)

for col in ["new_cases", "new_deaths"]:
    if col in df.columns:
        count = (df[col] < 0).sum()
        report.append(f"{col}: {count} negative values")

# Cumulative decreases
report.append("\n4. CUMULATIVE TREND CHECK")
report.append("-" * 60)

for col in ["total_cases", "total_deaths"]:
    if col in df.columns:
        decreases = 0

        for country, group in df.groupby("location"):
            values = group[col].dropna()
            decreases += (values.diff() < 0).sum()

        report.append(
            f"{col}: {decreases} decreases between "
            "consecutive available observations"
        )

# Population checks
report.append("\n5. POPULATION VALIDATION")
report.append("-" * 60)

if "population" in df.columns:
    report.append(
        f"Missing population values: {df['population'].isna().sum()}"
    )
    report.append(
        f"Zero or negative population values: "
        f"{(df['population'] <= 0).sum()}"
    )

# --------------------------------
# 4. COUNTRY-WISE QUALITY CHECKS
# --------------------------------

country_summary = []

report.append("\n6. COUNTRY-WISE ANALYSIS")
report.append("-" * 60)

for country, group in df.groupby("location"):

    group = group.sort_values("date")

    start = group["date"].min()
    end = group["date"].max()

    expected_days = (end - start).days + 1
    actual_days = group["date"].nunique()

    missing_dates = expected_days - actual_days

    row = {
        "country": country,
        "total_records": len(group),
        "start_date": start,
        "end_date": end,
        "missing_calendar_dates": missing_dates
    }

    for col in numeric_columns:
        if col in group.columns:
            row[f"{col}_missing"] = group[col].isna().sum()

    country_summary.append(row)

    report.append(f"\nCountry: {country}")
    report.append(f"Records: {len(group)}")
    report.append(f"Date range: {start} to {end}")
    report.append(f"Missing calendar dates: {missing_dates}")

country_df = pd.DataFrame(country_summary)
country_df.to_csv(COUNTRY_FILE, index=False)

# --------------------------------
# 5. DATA CLEANING
# --------------------------------

# Do not replace missing values with zero.
# Do not delete negative reporting corrections.
# Do not remove records unless a justified rule exists.

cleaned_df = df.copy()

# Save cleaned dataset
cleaned_df.to_csv(CLEAN_FILE, index=False)

# --------------------------------
# 6. SAVE QUALITY REPORT
# --------------------------------

report.append("\n7. CLEANING DECISIONS")
report.append("-" * 60)

report.append("Date values converted to datetime.")
report.append("Numeric columns converted to numeric types.")
report.append("Records sorted by country and date.")
report.append("Missing values preserved.")
report.append("Negative reporting values preserved.")
report.append("No records arbitrarily deleted.")
report.append("Original raw dataset remains unchanged.")

report_text = "\n".join(report)

QUALITY_FILE.write_text(report_text, encoding="utf-8")

print("\n" + report_text)

print("\nFILES GENERATED SUCCESSFULLY:")
print(CLEAN_FILE.name)
print(QUALITY_FILE.name)
print(COUNTRY_FILE.name)
print(DUPLICATE_FILE.name)
