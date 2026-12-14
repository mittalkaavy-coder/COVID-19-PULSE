
import pandas as pd
from pathlib import Path

# Project files
PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "data" / "raw" / "owid-covid-data.csv"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "covid_selected_countries.csv"
REPORT_FILE = PROJECT_ROOT / "reports" / "dataset_inspection.txt"

countries = [
    "India",
    "United States",
    "Brazil",
    "United Kingdom",
    "South Africa"
]

columns = [
    "iso_code", "continent", "location", "date",
    "total_cases", "new_cases", "new_cases_smoothed",
    "total_deaths", "new_deaths", "new_deaths_smoothed",
    "population", "total_cases_per_million",
    "new_cases_per_million", "total_deaths_per_million",
    "new_deaths_per_million"
]

print("Reading original dataset...")

# Read available columns only
available_columns = pd.read_csv(INPUT_FILE, nrows=0).columns.tolist()
selected_columns = [c for c in columns if c in available_columns]

df = pd.read_csv(
    INPUT_FILE,
    usecols=selected_columns,
    low_memory=False
)

print("Original dataset loaded!")
print("Total rows:", len(df))
print("Total columns:", len(df.columns))

# Convert date
df["date"] = pd.to_datetime(df["date"], errors="coerce")

# Filter selected countries
filtered = df[df["location"].isin(countries)].copy()
filtered = filtered.sort_values(["location", "date"])

# Save filtered data without deleting corrections or missing records
filtered.to_csv(OUTPUT_FILE, index=False)

# Build inspection report
lines = []

lines.append("COVID-19 DATASET INSPECTION REPORT")
lines.append("=" * 50)

lines.append(f"Original rows: {len(df)}")
lines.append(f"Filtered rows: {len(filtered)}")
lines.append(f"Columns: {list(filtered.columns)}")

lines.append("\nDATE COVERAGE")
lines.append("-" * 50)
lines.append(f"Start date: {filtered['date'].min()}")
lines.append(f"End date: {filtered['date'].max()}")

lines.append("\nCOUNTRY-WISE RECORDS")
lines.append("-" * 50)

for country in countries:
    country_df = filtered[filtered["location"] == country]

    if country_df.empty:
        lines.append(f"{country}: NO RECORDS FOUND")
        continue

    lines.append(
        f"{country}: {len(country_df)} rows | "
        f"{country_df['date'].min().date()} to "
        f"{country_df['date'].max().date()}"
    )

lines.append("\nMISSING VALUES")
lines.append("-" * 50)

for column in filtered.columns:
    missing = filtered[column].isna().sum()
    percentage = missing / len(filtered) * 100
    lines.append(
        f"{column}: {missing} ({percentage:.2f}%)"
    )

lines.append("\nDUPLICATE COUNTRY-DATE RECORDS")
lines.append("-" * 50)

duplicates = filtered.duplicated(
    subset=["iso_code", "date"]
).sum()

lines.append(f"Duplicate country-date records: {duplicates}")

lines.append("\nNEGATIVE DAILY REPORTING VALUES")
lines.append("-" * 50)

for column in ["new_cases", "new_deaths"]:
    if column in filtered.columns:
        count = (filtered[column] < 0).sum()
        lines.append(f"{column}: {count}")

lines.append("\nMISSING CALENDAR DAYS")
lines.append("-" * 50)

for country in countries:
    country_df = filtered[filtered["location"] == country]

    if country_df.empty:
        continue

    actual_days = country_df["date"].nunique()
    expected_days = (
        country_df["date"].max() -
        country_df["date"].min()
    ).days + 1

    missing_days = expected_days - actual_days

    lines.append(
        f"{country}: {missing_days} missing dates "
        f"out of {expected_days} expected dates"
    )

lines.append("\nIMPORTANT")
lines.append("-" * 50)
lines.append(
    "Negative values and missing observations have been "
    "preserved. No corrections or imputations were applied."
)

# Save report
report = "\n".join(lines)
REPORT_FILE.write_text(report, encoding="utf-8")

print("\n".join(lines))

print("\nFiles created successfully:")
print(OUTPUT_FILE)
print(REPORT_FILE)
