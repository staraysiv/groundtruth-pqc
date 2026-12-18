import { useEffect, useId, useMemo, useRef, useState } from "react";
import { useOverview } from "./App";
import { api, type CaseSummary, type Overview } from "./api";
import { enc, norm } from "./lib";

export interface Hit { group: "Scanners" | "Algorithms" | "Cases"; label: string; detail: string; href: string }

const LIMIT = { Scanners: 5, Algorithms: 6, Cases: 8 };

/** What the search box offers for `text`: scanners by name, algorithms by language, then cases. */
export function searchHits(text: string, ov: Overview, cases: Record<string, CaseSummary[]>): Hit[] {
  const t = norm(text.trim());
  if (!t) return [];
  const label = (lang: string) => ov.languages.find((l) => l.lang === lang)?.label ?? lang;
  const hits: Hit[] = [];

  for (const [sc, name] of Object.entries(ov.names)) {
    if (!norm(name + sc).includes(t)) continue;
    const boards = ov.languages
      .map((l) => ({ l, f1: ov.leaderboards[l.lang]?.find((r) => r.scanner === sc)?.overall?.f1 }))
      .filter((x) => x.f1 != null)
      .sort((a, b) => (b.f1 ?? 0) - (a.f1 ?? 0));
    const best = boards[0];
    if (best) hits.push({ group: "Scanners", label: name, detail: `reads ${boards.map((b) => b.l.label).join(", ")}`, href: `#/board/${enc(best.l.lang)}` });
  }

  const families = new Map<string, Map<string, number>>();  // family -> language -> cases
  for (const [lang, list] of Object.entries(cases)) for (const c of list) for (const f of c.families ?? []) {
    if (!norm(f).includes(t)) continue;
    const m = families.get(f) ?? new Map<string, number>();
    m.set(lang, (m.get(lang) ?? 0) + 1);
    families.set(f, m);
  }
  for (const [f, m] of [...families].sort((a, b) => (norm(a[0]) === t ? -1 : 0) - (norm(b[0]) === t ? -1 : 0) || a[0].localeCompare(b[0])))
    for (const [lang, n] of m) hits.push({ group: "Algorithms", label: `${f} in ${label(lang)}`, detail: `${n} case${n === 1 ? "" : "s"}`, href: `#/cases/${enc(lang)}?q=${enc(f)}` });

  for (const [lang, list] of Object.entries(cases)) for (const c of list)
    if (norm(c.id).includes(t)) hits.push({ group: "Cases", label: c.id, detail: `${label(lang)}, ${c.category}`, href: `#/case/${enc(lang)}/${enc(c.id)}` });

  const count = { Scanners: 0, Algorithms: 0, Cases: 0 };
  return hits.filter((h) => ++count[h.group] <= LIMIT[h.group]);
}

export function Search() {
  const ov = useOverview();
  const [text, setText] = useState("");
  const [open, setOpen] = useState(false);
  const [active, setActive] = useState(0);
  const [cases, setCases] = useState<Record<string, CaseSummary[]> | null>(null);
  const [failed, setFailed] = useState(false);
  const input = useRef<HTMLInputElement>(null);
  const id = useId();

  const loadCases = () => {  // the case lists load the first time the box is used
    if (cases || failed) return;
    Promise.all(ov.languages.map((l) => api<CaseSummary[]>(`/api/cases?lang=${enc(l.lang)}`).then((list) => [l.lang, Array.isArray(list) ? list : []] as const)))
      .then((pairs) => setCases(Object.fromEntries(pairs)), () => setFailed(true));
  };

  useEffect(() => {
    const onKey = (e: KeyboardEvent) => {
      const typing = e.target instanceof Element && e.target.closest("input, textarea, select, [contenteditable]");
      if ((e.key === "k" && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !typing)) {
        e.preventDefault();
        input.current?.focus();
        input.current?.select();
      }
    };
    window.addEventListener("keydown", onKey);
    return () => window.removeEventListener("keydown", onKey);
  }, []);

  const hits = useMemo(() => searchHits(text, ov, cases ?? {}), [text, ov, cases]);
  useEffect(() => setActive(0), [text]);
  const go = (h: Hit | undefined) => {
    if (!h) return;
    window.location.hash = h.href;
    setOpen(false);
    setText("");
    input.current?.blur();
  };
  const show = open && text.trim() !== "";

  return (
    <div className="search" onBlur={(e) => { if (!e.currentTarget.contains(e.relatedTarget as Node)) setOpen(false); }}>
      <input ref={input} type="search" role="combobox" aria-label="Search cases, algorithms and scanners" placeholder="Search cases, algorithms, scanners"
        aria-expanded={show} aria-controls={`${id}-list`} aria-autocomplete="list" aria-activedescendant={show && hits[active] ? `${id}-${active}` : undefined}
        value={text} maxLength={100} autoComplete="off" spellCheck={false}
        onFocus={() => { loadCases(); setOpen(true); }}
        onChange={(e) => { setText(e.target.value); setOpen(true); }}
        onKeyDown={(e) => {
          if (e.key === "ArrowDown") { e.preventDefault(); setActive((a) => Math.min(a + 1, hits.length - 1)); }
          else if (e.key === "ArrowUp") { e.preventDefault(); setActive((a) => Math.max(a - 1, 0)); }
          else if (e.key === "Enter") { e.preventDefault(); go(hits[active]); }
          else if (e.key === "Escape") { setOpen(false); input.current?.blur(); }
        }} />
      <kbd className="search-key" aria-hidden="true">/</kbd>
      {show && (
        <div className="search-pop">
          <ul id={`${id}-list`} role="listbox" aria-label="Results">
            {hits.map((h, i) => (
              <li key={h.href + i} id={`${id}-${i}`} role="option" aria-selected={i === active} className={i === active ? "on" : undefined}
                onMouseEnter={() => setActive(i)} onMouseDown={(e) => { e.preventDefault(); go(h); }}>
                {(i === 0 || hits[i - 1]!.group !== h.group) && <span className="search-group">{h.group}</span>}
                <span className="search-label">{h.label}</span><span className="search-detail">{h.detail}</span>
              </li>
            ))}
          </ul>
          {!hits.length && <p className="search-none">{failed ? "Couldn't load the cases to search. Is python3 -m app still running?" : !cases ? "Loading…" : `Nothing matches "${text.trim()}".`}</p>}
        </div>
      )}
    </div>
  );
}
