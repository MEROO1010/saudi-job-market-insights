# Saudi Job Market Insights

python3 - << 'PY'
import pathlib
p = pathlib.Path("README.md")
t = p.read_text()
link = "\n**▶️ Live dashboard: https://saudi-job-market-insightsgit-ocunlezh2th5qh9hptvgcp.streamlit.app/**\n"
if "Live dashboard" not in t:
    t = t.replace("# Saudi Job Market Insights\n", "# Saudi Job Market Insights\n" + link, 1)
    p.write_text(t)
print("done")
PY
git add README.md
git commit -m "Add live dashboard link to README"
git push

**Where are the jobs, which sectors pay more, and how much does experience matter?
An analysis of 1,387 Saudi job postings (4,163 open positions) from the Jadarat platform.**

![Job postings by city](outputs/charts/postings_by_city.png)

## Key findings

- **Riyadh dominates, Jeddah is second.** Riyadh accounts for 486 postings (35.0%)
  and 1,423 open positions; Jeddah follows with 237 postings (17.1%) and 802 positions.
  Together with the Eastern Province, the top three regions hold about 82% of postings.
- **Technology pays the most — but posts the least.** Technology & Communications has the
  highest median advertised salary (7,000 SAR/month vs. 4,500 SAR overall), yet only
  50 postings in this snapshot. High pay, thin supply of listings.
- **Experience is priced in clear steps.** Median advertised salary rises from
  4,000 SAR (no experience required) to 5,000 SAR (2 years), 6,000 SAR (4 years),
  and around 10,000 SAR (10+ years).
- **Most postings ask for little experience.** 57.0% require none and 86.8% require
  two years or less — this snapshot is heavily entry-level.
- **Postings ≠ positions.** Logistics & Transportation has only 53 postings but
  844 open positions, so counting postings alone understates real demand.

![Median salary by sector](outputs/charts/median_salary_by_sector.png)

![Median salary by experience](outputs/charts/median_salary_by_experience.png)

## Skills layer: what AI & data employers ask for

A second dataset — Saudi LinkedIn postings for AI and data roles with full job
descriptions — answers a different question: *which skills* are employers asking for?
The raw file has 647 rows but only **298 unique job descriptions**, so duplicates
were removed before counting; otherwise every percentage would be distorted.
Skills were extracted with a documented dictionary of word-boundary patterns
(`skills_analysis.py`), counted once per posting.

![Most requested skills](outputs/charts/top_skills.png)

- **Python (32.2%) and SQL (25.5%) lead**, and they travel together: 40 postings
  (13.4%) ask for both — the single most common skill pair.
- **Dashboards and BI are core work, not extras.** "Dashboards" appears in 20.1% of
  postings and Business Intelligence in 16.8%; Power BI (9.7%) is asked for more
  often than Tableau (6.7%) or Excel (8.4%).
- **Cloud is now a baseline expectation.** 19.1% of postings name AWS, Azure, or GCP,
  and employers often list more than one (AWS + Azure together in 27 postings).
- **AI terms are present but not dominant.** 19.5% of postings mention machine
  learning, deep learning, NLP, computer vision, generative AI, or LLMs;
  LLMs alone appear in 7.7% and generative AI in 6.0%.
- **Bilingual is a real requirement.** Arabic appears in 13.4% of postings and
  English in 20.5%; 34 postings (11.4%) explicitly ask for both.

## Data

- Source: [Jadarat: Saudi Job Market Dataset](https://www.kaggle.com/datasets/shaykhaaldawsari/jadarat-cleaned-data-csv) on Kaggle
- Period covered: 1 Oct 2022 – 23 Jan 2023 (a historical snapshot, not today's market)
- 1,470 raw rows → 1,387 after removing 83 exact duplicate postings
- Fields: job title (simplified), posting date, company, company type/size, sector,
  region, city, benefits, contract type, open positions, required experience, salary
- Skills layer source: [Saudi Arabia LinkedIn AI & Data Job Postings](https://www.kaggle.com/datasets/saudidata2030/saudi-arabia-linkedin-ai-and-data-job-postings)
  on Kaggle — 647 rows → 298 unique descriptions, posted Sep 2024 – Apr 2026
  (mostly early 2026), with company, location, employment type, and full description text

## Method

1. Removed exact duplicate postings and documented the count.
2. Normalised city labels (raw values are upper-case and sometimes truncated).
3. Compared postings **and** open positions separately.
4. Used median salary instead of the mean, because salaries are right-skewed
   (median 4,500 SAR vs. mean 5,271 SAR, max 35,000 SAR).
5. Cross-checked the same questions in SQL (`sql/queries.sql`).

## Limitations

- The snapshot is from late 2022 / early 2023, so it describes that period only.
- Job titles are simplified into 44 categories (e.g. "Analyst", "Developer"),
  so fine-grained roles such as UI/UX Designer cannot be isolated.
- Almost all postings are private-sector (only 5 semi-government), so company-type
  comparisons are not meaningful here.
- Advertised salary is the employer's posted figure, not a verified paid salary.
- The skills layer counts skill *mentions* in description text; a mention can be a
  hard requirement or a nice-to-have, and the dictionary cannot tell them apart.
- LinkedIn postings skew toward Riyadh (194 of 298 unique postings) and larger
  employers, so they do not represent the whole Saudi market.

## Run it

```bash
pip install -r requirements.txt
# download both CSVs from Kaggle into data/ (see data/README.md)
python analysis.py          # Jadarat market analysis
python skills_analysis.py   # LinkedIn AI & data skills layer
```

Outputs land in `outputs/` (summary CSVs) and `outputs/charts/` (PNG charts).

## Interactive dashboard

```bash
streamlit run app.py
```

Three tabs — where the jobs are (city/sector, postings vs. open positions),
salary (by sector and by required experience), and skills employers want
(category filter, skill search, and skill pairs). The dashboard reads the
committed summary tables in `outputs/`, so it deploys on Streamlit Community
Cloud with `app.py` as the main file, no raw data needed.

## Tools

Python · Pandas · Matplotlib · SQL · Streamlit · Plotly
