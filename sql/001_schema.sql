CREATE TABLE IF NOT EXISTS raw_jobs (
    id BIGSERIAL PRIMARY KEY,
    source TEXT NOT NULL,
    source_job_id TEXT NOT NULL,
    title TEXT,
    company TEXT,
    location TEXT,
    description TEXT,
    salary_min NUMERIC,
    salary_max NUMERIC,
    category TEXT,
    posted_at TIMESTAMPTZ,
    url TEXT,
    fetched_at TIMESTAMPTZ DEFAULT NOW(),
    UNIQUE (source, source_job_id)
);

CREATE TABLE IF NOT EXISTS job_skills (
    job_id BIGINT REFERENCES raw_jobs(id) ON DELETE CASCADE,
    skill TEXT NOT NULL,
    PRIMARY KEY (job_id, skill)
);

CREATE INDEX IF NOT EXISTS idx_job_skills_skill ON job_skills (skill);
