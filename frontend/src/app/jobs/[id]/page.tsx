"use client";

import Link from "next/link";
import { useParams } from "next/navigation";
import { Suspense, useEffect, useState } from "react";
import { ColdStartBanner } from "@/components/ColdStartBanner";
import { SkillChips } from "@/components/SkillChips";
import { ApiError, apiRequest } from "@/lib/api";
import { API_BASE_URL } from "@/lib/constants";
import { buildApplyUrl, formatUtcTimestamp } from "@/lib/helpers.mjs";
import type { JobDetail } from "@/lib/types";

function JobDetailContent() {
  const params = useParams<{ id: string }>();
  const jobId = params?.id;
  const [job, setJob] = useState<JobDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [waking, setWaking] = useState(false);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    if (!jobId) return;
    let active = true;
    setLoading(true);
    apiRequest<JobDetail>(`/jobs/${jobId}`, { onColdStart: setWaking })
      .then((data) => {
        if (active) setJob(data);
      })
      .catch((err) => {
        if (active) {
          setError(err instanceof ApiError ? err.message : "Could not load job details.");
        }
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, [jobId]);

  if (loading) {
    return (
      <div className="space-y-4">
        <ColdStartBanner visible={waking} />
        <p role="status" className="text-sm text-muted">
          Loading job details...
        </p>
      </div>
    );
  }

  if (error || !job) {
    return (
      <div className="max-w-lg mx-auto rounded-xl border border-border bg-surface p-8 text-center">
        <h1 className="text-lg font-bold text-foreground">{error || "Job not found"}</h1>
        <Link
          href="/for-you"
          className="mt-4 inline-flex items-center min-h-[42px] rounded-lg bg-accent px-5 text-sm font-semibold text-white hover:bg-accent-hover"
        >
          Back to For you
        </Link>
      </div>
    );
  }

  const salaryText =
    job.salary_min || job.salary_max
      ? `${job.salary_min ? job.salary_min.toLocaleString() : "—"} – ${
          job.salary_max ? job.salary_max.toLocaleString() : "—"
        }`
      : "Not disclosed";

  return (
    <div className="space-y-6">
      <div>
        <Link href="/for-you" className="text-sm font-medium text-accent hover:underline">
          ← Back to For you
        </Link>
      </div>

      <article className="rounded-2xl border border-border bg-surface p-6 sm:p-8 shadow-xs space-y-6">
        <div className="flex flex-wrap items-start justify-between gap-4 border-b border-slate-100 pb-5">
          <div>
            <h1 className="text-2xl font-bold tracking-tight text-foreground">
              {job.title || "Untitled role"}
            </h1>
            <p className="mt-1 text-sm text-muted">
              {[job.company, job.location, job.job_type, job.category].filter(Boolean).join(" · ")}
            </p>
            <p className="mt-2 text-xs text-muted">
              Salary: <span className="font-medium text-foreground">{salaryText}</span> · Posted:{" "}
              {formatUtcTimestamp(job.posted_at)}
            </p>
          </div>

          <a
            href={buildApplyUrl(API_BASE_URL, job.job_id)}
            target="_blank"
            rel="noopener noreferrer"
            className="inline-flex items-center justify-center min-h-[48px] rounded-lg bg-accent px-6 text-sm font-semibold text-white hover:bg-accent-hover transition-colors"
          >
            Apply on source site ↗
          </a>
        </div>

        <section>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-muted mb-2">
            Tracked skills
          </h2>
          <SkillChips matched={job.skills} missing={[]} />
        </section>

        <section>
          <h2 className="text-sm font-semibold uppercase tracking-wide text-muted mb-2">
            Job description
          </h2>
          <p className="whitespace-pre-line text-sm leading-relaxed text-slate-800">
            {job.description || "No description provided."}
          </p>
        </section>
      </article>
    </div>
  );
}

export default function JobDetailPage() {
  return (
    <Suspense fallback={<p role="status" className="text-sm text-muted">Loading job details...</p>}>
      <JobDetailContent />
    </Suspense>
  );
}
