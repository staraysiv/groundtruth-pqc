// Talking to python3 -m app. Every failure becomes an AppError with a message written for the person using the page.

export const MAX_UPLOAD = 64 * 2 ** 20;
const TIMEOUT_MS = 30_000;

export class AppError extends Error {
  readonly retry: boolean;
  readonly notFound: boolean;
  constructor(message: string, { retry = true, notFound = false } = {}) {
    super(message);
    this.retry = retry;
    this.notFound = notFound;
  }
}

export const notFound = (message = "There is no page at this address.") => new AppError(message, { retry: false, notFound: true });

export async function api<T>(path: string, init: RequestInit = {}): Promise<T> {
  const ctl = new AbortController();
  const timer = setTimeout(() => ctl.abort(), TIMEOUT_MS);
  const outer = init.signal;
  outer?.addEventListener("abort", () => ctl.abort());
  try {
    let r: Response;
    try {
      r = await fetch(path, { ...init, signal: ctl.signal, cache: "no-store" });
    } catch (e) {
      if (outer?.aborted) throw e;
      throw new AppError((e as Error).name === "AbortError" ? "The app took more than 30 seconds to answer."
        : "Can't reach the app. Is python3 -m app still running in a terminal? Start it again, then try again.");
    }
    let body: unknown = null;
    try { body = await r.json(); } catch { /* not JSON */ }
    if (!r.ok || body === null || typeof body !== "object") {
      const msg = (body as { error?: string } | null)?.error || `The app sent an answer this page can't read (HTTP ${r.status}).`;
      throw r.status === 404 && body !== null ? notFound(msg) : new AppError(msg, { retry: r.status >= 500 || body === null });
    }
    return body as T;
  } finally {
    clearTimeout(timer);
  }
}

// ---- shapes the server sends --------------------------------------------------------------

export interface Rates { tp?: number; fp?: number; fn?: number; precision?: number | null; recall?: number | null; f1?: number | null }
export interface Language { lang: string; label: string; cases: number; assets: number }
export interface BoardRow {
  scanner: string; name: string; version: string; overall: Rates;
  categories: Record<string, number | null | undefined>; negative_fp: number;
  cbom: { valid: boolean; errors: number } | null;
}
export interface Overview {
  languages: Language[];
  leaderboards: Record<string, BoardRow[]>;
  crosscheck: { total: number; hits: Record<string, number> };
  names: Record<string, string>;
}
export interface CaseSummary { id: string; category: string; families: string[]; found_by: string[] }
export interface Asset { family: string; file: string; at: [string, number][]; optional: boolean; note: string; primitive: string }
export interface Finding { file: string; line: number; family: string | null; raw: string; status: "matched" | "false alarm" | "unclassified" }
export interface ScannerOnCase { name: string; tp: number; fn: number; fp: number; misses: string[]; findings: Finding[] }
export interface CaseDetail {
  lang: string; id: string; category: string; files: Record<string, string>; assets: Asset[]; scanners: Record<string, ScannerOnCase>;
}
export interface ScoreCase { case: string; category: string; tp: number; fn: number; fp: number }
export interface LanguageScore { overall: Rates; rank: number; of: number; cases: ScoreCase[]; unclassified: number }
export interface ScoreResult {
  format: string; findings: number; outside_corpus: number;
  languages: Record<string, LanguageScore>;
  cbom?: { valid?: boolean; errors?: number; skipped?: boolean };
}

export interface HistoryPoint {
  key: string; time?: string; run_url?: string;
  commit: string; date: string; subject: string; version: string; answer_key: string; overall: Rates;
  causes: string[]; change: number | null; previous_version: string; added_cases: number; removed_cases: number;
  lost: string[]; gained: string[]; new_false_alarms: string[]; fixed_false_alarms: string[];
}
export interface HistoryScanner { scanner: string; name: string; source: "gate" | "benchmark"; points: HistoryPoint[] }
export interface History { lang: string; scanners: HistoryScanner[]; gate_files: number; unreadable_lines: number }

export function checkOverview(o: Overview): Overview {
  if (!Array.isArray(o.languages) || !o.leaderboards || !o.names) throw new AppError("The app's results look incomplete. Restart python3 -m app.");
  for (const l of o.languages) o.leaderboards[l.lang] ??= [];
  o.crosscheck ??= { total: 0, hits: {} };
  return o;
}
