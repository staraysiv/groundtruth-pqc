import { useEffect, useMemo, useState } from "react";
import { useLanguage, useOverview } from "../App";
import { api, AppError, notFound, type CaseSummary } from "../api";
import { Bar, Heading, LinkRow, Loaded, Pill, Table } from "../components";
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

  return (
    <>
      <Heading title={`${label} cases`}>Cases</Heading>
      <p className="lead">
        Every test program in the answer key. "Found by" counts the scanners that found at least one of its assets; negative
        cases have nothing to find.
      </p>
      <div className="row">
        <select aria-label="Language" value={lang} onChange={(e) => { window.location.hash = `#/cases/${enc(e.target.value)}`; }}>
          {ov.languages.map((x) => <option key={x.lang} value={x.lang}>{x.label}</option>)}
        </select>
        <select aria-label="Category" value={cat} onChange={(e) => setCat(e.target.value)}>
          <option value="">all categories</option>
          {CATS.map((c) => <option key={c}>{c}</option>)}
        </select>
        <input type="search" aria-label="Filter by case name or algorithm" placeholder="filter by name or algorithm" size={28}
          maxLength={200} autoComplete="off" value={text} onChange={(e) => setText(e.target.value)} />
        <select aria-label="Scanner to open cases with" value={sel} onChange={(e) => setSel(e.target.value)}>
          <option value="">open with scanner…</option>
          {scanners.map((s) => <option key={s} value={s}>{ov.names[s] ?? s}</option>)}
        </select>
        <span className="dim" aria-live="polite">{shown.length} of {list.length}</span>
      </div>
      <Table caption={`${label} cases`} empty='No cases match. Clear the filter or pick "all categories".'
        head={<><th scope="col">Case</th><th scope="col">Category</th><th scope="col">Algorithms</th><th scope="col">Found by</th></>}>
        {shown.map((c) => {
          const href = `#/case/${enc(lang)}/${enc(c.id)}${sel ? "?s=" + enc(sel) : ""}`;
          const found = (c.found_by ?? []).length;
          return (
            <LinkRow key={c.id} href={href}>
              <td><a className="go" href={href}>{c.id}</a></td>
              <td className="dim">{c.category}</td>
              <td>{(c.families ?? []).length ? c.families.map((f) => <Pill key={f}>{f}</Pill>) : <span className="dim">none (negative)</span>}</td>
              <td>{c.category === "negative" || !total ? <span className="dim">—</span>
                : <>{found} of {total}<Bar value={found} max={total} width={80} bad={!found} /></>}</td>
            </LinkRow>
          );
        })}
      </Table>
    </>
  );
}
