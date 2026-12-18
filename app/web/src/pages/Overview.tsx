import { useMemo } from "react";
import { useOverview } from "../App";
import { F1Chart } from "../chart";
import { GradeLegend, PageHeader, Score, Stat } from "../components";
import { enc, num } from "../lib";
import { DataTable, type Column } from "../table";

interface Row { scanner: string; name: string; f1: Record<string, number | null | undefined>; cc: number | undefined; sum: number }

export function OverviewPage() {
  const ov = useOverview();
  const langs = ov.languages, cc = ov.crosscheck;
  const rows = useMemo<Row[]>(() => {
    const f1: Record<string, Record<string, number | null | undefined>> = {};
    for (const l of langs) for (const r of ov.leaderboards[l.lang] ?? []) (f1[r.scanner] ??= {})[l.lang] = r.overall?.f1;
    return Object.entries(f1).map(([scanner, v]) => ({
      scanner, name: ov.names[scanner] ?? scanner, f1: v, cc: cc.hits[scanner], sum: langs.reduce((s, l) => s + num(v[l.lang]), 0),
    }));
  }, [ov, langs, cc]);
  const best = Object.fromEntries(langs.map((l) => [l.lang, Math.max(0, ...rows.map((r) => num(r.f1[l.lang])))]));
  const ccBest = Math.max(0, ...rows.map((r) => num(r.cc)));
  const columns: Column<Row>[] = [
    { key: "name", header: "Scanner", rowHeader: true, sort: (r) => r.name, cell: (r) => r.name },
    ...langs.map((l): Column<Row> => ({
      key: l.lang, header: `${l.label} F1`, numeric: true, sort: (r) => r.f1[l.lang], csv: (r) => r.f1[l.lang] == null ? "" : Math.round(num(r.f1[l.lang]) * 1000) / 10,
      cell: (r) => r.f1[l.lang] == null ? <span className="dim" title="doesn't read this language">—</span>
        : <Score value={r.f1[l.lang]} best={num(r.f1[l.lang]) > 0 && r.f1[l.lang] === best[l.lang]} />,
    })),
    ...(cc.total > 0 ? [{ key: "cc", header: `CryptoAPI-Bench (of ${num(cc.total)})`, numeric: true, sort: (r: Row) => r.cc,
      cell: (r: Row) => r.cc == null ? "—" : <span className={r.cc === ccBest && ccBest > 0 ? "best" : undefined}>{r.cc}</span> }] : []),
    { key: "sum", header: "Sum of F1", numeric: true, sort: (r) => r.sum, csv: (r) => Math.round(r.sum * 1000) / 10, cell: (r) => <span className="dim">{Math.round(r.sum * 100)}</span> },
  ];
  const cases = langs.reduce((s, l) => s + num(l.cases), 0), assets = langs.reduce((s, l) => s + num(l.assets), 0);
  return (
    <>
      <PageHeader title="Overview" heading="How well do crypto scanners find the crypto?"
        subtitle={<>Every scanner was run on {cases} labelled test programs and scored against the answer key: each crypto asset, by file and line.</>} />
      <div className="stats">
        <Stat value={rows.length} label="scanners scored" />
        <Stat value={cases} label={`test programs, ${assets} assets`} href="#/cases/python" />
        {langs.map((l) => <Stat key={l.lang} value={num(l.cases)} label={`${l.label} cases`} href={`#/cases/${enc(l.lang)}`} />)}
      </div>
      <F1Chart ov={ov} />
      <section className="panel" aria-labelledby="table-title">
        <div className="panel-head">
          <h3 id="table-title">All scores</h3>
          <p>F1 balances precision (reports that are right) and recall (assets found). A dash means the scanner doesn't read that language; the best in each column is outlined.</p>
          <GradeLegend />
        </div>
        <DataTable rows={rows} columns={columns} rowKey={(r) => r.scanner} caption="F1 score of each scanner by language" exportName="groundtruth-pqc-overview"
          initialSort={{ key: "sum", dir: "desc" }} maxHeight={false} empty="No results yet. Run python3 -m harness.run --lang all, then restart the app." />
      </section>
    </>
  );
}
