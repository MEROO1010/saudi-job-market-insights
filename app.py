"""Saudi Job Market Insights — interactive dashboard.

Reads the committed summary tables in outputs/ (produced by analysis.py and
skills_analysis.py), so it deploys without the raw Kaggle files.

Run locally:  streamlit run app.py
Deploy:       Streamlit Community Cloud -> main file path: app.py
"""
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "outputs"
TEAL = "#0f766e"

st.set_page_config(page_title="Saudi Job Market Insights", page_icon="📊", layout="wide")


@st.cache_data
def load(name: str, index_col: int | None = 0) -> pd.DataFrame:
    return pd.read_csv(OUT / name, index_col=index_col)


by_city = load("by_city.csv")
by_sector = load("by_sector.csv")
by_experience = load("by_experience.csv")
skills = load("skills.csv", index_col=None)
skill_pairs = load("skill_pairs.csv", index_col=None)

st.title("📊 Saudi Job Market Insights")
st.caption(
    "1,387 Jadarat job postings (Oct 2022 – Jan 2023) + skills from 298 unique "
    "Saudi LinkedIn AI & data postings. Historical snapshots — see README for limitations."
)

col1, col2, col3, col4 = st.columns(4)
col1.metric("Job postings analysed", "1,387")
col2.metric("Open positions", "4,163")
col3.metric("Median advertised salary", "4,500 SAR")
col4.metric("Top skill requested", "Python (32.2%)")

tab_market, tab_salary, tab_skills = st.tabs(["🏙️ Where the jobs are", "💰 Salary", "🛠️ Skills employers want"])

with tab_market:
    view = st.radio("Show by", ["City", "Sector"], horizontal=True)
    table = by_city if view == "City" else by_sector
    top_n = st.slider("How many to show", 5, 15, 8)
    metric = st.selectbox("Metric", ["postings", "open_positions"],
                          format_func=lambda m: "Job postings" if m == "postings" else "Open positions")
    chart_data = table.head(top_n).reset_index()
    label_col = chart_data.columns[0]
    fig = px.bar(chart_data.sort_values(metric), x=metric, y=label_col, orientation="h",
                 color_discrete_sequence=[TEAL],
                 labels={metric: metric.replace("_", " ").title(), label_col: ""})
    st.plotly_chart(fig, width="stretch")
    st.dataframe(table.head(top_n), width="stretch")
    st.info("Riyadh holds 35.0% of postings and Jeddah 17.1% — but postings ≠ positions: "
            "Logistics has few postings and 844 open positions.")

with tab_salary:
    st.subheader("Median advertised salary by sector (SAR / month)")
    sector_chart = by_sector.sort_values("median_salary_sar").reset_index()
    fig = px.bar(sector_chart, x="median_salary_sar", y="eco_activity", orientation="h",
                 color_discrete_sequence=[TEAL],
                 labels={"median_salary_sar": "Median salary (SAR)", "eco_activity": ""})
    st.plotly_chart(fig, width="stretch")
    st.info("Technology & Communications pays the most (7,000 SAR median) "
            "but had only 50 postings in this snapshot.")

    st.subheader("Median salary by required experience")
    exp_chart = by_experience.reset_index().rename(columns={"exper": "experience_years"})
    fig = px.line(exp_chart, x="experience_years", y="median_salary_sar", markers=True,
                  color_discrete_sequence=[TEAL],
                  labels={"experience_years": "Required experience (years)",
                          "median_salary_sar": "Median salary (SAR)"})
    st.plotly_chart(fig, width="stretch")
    st.dataframe(by_experience, width="stretch")

with tab_skills:
    categories = ["All categories"] + sorted(skills["category"].unique())
    category = st.selectbox("Skill category", categories)
    shown = skills if category == "All categories" else skills[skills["category"] == category]
    shown = shown.head(15)
    fig = px.bar(shown.sort_values("share_of_postings_pct"),
                 x="share_of_postings_pct", y="skill", orientation="h",
                 color_discrete_sequence=[TEAL],
                 labels={"share_of_postings_pct": "Share of postings mentioning it (%)", "skill": ""})
    st.plotly_chart(fig, width="stretch")

    search = st.text_input("Check a skill (e.g. Power BI, Docker, Arabic)")
    if search:
        match = skills[skills["skill"].str.contains(search, case=False, na=False)]
        if match.empty:
            st.warning(f"No tracked skill matches “{search}”.")
        else:
            st.dataframe(match, width="stretch", hide_index=True)

    st.subheader("Skills that travel together")
    st.dataframe(skill_pairs.head(10), width="stretch", hide_index=True)
    st.info("Python + SQL is the most common pair (40 postings). "
            "Arabic + English together appear in 34 postings (11.4%).")

st.divider()
st.caption("Built by Marwah Alsaggaf · Python · Pandas · SQL · Streamlit · Plotly — "
           "method and limitations in the project README.")
