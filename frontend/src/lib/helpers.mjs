/**
 * Build a URL query string while omitting null, undefined, and blank values.
 */
export function buildQueryString(params = {}) {
  const sp = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value === null || value === undefined) continue;
    const text = String(value).trim();
    if (!text) continue;
    sp.set(key, text);
  }
  const encoded = sp.toString();
  return encoded ? `?${encoded}` : "";
}

/**
 * Build the tracked apply-redirect URL for a job posting.
 */
export function buildApplyUrl(apiBaseUrl, jobId) {
  const base = String(apiBaseUrl || "").replace(/\/+$/, "");
  return `${base}/go/${jobId}`;
}

/**
 * Format an ISO timestamp string in UTC as YYYY-MM-DD HH:MM UTC.
 */
export function formatUtcTimestamp(isoString) {
  if (!isoString) return "Not available yet";
  const date = new Date(isoString);
  if (Number.isNaN(date.getTime())) return "Not available yet";
  const year = date.getUTCFullYear();
  const month = String(date.getUTCMonth() + 1).padStart(2, "0");
  const day = String(date.getUTCDate()).padStart(2, "0");
  const hours = String(date.getUTCHours()).padStart(2, "0");
  const mins = String(date.getUTCMinutes()).padStart(2, "0");
  return `${year}-${month}-${day} ${hours}:${mins} UTC`;
}

/**
 * Return an accessible tone and label for a 0-100 match percentage.
 */
export function getMatchTone(matchPct) {
  const score = Number(matchPct) || 0;
  if (score >= 70) {
    return { tone: "high", label: "Strong match" };
  }
  if (score >= 45) {
    return { tone: "medium", label: "Moderate match" };
  }
  return { tone: "low", label: "Stretch role" };
}

/**
 * Build an Authorization header object when a JWT token is available.
 */
export function authHeader(token) {
  if (!token || typeof token !== "string" || !token.trim()) {
    return {};
  }
  return { Authorization: `Bearer ${token.trim()}` };
}
