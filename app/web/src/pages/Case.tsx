import { useState } from "react";
import { useLanguage, useOverview } from "../App";
import { api, AppError, notFound, type Asset, type CaseDetail, type Finding, type ScannerOnCase } from "../api";
import { Loaded, PageHeader, Pill } from "../components";
import { enc, num, useLoad } from "../lib";

export function CasePage({ args, q }: { args: string[]; q: URLSearchParams }) {
  const [lang, id, ...rest] = args;
  if (!id || rest.length) throw notFound();
  const l = useLanguage(lang);
  const [load, retry] = useLoad(`case/${l.lang}/${id}`, (signal) => api<CaseDetail>(`/api/case?lang=${enc(l.lang)}&id=${enc(id)}`, { signal })
    .then((d) => {
      if (!d.files || !d.scanners || !Array.isArray(d.assets)) throw new AppError("The app's answer for this case looks wrong. Restart python3 -m app.");
      if (!Object.keys(d.files).length) throw new AppError("This case has no files.", { retry: false });
      return d;
    }), { keep: true });
  return <Loaded load={load} retry={retry}>{(d) => <CaseView d={d} label={l.label} scanner={q.get("s")} />}</Loaded>;
}

const NONE: ScannerOnCase = { name: "no scanner", findings: [], misses: [], tp: 0, fn: 0, fp: 0 };
const STATUS = { matched: "good", "false alarm": "bad", unclassified: "warn" } as const;

function Badge({ x }: { x: ScannerOnCase }) {
  if (!x.tp && !x.fn && !x.fp) return <Pill kind="good">clean</Pill>;
  return <>
    {x.tp > 0 && <Pill kind="good">{num(x.tp)} found</Pill>}
    {x.fn > 0 && <Pill kind="bad">{num(x.fn)} missed</Pill>}
    {x.fp > 0 && <Pill kind="warn">{num(x.fp)} false</Pill>}
  </>;
}

function CaseView({ d, label, scanner }: { d: CaseDetail; label: string; scanner: string | null }) {
  const ov = useOverview();
  const order = (ov.leaderboards[d.lang] ?? []).map((r) => r.scanner).filter((k) => d.scanners[k]);
  const sel = scanner && d.scanners[scanner] ? scanner : order[0];
  const s = (sel && d.scanners[sel]) || NONE;
  const files = Object.keys(d.files);
  const [file, setFile] = useState(files[0]!);  // kept while switching scanners: this view stays mounted for the case

  const labels = new Map<number, Asset[]>();
  for (const a of d.assets) for (const [f, ln] of a.at ?? []) if (f === file) labels.set(ln, [...(labels.get(ln) ?? []), a]);
  const found = new Map<number, Finding[]>();
  for (const f of s.findings ?? []) if (f.file === file) found.set(f.line, [...(found.get(f.line) ?? []), f]);
  const misses = (s.misses ?? []).map((m) => String(m).split("@")[0]);
  const required = d.assets.filter((a) => !a.optional);

  return (
    <>
      <PageHeader title={d.id} tag={<Pill>{d.category}</Pill>}
        subtitle={required.length ? required.map((a, i) => (
          <span key={i}>{i > 0 && "; "}<b>{a.family}</b> ({a.primitive}){a.note && `: ${a.note}`}</span>
        )) : "No crypto to find: any report here is a false alarm."}
        actions={<a className="btn-secondary" href={`#/cases/${enc(d.lang)}${sel ? "?s=" + enc(sel) : ""}`}>All {label} cases</a>} />
      <div className="split">
        <nav className="side" aria-label="Scanners">
          {order.length ? order.map((k) => (
            <a key={k} href={`#/case/${enc(d.lang)}/${enc(d.id)}?s=${enc(k)}`} aria-current={k === sel ? "true" : undefined}>
              <span>{d.scanners[k]!.name}</span><span><Badge x={d.scanners[k]!} /></span>
            </a>
          )) : <p className="dim pad">No scanner has results for this language.</p>}
        </nav>
        <div className="panel flush code-panel">
          <div className="tabs" role="group" aria-label="Files">
            {files.map((f) => <button key={f} aria-pressed={f === file} onClick={() => setFile(f)}>{f}</button>)}
          </div>
          <div className="code" tabIndex={0} aria-label={`Source of ${file}`}>
            {String(d.files[file] ?? "").split("\n").map((src, i) => {
              const n = i + 1, labs = labels.get(n) ?? [], fs = found.get(n) ?? [];
              return (
                <div key={n} className={labs.length ? "lab" : undefined}>
                  <div className="ln"><span className="no">{n}</span><span className="src">{src || " "}</span></div>
                  {(labs.length > 0 || fs.length > 0) && (
                    <div className={fs.some((f) => f.status === "false alarm") && !labs.length ? "ann false" : "ann"}><span className="no" />
                      <span>
                        {labs.map((a, j) => <Pill key={"l" + j} kind="label" title={a.note}>answer key: {a.family}{a.optional ? " (optional)" : ""}</Pill>)}
                        {fs.map((f, j) => <Pill key={"f" + j} kind={STATUS[f.status] ?? "warn"} title={f.raw}>{f.family || f.raw}: {f.status}</Pill>)}
                      </span>
                    </div>
                  )}
                </div>
              );
            })}
          </div>
          <p className="legend pad">
            Highlighted lines are where the answer key places an asset. Tags show what <b>{s.name}</b> reported: green matched
            an asset, red is a false alarm, amber is a name the scorer can't map to an algorithm.
            {misses.length > 0 && ` Missed: ${misses.join(", ")}.`}
          </p>
        </div>
      </div>
    </>
  );
}
