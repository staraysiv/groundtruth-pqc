import { useEffect, useState } from "react";
import { useLanguage } from "../App";
import { api, AppError, notFound, type History, type HistoryPoint, type HistoryScanner } from "../api";
import { Loaded, PageHeader, Pill, Score } from "../components";
import { enc, num, pct, useLoad } from "../lib";
import { DataTable, type Column } from "../table";

const DROP = 0.005;  // smaller moves are rounding, not a change worth flagging
const pts = (x: number | null | undefined) => (x == null ? "—" : `${x > 0 ? "+" : x < 0 ? "−" : "±"}${Math.abs(Math.round(x * 1000) / 10)} pts`);
const last = (s: HistoryScanner) => s.points[s.points.length - 1]!;  // only scanners with runs are listed
const worst = (s: HistoryScanner) => s.points.reduce<HistoryPoint | null>((w, p) => (p.change != null && p.change < (w?.change ?? 0) ? p : w), null);
const caseOf = (asset: string) => asset.split("@")[1]?.split("/")[1] ?? "";

/** F1 over the runs, one hue, a dot per run. A drop gets the danger colour on its dot. */
export function Trend({ points, width, height, axis = false, label }: {
  points: HistoryPoint[]; width: number; height: number; axis?: boolean; label: string;
}) {
  const [hover, setHover] = useState<number | null>(null);
  const left = axis ? 34 : 4, right = 6, top = 6, bottom = axis ? 20 : 4;
  const w = width - left - right, h = height - top - bottom;
  const x = (i: number) => left + (points.length > 1 ? (i / (points.length - 1)) * w : w / 2);
  const y = (v: number | null | undefined) => top + (1 - num(v)) * h;
  const line = points.map((p, i) => `${i ? "L" : "M"}${x(i).toFixed(1)},${y(p.overall.f1).toFixed(1)}`).join("");
  const end = points[points.length - 1];
  const every = Math.ceil(points.length / 8);  // at most about eight commit labels, however many runs
  return (
    <svg className="trend" viewBox={`0 0 ${width} ${height}`} width={width} height={height} role="img"
      aria-label={`${label}: F1 ${points.map((p) => pct(p.overall.f1)).join(", ")}, oldest first`}>
      {axis && [0, 0.5, 1].map((t) => (
        <g key={t}>
          <line className="grid" x1={left} x2={width - right} y1={y(t)} y2={y(t)} />
          <text className="tick" x={left - 6} y={y(t)} textAnchor="end" dominantBaseline="central">{t * 100}%</text>
        </g>
      ))}
      <path className="line" d={line} />
      {points.map((p, i) => {
        const drop = p.change != null && p.change < -DROP;
        const show = axis || i === points.length - 1 || drop;
        return (
          <g key={i} onMouseEnter={() => setHover(i)} onMouseLeave={() => setHover(null)}>
            {axis && <rect className="hit" x={x(i) - Math.max(2, Math.min(12, w / points.length / 2))} y={0} width={Math.max(4, Math.min(24, w / points.length))} height={height} />}
            {show && <circle className={drop ? "dot drop" : "dot"} cx={x(i)} cy={y(p.overall.f1)} r={hover === i ? 5 : axis ? 4 : 2.5} />}
            {axis && (i % every === 0 || i === points.length - 1) && (i === points.length - 1 || points.length - 1 - i >= every / 2) && <text className="tick" x={x(i)} y={height - 4} textAnchor={i === 0 ? "start" : i === points.length - 1 ? "end" : "middle"}>{p.commit}</text>}
            <title>{`${p.date} ${p.commit}: F1 ${pct(p.overall.f1)} (${pts(p.change)}). ${p.subject}`}</title>
          </g>
        );
      })}
      {axis && end && <text className="value" x={x(points.length - 1) - 8} y={y(end.overall.f1) - 10} textAnchor="end">{pct(end.overall.f1)}</text>}
    </svg>
  );
}

function Why({ p }: { p: HistoryPoint }) {
  return (
    <>
      {p.causes.map((c) => c === "answer key"
        ? <Pill key={c} kind="label" title="The corpus or labels changed, so the scanner was scored on different cases">
            Answer key changed{p.added_cases ? `, +${p.added_cases} cases` : ""}{p.removed_cases ? `, −${p.removed_cases} cases` : ""}</Pill>
        : c === "scanner"
          ? <Pill key={c} kind="warn" title={`${p.previous_version} → ${p.version}`}>Scanner changed</Pill>
          : c === "your change"
            ? <Pill key={c} kind="warn" title="Same scanner version and answer key, a different commit under test">Your commit</Pill>
            : <Pill key={c}>{c === "first run" ? "First run" : c === "re-run" ? "Re-run" : "Scorer or re-run"}</Pill>)}
    </>
  );
}

function Assets({ lang, scanner, title, items, kind }: { lang: string; scanner: string; title: string; items: string[]; kind: "good" | "bad" }) {
  if (!items.length) return null;
  return (
    <details className="assets">
      <summary><Pill kind={kind}>{items.length}</Pill> {title}</summary>
      <ul>{items.map((a) => <li key={a}><a href={`#/case/${enc(lang)}/${enc(caseOf(a))}?s=${enc(scanner)}`}><code>{a}</code></a></li>)}</ul>
    </details>
  );
}

export function HistoryPage({ args, q }: { args: string[]; q: URLSearchParams }) {
  const [lang = "python", ...rest] = args;
  if (rest.length) throw notFound();
  const l = useLanguage(lang);
  const [load, retry] = useLoad(`history/${l.lang}`, (signal) => api<History>(`/api/history?lang=${enc(l.lang)}`, { signal })
    .then((h) => { if (!Array.isArray(h.scanners)) throw new AppError("The app's history looks wrong. Restart python3 -m app."); return h; }), { keep: true });
  return <Loaded load={load} retry={retry}>{(h) => <HistoryView lang={l.lang} label={l.label} h={h} q={q} />}</Loaded>;
}

function HistoryView({ lang, label, h, q }: { lang: string; label: string; h: History; q: URLSearchParams }) {
  const scanners = h.scanners.filter((s) => s.points.length);
  const byF1 = [...scanners].sort((a, b) => Number(b.source === "gate") - Number(a.source === "gate") || num(last(b).overall.f1) - num(last(a).overall.f1));
  const sel = scanners.find((s) => s.scanner === q.get("s")) ?? byF1[0];
  useEffect(() => {
    if (sel && q.get("s") !== sel.scanner) window.history.replaceState(null, "", `#/history/${enc(lang)}?s=${enc(sel.scanner)}`);
  }, [lang, sel, q]);

  const columns: Column<HistoryScanner>[] = [
    { key: "name", header: "Scanner", rowHeader: true, sort: (s) => s.name, cell: (s) => <>{s === sel ? <b>{s.name}</b> : s.name}{s.source === "gate" && <> <Pill kind="label">your gate runs</Pill></>}</> },
    { key: "f1", header: "F1 now", numeric: true, sort: (s) => last(s).overall.f1, csv: (s) => num(last(s).overall.f1), cell: (s) => <Score value={last(s).overall.f1} /> },
    { key: "trend", header: "F1 over time", cell: (s) => <Trend points={s.points} width={128} height={28} label={s.name} /> },
    { key: "change", header: "Last change", numeric: true, sort: (s) => last(s).change, csv: (s) => last(s).change,
      cell: (s) => { const c = last(s).change; return c != null && c < -DROP ? <Pill kind="bad">{pts(c)}</Pill> : <span className="dim">{pts(c)}</span>; } },
    { key: "worst", header: "Biggest drop", numeric: true, sort: (s) => worst(s)?.change ?? 0, csv: (s) => worst(s)?.change ?? "",
      cell: (s) => { const w = worst(s); return w ? <span title={w.subject}>{pts(w.change)} <span className="dim">at {w.commit}</span></span> : <span className="dim">none</span>; } },
    { key: "runs", header: "Runs", numeric: true, sort: (s) => s.points.length, cell: (s) => s.points.length },
  ];

  const runs = sel ? [...sel.points].reverse() : [];
  const runColumns: Column<HistoryPoint>[] = [
    { key: "commit", header: "Commit", sort: (p) => p.time ?? p.date, csv: (p) => `${p.commit} ${p.time ?? p.date}`,
      cell: (p) => <>{p.run_url ? <a href={p.run_url} target="_blank" rel="noopener noreferrer" title="Open the CI run"><code>{p.commit}</code></a> : <code>{p.commit}</code>}
        <small className="under">{p.time ? p.time.replace("T", " ").replace("Z", " UTC") : p.date}</small></> },
    { key: "subject", header: sel?.source === "gate" ? "Run" : "Benchmark change", rowHeader: true, sort: (p) => p.subject,
      cell: (p) => <span className="wrap">{p.subject}<small className="under">{p.version}</small></span> },
    { key: "f1", header: "F1", numeric: true, sort: (p) => p.overall.f1, csv: (p) => num(p.overall.f1), cell: (p) => <Score value={p.overall.f1} /> },
    { key: "change", header: "Change", numeric: true, sort: (p) => p.change, csv: (p) => p.change,
      cell: (p) => p.change != null && p.change < -DROP ? <Pill kind="bad">{pts(p.change)}</Pill>
        : p.change != null && p.change > DROP ? <Pill kind="good">{pts(p.change)}</Pill> : <span className="dim">{pts(p.change)}</span> },
    { key: "why", header: "Why it moved", sort: (p) => p.causes.join(" "), csv: (p) => p.causes.join("; "), cell: (p) => <Why p={p} /> },
    { key: "assets", header: "Assets", sort: (p) => p.lost.length - p.gained.length,
      csv: (p) => `lost ${p.lost.length}, found ${p.gained.length}, new false alarms ${p.new_false_alarms.length}`,
      cell: (p) => (p.lost.length + p.gained.length + p.new_false_alarms.length + p.fixed_false_alarms.length) ? <>
        <Assets lang={lang} scanner={sel!.scanner} title="no longer found" items={p.lost} kind="bad" />
        <Assets lang={lang} scanner={sel!.scanner} title="new false alarms" items={p.new_false_alarms} kind="bad" />
        <Assets lang={lang} scanner={sel!.scanner} title="newly found" items={p.gained} kind="good" />
        <Assets lang={lang} scanner={sel!.scanner} title="false alarms gone" items={p.fixed_false_alarms} kind="good" />
      </> : <span className="dim">same as before</span> },
  ];

  return (
    <>
      <PageHeader title={`${label} score history`}
        subtitle={<>Each scanner's F1 at every benchmark release that changed its result, and at every gate run of your own scanners.
          A move is put down to the answer key (new or changed cases), the scanner (a new version or settings), your commit, or none
          of these, with the assets it stopped or started finding in the cases both runs scored.</>} />
      {h.unreadable_lines > 0 && <section className="panel"><p>{h.unreadable_lines} lines of the gate history files couldn't be read and are left out.</p></section>}
      {!h.gate_files && scanners.length > 0 && (
        <section className="panel"><p>To follow your own scanner here, add <code>--history gate-history.jsonl --name "my scanner"</code> to
          its gate runs, keep that file between runs, and start the app with <code>python3 -m app --gate-history gate-history.jsonl</code>.</p></section>
      )}
      {!scanners.length ? (
        <section className="panel"><p>No history to show. It comes from the git history of <code>results/</code>, so run the app
          from a git checkout of the repository rather than a downloaded copy.</p></section>
      ) : <>
        <section className="panel flush">
          <DataTable rows={byF1} columns={columns} rowKey={(s) => s.scanner} caption={`${label} scanners over time`}
            exportName={`groundtruth-pqc-${lang}-history`} href={(s) => `#/history/${enc(lang)}?s=${enc(s.scanner)}`} maxHeight={false} empty="No scanner has a history yet." />
        </section>
        {sel && (
          <section className="panel" aria-labelledby="runs-title">
            <div className="panel-head">
              <h3 id="runs-title">{sel.name}</h3>
              <p>F1 at each run, oldest on the left; a red dot is a drop. Hover a dot for its commit. The table lists every run, newest first.</p>
            </div>
            <figure className="chart-panel trend-big"><Trend points={sel.points} width={720} height={200} axis label={sel.name} /></figure>
            <DataTable rows={runs} columns={runColumns} rowKey={(p) => p.key} caption={`${sel.name} runs`}
              exportName={`groundtruth-pqc-${lang}-${sel.scanner}-runs`} maxHeight={false} empty="No runs." />
          </section>
        )}
      </>}
    </>
  );
}
