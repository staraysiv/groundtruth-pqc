import { useLanguage, useOverview } from "../App";
import { notFound } from "../api";
import { Bar, Heading, LinkRow, Pill, Table } from "../components";
import { enc, num, pct } from "../lib";

const CATS = ["direct", "alias", "wrapper", "runtime-config"];

export function BoardPage({ args }: { args: string[] }) {
  const [lang, ...rest] = args;
  if (rest.length) throw notFound();
  const ov = useOverview();
  const l = useLanguage(lang);
  const rows = ov.leaderboards[l.lang] ?? [];
  return (
    <>
      <Heading title={`${l.label} leaderboard`} />
      <p className="lead">{num(l.cases)} cases, {num(l.assets)} labelled assets. Category columns are recall. Pick a scanner to see its cases.</p>
      <div className="row" role="group" aria-label="Language">
        {ov.languages.map((x) => <a key={x.lang} className="pill" href={`#/board/${enc(x.lang)}`} aria-current={x.lang === l.lang ? "page" : undefined}>{x.label}</a>)}
      </div>
      <Table caption={`${l.label} leaderboard`} empty="No scanner has results for this language yet."
        head={<>
          <th scope="col">Scanner</th><th scope="col">Version</th>
          <th scope="col" className="n">Precision</th><th scope="col" className="n">Recall</th><th scope="col" className="n">F1</th>
          {CATS.map((c) => <th key={c} scope="col" className="n">{c}</th>)}
          <th scope="col" className="n">False alarms on negatives</th><th scope="col">CBOM</th>
        </>}>
        {rows.map((r) => {
          const href = `#/cases/${enc(l.lang)}?s=${enc(r.scanner)}`;
          return (
            <LinkRow key={r.scanner} href={href}>
              <td><a className="go" href={href}>{r.name}</a></td>
              <td className="dim">{r.version}</td>
              <td className="n">{pct(r.overall?.precision)}</td>
              <td className="n">{pct(r.overall?.recall)}</td>
              <td className="n"><b>{pct(r.overall?.f1)}</b><Bar value={num(r.overall?.f1)} max={1} width={60} /></td>
              {CATS.map((c) => <td key={c} className="n">{pct(r.categories?.[c])}</td>)}
              <td className="n">{num(r.negative_fp)}</td>
              <td>{r.cbom == null ? <span className="dim">none</span> : r.cbom.valid ? <Pill kind="good">valid</Pill> : <Pill kind="bad">{num(r.cbom.errors)} errors</Pill>}</td>
            </LinkRow>
          );
        })}
      </Table>
    </>
  );
}
