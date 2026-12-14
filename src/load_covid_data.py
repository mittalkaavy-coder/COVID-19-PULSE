
import os
from pathlib import Path

import oracledb
import pandas as pd

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    pass

# ---------------- CONFIGURATION ----------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CSV_FILE = PROJECT_ROOT / "data" / "processed" / "covid_cleaned.csv"
BATCH_SIZE = 1000

USERNAME = os.environ.get("ORACLE_USER")
PASSWORD = os.environ.get("ORACLE_PASSWORD")
DSN = os.environ.get("ORACLE_DSN")

missing_env = [
    name
    for name, value in (
        ("ORACLE_USER", USERNAME),
        ("ORACLE_PASSWORD", PASSWORD),
        ("ORACLE_DSN", DSN),
    )
    if not value
]
if missing_env:
    raise ValueError(
        f"Missing required Oracle environment variables: {', '.join(missing_env)}"
    )

# ---------------- READ DATA ----------------

print("Reading cleaned COVID dataset...")

df = pd.read_csv(CSV_FILE)
df["date"] = pd.to_datetime(df["date"], errors="coerce")
df = df.dropna(subset=["date", "iso_code", "location"])
df = df.sort_values(["location", "date"])

numeric_columns = [
    "total_cases",
    "new_cases",
    "new_cases_smoothed",
    "total_deaths",
    "new_deaths",
    "new_deaths_smoothed",
    "total_cases_per_million",
    "new_cases_per_million",
    "total_deaths_per_million",
    "new_deaths_per_million",
    "population"
]

for col in numeric_columns:
    df[col] = pd.to_numeric(df[col], errors="coerce")

df = df.where(pd.notna(df), None)

print("Records loaded from CSV:", len(df))

# ---------------- ORACLE CONNECTION ----------------

connection = None

try:
    print("\nConnecting to Oracle FreeSQL...")

    connection = oracledb.connect(
        user=USERNAME,
        password=PASSWORD,
        dsn=DSN
    )

    cursor = connection.cursor()
    print("Oracle connection successful!")

    # Check tables before loading
    tables = [
        "DIM_COUNTRY",
        "DIM_DATE",
        "FACT_COVID_DAILY"
    ]

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]

        if count > 0:
            raise RuntimeError(
                f"{table} already contains {count} rows. "
                "Loading stopped to prevent duplicate data."
            )

    # ---------------- DIM_COUNTRY ----------------

    print("\nLoading DIM_COUNTRY...")

    country_df = (
        df[["iso_code", "location", "continent", "population"]]
        .drop_duplicates(subset=["iso_code"])
    )

    country_rows = [
        (
            row.iso_code,
            row.location,
            row.continent,
            int(row.population) if pd.notna(row.population) else None
        )
        for row in country_df.itertuples(index=False)
    ]

    cursor.executemany("""
        INSERT INTO DIM_COUNTRY
        (ISO_CODE, COUNTRY_NAME, CONTINENT, POPULATION)
        VALUES (:1, :2, :3, :4)
    """, country_rows)

    # Retrieve generated country keys
    cursor.execute("""
        SELECT COUNTRY_KEY, ISO_CODE
        FROM DIM_COUNTRY
    """)

    country_keys = {
        iso_code: country_key
        for country_key, iso_code in cursor.fetchall()
    }

    print("Countries inserted:", len(country_rows))

    # ---------------- DIM_DATE ----------------

    print("\nLoading DIM_DATE...")

    date_values = sorted(df["date"].dropna().unique())

    date_rows = []

    for date_value in date_values:
        date_value = pd.Timestamp(date_value)

        date_rows.append((
            int(date_value.strftime("%Y%m%d")),
            date_value.to_pydatetime(),
            date_value.day,
            date_value.month,
            date_value.strftime("%B"),
            date_value.quarter,
            date_value.year
        ))

    cursor.executemany("""
        INSERT INTO DIM_DATE
        (DATE_KEY, FULL_DATE, DAY_NUMBER, MONTH_NUMBER,
         MONTH_NAME, QUARTER_NUMBER, YEAR_NUMBER)
        VALUES (:1, :2, :3, :4, :5, :6, :7)
    """, date_rows)

    print("Dates inserted:", len(date_rows))

    # ---------------- FACT_COVID_DAILY ----------------

    print("\nLoading FACT_COVID_DAILY...")

    fact_columns = [
        "total_cases",
        "new_cases",
        "new_cases_smoothed",
        "total_deaths",
        "new_deaths",
        "new_deaths_smoothed",
        "total_cases_per_million",
        "new_cases_per_million",
        "total_deaths_per_million",
        "new_deaths_per_million"
    ]

    fact_rows = []

    for row in df.itertuples(index=False):
        date_value = pd.Timestamp(row.date)
        date_key = int(date_value.strftime("%Y%m%d"))
        country_key = country_keys[row.iso_code]

        values = []

        for column in fact_columns:
            value = getattr(row, column)
            values.append(
                float(value) if pd.notna(value) else None
            )

        fact_rows.append((date_key, country_key, *values))

    insert_sql = """
        INSERT INTO FACT_COVID_DAILY
        (
            DATE_KEY, COUNTRY_KEY,
            TOTAL_CASES, NEW_CASES, NEW_CASES_SMOOTHED,
            TOTAL_DEATHS, NEW_DEATHS, NEW_DEATHS_SMOOTHED,
            TOTAL_CASES_PER_MILLION, NEW_CASES_PER_MILLION,
            TOTAL_DEATHS_PER_MILLION, NEW_DEATHS_PER_MILLION
        )
        VALUES
        (
            :1, :2, :3, :4, :5, :6,
            :7, :8, :9, :10, :11, :12
        )
    """

    for start in range(0, len(fact_rows), BATCH_SIZE):
        batch = fact_rows[start:start + BATCH_SIZE]
        cursor.executemany(insert_sql, batch)
        print(
            f"Inserted {min(start + BATCH_SIZE, len(fact_rows))}"
            f"/{len(fact_rows)} fact records"
        )

    connection.commit()

    # ---------------- VALIDATION ----------------

    print("\nVerifying Oracle table counts...")

    for table in tables:
        cursor.execute(f"SELECT COUNT(*) FROM {table}")
        count = cursor.fetchone()[0]
        print(f"{table}: {count} records")

    print("\nCOVID dataset loading completed successfully!")

except Exception as error:
    if connection:
        connection.rollback()

    print("\nDATA LOADING FAILED!")
    print(error)

finally:
    if connection:
        connection.close()
        print("\nOracle connection closed.")
