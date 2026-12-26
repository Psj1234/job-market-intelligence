CREATE OR REPLACE VIEW v_top_skills AS
SELECT
    js.skill,
    COUNT(DISTINCT js.job_id) AS postings,
    ROUND(
        100.0 * COUNT(DISTINCT js.job_id)
        / NULLIF((SELECT COUNT(*) FROM raw_jobs), 0),
        1
    ) AS share_pct
FROM job_skills js
GROUP BY js.skill
ORDER BY postings DESC, js.skill ASC;

CREATE OR REPLACE VIEW v_top_skills_by_city AS
SELECT
    rj.location AS city,
    js.skill,
    COUNT(DISTINCT rj.id) AS postings
FROM raw_jobs rj
JOIN job_skills js ON js.job_id = rj.id
WHERE rj.location IS NOT NULL AND TRIM(rj.location) <> ''
GROUP BY rj.location, js.skill
ORDER BY rj.location ASC, postings DESC, js.skill ASC;

CREATE OR REPLACE VIEW v_skill_trend_weekly AS
SELECT
    date_trunc('week', rj.posted_at)::date AS week,
    js.skill,
    COUNT(DISTINCT rj.id) AS postings
FROM raw_jobs rj
JOIN job_skills js ON js.job_id = rj.id
WHERE rj.posted_at IS NOT NULL
GROUP BY date_trunc('week', rj.posted_at)::date, js.skill
ORDER BY week ASC, postings DESC, js.skill ASC;

CREATE OR REPLACE VIEW v_postings_weekly AS
SELECT
    date_trunc('week', posted_at)::date AS week,
    COUNT(*) AS postings
FROM raw_jobs
WHERE posted_at IS NOT NULL
GROUP BY date_trunc('week', posted_at)::date
ORDER BY week ASC;

CREATE OR REPLACE VIEW v_salary_by_category AS
SELECT
    category,
    ROUND((PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary_min))::numeric, 2) AS median_salary_min,
    ROUND((PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY salary_max))::numeric, 2) AS median_salary_max,
    COUNT(*)::bigint AS n_postings
FROM raw_jobs
WHERE salary_min IS NOT NULL OR salary_max IS NOT NULL
GROUP BY category
ORDER BY n_postings DESC, category ASC;

CREATE OR REPLACE VIEW v_company_hiring AS
WITH company_counts AS (
    SELECT
        company,
        COUNT(*) AS postings
    FROM raw_jobs
    WHERE company IS NOT NULL AND TRIM(company) <> ''
    GROUP BY company
),
company_skills AS (
    SELECT
        rj.company,
        js.skill,
        COUNT(DISTINCT rj.id) AS skill_postings,
        ROW_NUMBER() OVER (
            PARTITION BY rj.company
            ORDER BY COUNT(DISTINCT rj.id) DESC, js.skill ASC
        ) AS rn
    FROM raw_jobs rj
    JOIN job_skills js ON js.job_id = rj.id
    WHERE rj.company IS NOT NULL AND TRIM(rj.company) <> ''
    GROUP BY rj.company, js.skill
)
SELECT
    cc.company,
    cc.postings,
    cs.skill AS top_skill
FROM company_counts cc
LEFT JOIN company_skills cs
    ON cs.company = cc.company AND cs.rn = 1
ORDER BY cc.postings DESC, cc.company ASC;
