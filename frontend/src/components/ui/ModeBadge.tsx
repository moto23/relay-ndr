import { FlaskConical, Radio } from "lucide-react";

export function ModeBadge({
  demo,
  compact = false,
}: {
  demo: boolean;
  compact?: boolean;
}) {
  if (demo) {
    return (
      <span
        className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border border-amber-border bg-amber-soft px-2.5 py-1 text-xs font-semibold text-amber"
        title="Synthetic demo mode uses an isolated schema, local classifier, and no TMS dispatcher. Write-backs stay queued."
      >
        <FlaskConical className="h-3.5 w-3.5 shrink-0" strokeWidth={2} aria-hidden="true" />
        <span>{compact ? "Demo" : "Synthetic demo"}</span>
      </span>
    );
  }
  return (
    <span
      className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border border-accent-border bg-accent-soft px-2.5 py-1 text-xs font-semibold text-accent"
      title="Live mode scoped to the configured operations source."
    >
      <Radio className="h-3.5 w-3.5 shrink-0" strokeWidth={2} aria-hidden="true" />
      <span>Live</span>
    </span>
  );
}
