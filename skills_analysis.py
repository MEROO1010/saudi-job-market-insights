"""Skills layer: which skills do Saudi AI & data employers actually ask for?

Input : data/dataset_linkedin-jobs.csv (Kaggle, see data/README.md)
Output: outputs/skills.csv, outputs/skill_pairs.csv,
        outputs/charts/top_skills.png

Method: dictionary-based extraction with word-boundary regexes over the job
description text. A skill counts once per posting, however often it is named.
Exact duplicate descriptions are removed first — in the raw file 647 rows
contain only 298 unique descriptions, so skipping this step would badly
distort every percentage.

Run:  python skills_analysis.py
"""
import itertools
import re
import warnings
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

warnings.filterwarnings("ignore", message="This pattern is interpreted as a regular expression")

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data" / "dataset_linkedin-jobs.csv"
OUT = ROOT / "outputs"
CHARTS = OUT / "charts"

# skill -> (category, regex). Patterns use word boundaries to avoid
# false hits such as "java" inside "javascript".
SKILLS = {
    "Python": ("Programming", r"\bpython\b"),
    "SQL": ("Programming", r"\bsql\b"),
    "Java": ("Programming", r"\bjava\b(?!script)"),
    "JavaScript": ("Programming", r"\bjavascript\b"),
    "Scala": ("Programming", r"\bscala\b"),
    "MATLAB": ("Programming", r"\bmatlab\b"),
    "Excel": ("BI & Reporting", r"\bexcel\b"),
    "Power BI": ("BI & Reporting", r"\bpower\s*bi\b"),
    "Tableau": ("BI & Reporting", r"\btableau\b"),
    "Looker": ("BI & Reporting", r"\blooker\b"),
    "Business Intelligence": ("BI & Reporting", r"\b(?:business intelligence|bi)\b"),
    "Dashboards": ("BI & Reporting", r"\bdashboards?\b"),
    "Data Visualization": ("BI & Reporting", r"\bdata visuali[sz]ation\b"),
    "Machine Learning": ("AI / ML", r"\bmachine learning\b"),
    "Deep Learning": ("AI / ML", r"\bdeep learning\b"),
    "NLP": ("AI / ML", r"\b(?:nlp|natural language processing)\b"),
    "Computer Vision": ("AI / ML", r"\bcomputer vision\b"),
    "Generative AI": ("AI / ML", r"\b(?:generative ai|genai|gen ai)\b"),
    "LLMs": ("AI / ML", r"\b(?:llms?|large language models?)\b"),
    "TensorFlow": ("AI / ML", r"\btensorflow\b"),
    "PyTorch": ("AI / ML", r"\bpytorch\b"),
    "scikit-learn": ("AI / ML", r"\b(?:scikit[- ]learn|sklearn)\b"),
    "MLOps": ("AI / ML", r"\bmlops\b"),
    "AWS": ("Cloud & Data Engineering", r"\b(?:aws|amazon web services)\b"),
    "Azure": ("Cloud & Data Engineering", r"\bazure\b"),
    "GCP": ("Cloud & Data Engineering", r"\b(?:gcp|google cloud)\b"),
    "Spark": ("Cloud & Data Engineering", r"\b(?:apache spark|spark)\b"),
    "Kafka": ("Cloud & Data Engineering", r"\bkafka\b"),
    "Airflow": ("Cloud & Data Engineering", r"\bairflow\b"),
    "dbt": ("Cloud & Data Engineering", r"\bdbt\b"),
    "Snowflake": ("Cloud & Data Engineering", r"\bsnowflake\b"),
    "ETL": ("Cloud & Data Engineering", r"\betl\b"),
    "Docker": ("Cloud & Data Engineering", r"\bdocker\b"),
    "Kubernetes": ("Cloud & Data Engineering", r"\b(?:kubernetes|k8s)\b"),
    "Git": ("Cloud & Data Engineering", r"\bgit\b"),
    "APIs": ("Cloud & Data Engineering", r"\bapis?\b"),
    "Statistics": ("Analysis", r"\bstatistic"),
    "Forecasting": ("Analysis", r"\bforecast"),
    "Data Analysis": ("Analysis", r"\bdata analysis\b"),
    "Data Science": ("Analysis", r"\bdata science\b"),
    "Data Engineering": ("Analysis", r"\bdata engineering\b"),
    "Arabic": ("Languages", r"\barabic\b"),
    "English": ("Languages", r"\benglish\b"),
}


def load() -> pd.DataFrame:
    df = pd.read_csv(DATA)
    df["posted_at"] = pd.to_datetime(df["PostedAt"], errors="coerce")
    key = (
        df["JobDescription"].str.lower()
        .str.replace(r"\s+", " ", regex=True)
        .str.strip()
    )
    unique = df.loc[~key.duplicated()].copy()
    print(f"Rows: {len(df)} raw -> {len(unique)} unique job descriptions")
    print(f"Period: {unique['posted_at'].min().date()} to {unique['posted_at'].max().date()}")
    return unique


def main() -> None:
    CHARTS.mkdir(parents=True, exist_ok=True)
    df = load()
    text = df["JobDescription"].str.lower()
    mentions = {skill: text.str.contains(pattern, regex=True) for skill, (_, pattern) in SKILLS.items()}

    table = pd.DataFrame(
        [
            {
                "skill": skill,
                "category": SKILLS[skill][0],
                "postings": int(mask.sum()),
                "share_of_postings_pct": round(mask.mean() * 100, 1),
            }
            for skill, mask in mentions.items()
        ]
    ).sort_values("postings", ascending=False)
    table.to_csv(OUT / "skills.csv", index=False)
    print(table.head(20).to_string(index=False))

    combos = {
        "Python + SQL together": mentions["Python"] & mentions["SQL"],
        "Any cloud (AWS/Azure/GCP)": mentions["AWS"] | mentions["Azure"] | mentions["GCP"],
        "Any BI tool (Power BI/Tableau/Looker)": mentions["Power BI"] | mentions["Tableau"] | mentions["Looker"],
        "Any AI/ML term": (
            mentions["Machine Learning"] | mentions["Deep Learning"] | mentions["NLP"]
            | mentions["Computer Vision"] | mentions["Generative AI"] | mentions["LLMs"]
        ),
        "Arabic + English together": mentions["Arabic"] & mentions["English"],
    }
    for name, mask in combos.items():
        print(f"{name}: {int(mask.sum())} ({mask.mean() * 100:.1f}%)")

    pairs = []
    frequent = [s for s in SKILLS if mentions[s].sum() >= 15]
    for a, b in itertools.combinations(frequent, 2):
        n = int((mentions[a] & mentions[b]).sum())
        if n >= 12:
            pairs.append({"skill_a": a, "skill_b": b, "postings_with_both": n})
    pairs_df = pd.DataFrame(pairs).sort_values("postings_with_both", ascending=False)
    pairs_df.to_csv(OUT / "skill_pairs.csv", index=False)
    print("\nTop skill pairs\n", pairs_df.head(10).to_string(index=False))

    top = table.head(15).set_index("skill")["share_of_postings_pct"]
    fig, ax = plt.subplots(figsize=(8, 5.5))
    top.sort_values().plot(kind="barh", ax=ax, color="#0f766e")
    ax.set_title("Most requested skills in Saudi AI & data job postings", loc="left",
                 fontsize=12, fontweight="bold")
    ax.set_xlabel("Share of unique postings mentioning the skill (%)")
    ax.set_ylabel("")
    fig.tight_layout()
    fig.savefig(CHARTS / "top_skills.png", dpi=200)
    print(f"\nSaved outputs to {OUT}")


if __name__ == "__main__":
    main()
