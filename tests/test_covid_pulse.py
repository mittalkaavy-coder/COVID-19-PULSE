"""Automated data quality, schema, security, and reconciliation tests for COVID-19 PULSE."""

from pathlib import Path
import re
import sqlite3

import pandas as pd
import pytest

PROJECT_ROOT = Path(__file__).resolve().parent.parent
CLEAN_CSV = PROJECT_ROOT / "data" / "processed" / "covid_cleaned.csv"
SUMMARY_CSV = PROJECT_ROOT / "reports" / "analysis_outputs" / "country_summary.csv"
PEAKS_CSV = PROJECT_ROOT / "reports" / "analysis_outputs" / "smoothed_case_peaks.csv"
SRC_DIR = PROJECT_ROOT / "src"

EXPECTED_COUNTRIES = {
    "IND": "India",
    "USA": "United States",
    "BRA": "Brazil",
    "GBR": "United Kingdom",
    "ZAF": "South Africa",
}
CUTOFF_DATE = pd.Timestamp("2024-08-04")


@pytest.fixture(scope="module")
def cleaned_df() -> pd.DataFrame:
    df = pd.read_csv(CLEAN_CSV, low_memory=False)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    return df


def test_no_duplicate_country_date_keys(cleaned_df: pd.DataFrame) -> None:
    assert cleaned_df.duplicated(subset=["iso_code", "date"]).sum() == 0
    assert cleaned_df.duplicated(subset=["location", "date"]).sum() == 0


def test_required_fields_present_and_missingness_preserved(cleaned_df: pd.DataFrame) -> None:
    required_non_null = ["iso_code", "continent", "location", "date", "population"]
    for col in required_non_null:
        assert cleaned_df[col].isna().sum() == 0, f"Unexpected NULLs in {col}"

    # Verify missing values were preserved rather than zero-imputed
    us_missing = cleaned_df[
        (cleaned_df["location"] == "United States") & (cleaned_df["date"] <= CUTOFF_DATE)
    ]["new_cases"].isna().sum()
    assert us_missing == 442

    india_trailing = cleaned_df[
        (cleaned_df["location"] == "India") & (cleaned_df["date"] > CUTOFF_DATE)
    ]
    assert len(india_trailing) == 8
    assert india_trailing["total_cases"].isna().all()


def test_valid_numeric_ranges_and_monotonic_cumulatives(cleaned_df: pd.DataFrame) -> None:
    assert (cleaned_df["population"] > 0).all()

    for col in ("total_cases", "total_deaths", "new_cases", "new_deaths",
                "total_cases_per_million", "total_deaths_per_million"):
        valid = cleaned_df[col].dropna()
        assert (valid >= 0).all(), f"Negative value found in {col}"

    for _, grp in cleaned_df.sort_values("date").groupby("location"):
        for cum_col in ("total_cases", "total_deaths"):
            diffs = grp[cum_col].dropna().diff().dropna()
            assert (diffs >= 0).all(), f"Cumulative decrease detected in {cum_col}"


def test_dimension_matching_and_integrity(cleaned_df: pd.DataFrame) -> None:
    country_map = (
        cleaned_df[["iso_code", "location", "population"]]
        .drop_duplicates()
    )
    assert len(country_map) == 5
    observed = dict(zip(country_map["iso_code"], country_map["location"]))
    assert observed == EXPECTED_COUNTRIES

    # Each iso_code maps to exactly one population value
    assert cleaned_df.groupby("iso_code")["population"].nunique().max() == 1


def test_python_sql_star_schema_reconciliation(cleaned_df: pd.DataFrame) -> None:
    """Reconcile reports/analysis_outputs/country_summary.csv against a relational SQL star-schema mirror."""
    conn = sqlite3.connect(":memory:")
    conn.execute(
        "CREATE TABLE DIM_COUNTRY (COUNTRY_KEY INTEGER PRIMARY KEY AUTOINCREMENT, "
        "ISO_CODE TEXT UNIQUE, COUNTRY_NAME TEXT, CONTINENT TEXT, POPULATION INTEGER)"
    )
    conn.execute(
        "CREATE TABLE DIM_DATE (DATE_KEY INTEGER PRIMARY KEY, FULL_DATE TEXT UNIQUE, "
        "YEAR_NUMBER INTEGER)"
    )
    conn.execute(
        "CREATE TABLE FACT_COVID_DAILY (DATE_KEY INTEGER, COUNTRY_KEY INTEGER, "
        "TOTAL_CASES REAL, TOTAL_DEATHS REAL, TOTAL_CASES_PER_MILLION REAL, "
        "TOTAL_DEATHS_PER_MILLION REAL, PRIMARY KEY (DATE_KEY, COUNTRY_KEY))"
    )

    countries = cleaned_df[["iso_code", "location", "continent", "population"]].drop_duplicates("iso_code")
    conn.executemany(
        "INSERT INTO DIM_COUNTRY (ISO_CODE, COUNTRY_NAME, CONTINENT, POPULATION) VALUES (?,?,?,?)",
        countries.itertuples(index=False, name=None),
    )
    ck = dict(conn.execute("SELECT ISO_CODE, COUNTRY_KEY FROM DIM_COUNTRY").fetchall())

    dates = sorted(cleaned_df["date"].dropna().unique())
    conn.executemany(
        "INSERT INTO DIM_DATE VALUES (?,?,?)",
        [(int(pd.Timestamp(d).strftime("%Y%m%d")), pd.Timestamp(d).strftime("%Y-%m-%d"), pd.Timestamp(d).year) for d in dates],
    )

    fact_rows = [
        (
            int(pd.Timestamp(r.date).strftime("%Y%m%d")),
            ck[r.iso_code],
            None if pd.isna(r.total_cases) else float(r.total_cases),
            None if pd.isna(r.total_deaths) else float(r.total_deaths),
            None if pd.isna(r.total_cases_per_million) else float(r.total_cases_per_million),
            None if pd.isna(r.total_deaths_per_million) else float(r.total_deaths_per_million),
        )
        for r in cleaned_df.itertuples(index=False)
    ]
    conn.executemany("INSERT INTO FACT_COVID_DAILY VALUES (?,?,?,?,?,?)", fact_rows)

    sql_rows = conn.execute(
        """
        SELECT
            c.COUNTRY_NAME,
            MAX(f.TOTAL_CASES) AS total_cases,
            MAX(f.TOTAL_DEATHS) AS total_deaths,
            ROUND(MAX(f.TOTAL_CASES_PER_MILLION), 2) AS cases_per_million,
            ROUND(MAX(f.TOTAL_DEATHS_PER_MILLION), 2) AS deaths_per_million,
            ROUND((MAX(f.TOTAL_DEATHS) / NULLIF(MAX(f.TOTAL_CASES), 0)) * 100, 2) AS cfr_pct
        FROM FACT_COVID_DAILY f
        JOIN DIM_COUNTRY c ON f.COUNTRY_KEY = c.COUNTRY_KEY
        JOIN DIM_DATE d ON f.DATE_KEY = d.DATE_KEY
        WHERE d.FULL_DATE <= '2024-08-04'
          AND f.TOTAL_CASES IS NOT NULL
        GROUP BY c.COUNTRY_NAME
        """
    ).fetchall()
    sql_df = pd.DataFrame(
        sql_rows,
        columns=["location", "total_cases", "total_deaths", "cases_per_million", "deaths_per_million", "cfr_pct"],
    ).set_index("location")

    py_df = pd.read_csv(SUMMARY_CSV).set_index("location")
    assert set(py_df.index) == set(sql_df.index)

    for country in py_df.index:
        assert py_df.loc[country, "total_cases"] == pytest.approx(sql_df.loc[country, "total_cases"])
        assert py_df.loc[country, "total_deaths"] == pytest.approx(sql_df.loc[country, "total_deaths"])
        assert py_df.loc[country, "cases_per_million"] == pytest.approx(sql_df.loc[country, "cases_per_million"])
        assert py_df.loc[country, "deaths_per_million"] == pytest.approx(sql_df.loc[country, "deaths_per_million"])
        assert py_df.loc[country, "case_fatality_pct"] == pytest.approx(sql_df.loc[country, "cfr_pct"])


def test_no_hardcoded_oracle_credentials_in_src() -> None:
    for py_file in SRC_DIR.glob("*.py"):
        content = py_file.read_text(encoding="utf-8")
        assert "tcps://db.freesql.com" not in content, f"Hardcoded DSN in {py_file.name}"
        assert not re.search(r'USERNAME\s*=\s*["\']', content), f"Hardcoded username in {py_file.name}"
