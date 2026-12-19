import { useEffect, useState } from "react";
import { AppError } from "./api";

// ---- formatting -----------------------------------------------------------------------------

export const num = (x: unknown): number => (typeof x === "number" && Number.isFinite(x) ? x : 0);
export const pct = (x: unknown): string => (typeof x === "number" && Number.isFinite(x) ? `${Math.round(x * 100)}%` : "—");
// Five equal score bands, 0–20% … 80–100%; null when there's no score
export const grade = (x: unknown): number | null => (typeof x === "number" && Number.isFinite(x) ? Math.min(4, Math.max(0, Math.floor(x * 5))) : null);
export const BANDS = ["0–20%", "20–40%", "40–60%", "60–80%", "80–100%"];
export const enc = encodeURIComponent;
export const norm = (x: string) => x.toLowerCase().replace(/[-_\s]/g, "");

// ---- hash routing: #/<page>/<args>?<query> ----------------------------------------------------

export interface Route { path: string; parts: string[]; q: URLSearchParams }

export function parseHash(hash: string): Route {
  const raw = hash.replace(/^#\/?/, "");
  const at = raw.indexOf("?");
  const path = at < 0 ? raw : raw.slice(0, at);
  let parts: string[];
  try {
    parts = path.split("/").filter(Boolean).map(decodeURIComponent);
  } catch {
    parts = ["\u0000"]; // a malformed %-escape: no page matches it
  }
  return { path, parts, q: new URLSearchParams(at < 0 ? "" : raw.slice(at + 1)) };
}

export function useRoute(): Route {
  const [hash, setHash] = useState(() => window.location.hash);
  useEffect(() => {
    const on = () => setHash(window.location.hash);
    window.addEventListener("hashchange", on);
    return () => window.removeEventListener("hashchange", on);
  }, []);
  return parseHash(hash);
}

// ---- loading data: stale answers are dropped, errors kept for the page to show -----------------

export type Load<T> = { state: "loading" } | { state: "ready"; data: T } | { state: "error"; error: unknown };

const cache = new Map<string, unknown>();
export const clearCache = () => cache.clear();  // for tests

export function useLoad<T>(key: string, fetcher: (signal: AbortSignal) => Promise<T>, { keep = false } = {}): [Load<T>, () => void] {
  const [attempt, setAttempt] = useState(0);
  const [load, setLoad] = useState<Load<T>>(() => (keep && cache.has(key) ? { state: "ready", data: cache.get(key) as T } : { state: "loading" }));
  useEffect(() => {
    if (keep && cache.has(key)) {
      setLoad({ state: "ready", data: cache.get(key) as T });
      return;
    }
    const ctl = new AbortController();
    setLoad({ state: "loading" });
    fetcher(ctl.signal).then(
      (data) => { if (!ctl.signal.aborted) { if (keep) cache.set(key, data); setLoad({ state: "ready", data }); } },
      (error) => { if (!ctl.signal.aborted) setLoad({ state: "error", error }); },
    );
    return () => ctl.abort(); // the person moved on: this answer is no longer wanted
    // fetcher is left out on purpose: key names what is fetched
  }, [key, attempt]);
  return [load, () => { cache.delete(key); setAttempt((a) => a + 1); }];
}

export const isAppError = (e: unknown): e is AppError => e instanceof AppError;

export type Theme = "light" | "dark";
/** The theme the person picked last; light unless they chose dark. Storage can be blocked, so it never throws. */
export function savedTheme(): Theme {
  const asked = new URLSearchParams(location.search).get("theme");  // ?theme=dark opens the page dark, as the demo recorder does
  if (asked === "dark" || asked === "light") return asked;
  try { return localStorage.getItem("theme") === "dark" ? "dark" : "light"; } catch { return "light"; }
}
export function applyTheme(t: Theme) {
  document.documentElement.dataset.theme = t;
  try { localStorage.setItem("theme", t); } catch { /* the choice lasts until the page closes */ }
}
