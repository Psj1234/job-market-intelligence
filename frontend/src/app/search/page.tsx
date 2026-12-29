"use client";

import Link from "next/link";
import { useState } from "react";
import { ColdStartBanner } from "@/components/ColdStartBanner";
import { FilterBar, type JobFilters } from "@/components/FilterBar";
import { SkillChips } from "@/components/SkillChips";
import { ApiError, apiRequest } from "@/lib/api";
import { API_BASE_URL } from "@/lib/constants";
import { buildApplyUrl, buildQueryString, formatUtcTimestamp } from "@/lib/helpers.mjs";
import type { JobSearchResult } from "@/lib/types";

export default function SearchPage() {
  const [query, setQuery] = useState("data analyst");
  const [filters, setFilters] = useState<JobFilters>({
    category: "",
    location: "",
    job_type: "",
  });
  const [results, setResults] = useState<JobSearchResult[]>([]);
  const [hasSearched, setHasSearched] = useState(false);
  const [loading, setLoading] = useState(false);
  const [waking, setWaking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  async function runSearch() {
    if (!query.trim()) {
      setError("Please enter a keyword to search.");
      return;
    }
    setLoading(true);
    setError(null);
    setHasSearched(true);
    try {
      const qs = buildQueryString({
        q: query,
        category: filters.category,
        location: filters.location,
        job_type: filters.job_type,
        limit: 25,
      });
      const data = await apiRequest<JobSearchResult[]>(`/search${qs}`, {
        onColdStart: setWaking,
      });
      setResults(data);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Search failed. Please try again.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-foreground">Search jobs</h1>
        <p className="mt-1 text-sm text-muted">
          Public keyword search across all tracked India postings—no login required.
        </p>
      </div>

      <ColdStartBanner visible={waking} />

      <FilterBar
        showQuery
        query={query}
        onQueryChange={setQuery}
        filters={filters}
        onChange={setFilters}
        onSubmit={runSearch}
        submitLabel={loading ? "Searching..." : "Search"}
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
          Searching postings...
        </p>
      )}

      {hasSearched && !loading && !error && results.length === 0 && (
        <div className="rounded-xl border border-border bg-surface p-8 text-center text-sm text-muted">
          No postings found for &ldquo;{query}&rdquo;. Try a broader keyword or clear a filter.
        </div>
      )}

      <div className="space-y-4">
        {results.map((job) => (
          <article key={job.job_id} className="rounded-xl border border-border bg-surface p-5 shadow-xs">
            <h2 className="text-lg font-semibold text-foreground">
              <Link href={`/jobs/${job.job_id}`} className="hover:text-accent hover:underline">
                {job.title || "Untitled role"}
              </Link>
            </h2>
            <p className="mt-0.5 text-sm text-muted">
              {[job.company, job.city].filter(Boolean).join(" · ")}
            </p>
            <div className="mt-3">
              <SkillChips matched={job.skills} missing={[]} />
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
