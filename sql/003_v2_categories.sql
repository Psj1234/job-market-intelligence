ALTER TABLE raw_jobs
    ADD COLUMN IF NOT EXISTS job_type TEXT;

UPDATE raw_jobs
SET
    job_type = category,
    category = 'data_analytics'
WHERE job_type IS NULL
  AND category IN (
      'Full–time',
      'Full-time',
      'FULLTIME',
      'Part-time',
      'Part–time',
      'PARTTIME',
      'Contractor',
      'CONTRACTOR',
      'Internship',
      'INTERN',
      'INTERNSHIP',
      'Full–time and Internship',
      'Temporary',
      'TEMPORARY'
  );
