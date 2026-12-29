"use client";

import { CATEGORY_OPTIONS, JOB_TYPE_OPTIONS } from "@/lib/constants";

export interface JobFilters {
  category: string;
  location: string;
  job_type: string;
}

export function FilterBar({
  filters,
  onChange,
  onSubmit,
  submitLabel = "Apply filters",
  showQuery = false,
  query = "",
  onQueryChange,
  disabled = false,
}: {
  filters: JobFilters;
  onChange: (next: JobFilters) => void;
  onSubmit: () => void;
  submitLabel?: string;
  showQuery?: boolean;
  query?: string;
  onQueryChange?: (q: string) => void;
  disabled?: boolean;
}) {
  function handleFormSubmit(e: React.FormEvent<HTMLFormElement>) {
    e.preventDefault();
    onSubmit();
  }

  return (
    <search>
      <form
        onSubmit={handleFormSubmit}
        className="rounded-xl border border-border bg-surface p-4 shadow-xs"
      >
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 items-end">
          {showQuery && (
            <div className="flex flex-col gap-1.5 sm:col-span-2 lg:col-span-1">
              <label htmlFor="filter-query" className="text-sm font-medium text-foreground">
                Keyword
              </label>
              <input
                id="filter-query"
                name="q"
                type="search"
                required
                value={query}
                onChange={(e) => onQueryChange?.(e.target.value)}
                placeholder="e.g. power bi, analyst"
                autoCorrect="off"
                autoCapitalize="none"
                spellCheck={false}
                className="min-h-[44px] w-full rounded-lg border border-slate-300 bg-white px-3 text-foreground"
              />
            </div>
          )}

          <div className="flex flex-col gap-1.5">
            <label htmlFor="filter-category" className="text-sm font-medium text-foreground">
              Category
            </label>
            <select
              id="filter-category"
              name="category"
              value={filters.category}
              onChange={(e) => onChange({ ...filters, category: e.target.value })}
              className="min-h-[44px] w-full rounded-lg border border-slate-300 bg-white px-3 text-foreground"
            >
              {CATEGORY_OPTIONS.map((opt) => (
                <option key={opt.value || "all"} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          <div className="flex flex-col gap-1.5">
            <label htmlFor="filter-location" className="text-sm font-medium text-foreground">
              Location
            </label>
            <input
              id="filter-location"
              name="location"
              type="text"
              value={filters.location}
              onChange={(e) => onChange({ ...filters, location: e.target.value })}
              placeholder="e.g. Bengaluru, Mumbai"
              className="min-h-[44px] w-full rounded-lg border border-slate-300 bg-white px-3 text-foreground"
            />
          </div>

          <div className="flex flex-col gap-1.5">
            <label htmlFor="filter-job-type" className="text-sm font-medium text-foreground">
              Job type
            </label>
            <select
              id="filter-job-type"
              name="job_type"
              value={filters.job_type}
              onChange={(e) => onChange({ ...filters, job_type: e.target.value })}
              className="min-h-[44px] w-full rounded-lg border border-slate-300 bg-white px-3 text-foreground"
            >
              {JOB_TYPE_OPTIONS.map((opt) => (
                <option key={opt.value || "all"} value={opt.value}>
                  {opt.label}
                </option>
              ))}
            </select>
          </div>

          {!showQuery && (
            <button
              type="submit"
              disabled={disabled}
              className="min-h-[44px] rounded-lg bg-accent px-4 text-sm font-semibold text-white hover:bg-accent-hover disabled:opacity-60 transition-colors cursor-pointer"
            >
              {submitLabel}
            </button>
          )}
        </div>

        {showQuery && (
          <div className="mt-4 flex justify-end">
            <button
              type="submit"
              disabled={disabled}
              className="min-h-[44px] rounded-lg bg-accent px-5 text-sm font-semibold text-white hover:bg-accent-hover disabled:opacity-60 transition-colors cursor-pointer"
            >
              {submitLabel}
            </button>
          </div>
        )}
      </form>
    </search>
  );
}
