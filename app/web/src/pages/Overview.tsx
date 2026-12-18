import { useOverview } from "../App";
import { Heading, Table } from "../components";
import { enc, num, pct } from "../lib";

export function OverviewPage() {
  const ov = useOverview();
  const langs = ov.languages, cc = ov.crosscheck;
  const f1: Record<string, Record<string, number | null | undefined>> = {};
  for (const l of langs) for (const r of ov.leaderboards[l.lang] ?? []) (f1[r.scanner] ??= {})[l.lang] = r.overall?.f1;
  const best = Object.fromEntries(langs.map((l) => [l.lang, Math.max(0, ...(ov.leaderboards[l.lang] ?? []).map((r) => num(r.overall?.f1)))]));
  const ccBest = Math.max(0, ...Object.values(cc.hits));
  const sum = (sc: string) => langs.reduce((s, l) => s + num(f1[sc]?.[l.lang]), 0);
  const order = Object.keys(f1).sort((a, b) => sum(b) - sum(a) || a.localeCompare(b));
  const showCc = cc.total > 0;
  const total = langs.reduce((s, l) => s + num(l.cases), 0);
  return (
    <>
      <Heading title="Overview">How well do crypto scanners find the crypto?</Heading>
      <p className="lead">
        {total} labelled test programs, with every crypto asset in them listed by file and line. Each scanner below was run on
        them and scored. Pick a language for its full leaderboard, or open <a href="#/cases/python">Cases</a> to see what each
        scanner found, line by line.
      </p>
      <div className="cards">
        {langs.map((l) => (
          <a key={l.lang} className="card" href={`#/cases/${enc(l.lang)}`}>
            <b>{num(l.cases)}</b><small>{l.label} cases, {num(l.assets)} assets</small>
          </a>
        ))}
      </div>
      <Table caption="F1 score of each scanner by language" empty="No results yet. Run python3 -m harness.run --lang all, then restart the app."
        head={<>
          <th scope="col">Scanner</th>
          {langs.map((l) => <th key={l.lang} scope="col" className="n"><a href={`#/board/${enc(l.lang)}`}>{l.label} F1</a></th>)}
          {showCc && <th scope="col" className="n">CryptoAPI-Bench ({num(cc.total)})</th>}
        </>}>
        {order.map((sc) => (
          <tr key={sc}>
            <th scope="row">{ov.names[sc] ?? sc}</th>
            {langs.map((l) => {
              const v = f1[sc]?.[l.lang];
              return <td key={l.lang} className={`n ${v != null && v > 0 && v === best[l.lang] ? "best" : ""}`}>
                {v == null ? <span className="dim" title="does not read this language">—</span> : pct(v)}
              </td>;
            })}
            {showCc && <td className={`n ${cc.hits[sc] === ccBest && ccBest > 0 ? "best" : ""}`}>{cc.hits[sc] ?? "—"}</td>}
          </tr>
        ))}
      </Table>
      <p className="legend">
        F1 balances precision (how many reports are right) and recall (how many assets are found). A dash means the scanner
        doesn't read that language. The best in each column is highlighted.
      </p>
    </>
  );
}
