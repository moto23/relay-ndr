import { useState } from "react";
import { Check, Copy } from "lucide-react";
import { AnimatePresence, motion, useReducedMotion } from "motion/react";

interface CopyButtonProps {
  value: string;
  label: string;
  compact?: boolean;
  className?: string;
}

export function CopyButton({
  value,
  label,
  compact = false,
  className = "",
}: CopyButtonProps) {
  const [copied, setCopied] = useState(false);
  const reducedMotion = useReducedMotion();

  async function handleCopy() {
    try {
      await navigator.clipboard.writeText(value);
      setCopied(true);
      window.setTimeout(() => setCopied(false), 1800);
    } catch {
      // Clipboard API unavailable in insecure context; keep button quiet.
    }
  }

  return (
    <button
      type="button"
      onClick={handleCopy}
      aria-label={copied ? `${label} copied` : `Copy ${label}`}
      title={copied ? "Copied" : `Copy ${label}`}
      className={`btn-press inline-flex shrink-0 cursor-pointer items-center gap-1.5 rounded-[var(--radius-control)] border border-border-default bg-surface-elevated px-2 py-1 text-xs font-medium text-ink-secondary hover:border-border-control hover:bg-surface-hover hover:text-ink-primary ${className}`}
    >
      <span className="relative inline-flex h-3.5 w-3.5 items-center justify-center">
        <AnimatePresence mode="wait" initial={false}>
          {copied ? (
            <motion.span
              key="check"
              initial={reducedMotion ? { opacity: 0 } : { opacity: 0, scale: 0.25, filter: "blur(4px)" }}
              animate={reducedMotion ? { opacity: 1 } : { opacity: 1, scale: 1, filter: "blur(0px)" }}
              exit={reducedMotion ? { opacity: 0 } : { opacity: 0, scale: 0.25, filter: "blur(4px)" }}
              transition={reducedMotion ? { duration: 0.12 } : { type: "spring", duration: 0.3, bounce: 0 }}
              className="inline-flex text-accent"
            >
              <Check className="h-3.5 w-3.5" strokeWidth={2.25} aria-hidden="true" />
            </motion.span>
          ) : (
            <motion.span
              key="copy"
              initial={reducedMotion ? { opacity: 0 } : { opacity: 0, scale: 0.25, filter: "blur(4px)" }}
              animate={reducedMotion ? { opacity: 1 } : { opacity: 1, scale: 1, filter: "blur(0px)" }}
              exit={reducedMotion ? { opacity: 0 } : { opacity: 0, scale: 0.25, filter: "blur(4px)" }}
              transition={reducedMotion ? { duration: 0.12 } : { type: "spring", duration: 0.3, bounce: 0 }}
              className="inline-flex"
            >
              <Copy className="h-3.5 w-3.5" strokeWidth={1.75} aria-hidden="true" />
            </motion.span>
          )}
        </AnimatePresence>
      </span>
      {compact ? null : <span>{copied ? "Copied" : "Copy"}</span>}
      <span className="sr-only" role="status">
        {copied ? `${label} copied to clipboard` : ""}
      </span>
    </button>
  );
}
