--
-- PostgreSQL database dump
--

\restrict 5RuLipcrzIY79d90gkcV5rtUPHozJhWvwK8K0NNUsSm15wBNlOtacrA3UVSpOyM

-- Dumped from database version 16.16 (Debian 16.16-1.pgdg13+1)
-- Dumped by pg_dump version 16.16 (Debian 16.16-1.pgdg13+1)

SET statement_timeout = 0;
SET lock_timeout = 0;
SET idle_in_transaction_session_timeout = 0;
SET client_encoding = 'UTF8';
SET standard_conforming_strings = on;
SELECT pg_catalog.set_config('search_path', '', false);
SET check_function_bodies = false;
SET xmloption = content;
SET client_min_messages = warning;
SET row_security = off;

SET default_tablespace = '';

SET default_table_access_method = heap;

--
-- Name: job_skills; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.job_skills (
    job_id bigint NOT NULL,
    skill text NOT NULL
);


--
-- Name: raw_jobs; Type: TABLE; Schema: public; Owner: -
--

CREATE TABLE public.raw_jobs (
    id bigint NOT NULL,
    source text NOT NULL,
    source_job_id text NOT NULL,
    title text,
    company text,
    location text,
    description text,
    salary_min numeric,
    salary_max numeric,
    category text,
    posted_at timestamp with time zone,
    url text,
    fetched_at timestamp with time zone DEFAULT now()
);


--
-- Name: raw_jobs_id_seq; Type: SEQUENCE; Schema: public; Owner: -
--

CREATE SEQUENCE public.raw_jobs_id_seq
    START WITH 1
    INCREMENT BY 1
    NO MINVALUE
    NO MAXVALUE
    CACHE 1;


--
-- Name: raw_jobs_id_seq; Type: SEQUENCE OWNED BY; Schema: public; Owner: -
--

ALTER SEQUENCE public.raw_jobs_id_seq OWNED BY public.raw_jobs.id;


--
-- Name: v_company_hiring; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.v_company_hiring AS
 WITH company_counts AS (
         SELECT raw_jobs.company,
            count(*) AS postings
           FROM public.raw_jobs
          WHERE ((raw_jobs.company IS NOT NULL) AND (TRIM(BOTH FROM raw_jobs.company) <> ''::text))
          GROUP BY raw_jobs.company
        ), company_skills AS (
         SELECT rj.company,
            js.skill,
            count(DISTINCT rj.id) AS skill_postings,
            row_number() OVER (PARTITION BY rj.company ORDER BY (count(DISTINCT rj.id)) DESC, js.skill) AS rn
           FROM (public.raw_jobs rj
             JOIN public.job_skills js ON ((js.job_id = rj.id)))
          WHERE ((rj.company IS NOT NULL) AND (TRIM(BOTH FROM rj.company) <> ''::text))
          GROUP BY rj.company, js.skill
        )
 SELECT cc.company,
    cc.postings,
    cs.skill AS top_skill
   FROM (company_counts cc
     LEFT JOIN company_skills cs ON (((cs.company = cc.company) AND (cs.rn = 1))))
  ORDER BY cc.postings DESC, cc.company;


--
-- Name: v_postings_weekly; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.v_postings_weekly AS
 SELECT (date_trunc('week'::text, posted_at))::date AS week,
    count(*) AS postings
   FROM public.raw_jobs
  WHERE (posted_at IS NOT NULL)
  GROUP BY ((date_trunc('week'::text, posted_at))::date)
  ORDER BY ((date_trunc('week'::text, posted_at))::date);


--
-- Name: v_salary_by_category; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.v_salary_by_category AS
 SELECT category,
    round((percentile_cont((0.5)::double precision) WITHIN GROUP (ORDER BY ((salary_min)::double precision)))::numeric, 2) AS median_salary_min,
    round((percentile_cont((0.5)::double precision) WITHIN GROUP (ORDER BY ((salary_max)::double precision)))::numeric, 2) AS median_salary_max,
    count(*) AS n_postings
   FROM public.raw_jobs
  WHERE ((salary_min IS NOT NULL) OR (salary_max IS NOT NULL))
  GROUP BY category
  ORDER BY (count(*)) DESC, category;


--
-- Name: v_skill_trend_weekly; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.v_skill_trend_weekly AS
 SELECT (date_trunc('week'::text, rj.posted_at))::date AS week,
    js.skill,
    count(DISTINCT rj.id) AS postings
   FROM (public.raw_jobs rj
     JOIN public.job_skills js ON ((js.job_id = rj.id)))
  WHERE (rj.posted_at IS NOT NULL)
  GROUP BY ((date_trunc('week'::text, rj.posted_at))::date), js.skill
  ORDER BY ((date_trunc('week'::text, rj.posted_at))::date), (count(DISTINCT rj.id)) DESC, js.skill;


--
-- Name: v_top_skills; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.v_top_skills AS
 SELECT skill,
    count(DISTINCT job_id) AS postings,
    round(((100.0 * (count(DISTINCT job_id))::numeric) / (NULLIF(( SELECT count(*) AS count
           FROM public.raw_jobs), 0))::numeric), 1) AS share_pct
   FROM public.job_skills js
  GROUP BY skill
  ORDER BY (count(DISTINCT job_id)) DESC, skill;


--
-- Name: v_top_skills_by_city; Type: VIEW; Schema: public; Owner: -
--

CREATE VIEW public.v_top_skills_by_city AS
 SELECT rj.location AS city,
    js.skill,
    count(DISTINCT rj.id) AS postings
   FROM (public.raw_jobs rj
     JOIN public.job_skills js ON ((js.job_id = rj.id)))
  WHERE ((rj.location IS NOT NULL) AND (TRIM(BOTH FROM rj.location) <> ''::text))
  GROUP BY rj.location, js.skill
  ORDER BY rj.location, (count(DISTINCT rj.id)) DESC, js.skill;


--
-- Name: raw_jobs id; Type: DEFAULT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.raw_jobs ALTER COLUMN id SET DEFAULT nextval('public.raw_jobs_id_seq'::regclass);


--
-- Name: job_skills job_skills_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_skills
    ADD CONSTRAINT job_skills_pkey PRIMARY KEY (job_id, skill);


--
-- Name: raw_jobs raw_jobs_pkey; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.raw_jobs
    ADD CONSTRAINT raw_jobs_pkey PRIMARY KEY (id);


--
-- Name: raw_jobs raw_jobs_source_source_job_id_key; Type: CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.raw_jobs
    ADD CONSTRAINT raw_jobs_source_source_job_id_key UNIQUE (source, source_job_id);


--
-- Name: idx_job_skills_skill; Type: INDEX; Schema: public; Owner: -
--

CREATE INDEX idx_job_skills_skill ON public.job_skills USING btree (skill);


--
-- Name: job_skills job_skills_job_id_fkey; Type: FK CONSTRAINT; Schema: public; Owner: -
--

ALTER TABLE ONLY public.job_skills
    ADD CONSTRAINT job_skills_job_id_fkey FOREIGN KEY (job_id) REFERENCES public.raw_jobs(id) ON DELETE CASCADE;


--
-- PostgreSQL database dump complete
--

\unrestrict 5RuLipcrzIY79d90gkcV5rtUPHozJhWvwK8K0NNUsSm15wBNlOtacrA3UVSpOyM

