"use client";

import Link from "next/link";
import { useCallback, useEffect, useState } from "react";
import { ColdStartBanner } from "@/components/ColdStartBanner";
import { FilterBar, type JobFilters } from "@/components/FilterBar";
import { MatchBadge } from "@/components/MatchBadge";
import { SkillChips } from "@/components/SkillChips";
import { ApiError, apiRequest } from "@/lib/api";
import { getToken } from "@/lib/auth";
import { API_BASE_URL } from "@/lib/constants";
import { buildApplyUrl, buildQueryString, formatUtcTimestamp } from "@/lib/helpers.mjs";
import type { MarketStats, MatchedJob } from "@/lib/types";

export default function ForYouPage() {
  const [hasToken, setHasToken] = useState<boolean | null>(null);
  const [filters, setFilters] = useState<JobFilters>({
    category: "",
    location: "",
    job_type: "",
  });
  const [jobs, setJobs] = useState<MatchedJob[]>([]);
  const [stats, setStats] = useState<MarketStats | null>(null);
  const [loading, setLoading] = useState(false);
  const [waking, setWaking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const loadFeed = useCallback(async (activeFilters: JobFilters) => {
    setLoading(true);
    setError(null);
    try {
      const qs = buildQueryString({
        category: activeFilters.category,
        location: activeFilters.location,
        job_type: activeFilters.job_type,
        limit: 25,
      });
      const data = await apiRequest<MatchedJob[]>(`/match${qs}`, {
        auth: true,
        onColdStart: setWaking,
      });
      setJobs(data);
    } catch (err) {
      if (err instanceof ApiError && err.status === 401) {
        setHasToken(false);
      } else {
        setError(err instanceof ApiError ? err.message : "Could not load matched jobs.");
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    const tokenPresent = Boolean(getToken());
    setHasToken(tokenPresent);
    apiRequest<MarketStats>("/stats").then(setStats).catch(() => {});
    if (tokenPresent) {
      loadFeed({ category: "", location: "", job_type: "" });
    }
  }, [loadFeed]);

  if (hasToken === false) {
    return (
      <div className="max-w-lg mx-auto rounded-2xl border border-border bg-surface p-8 text-center">
        <h1 className="text-xl font-bold text-foreground">Log in for your personalised feed</h1>
        <p className="mt-2 text-sm text-muted">
          Sign in and upload your PDF resume to see jobs ranked by skill overlap and description match.
        </p>
        <div className="mt-5 flex justify-center gap-3">
          <Link
            href="/login"
            className="inline-flex items-center min-h-[44px] rounded-lg bg-accent px-5 text-sm font-semibold text-white hover:bg-accent-hover"
          >
            Log in
          </Link>
          <Link
            href="/signup"
            className="inline-flex items-center min-h-[44px] rounded-lg border border-border px-5 text-sm font-semibold text-foreground hover:bg-slate-50"
          >
            Sign up
          </Link>
        </div>
      </div>
    );
  }

  return (
    <div className="space-y-6">
      <div className="flex flex-wrap items-end justify-between gap-2">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-foreground">For you</h1>
          <p className="mt-1 text-sm text-muted">
            Jobs ranked against your skills and resume text.
          </p>
        </div>
        <p className="text-xs text-muted">
          Last pipeline run: {stats ? formatUtcTimestamp(stats.last_ingest_at) : "—"}
        </p>
      </div>

      <ColdStartBanner visible={waking} />

      <FilterBar
        filters={filters}
        onChange={setFilters}
        onSubmit={() => loadFeed(filters)}
        submitLabel={loading ? "Loading..." : "Apply filters"}
        disabled={loading}
      />

      {error && (
        <div
          role="alert"
          className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800"
        >
          {error}
        </div>
      )}

      {loading && (
        <p role="status" className="text-sm text-muted">
          Scoring matching jobs...
        </p>
      )}

      {!loading && !error && jobs.length === 0 && (
        <div className="rounded-xl border border-border bg-surface p-8 text-center">
          <p className="text-sm font-medium text-foreground">No jobs matched those filters.</p>
          <p className="mt-1 text-xs text-muted">
            Try clearing a filter, or upload a resume if you haven&apos;t yet.
          </p>
        </div>
      )}

      <div className="space-y-4">
        {jobs.map((job) => (
          <article
            key={job.job_id}
            className="rounded-xl border border-border bg-surface p-5 shadow-xs hover:border-slate-300 transition-colors"
          >
            <div className="flex flex-wrap items-start justify-between gap-3">
              <div>
                <h2 className="text-lg font-semibold text-foreground">
                  <Link href={`/jobs/${job.job_id}`} className="hover:text-accent hover:underline">
                    {job.title || "Untitled role"}
                  </Link>
                </h2>
                <p className="mt-0.5 text-sm text-muted">
                  {[job.company, job.location, job.job_type, job.category]
                    .filter(Boolean)
                    .join(" · ")}
                </p>
              </div>
              <MatchBadge matchPct={job.match_pct} />
            </div>

            <div className="mt-4">
              <SkillChips matched={job.matched_skills} missing={job.missing_skills} />
            </div>

            <div className="mt-4 flex flex-wrap items-center justify-between gap-2 border-t border-slate-100 pt-3">
              <span className="text-xs text-muted">
                Posted: {formatUtcTimestamp(job.posted_at)}
              </span>
              <div className="flex items-center gap-2">
                <Link
                  href={`/jobs/${job.job_id}`}
                  className="inline-flex items-center min-h-[38px] rounded-lg border border-border px-3.5 text-xs font-semibold text-foreground hover:bg-slate-50"
                >
                  Details
                </Link>
                <a
                  href={buildApplyUrl(API_BASE_URL, job.job_id)}
                  target="_blank"
                  rel="noopener noreferrer"
                  className="inline-flex items-center min-h-[38px] rounded-lg bg-accent px-3.5 text-xs font-semibold text-white hover:bg-accent-hover"
                >
                  Apply ↗
                </a>
              </div>
            </div>
          </article>
        ))}
      </div>
    </div>
  );
}
