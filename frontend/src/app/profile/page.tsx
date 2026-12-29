"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { ColdStartBanner } from "@/components/ColdStartBanner";
import { SkillChips } from "@/components/SkillChips";
import { ApiError, apiRequest } from "@/lib/api";
import { getToken } from "@/lib/auth";
import { formatUtcTimestamp } from "@/lib/helpers.mjs";
import type { ResumeMetadata, UserOut, UserSkillsResponse } from "@/lib/types";

export default function ProfilePage() {
  const [hasToken, setHasToken] = useState<boolean | null>(null);
  const [user, setUser] = useState<UserOut | null>(null);
  const [resume, setResume] = useState<ResumeMetadata | null>(null);
  const [skills, setSkills] = useState<string[]>([]);
  const [loading, setLoading] = useState(false);
  const [deleting, setDeleting] = useState(false);
  const [waking, setWaking] = useState(false);
  const [message, setMessage] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const tokenPresent = Boolean(getToken());
    setHasToken(tokenPresent);
    if (!tokenPresent) return;

    setLoading(true);
    Promise.all([
      apiRequest<UserOut>("/auth/me", { auth: true, onColdStart: setWaking }),
      apiRequest<UserSkillsResponse>("/profile/skills", { auth: true }),
      apiRequest<ResumeMetadata>("/profile/resume", { auth: true }).catch((err) => {
        if (err instanceof ApiError && err.status === 404) return null;
        throw err;
      }),
    ])
      .then(([me, skillRes, resumeRes]) => {
        setUser(me);
        setSkills(skillRes.skills);
        setResume(resumeRes);
      })
      .catch((err) => {
        if (err instanceof ApiError && err.status === 401) {
          setHasToken(false);
        } else {
          setError(err instanceof ApiError ? err.message : "Could not load your profile.");
        }
      })
      .finally(() => setLoading(false));
  }, []);

  async function handleDeleteNow() {
    setDeleting(true);
    setError(null);
    setMessage(null);
    try {
      const res = await apiRequest<{ message: string }>("/profile/resume", {
        method: "DELETE",
        auth: true,
        onColdStart: setWaking,
      });
      setResume(null);
      setSkills([]);
      setMessage(res.message);
    } catch (err) {
      setError(err instanceof ApiError ? err.message : "Could not delete resume.");
    } finally {
      setDeleting(false);
    }
  }

  if (hasToken === false) {
    return (
      <div className="max-w-lg mx-auto rounded-2xl border border-border bg-surface p-8 text-center">
        <h1 className="text-xl font-bold text-foreground">Log in to view your profile</h1>
        <Link
          href="/login"
          className="mt-5 inline-flex items-center min-h-[44px] rounded-lg bg-accent px-5 text-sm font-semibold text-white hover:bg-accent-hover"
        >
          Log in
        </Link>
      </div>
    );
  }

  return (
    <div className="max-w-2xl mx-auto space-y-6">
      <div>
        <h1 className="text-2xl font-bold tracking-tight text-foreground">Your profile</h1>
        {user && <p className="mt-1 text-sm text-muted">Signed in as {user.email}</p>}
      </div>

      <ColdStartBanner visible={waking} />

      {error && (
        <div role="alert" className="rounded-lg border border-red-200 bg-red-50 px-4 py-3 text-sm text-red-800">
          {error}
        </div>
      )}

      {message && (
        <div
          role="status"
          aria-live="polite"
          className="rounded-xl border border-amber-200 bg-amber-50 p-4 text-sm text-amber-950 space-y-2"
        >
          <p className="font-medium">{message}</p>
          <Link
            href="/upload"
            className="inline-flex items-center min-h-[38px] rounded-lg bg-accent px-4 text-xs font-semibold text-white hover:bg-accent-hover"
          >
            Upload a new resume
          </Link>
        </div>
      )}

      {loading ? (
        <p role="status" className="text-sm text-muted">
          Loading profile...
        </p>
      ) : (
        <>
          <section className="rounded-xl border border-border bg-surface p-6 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <h2 className="text-base font-semibold text-foreground">Stored resume</h2>
              <Link href="/upload" className="text-sm font-medium text-accent hover:underline">
                {resume ? "Replace PDF" : "Upload PDF"}
              </Link>
            </div>

            {resume ? (
              <div className="space-y-3">
                <dl className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
                  <div>
                    <dt className="text-xs text-muted">File name</dt>
                    <dd className="font-medium text-foreground">{resume.file_name}</dd>
                  </div>
                  <div>
                    <dt className="text-xs text-muted">PDF expires</dt>
                    <dd className="font-medium text-foreground">
                      {formatUtcTimestamp(resume.expires_at)}
                    </dd>
                  </div>
                </dl>
                <div className="pt-2">
                  <button
                    type="button"
                    disabled={deleting}
                    onClick={handleDeleteNow}
                    className="inline-flex items-center min-h-[42px] rounded-lg border border-red-300 bg-white px-4 text-sm font-semibold text-red-700 hover:bg-red-50 disabled:opacity-60 transition-colors cursor-pointer"
                  >
                    {deleting ? "Deleting..." : "Delete now"}
                  </button>
                  <p className="mt-1.5 text-xs text-muted">
                    Deletes both the stored PDF and your extracted skills immediately.
                  </p>
                </div>
              </div>
            ) : (
              <p className="text-sm text-muted">
                No resume PDF is currently stored. Upload a new resume to refresh your matches.
              </p>
            )}
          </section>

          <section className="rounded-xl border border-border bg-surface p-6 space-y-3">
            <h2 className="text-base font-semibold text-foreground">
              Extracted skills ({skills.length})
            </h2>
            {skills.length > 0 ? (
              <SkillChips matched={skills} missing={[]} />
            ) : (
              <p className="text-sm text-muted">
                No skills on file yet. Upload a PDF resume to extract skills.
              </p>
            )}
          </section>
        </>
      )}
    </div>
  );
}
