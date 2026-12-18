import { useEffect, useRef, useState } from "react";
import { useOverview } from "../App";
import { api, AppError, MAX_UPLOAD, notFound, type ScoreResult } from "../api";
import { PageHeader } from "../components";
import { DataTable, type Column } from "../table";
import type { ScoreCase } from "../api";
import { enc, num, pct } from "../lib";

type State =
  | { kind: "idle" }
  | { kind: "busy"; label: string }
  | { kind: "error"; message: string }
  | { kind: "done"; label: string; note: string; result: ScoreResult };

const capital = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

/** Checks the file before sending: empty, too big or unreadable files never reach the server. */
export async function readUpload(blob: Blob | undefined, label: string): Promise<ArrayBuffer> {
  if (!blob || !blob.size) throw new AppError(`${label || "This file"} is empty.`);
  if (blob.size > MAX_UPLOAD) throw new AppError(`${label} is ${(blob.size / 2 ** 20).toFixed(1)} MB; the limit is 64 MB.`);
  try {
    return await blob.arrayBuffer();
  } catch {
    throw new AppError(`Couldn't read ${label}. If it's a folder, drop the scanner's output file instead.`);
  }
}

export function ScorePage({ args }: { args: string[] }) {
  const [arg, ...rest] = args;
  if ((arg && arg !== "sample") || rest.length) throw notFound();
  const ov = useOverview();
  const [lang, setLang] = useState("auto");
  const [state, setState] = useState<State>({ kind: "idle" });
  const [over, setOver] = useState(false);
  const last = useRef<{ blob: Blob; label: string } | null>(null);
  const token = useRef(0);
  const live = useRef<HTMLDivElement>(null);

  const run = async (blob: Blob | undefined, label: string, note = "", forLang = lang) => {
    const my = ++token.current;
    try {
      const body = await readUpload(blob, label);
      last.current = { blob: blob!, label };
      setState({ kind: "busy", label });
      const result = await api<ScoreResult>(`/api/score?lang=${enc(forLang)}`, { method: "POST", body, headers: { "Content-Type": "application/json" } });
      if (my !== token.current) return;  // a newer file replaced this one
      setState({ kind: "done", label, note, result });
      const first = Object.values(result.languages ?? {})[0];
      if (live.current) live.current.textContent = first ? `Scored ${label}: F1 ${pct(first.overall?.f1)}` : `Scored ${label}`;
    } catch (e) {
      if (my !== token.current) return;
      if (!(e instanceof AppError)) throw e;
      setState({ kind: "error", message: capital(e.message) });
    }
  };

  const take = (files: FileList | null | undefined, items?: DataTransferItemList) => {
    if (!files?.length) return;
    if (items?.[0]?.webkitGetAsEntry?.()?.isDirectory) {
      setState({ kind: "error", message: "That's a folder. Drop the scanner's output file (a .json or .sarif) instead." });
      return;
    }
    run(files[0], files[0]!.name, files.length > 1 ? `Only the first of the ${files.length} files was scored.` : "");
  };

  const trySample = async () => {
    try {
      run(new Blob([JSON.stringify(await api<object>("/api/sample"))]), "sample-cbom.json");
    } catch (e) {
      if (!(e instanceof AppError)) throw e;
      setState({ kind: "error", message: e.message });
    }
  };

  useEffect(() => {  // a file dropped anywhere on this page is taken in
    const onDrop = (e: DragEvent) => take(e.dataTransfer?.files, e.dataTransfer?.items);
    window.addEventListener("drop", onDrop);
    return () => window.removeEventListener("drop", onDrop);
  });
  useEffect(() => { if (arg === "sample") trySample(); }, []);  // once, when #/score/sample opens
  useEffect(() => { document.body.classList.toggle("busy", state.kind === "busy"); return () => document.body.classList.remove("busy"); }, [state.kind]);

  const busy = state.kind === "busy";
  return (
    <>
      <PageHeader title="Score your scanner"
        subtitle={<>Run any crypto scanner on the <code>corpus/</code> folder (or one language inside it), then drop its CycloneDX CBOM or
          SARIF file here. It's scored against the same answer key as the leaderboard, on this machine: nothing is uploaded anywhere.</>} />
      <section className="panel">
      <div className="row">
        <label>Language{" "}
          <select value={lang} disabled={busy} onChange={(e) => { setLang(e.target.value); if (last.current) run(last.current.blob, last.current.label, "", e.target.value); }}>
            <option value="auto">detect from paths</option>
            {ov.languages.map((l) => <option key={l.lang} value={l.lang}>{l.label}</option>)}
          </select>
        </label>
        <button disabled={busy} onClick={trySample}>Try a sample CBOM</button>
        <span className="dim">(PQBlocks cbom-scanner on the Python cases)</span>
      </div>
      <label className={`drop ${over ? "over" : ""}`} onDragOver={() => setOver(true)} onDragLeave={() => setOver(false)} onDrop={() => setOver(false)}>
        <input type="file" className="sr" disabled={busy} accept=".json,.sarif,.cdx,application/json"
          onChange={(e) => { take(e.target.files); e.target.value = ""; }} />
        <b>Drop a CBOM or SARIF file</b><br />or click to choose one (up to 64 MB)
      </label>
      </section>
      <div ref={live} className="sr" aria-live="polite" />
      {state.kind === "busy" && <p className="dim">Scoring {state.label}…</p>}
      {state.kind === "error" && <div className="notice" role="alert"><p className="flush">{state.message}</p></div>}
      {state.kind === "done" && <Result r={state.result} label={state.label} note={state.note} />}
    </>
  );
}

const CASE_COLUMNS: Column<ScoreCase>[] = [
  { key: "case", header: "Case", rowHeader: true, sort: (c) => c.case, cell: (c) => c.case },
  { key: "category", header: "Category", sort: (c) => c.category, cell: (c) => <span className="dim">{c.category}</span> },
  { key: "tp", header: "Found", numeric: true, sort: (c) => c.tp, cell: (c) => c.tp || "" },
  { key: "fn", header: "Missed", numeric: true, sort: (c) => c.fn, cell: (c) => c.fn ? <span className="miss">{c.fn}</span> : "" },
  { key: "fp", header: "False alarms", numeric: true, sort: (c) => c.fp, cell: (c) => c.fp ? <span className="miss">{c.fp}</span> : "" },
];

function Result({ r, label, note }: { r: ScoreResult; label: string; note: string }) {
  const ov = useOverview();
  const cbom = !r.cbom ? "" : r.cbom.skipped ? "; CBOM schema check skipped (pip install jsonschema to add it)"
    : `; CBOM ${r.cbom.valid ? "valid CycloneDX 1.6" : `invalid: ${num(r.cbom.errors)} schema errors`}`;
  return (
    <>
      <p className="legend">
        {label}: {r.format}, {num(r.findings)} findings{r.outside_corpus ? `, ${num(r.outside_corpus)} outside the corpus (not scored)` : ""}{cbom}{note && `. ${note}`}
      </p>
      {Object.entries(r.languages ?? {}).map(([lang, x]) => {
        const L = ov.languages.find((l) => l.lang === lang) ?? { label: lang };
        const o = x.overall ?? {};
        return (
          <section key={lang}>
            <h2>{L.label}</h2>
            <div className="big">
              <div className="card score"><b>{pct(o.f1)}</b><small>F1, rank {num(x.rank)} of {num(x.of)} with the leaderboard</small></div>
              <div className="card"><b>{pct(o.precision)}</b><small>precision: {num(o.tp)} right, {num(o.fp)} false alarms</small></div>
              <div className="card"><b>{pct(o.recall)}</b><small>recall: {num(o.tp)} of {num(o.tp) + num(o.fn)} assets</small></div>
            </div>
            {x.unclassified > 0 && <p className="legend">{num(x.unclassified)} findings name something the scorer can't map to an algorithm; they count as neither right nor wrong.</p>}
            <DataTable rows={x.cases ?? []} columns={CASE_COLUMNS} rowKey={(c) => c.case} caption={`${L.label} result by case`}
              exportName={`groundtruth-pqc-score-${lang}-${label.replace(/\.[^.]*$/, "")}`} href={(c) => `#/case/${enc(lang)}/${enc(c.case)}`}
              initialSort={{ key: "fn", dir: "desc" }} empty="No findings in this language's cases." />
          </section>
        );
      })}
    </>
  );
}
