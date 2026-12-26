-- check: no_null_skill
SELECT COUNT(*) AS violations
FROM job_skills
WHERE skill IS NULL OR TRIM(skill) = '';

-- check: no_orphan_job_skills
SELECT COUNT(*) AS violations
FROM job_skills js
LEFT JOIN raw_jobs rj ON rj.id = js.job_id
WHERE rj.id IS NULL;

-- check: no_negative_counts
SELECT
    (SELECT COUNT(*) FROM v_top_skills WHERE postings < 0 OR share_pct < 0)
  + (SELECT COUNT(*) FROM v_top_skills_by_city WHERE postings < 0)
  + (SELECT COUNT(*) FROM v_skill_trend_weekly WHERE postings < 0)
  + (SELECT COUNT(*) FROM v_postings_weekly WHERE postings < 0)
  + (SELECT COUNT(*) FROM v_salary_by_category WHERE n_postings < 0)
  + (SELECT COUNT(*) FROM v_company_hiring WHERE postings < 0) AS violations;

-- check: weekly_buckets_in_order
WITH ordered AS (
    SELECT week, LAG(week) OVER () AS prev_week
    FROM v_postings_weekly
)
SELECT COUNT(*) AS violations
FROM ordered
WHERE week IS NULL
   OR (prev_week IS NOT NULL AND week <= prev_week);
