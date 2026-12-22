import { useEffect } from "react";
import { useSearchParams } from "react-router-dom";
import { KNOWN_REASONS, KNOWN_STATUSES, LANGUAGES } from "./status";

// Only synthetic reviewer filters belong in the URL. Never serialize tokens or chat.
export function useReviewFilters(reviewer: boolean) {
  const [params, setParams] = useSearchParams();
  const read = (key: string) => reviewer ? params.get(key) ?? "" : "";
  return {
    status: KNOWN_STATUSES.find(s => s === read("status")) ?? "",
    language: LANGUAGES.find(l => l.value === read("language"))?.value ?? ("" as const),
    reason: KNOWN_REASONS.find(r => r === read("reason")) ?? "",
    brand: read("brand").slice(0, 64),
    limit: Number(read("limit")),
    offset: Number(read("offset")),
    setParams,
  };
}

export function useSaveFilters(
  reviewer: boolean,
  setParams: ReturnType<typeof useSearchParams>[1],
  values: Record<string, string | number>,
) {
  const query = new URLSearchParams();
  for (const [key, value] of Object.entries(values)) {
    if (value) query.set(key, String(value));
  }
  const search = query.toString();
  useEffect(() => {
    if (reviewer && search !== window.location.search.slice(1)) {
      setParams(search, { replace: true, preventScrollReset: true });
    }
  }, [search, setParams, reviewer]);
}
