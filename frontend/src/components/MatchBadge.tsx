import { getMatchTone } from "@/lib/helpers.mjs";

export function MatchBadge({ matchPct }: { matchPct: number }) {
  const { tone, label } = getMatchTone(matchPct);
  const styles =
    tone === "high"
      ? "bg-emerald-50 text-emerald-800 border-emerald-200"
      : tone === "medium"
        ? "bg-amber-50 text-amber-800 border-amber-200"
        : "bg-slate-100 text-slate-700 border-slate-200";

  return (
    <span
      className={`inline-flex items-center gap-1.5 rounded-full border px-2.5 py-1 text-xs font-semibold whitespace-nowrap ${styles}`}
    >
      <span>{matchPct.toFixed(1)}%</span>
      <span className="font-normal opacity-80">· {label}</span>
    </span>
  );
}
