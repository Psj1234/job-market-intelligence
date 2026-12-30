"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ColdStartBanner } from "@/components/ColdStartBanner";
import { apiRequest } from "@/lib/api";
import { getToken } from "@/lib/auth";
import { formatUtcTimestamp } from "@/lib/helpers.mjs";
import type { MarketStats } from "@/lib/types";
import { Analytics } from "@vercel/analytics/next"

export default function LandingPage() {
  const [stats, setStats] = useState<MarketStats | null>(null);
  const [waking, setWaking] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [loggedIn, setLoggedIn] = useState(false);

  useEffect(() => {
    setLoggedIn(Boolean(getToken()));
    let active = true;
    apiRequest<MarketStats>("/stats", { onColdStart: setWaking })
      .then((data) => {
        if (active) setStats(data);
      })
      .catch(() => {
        if (active) setError("Could not load live market stats right now.");
      });
    return () => {
      active = false;
    };
  }, []);

  return (
    <div className="space-y-8">
      <ColdStartBanner visible={waking} />

      <section className="rounded-2xl border border-border bg-surface p-8 sm:p-10 shadow-xs">
        <p className="text-xs font-semibold uppercase tracking-wider text-accent">
          India Job Market Intelligence
        </p>
        <h1 className="mt-3 text-3xl sm:text-4xl font-bold tracking-tight text-foreground max-w-2xl">
          Match your resume to real India job postings in seconds.
        </h1>
        <p className="mt-4 text-base text-muted max-w-2xl leading-relaxed">
          Upload a PDF resume, keep it for 10 or 30 days, and get a ranked feed of matching
          roles across data, engineering, marketing, finance, HR, design, sales, and operations—with
          matched and missing skills for every posting.
        </p>
        <div className="mt-6 flex flex-wrap gap-3">
          <Link
            href={loggedIn ? "/upload" : "/signup"}
            className="inline-flex items-center justify-center min-h-[48px] rounded-lg bg-accent px-6 text-sm font-semibold text-white hover:bg-accent-hover transition-colors"
          >
            {loggedIn ? "Upload resume" : "Get started free"}
          </Link>
          <Link
            href="/for-you"
            className="inline-flex items-center justify-center min-h-[48px] rounded-lg border border-border bg-white px-6 text-sm font-semibold text-foreground hover:bg-slate-50 transition-colors"
          >
            View For you feed
          </Link>
          <Link
            href="/search"
            className="inline-flex items-center justify-center min-h-[48px] rounded-lg px-4 text-sm font-medium text-accent hover:underline"
          >
            Browse public search →
          </Link>
        </div>
      </section>

      <section aria-label="Live market snapshot" className="grid grid-cols-1 sm:grid-cols-3 gap-4">
        <div className="rounded-xl border border-border bg-surface p-5">
          <p className="text-xs font-medium uppercase tracking-wide text-muted">Tracked postings</p>
          <p className="mt-2 text-2xl font-bold text-foreground">
            {stats ? stats.total_postings.toLocaleString() : "—"}
          </p>
        </div>
        <div className="rounded-xl border border-border bg-surface p-5">
          <p className="text-xs font-medium uppercase tracking-wide text-muted">Distinct companies</p>
          <p className="mt-2 text-2xl font-bold text-foreground">
            {stats ? stats.distinct_companies.toLocaleString() : "—"}
          </p>
        </div>
        <div className="rounded-xl border border-border bg-surface p-5">
          <p className="text-xs font-medium uppercase tracking-wide text-muted">Last pipeline run</p>
          <p className="mt-2 text-sm font-semibold text-foreground">
            {stats ? formatUtcTimestamp(stats.last_ingest_at) : error ? "Unavailable" : "Loading..."}
          </p>
        </div>
      </section>

      <section className="grid grid-cols-1 md:grid-cols-3 gap-4">
        {[
          {
            step: "1. Upload PDF",
            desc: "Choose a 10- or 30-day retention window. Raw PDF bytes are deleted automatically when expired.",
          },
          {
            step: "2. See your match %",
            desc: "Pure skill overlap plus TF-IDF description similarity ranks every posting from strongest fit down.",
          },
          {
            step: "3. Apply directly",
            desc: "Inspect missing skills on each job detail page and jump straight to the original posting.",
          },
        ].map((item) => (
          <div key={item.step} className="rounded-xl border border-border bg-surface p-5">
            <h2 className="text-sm font-semibold text-foreground">{item.step}</h2>
            <p className="mt-2 text-sm text-muted leading-relaxed">{item.desc}</p>
          </div>
        ))}
      </section>
    </div>
  );
}
