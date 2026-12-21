import { forwardRef, type ButtonHTMLAttributes, type ReactNode } from "react";
import { Loader2 } from "lucide-react";

type Variant = "primary" | "secondary" | "ghost" | "danger" | "danger-outline";
type Size = "sm" | "md" | "lg" | "icon";

interface ButtonProps extends ButtonHTMLAttributes<HTMLButtonElement> {
  variant?: Variant;
  size?: Size;
  loading?: boolean;
  icon?: ReactNode;
}

const VARIANT_CLASSES: Record<Variant, string> = {
  primary:
    "bg-accent text-ink-inverse border border-transparent hover:bg-accent-bright font-semibold",
  secondary:
    "bg-surface-elevated text-ink-primary border border-border-default hover:bg-surface-hover hover:border-border-control font-medium",
  ghost:
    "bg-transparent text-ink-secondary border border-transparent hover:bg-surface-hover hover:text-ink-primary font-medium",
  danger:
    "bg-coral-strong text-white border border-transparent hover:bg-coral hover:text-ink-inverse font-semibold",
  "danger-outline":
    "bg-coral-soft text-coral border border-coral-border hover:bg-coral/20 font-medium",
};

const SIZE_CLASSES: Record<Size, string> = {
  sm: "h-8 px-3 text-xs gap-1.5 rounded-[var(--radius-control)]",
  md: "h-10 px-4 text-sm gap-2 rounded-[var(--radius-control)]",
  lg: "h-11 px-5 text-sm gap-2 rounded-[var(--radius-control)]",
  icon: "h-9 w-9 p-0 rounded-[var(--radius-control)] justify-center",
};

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(
  function Button(
    {
      variant = "secondary",
      size = "md",
      loading = false,
      icon,
      disabled,
      className = "",
      type = "button",
      children,
      ...rest
    },
    ref,
  ) {
    const isDisabled = disabled || loading;
    return (
      <button
        ref={ref}
        type={type}
        disabled={isDisabled}
        aria-busy={loading || undefined}
        className={`btn-press inline-flex shrink-0 cursor-pointer items-center justify-center whitespace-nowrap select-none disabled:cursor-not-allowed disabled:opacity-50 ${VARIANT_CLASSES[variant]} ${SIZE_CLASSES[size]} ${className}`}
        {...rest}
      >
        {loading ? (
          <Loader2
            className="h-4 w-4 shrink-0 animate-spin"
            strokeWidth={2}
            aria-hidden="true"
          />
        ) : icon ? (
          <span className="inline-flex shrink-0" aria-hidden="true">
            {icon}
          </span>
        ) : null}
        {children}
      </button>
    );
  },
);
