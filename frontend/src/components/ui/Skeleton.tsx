export function Skeleton({ className = "" }: { className?: string }) {
  return (
    <div
      className={`skeleton rounded-[var(--radius-control)] ${className}`}
      aria-hidden="true"
    />
  );
}
