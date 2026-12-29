import assert from "node:assert/strict";
import test from "node:test";

import {
  authHeader,
  buildApplyUrl,
  buildQueryString,
  formatUtcTimestamp,
  getMatchTone,
} from "../src/lib/helpers.mjs";

test("buildQueryString omits empty values and encodes parameters", () => {
  const qs = buildQueryString({
    q: "power bi",
    category: "data_analytics",
    location: "  Bengaluru  ",
    job_type: "",
    limit: 20,
    ignored: undefined,
  });
  assert.equal(qs, "?q=power+bi&category=data_analytics&location=Bengaluru&limit=20");
  assert.equal(buildQueryString({ category: "", location: "   " }), "");
});

test("buildApplyUrl strips trailing slash and builds /go/{id}", () => {
  assert.equal(buildApplyUrl("http://127.0.0.1:8000/", 42), "http://127.0.0.1:8000/go/42");
  assert.equal(
    buildApplyUrl("https://job-market-intelligence-zqzz.onrender.com", 7),
    "https://job-market-intelligence-zqzz.onrender.com/go/7",
  );
});

test("formatUtcTimestamp formats ISO dates in UTC and handles null", () => {
  assert.equal(formatUtcTimestamp(null), "Not available yet");
  assert.equal(formatUtcTimestamp("2026-12-29T18:30:00Z"), "2026-12-29 18:30 UTC");
  assert.equal(formatUtcTimestamp("not-a-date"), "Not available yet");
});

test("getMatchTone returns accessible label and tone by match score", () => {
  assert.equal(getMatchTone(82).tone, "high");
  assert.equal(getMatchTone(55).tone, "medium");
  assert.equal(getMatchTone(28).tone, "low");
});

test("authHeader returns Bearer header only when token exists", () => {
  assert.deepEqual(authHeader(null), {});
  assert.deepEqual(authHeader(""), {});
  assert.deepEqual(authHeader("abc.def.ghi"), { Authorization: "Bearer abc.def.ghi" });
});
