"""Reproducible cross-country COVID-19 analysis for COVID-19 PULSE.

Methodology & Data Scope:
- Source: Our World in Data (OWID) COVID-19 dataset (data/processed/covid_cleaned.csv).
- Countries: India, United States, Brazil, United Kingdom, South Africa.
- Common comparison cutoff: 2024-08-04.
  India has 8 extra rows (2024-08-05 to 2024-08-12) in which all epidemiological
  case/death columns are NaN; filtering <= 2024-08-04 aligns all five countries
  to their last common reporting date.
- Missing values and weekly-to-daily reporting artifacts (stepwise smoothed trends
  and missing US daily new_cases from 2023-05-21 onward) are preserved without
  zero-imputation.
- Reported Case Fatality Percentage (CFR %) is defined as:
    (cumulative total_deaths / cumulative total_cases) * 100
  evaluated at the common comparison cutoff (2024-08-04).
"""

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# ---------------- CONFIGURATION ----------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "covid_cleaned.csv"
OUTPUT_DIR = PROJECT_ROOT / "reports" / "analysis_outputs"
LIMITATIONS_FILE = PROJECT_ROOT / "reports" / "analysis_limitations.txt"

COMMON_CUTOFF_DATE = pd.Timestamp("2024-08-04")

COUNTRIES = [
    "India",
    "United States",
    "Brazil",
    "United Kingdom",
    "South Africa",
]

NUMERIC_COLUMNS = [
    "population",
    "new_cases",
    "total_cases",
    "new_cases_smoothed",
    "new_deaths",
    "total_deaths",
    "new_deaths_smoothed",
    "total_cases_per_million",
    "new_cases_per_million",
    "total_deaths_per_million",
    "new_deaths_per_million",
]

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
sns.set_theme(style="whitegrid")


def load_prepared_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Load cleaned CSV and return (full_df, cutoff_df) without imputing missing values."""
    df = pd.read_csv(INPUT_FILE, low_memory=False)
    df["date"] = pd.to_datetime(df["date"], errors="coerce")
    df = df[df["location"].isin(COUNTRIES)].copy()
    df = df.sort_values(["location", "date"]).reset_index(drop=True)

    for col in NUMERIC_COLUMNS:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors="coerce")

    cutoff_df = df[df["date"] <= COMMON_CUTOFF_DATE].copy()
    return df, cutoff_df


def build_country_summary(cutoff_df: pd.DataFrame) -> pd.DataFrame:
    """Build country-level KPI summary at the 2024-08-04 comparison cutoff."""
    rows = []
    for country in COUNTRIES:
        grp = cutoff_df[cutoff_df["location"] == country].sort_values("date")
        valid_cases = grp.dropna(subset=["total_cases"])
        latest = valid_cases.iloc[-1]

        total_cases = float(latest["total_cases"])
        total_deaths = float(latest["total_deaths"])
        cfr_pct = round((total_deaths / total_cases) * 100, 2) if total_cases > 0 else None

        rows.append(
            {
                "location": country,
                "iso_code": latest["iso_code"],
                "population": int(latest["population"]),
                "cutoff_date": COMMON_CUTOFF_DATE.strftime("%Y-%m-%d"),
                "latest_reported_date": latest["date"].strftime("%Y-%m-%d"),
                "total_cases": total_cases,
                "total_deaths": total_deaths,
                "cases_per_million": round(float(latest["total_cases_per_million"]), 2),
                "deaths_per_million": round(float(latest["total_deaths_per_million"]), 2),
                "case_fatality_pct": cfr_pct,
            }
        )

    return pd.DataFrame(rows).sort_values("total_cases", ascending=False).reset_index(drop=True)


def build_peak_summary(cutoff_df: pd.DataFrame) -> pd.DataFrame:
    """Identify peak 7-day smoothed case and death dates per country."""
    peaks = []
    for country in COUNTRIES:
        grp = cutoff_df[cutoff_df["location"] == country]
        case_valid = grp.dropna(subset=["new_cases_smoothed"])
        death_valid = grp.dropna(subset=["new_deaths_smoothed"])

        case_peak = case_valid.loc[case_valid["new_cases_smoothed"].idxmax()]
        death_peak = death_valid.loc[death_valid["new_deaths_smoothed"].idxmax()]

        peaks.append(
            {
                "country": country,
                "peak_date": case_peak["date"].strftime("%Y-%m-%d"),
                "peak_smoothed_cases": round(float(case_peak["new_cases_smoothed"]), 2),
                "peak_death_date": death_peak["date"].strftime("%Y-%m-%d"),
                "peak_smoothed_deaths": round(float(death_peak["new_deaths_smoothed"]), 2),
            }
        )
    return pd.DataFrame(peaks)


def generate_charts(cutoff_df: pd.DataFrame, summary: pd.DataFrame) -> None:
    """Generate publication-grade 300 DPI charts in reports/analysis_outputs."""
    # 1. India 7-day smoothed cases trend
    india = cutoff_df[cutoff_df["location"] == "India"]
    plt.figure(figsize=(12, 6))
    plt.plot(india["date"], india["new_cases_smoothed"], label="7-day smoothed cases")
    plt.title("COVID-19 Trend in India (Through 2024-08-04)")
    plt.xlabel("Date")
    plt.ylabel("Reported cases (7-day smoothed)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "india_covid_trend.png", dpi=300)
    plt.close()

    # 2. Cross-country smoothed cases comparison
    plt.figure(figsize=(13, 6))
    for country in COUNTRIES:
        cdf = cutoff_df[cutoff_df["location"] == country]
        plt.plot(cdf["date"], cdf["new_cases_smoothed"], label=country)
    plt.title("COVID-19 Trends: India vs Selected Countries (Through 2024-08-04)")
    plt.xlabel("Date")
    plt.ylabel("Reported cases (7-day smoothed)")
    plt.figtext(
        0.01,
        0.01,
        "Note: Weekly WHO reporting creates stepwise plateaus; US daily new_cases series ends 2023-05-20 (preserved as NaN afterward).",
        fontsize=8,
        color="#555555",
    )
    plt.legend()
    plt.tight_layout(rect=[0, 0.03, 1, 1])
    plt.savefig(OUTPUT_DIR / "country_comparison.png", dpi=300)
    plt.close()

    # 3. Cross-country smoothed deaths comparison
    plt.figure(figsize=(12, 6))
    for country in COUNTRIES:
        cdf = cutoff_df[cutoff_df["location"] == country]
        plt.plot(cdf["date"], cdf["new_deaths_smoothed"], label=country)
    plt.title("COVID-19 Death Trends by Country (Through 2024-08-04)")
    plt.xlabel("Date")
    plt.ylabel("Reported deaths (7-day smoothed)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "death_comparison.png", dpi=300)
    plt.close()

    # 4. Cumulative cases per million
    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=summary.sort_values("cases_per_million", ascending=False),
        x="location",
        y="cases_per_million",
        color="#4C72B0",
    )
    plt.title("Cumulative Reported Cases per Million (Cutoff: 2024-08-04)")
    plt.xlabel("Country")
    plt.ylabel("Cases per million")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "cases_per_million.png", dpi=300)
    plt.close()

    # 5. Cumulative deaths per million (Phase 4 addition)
    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=summary.sort_values("deaths_per_million", ascending=False),
        x="location",
        y="deaths_per_million",
        color="#C44E52",
    )
    plt.title("Cumulative Reported Deaths per Million (Cutoff: 2024-08-04)")
    plt.xlabel("Country")
    plt.ylabel("Deaths per million")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "deaths_per_million.png", dpi=300)
    plt.close()

    # 6. Reported Case Fatality Percentage (CFR %)
    plt.figure(figsize=(10, 6))
    sns.barplot(
        data=summary.sort_values("case_fatality_pct", ascending=False),
        x="location",
        y="case_fatality_pct",
        color="#DD8452",
    )
    plt.title("Reported Case Fatality Percentage (Cutoff: 2024-08-04)")
    plt.xlabel("Country")
    plt.ylabel("CFR (%) = Total Deaths / Total Cases * 100")
    plt.xticks(rotation=20)
    plt.tight_layout()
    plt.savefig(OUTPUT_DIR / "case_fatality_pct.png", dpi=300)
    plt.close()


def write_limitations_note(full_df: pd.DataFrame, cutoff_df: pd.DataFrame) -> None:
    """Document dataset cutoff, India's 8 trailing rows, and reporting limitations."""
    india_extra = full_df[
        (full_df["location"] == "India") & (full_df["date"] > COMMON_CUTOFF_DATE)
    ]
    us_missing_new_cases = cutoff_df[
        (cutoff_df["location"] == "United States") & (cutoff_df["new_cases"].isna())
    ]

    lines = [
        "COVID-19 PULSE — ANALYSIS METHODOLOGY & DATA LIMITATIONS",
        "=" * 64,
        f"Common cross-country comparison cutoff: {COMMON_CUTOFF_DATE.strftime('%Y-%m-%d')}",
        f"Total records in cleaned dataset: {len(full_df)}",
        f"Records within common cutoff (<= 2024-08-04): {len(cutoff_df)}",
        "",
        "1. INDIA'S ADDITIONAL EIGHT DAYS (2024-08-05 to 2024-08-12)",
        "-" * 64,
        f"India row count after 2024-08-04: {len(india_extra)}",
        f"Non-null total_cases in those 8 rows: {india_extra['total_cases'].notna().sum()}",
        f"Non-null total_deaths in those 8 rows: {india_extra['total_deaths'].notna().sum()}",
        "Explanation: India's series in OWID extends to 2024-08-12, but all 8 trailing",
        "dates contain NaN across case and death columns. Using 2024-08-04 as the",
        "comparison cutoff aligns all 5 countries on their last common reporting date.",
        "",
        "2. UNITED STATES MISSING DAILY NEW_CASES",
        "-" * 64,
        f"US rows missing new_cases (<= 2024-08-04): {len(us_missing_new_cases)}",
        f"Missing range: {us_missing_new_cases['date'].min().strftime('%Y-%m-%d')} to "
        f"{us_missing_new_cases['date'].max().strftime('%Y-%m-%d')}",
        "Explanation: Cumulative total_cases and total_deaths remain populated for the US",
        "through 2024-08-04, while daily new_cases became NaN starting 2023-05-21.",
        "Therefore, cumulative KPIs must use MAX(total_cases) rather than SUM(new_cases).",
        "",
        "3. WEEKLY-TO-DAILY REPORTING ARTIFACTS",
        "-" * 64,
        "OWID/WHO transitioned many countries from daily to weekly batch reporting.",
        "Weekly totals distributed across 7-day windows produce flat/stair-step lines",
        "in smoothed time-series charts rather than smooth organic daily curves.",
        "",
        "4. CASE FATALITY PERCENTAGE (CFR) DEFINITION",
        "-" * 64,
        "CFR (%) = (Cumulative Total Deaths / Cumulative Total Cases) * 100",
        "Evaluated at cutoff 2024-08-04. Reflects reported (confirmed) cases only;",
        "cross-country differences are influenced by testing rates and case ascertainment.",
    ]
    LIMITATIONS_FILE.write_text("\n".join(lines), encoding="utf-8")


def main() -> None:
    print("Reading cleaned COVID dataset...")
    full_df, cutoff_df = load_prepared_data()
    print(f"Full records: {len(full_df)} | Cutoff records (<= 2024-08-04): {len(cutoff_df)}")

    summary = build_country_summary(cutoff_df)
    summary.to_csv(OUTPUT_DIR / "country_summary.csv", index=False)

    peaks = build_peak_summary(cutoff_df)
    peaks.to_csv(OUTPUT_DIR / "smoothed_case_peaks.csv", index=False)

    generate_charts(cutoff_df, summary)
    write_limitations_note(full_df, cutoff_df)

    print("\nCOUNTRY SUMMARY (Cutoff: 2024-08-04)")
    print(summary.to_string(index=False))
    print("\nSMOOTHED CASE & DEATH PEAKS")
    print(peaks.to_string(index=False))
    print(f"\nOutputs saved in: {OUTPUT_DIR}")


if __name__ == "__main__":
    main()
