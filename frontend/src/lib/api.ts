import { clearToken, getToken } from "./auth";
import { API_BASE_URL, COLD_START_DELAY_MS } from "./constants";
import { authHeader } from "./helpers.mjs";

export class ApiError extends Error {
  status: number;
  constructor(status: number, message: string) {
    super(message);
    this.status = status;
  }
}

interface RequestOptions extends RequestInit {
  auth?: boolean;
  onColdStart?: (waking: boolean) => void;
}

export async function apiRequest<T>(
  path: string,
  options: RequestOptions = {},
): Promise<T> {
  const { auth = false, onColdStart, headers: extraHeaders, ...rest } = options;
  const headers = new Headers(extraHeaders);

  if (auth) {
    const token = getToken();
    for (const [k, v] of Object.entries(authHeader(token))) {
      headers.set(k, v);
    }
  }

  let timer: ReturnType<typeof setTimeout> | null = null;
  if (onColdStart) {
    timer = setTimeout(() => onColdStart(true), COLD_START_DELAY_MS);
  }

  try {
    const res = await fetch(`${API_BASE_URL}${path}`, {
      ...rest,
      headers,
      cache: "no-store",
    });

    if (res.status === 401 && auth) {
      clearToken();
    }

    const contentType = res.headers.get("content-type") || "";
    const isJson = contentType.includes("application/json");
    const body = isJson ? await res.json() : await res.text();

    if (!res.ok) {
      const detail =
        typeof body === "object" && body !== null && "detail" in body
          ? String((body as { detail: unknown }).detail)
          : `Request failed with status ${res.status}.`;
      throw new ApiError(res.status, detail);
    }

    return body as T;
  } finally {
    if (timer) clearTimeout(timer);
    if (onColdStart) onColdStart(false);
  }
}
