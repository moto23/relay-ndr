const dateTimeFormatter = new Intl.DateTimeFormat(undefined, {
  month: "short",
  day: "numeric",
  hour: "2-digit",
  minute: "2-digit",
});

const fullDateTimeFormatter = new Intl.DateTimeFormat(undefined, {
  year: "numeric",
  month: "short",
  day: "numeric",
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
});

const timeOnlyFormatter = new Intl.DateTimeFormat(undefined, {
  hour: "2-digit",
  minute: "2-digit",
  second: "2-digit",
});

const numberFormatter = new Intl.NumberFormat();

const pctFormatter = new Intl.NumberFormat(undefined, {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

export function formatCount(value: number): string {
  return numberFormatter.format(value);
}

export function formatPct(value: number | null): string {
  if (value === null || Number.isNaN(value)) return "Unavailable";
  return `${pctFormatter.format(value)}%`;
}

export function formatDuration(seconds: number | null): string {
  if (seconds === null || Number.isNaN(seconds)) return "Unavailable";
  if (seconds < 0) return "Unavailable";
  if (seconds < 60) {
    return `${Math.round(seconds)}s`;
  }
  const totalSeconds = Math.round(seconds);
  const hours = Math.floor(totalSeconds / 3600);
  const minutes = Math.floor((totalSeconds % 3600) / 60);
  const secs = totalSeconds % 60;
  if (hours > 0) {
    return `${hours}h ${minutes}m`;
  }
  return secs > 0 ? `${minutes}m ${secs}s` : `${minutes}m`;
}

export function formatTimestamp(iso: string | null): string {
  if (!iso) return "Unknown";
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return "Unknown";
  return dateTimeFormatter.format(parsed);
}

export function formatFullTimestamp(iso: string | null): string {
  if (!iso) return "Unknown";
  const parsed = new Date(iso);
  if (Number.isNaN(parsed.getTime())) return "Unknown";
  return fullDateTimeFormatter.format(parsed);
}

export function formatClock(ms: number): string {
  return timeOnlyFormatter.format(new Date(ms));
}

export function shortId(id: string, chars = 8): string {
  if (id.length <= chars) return id;
  return `${id.slice(0, chars)}…`;
}

/**
 * Computes candidate re-attempt dates for today through +3 days,
 * skipping Sundays to mirror backend valid_day rules.
 */
export function getReattemptDateBounds(): {
  min: string;
  max: string;
  defaultDay: string;
} {
  const formatter = new Intl.DateTimeFormat("en-CA", {
    timeZone: "Asia/Kolkata",
    year: "numeric",
    month: "2-digit",
    day: "2-digit",
  });

  const toIso = (date: Date) => formatter.format(date);
  const now = new Date();
  const min = toIso(now);
  const maxDate = new Date(now.getTime() + 3 * 86_400_000);
  const max = toIso(maxDate);

  let defaultDay = min;
  for (let offset = 1; offset <= 3; offset += 1) {
    const candidate = new Date(now.getTime() + offset * 86_400_000);
    const weekday = new Intl.DateTimeFormat("en-US", {
      timeZone: "Asia/Kolkata",
      weekday: "short",
    }).format(candidate);
    if (weekday !== "Sun") {
      defaultDay = toIso(candidate);
      break;
    }
  }
  return { min, max, defaultDay };
}

export function isSundayInIST(isoDate: string): boolean {
  if (!/^\d{4}-\d{2}-\d{2}$/.test(isoDate)) return false;
  const date = new Date(`${isoDate}T12:00:00+05:30`);
  if (Number.isNaN(date.getTime())) return false;
  return (
    new Intl.DateTimeFormat("en-US", {
      timeZone: "Asia/Kolkata",
      weekday: "short",
    }).format(date) === "Sun"
  );
}

export function createUuid(): string {
  if (typeof crypto !== "undefined" && typeof crypto.randomUUID === "function") {
    return crypto.randomUUID();
  }
  // Fallback RFC 4122 v4 generator using crypto.getRandomValues
  const bytes = new Uint8Array(16);
  crypto.getRandomValues(bytes);
  bytes[6] = ((bytes[6] ?? 0) & 0x0f) | 0x40;
  bytes[8] = ((bytes[8] ?? 0) & 0x3f) | 0x80;
  const hex = Array.from(bytes, (b) => b.toString(16).padStart(2, "0")).join("");
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

export function isValidUuid(value: string): boolean {
  return /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(
    value.trim(),
  );
}
