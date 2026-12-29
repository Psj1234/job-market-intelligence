export function SkillChips({
  matched = [],
  missing = [],
}: {
  matched?: string[];
  missing?: string[];
}) {
  if (matched.length === 0 && missing.length === 0) {
    return (
      <p className="text-xs text-muted">No tracked skill keywords detected in this posting.</p>
    );
  }

  return (
    <div className="flex flex-wrap gap-1.5">
      {matched.map((skill) => (
        <span
          key={`m-${skill}`}
          className="inline-flex items-center gap-1 rounded-md border border-emerald-200 bg-emerald-50 px-2 py-0.5 text-xs font-medium text-emerald-800"
        >
          <span aria-hidden="true">+</span>
          {skill}
        </span>
      ))}
      {missing.map((skill) => (
        <span
          key={`x-${skill}`}
          className="inline-flex items-center gap-1 rounded-md border border-slate-200 bg-slate-50 px-2 py-0.5 text-xs font-medium text-slate-600"
        >
          <span aria-hidden="true">−</span>
          {skill}
        </span>
      ))}
    </div>
  );
}
