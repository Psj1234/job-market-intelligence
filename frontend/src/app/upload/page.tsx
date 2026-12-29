"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ColdStartBanner } from "@/components/ColdStartBanner";
import { ApiError, apiRequest } from "@/lib/api";
import { getToken } from "@/lib/auth";
import { formatUtcTimestamp } from "@/lib/helpers.mjs";
import type { ResumeUploadResponse } from "@/lib/types";

export default function UploadPage() {
  const [hasToken, setHasToken] = useState<boolean | null>(null);
  const [file, setFile] = useState<File | null>(null);
  const [retentionDays, setRetentionDays] = useState<"10" | "30">("10");
  const [submitting, setSubmitting] = useState(false);
  const [waking, setWaking] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<ResumeUploadResponse | null>(null);

  useEffect(() => {
    setHasToken(Boolean(getToken()));
  }, []);

  async function handleSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    setError(null);
    setResult(null);

    if (!file) {
      setError("Please select a PDF resume file.");
      return;
    }

    const formData = new FormData();
    formData.append("file", file);
    formData.append("retention_days", retentionDays);

    setSubmitting(true);
    try {
      const data = await apiRequest<ResumeUploadResponse>("/profile/resume", {
        method: "POST",
        auth: true,
        body: formData,
        onColdStart: setWaking,
      });
      setResult(data);
    } catch (err) {
      setError(
        err instanceof ApiError ? err.message : "Upload failed. Please try a valid PDF under 5 MB.",
      );
    } finally {
      setSubmitting(false);
    }
  }

  if (hasToken === false) {
    return (
      <div className="max-w-lg mx-auto rounded-2xl border border-border bg-surface p-8 text-center">
        <h1 className="text-xl font-bold text-foreground">Log in to upload your resume</h1>
        <p className="mt-2 text-sm text-muted">
          Your resume and extracted skills are linked securely to your account.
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
    <div className="max-w-xl mx-auto">
      <ColdStartBanner visible={waking} />

      <div className="rounded-2xl border border-border bg-surface p-6 sm:p-8 shadow-xs">
        <h1 className="text-2xl font-bold tracking-tight text-foreground">Upload resume</h1>
        <p className="mt-1 text-sm text-muted">
          PDF only (max 5 MB). We extract skills for matching and automatically delete the raw PDF
          after your chosen retention period.
        </p>

        {error && (
          <div
            role="alert"
            aria-live="assertive"
            className="mt-4 rounded-lg border border-red-200 bg-red-50 px-3.5 py-2.5 text-sm text-red-800"
          >
            {error}
          </div>
        )}

        {result && (
          <div
            role="status"
            aria-live="polite"
            className="mt-4 rounded-xl border border-emerald-200 bg-emerald-50 p-4 text-sm text-emerald-950 space-y-2"
          >
            <p className="font-semibold">
              Uploaded {result.file_name} — found {result.skills_count} skills.
            </p>
            <p className="text-xs text-emerald-900">
              PDF auto-deletes on: {formatUtcTimestamp(result.expires_at)} ({result.retention_days} days)
            </p>
            {result.message && (
              <p className="rounded-md border border-amber-200 bg-amber-50 px-3 py-2 text-xs text-amber-900">
                {result.message}
              </p>
            )}
            <div className="pt-2 flex flex-wrap gap-3">
              <Link
                href="/for-you"
                className="inline-flex items-center min-h-[40px] rounded-lg bg-accent px-4 text-xs font-semibold text-white hover:bg-accent-hover"
              >
                Open For you feed →
              </Link>
              <Link
                href="/profile"
                className="inline-flex items-center min-h-[40px] rounded-lg border border-emerald-300 bg-white px-4 text-xs font-semibold text-emerald-900 hover:bg-emerald-100"
              >
                View extracted skills
              </Link>
            </div>
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-6">
          <div className="flex flex-col gap-1.5">
            <label htmlFor="resume-file" className="text-sm font-medium text-foreground">
              Resume PDF file
            </label>
            <input
              id="resume-file"
              name="file"
              type="file"
              accept="application/pdf,.pdf"
              required
              onChange={(e) => {
                setFile(e.target.files?.[0] || null);
                if (error) setError(null);
              }}
              className="block w-full rounded-lg border border-slate-300 bg-white p-2.5 text-sm text-foreground file:mr-4 file:rounded-md file:border-0 file:bg-teal-50 file:px-3 file:py-2 file:text-sm file:font-semibold file:text-accent hover:file:bg-teal-100"
            />
          </div>

          <fieldset className="space-y-2">
            <legend className="text-sm font-medium text-foreground">
              How long should we keep the PDF bytes?
            </legend>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
              {[
                { value: "10" as const, title: "10 days (default)", note: "Shortest retention window" },
                { value: "30" as const, title: "30 days", note: "Keep PDF longer for matching" },
              ].map((opt) => (
                <label
                  key={opt.value}
                  htmlFor={`retention-${opt.value}`}
                  className={`flex items-start gap-3 rounded-lg border p-3.5 cursor-pointer transition-colors ${
                    retentionDays === opt.value
                      ? "border-accent bg-teal-50/60"
                      : "border-border bg-white hover:bg-slate-50"
                  }`}
                >
                  <input
                    id={`retention-${opt.value}`}
                    type="radio"
                    name="retention_days"
                    value={opt.value}
                    checked={retentionDays === opt.value}
                    onChange={() => setRetentionDays(opt.value)}
                    className="mt-1 accent-accent"
                  />
                  <span>
                    <span className="block text-sm font-semibold text-foreground">{opt.title}</span>
                    <span className="block text-xs text-muted">{opt.note}</span>
                  </span>
                </label>
              ))}
            </div>
          </fieldset>

          <button
            type="submit"
            disabled={submitting}
            className="w-full min-h-[48px] rounded-lg bg-accent px-4 text-sm font-semibold text-white hover:bg-accent-hover disabled:opacity-60 transition-colors cursor-pointer"
          >
            {submitting ? "Uploading & extracting skills..." : "Upload and extract skills"}
          </button>
        </form>
      </div>
    </div>
  );
}
