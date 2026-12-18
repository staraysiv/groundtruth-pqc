import { useLanguage, useOverview } from "../App";
import { notFound, type BoardRow } from "../api";
import { GradeLegend, PageHeader, Pill, Score } from "../components";
import { enc, num } from "../lib";
import { DataTable, type Column } from "../table";

const CATS = ["direct", "alias", "wrapper", "runtime-config"];
const round = (x: number | null | undefined) => (x == null ? "" : Math.round(x * 1000) / 10);

export function BoardPage({ args }: { args: string[] }) {
  const [lang, ...rest] = args;
  if (rest.length) throw notFound();
  const ov = useOverview();
  const l = useLanguage(lang);
  const rows = ov.leaderboards[l.lang] ?? [];
  const columns: Column<BoardRow>[] = [
    { key: "name", header: "Scanner", rowHeader: true, sort: (r) => r.name, cell: (r) => r.name },
    { key: "version", header: "Version", sort: (r) => r.version, cell: (r) => <span className="dim">{r.version}</span> },
    { key: "precision", header: "Precision", numeric: true, sort: (r) => r.overall?.precision, csv: (r) => round(r.overall?.precision), cell: (r) => <Score value={r.overall?.precision} /> },
    { key: "recall", header: "Recall", numeric: true, sort: (r) => r.overall?.recall, csv: (r) => round(r.overall?.recall), cell: (r) => <Score value={r.overall?.recall} /> },
    { key: "f1", header: "F1", numeric: true, sort: (r) => r.overall?.f1, csv: (r) => round(r.overall?.f1),
      cell: (r) => <Score value={r.overall?.f1} /> },
    ...CATS.map((c): Column<BoardRow> => ({ key: c, header: `Recall: ${c}`, numeric: true, sort: (r) => r.categories?.[c], csv: (r) => round(r.categories?.[c]), cell: (r) => <Score value={r.categories?.[c]} /> })),
    { key: "neg", header: "False alarms on negatives", numeric: true, sort: (r) => num(r.negative_fp), cell: (r) => num(r.negative_fp) },
    { key: "cbom", header: "CBOM", sort: (r) => (r.cbom == null ? null : r.cbom.valid ? "valid" : "invalid"), csv: (r) => (r.cbom == null ? "none" : r.cbom.valid ? "valid" : `${num(r.cbom.errors)} errors`),
      cell: (r) => r.cbom == null ? <span className="dim">none</span> : r.cbom.valid ? <Pill kind="good">Valid</Pill> : <Pill kind="bad">{num(r.cbom.errors)} errors</Pill> },
  ];
  return (
    <>
      <PageHeader title={`${l.label} leaderboard`}
        subtitle={<>{num(l.cases)} cases, {num(l.assets)} labelled assets. Recall columns show how much of each kind of crypto the scanner found. Pick a scanner to see its cases.</>} />
      <GradeLegend />
      <section className="panel flush">
        <DataTable rows={rows} columns={columns} rowKey={(r) => r.scanner} caption={`${l.label} leaderboard`} exportName={`groundtruth-pqc-${l.lang}-leaderboard`}
          href={(r) => `#/cases/${enc(l.lang)}?s=${enc(r.scanner)}`} initialSort={{ key: "f1", dir: "desc" }} maxHeight={false}
          empty="No scanner has results for this language yet." />
      </section>
    </>
  );
}
