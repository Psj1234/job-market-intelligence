export function buildQueryString(
  params?: Record<string, string | number | null | undefined>,
): string;

export function buildApplyUrl(apiBaseUrl: string, jobId: number | string): string;

export function formatUtcTimestamp(isoString: string | null | undefined): string;

export function getMatchTone(matchPct: number): {
  tone: "high" | "medium" | "low";
  label: string;
};

export function authHeader(
  token: string | null | undefined,
): Record<string, string>;
