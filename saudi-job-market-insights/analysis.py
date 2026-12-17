"""Saudi Job Market Insights — reproducible analysis.

Input : data/processed_dataset.csv  (Jadarat dataset from Kaggle, see data/README.md)
Output: summary tables in outputs/ and charts in outputs/charts/

Run:  python analysis.py
"""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "processed_dataset.csv"
OUT = ROOT / "outputs"
CHARTS = OUT / "charts"

# City labels in the raw file are upper-case and sometimes truncated.
CITY_LABELS = {
    "AR RIYADH": "Riyadh",
    "JEDDAH": "Jeddah",
    "AD DAMMAM": "Dammam",
    "MAKKAH AL MUKARRAMAH": "Makkah",
    "AL KHOBAR": "Khobar",
    "AL MADINAH AL MUNAWARAH": "Madinah",
}


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA, parse_dates=["job_date"])
    before = len(df)
    df = df.drop_duplicates().copy()  # exact duplicate postings
    print(f"Rows: {before} raw -> {len(df)} after removing {before - len(df)} exact duplicates")
    df.columns = [c.strip().lower() for c in df.columns]
    df["city_clean"] = df["city"].str.strip().replace(CITY_LABELS)
    return df


def summarise(df: pd.DataFrame, by: str) -> pd.DataFrame:
    out = (
        df.groupby(by)
        .agg(
            postings=("salary", "size"),
            open_positions=("positions", "sum"),
            median_salary_sar=("salary", "median"),
            mean_salary_sar=("salary", "mean"),
        )
        .assign(share_of_postings_pct=lambda d: (d["postings"] / len(df) * 100).round(1))
        .sort_values("postings", ascending=False)
    )
    return out.round({"mean_salary_sar": 0})


def barh(series: pd.Series, title: str, xlabel: str, filename: str) -> None:
    fig, ax = plt.subplots(figsize=(8, 4.5))
    series.sort_values().plot(kind="barh", ax=ax, color="#0f766e")
    ax.set_title(title, loc="left", fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel("")
    for label in ax.get_yticklabels():
        label.set_fontsize(9)
    fig.tight_layout()
    fig.savefig(CHARTS / filename, dpi=200)
    plt.close(fig)


def main() -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    df = load()
    print(f"Period: {df['job_date'].min().date()} to {df['job_date'].max().date()}")
    print(f"Postings: {len(df)} | Open positions: {df['positions'].sum()}")

    tables = {
        "by_region": summarise(df, "region"),
        "by_city": summarise(df, "city_clean"),
        "by_sector": summarise(df, "eco_activity"),
        "by_job_title": summarise(df, "job_title"),
        "by_experience": summarise(df, "exper").sort_index(),
    }
    for name, table in tables.items():
        table.to_csv(OUT / f"{name}.csv")
        print(f"\n{name}\n{table.head(10).to_string()}")

    barh(tables["by_city"].head(6)["postings"], "Job postings by city", "Postings", "postings_by_city.png")
    barh(
        tables["by_sector"].sort_values("median_salary_sar", ascending=False).head(8)["median_salary_sar"],
        "Median advertised salary by sector (SAR)",
        "Median salary (SAR / month)",
        "median_salary_by_sector.png",
    )
    barh(
        tables["by_experience"]["median_salary_sar"],
        "Median advertised salary by required experience",
        "Median salary (SAR / month)",
        "median_salary_by_experience.png",
    )
    print(f"\nSaved tables to {OUT} and charts to {CHARTS}")


if __name__ == "__main__":
    main()
