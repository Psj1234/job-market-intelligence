export interface UserOut {
  id: number;
  email: string;
  created_at: string;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
}

export interface MarketStats {
  total_postings: number;
  distinct_companies: number;
  earliest_posted_at: string | null;
  latest_posted_at: string | null;
  last_ingest_at: string | null;
}

export interface ResumeMetadata {
  file_name: string;
  uploaded_at: string;
  expires_at: string;
  skills_count: number;
}

export interface ResumeUploadResponse extends ResumeMetadata {
  retention_days: number;
  message: string | null;
}

export interface UserSkillsResponse {
  skills: string[];
}

export interface MatchedJob {
  job_id: number;
  title: string | null;
  company: string | null;
  location: string | null;
  category: string | null;
  job_type: string | null;
  posted_at: string | null;
  match_pct: number;
  matched_skills: string[];
  missing_skills: string[];
  apply_url: string;
}

export interface JobSearchResult {
  job_id: number;
  title: string | null;
  company: string | null;
  city: string | null;
  url: string | null;
  posted_at: string | null;
  skills: string[];
}

export interface JobDetail {
  job_id: number;
  title: string | null;
  company: string | null;
  location: string | null;
  description: string | null;
  salary_min: number | null;
  salary_max: number | null;
  category: string | null;
  job_type: string | null;
  posted_at: string | null;
  url: string | null;
  skills: string[];
}
