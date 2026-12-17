-- Saudi Job Market Insights — SQL cross-checks
-- Table `jobs` = data/processed_dataset.csv loaded into SQLite/DuckDB.
-- Exact duplicates are removed first, matching analysis.py.

-- 1) Postings and open positions by region
SELECT region,
       COUNT(*)            AS postings,
       SUM(positions)      AS open_positions,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct
FROM (SELECT DISTINCT * FROM jobs)
GROUP BY region
ORDER BY postings DESC;

-- 2) Median advertised salary by sector (SQLite has no MEDIAN;
--    this uses the middle-row trick per group)
WITH ranked AS (
    SELECT eco_activity, salary,
           ROW_NUMBER() OVER (PARTITION BY eco_activity ORDER BY salary) AS rn,
           COUNT(*)     OVER (PARTITION BY eco_activity)               AS n
    FROM (SELECT DISTINCT * FROM jobs)
)
SELECT eco_activity,
       n AS postings,
       AVG(salary) AS median_salary_sar
FROM ranked
WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY eco_activity, n
ORDER BY median_salary_sar DESC;

-- 3) Entry-level share: postings requiring 0 or <= 2 years of experience
SELECT exper AS required_experience_years,
       COUNT(*) AS postings,
       ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (), 1) AS share_pct,
       ROUND(AVG(salary)) AS mean_salary_sar
FROM (SELECT DISTINCT * FROM jobs)
GROUP BY exper
ORDER BY exper;

-- 4) Riyadh vs Jeddah head-to-head
SELECT city,
       COUNT(*)       AS postings,
       SUM(positions) AS open_positions,
       ROUND(AVG(salary)) AS mean_salary_sar
FROM (SELECT DISTINCT * FROM jobs)
WHERE city IN ('AR RIYADH', 'JEDDAH')
GROUP BY city;
