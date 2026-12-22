import { Layers, Radio } from "lucide-react";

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
        className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-full bg-surface-elevated px-2.5 py-0.5 text-[0.6875rem] font-semibold tracking-[0.01em] text-ink-secondary"
        title="Changes are simulated in this private workspace."
      >
        <Layers className="h-3 w-3 shrink-0" strokeWidth={2} aria-hidden="true" />
        <span>{compact ? "Simulation" : "Simulated deliveries"}</span>
      </span>
    );
  }
  return (
    <span
      className="inline-flex items-center gap-1.5 whitespace-nowrap rounded-full border border-accent-border bg-accent-soft px-2.5 py-0.5 text-[0.6875rem] font-semibold tracking-[0.01em] text-accent"
      title="Live mode scoped to the configured operations source."
    >
      <Radio className="h-3 w-3 shrink-0" strokeWidth={2} aria-hidden="true" />
      <span>Live</span>
    </span>
  );
}
