export function ColdStartBanner({ visible }: { visible: boolean }) {
  if (!visible) return null;
  return (
    <div
      role="status"
      aria-live="polite"
      className="mb-4 rounded-lg border border-amber-200 bg-amber-50 px-4 py-3 text-sm text-amber-900"
    >
      Waking up the free-tier API — this can take 20–50 seconds on the first request. Thanks for waiting!
    </div>
  );
}
