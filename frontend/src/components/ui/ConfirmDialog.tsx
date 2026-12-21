import { useEffect, useId, useRef, type ReactNode } from "react";
import { X } from "lucide-react";
import { Button } from "./Button";

interface ConfirmDialogProps {
  open: boolean;
  title: string;
  description: ReactNode;
  confirmLabel: string;
  cancelLabel?: string;
  tone?: "primary" | "danger";
  loading?: boolean;
  onConfirm: () => void;
  onClose: () => void;
}

export function ConfirmDialog({
  open,
  title,
  description,
  confirmLabel,
  cancelLabel = "Cancel",
  tone = "primary",
  loading = false,
  onConfirm,
  onClose,
}: ConfirmDialogProps) {
  const titleId = useId();
  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) return;
    if (open && !dialog.open) {
      dialog.showModal();
    } else if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  return (
    <dialog
      ref={dialogRef}
      onCancel={(e) => {
        if (loading) {
          e.preventDefault();
          return;
        }
        onClose();
      }}
      onClick={(e) => {
        if (e.target === dialogRef.current && !loading) {
          onClose();
        }
      }}
      aria-labelledby={titleId}
      className="m-auto w-[min(28rem,calc(100%-2rem))] rounded-[var(--radius-panel)] border border-border-default bg-surface p-0 text-ink-primary shadow-[var(--shadow-overlay)] overscroll-contain"
    >
      <div className="p-5">
        <div className="flex items-start justify-between gap-3">
          <h2
            id={titleId}
            className="text-base font-semibold leading-snug text-ink-primary"
          >
            {title}
          </h2>
          <Button
            variant="ghost"
            size="icon"
            onClick={onClose}
            disabled={loading}
            aria-label="Close dialog"
            className="-me-2 -mt-1.5 h-8 w-8"
          >
            <X className="h-4 w-4" strokeWidth={2} />
          </Button>
        </div>
        <div className="mt-3 text-sm leading-relaxed text-ink-secondary">
          {description}
        </div>
        <div className="mt-6 flex flex-wrap justify-end gap-2">
          <Button variant="secondary" onClick={onClose} disabled={loading}>
            {cancelLabel}
          </Button>
          <Button
            variant={tone === "danger" ? "danger" : "primary"}
            onClick={onConfirm}
            loading={loading}
          >
            {confirmLabel}
          </Button>
        </div>
      </div>
    </dialog>
  );
}
