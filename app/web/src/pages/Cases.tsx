import { useEffect, useMemo, useState } from "react";
import { useLanguage, useOverview } from "../App";
import { api, AppError, notFound, type CaseSummary } from "../api";
import { Bar, Loaded, PageHeader, Pill } from "../components";
import { DataTable, type Column } from "../table";
import { enc, norm, useLoad } from "../lib";

export const CATS = ["direct", "alias", "wrapper", "runtime-config", "negative"];

export function CasesPage({ args, q }: { args: string[]; q: URLSearchParams }) {
  const [lang = "python", ...rest] = args;
  if (rest.length) throw notFound();
  const l = useLanguage(lang);
  const [load, retry] = useLoad(`cases/${l.lang}`, (signal) => api<CaseSummary[]>(`/api/cases?lang=${enc(l.lang)}`, { signal })
    .then((list) => { if (!Array.isArray(list)) throw new AppError("The app's case list looks wrong. Restart python3 -m app."); return list; }), { keep: true });
  return <Loaded load={load} retry={retry}>{(list) => <CaseList lang={l.lang} label={l.label} list={list} q={q} />}</Loaded>;
}

function CaseList({ lang, label, list, q }: { lang: string; label: string; list: CaseSummary[]; q: URLSearchParams }) {
  const ov = useOverview();
  const scanners = (ov.leaderboards[lang] ?? []).map((r) => r.scanner);
  const [text, setText] = useState((q.get("q") ?? "").slice(0, 200));
  const [cat, setCat] = useState(CATS.includes(q.get("c") ?? "") ? q.get("c")! : "");
  const [sel, setSel] = useState(scanners.includes(q.get("s") ?? "") ? q.get("s")! : "");

  useEffect(() => {  // keep the address in step so it can be shared or bookmarked; replaceState doesn't reload the page
    const qs = new URLSearchParams(Object.entries({ c: cat, q: text, s: sel }).filter(([, v]) => v));
    const s = qs.toString();
    window.history.replaceState(null, "", `#/cases/${enc(lang)}${s ? "?" + s : ""}`);
  }, [lang, text, cat, sel]);

  const shown = useMemo(() => {
    const t = norm(text);
    return list.filter((c) => (!cat || c.category === cat) && norm(c.id + (c.families ?? []).join("")).includes(t));
  }, [list, text, cat]);
  const total = scanners.length;
  const columns: Column<CaseSummary>[] = [
    { key: "id", header: "Case", rowHeader: true, sort: (c) => c.id, cell: (c) => c.id },
    { key: "category", header: "Category", sort: (c) => c.category, cell: (c) => <span className="dim">{c.category}</span> },
    { key: "families", header: "Algorithms", sort: (c) => (c.families ?? []).join(" "), csv: (c) => (c.families ?? []).join(" "),
      cell: (c) => (c.families ?? []).length ? c.families.map((f) => <Pill key={f}>{f}</Pill>) : <span className="dim">none (negative)</span> },
    { key: "found", header: "Found by", numeric: true, sort: (c) => (c.category === "negative" ? null : (c.found_by ?? []).length),
      cell: (c) => {
        const found = (c.found_by ?? []).length;
        return c.category === "negative" || !total ? <span className="dim">—</span> : <>{found} of {total}<Bar value={found} max={total} width={64} bad={!found} /></>;
      } },
  ];

  return (
    <>
      <PageHeader title={`${label} cases`} heading={`${label} cases`}
        subtitle={<>Every test program in the answer key. "Found by" counts the scanners that found at least one of its assets; negative cases have nothing to find.</>} />
      <section className="panel flush">
        <DataTable rows={shown} columns={columns} rowKey={(c) => c.id} caption={`${label} cases`} exportName={`groundtruth-pqc-${lang}-cases`}
          href={(c) => `#/case/${enc(lang)}/${enc(c.id)}${sel ? "?s=" + enc(sel) : ""}`}
          empty='No cases match. Clear the filter or pick "all categories".'
          toolbar={<>
            <input type="search" aria-label="Filter by case name or algorithm" placeholder="Filter by name or algorithm" size={26}
              maxLength={200} autoComplete="off" value={text} onChange={(e) => setText(e.target.value)} />
            <select aria-label="Language" value={lang} onChange={(e) => { window.location.hash = `#/cases/${enc(e.target.value)}`; }}>
              {ov.languages.map((x) => <option key={x.lang} value={x.lang}>{x.label}</option>)}
            </select>
            <select aria-label="Category" value={cat} onChange={(e) => setCat(e.target.value)}>
              <option value="">All categories</option>
              {CATS.map((c) => <option key={c} value={c}>{c}</option>)}
            </select>
            <select aria-label="Scanner to open cases with" value={sel} onChange={(e) => setSel(e.target.value)}>
              <option value="">Open cases with…</option>
              {scanners.map((x) => <option key={x} value={x}>{ov.names[x] ?? x}</option>)}
            </select>
            <span className="dim" aria-live="polite">{shown.length} of {list.length}</span>
          </>} />
      </section>
    </>
  );
}
