import { useState } from "react";
import type { Overview } from "./api";
import { enc, num, pct } from "./lib";

// Small multiples: one panel per language, scanners sorted by F1, one hue. The table below the chart is its text view.
const ROW = 22, BAR = 12, LABEL = 172, PLOT = 290, VALUE = 44, TOP = 6, AXIS = 22;

function bar(x0: number, y: number, w: number, h: number, r = 4) {
  if (w <= 0) return "";
  const rr = Math.min(r, w, h / 2);  // rounded at the data end, square at the baseline
  return `M${x0},${y}h${w - rr}a${rr},${rr} 0 0 1 ${rr},${rr}v${h - 2 * rr}a${rr},${rr} 0 0 1 -${rr},${rr}h-${w - rr}z`;
}

function Panel({ ov, lang, label }: { ov: Overview; lang: string; label: string }) {
  const rows = (ov.leaderboards[lang] ?? []).filter((r) => r.overall?.f1 != null).sort((a, b) => num(b.overall.f1) - num(a.overall.f1));
  const [hover, setHover] = useState<string | null>(null);
  const height = TOP + rows.length * ROW + AXIS;
  const width = LABEL + PLOT + VALUE;
  const lead = rows[0];
  return (
    <figure className="chart-panel">
      <figcaption><a href={`#/board/${enc(lang)}`}>{label}</a><span>{rows.length} scanners</span></figcaption>
      <svg viewBox={`0 0 ${width} ${height}`} width={width} height={height} role="img"
        aria-label={`${label}: ${lead ? `${lead.name} leads with ${pct(lead.overall.f1)} F1` : "no results"}. The table below lists every value.`}>
        {[0, 0.5, 1].map((t) => (
          <g key={t}>
            <line className="grid" x1={LABEL + t * PLOT} x2={LABEL + t * PLOT} y1={TOP - 2} y2={TOP + rows.length * ROW} />
            <text className="tick" x={LABEL + t * PLOT} y={height - 6} textAnchor={t === 0 ? "start" : t === 1 ? "end" : "middle"}>{t * 100}%</text>
          </g>
        ))}
        {rows.map((r, i) => {
          const y = TOP + i * ROW, f1 = num(r.overall.f1), on = hover === r.scanner;
          return (
            <g key={r.scanner} className={on ? "row on" : "row"} onMouseEnter={() => setHover(r.scanner)} onMouseLeave={() => setHover(null)}
              onClick={() => { window.location.hash = `#/cases/${enc(lang)}?s=${enc(r.scanner)}`; }}>
              <rect className="hit" x={0} y={y} width={width} height={ROW} />
              <text className="name" x={LABEL - 10} y={y + ROW / 2} dominantBaseline="central" textAnchor="end">
                {r.name.length > 24 ? r.name.slice(0, 23) + "…" : r.name}
              </text>
              <path className="mark" d={bar(LABEL, y + (ROW - BAR) / 2, f1 * PLOT, BAR)} />
              {(i === 0 || on) && <text className="value" x={LABEL + f1 * PLOT + 6} y={y + ROW / 2} dominantBaseline="central">{pct(f1)}</text>}
              <title>{`${r.name}: F1 ${pct(f1)}, precision ${pct(r.overall.precision)}, recall ${pct(r.overall.recall)}`}</title>
            </g>
          );
        })}
      </svg>
    </figure>
  );
}

export function F1Chart({ ov }: { ov: Overview }) {
  return (
    <section className="panel" aria-labelledby="chart-title">
      <div className="panel-head">
        <h3 id="chart-title">F1 by scanner, per language</h3>
        <p>Sorted best first. Hover a bar for precision and recall; click it to open that scanner's cases.</p>
      </div>
      <div className="chart-grid">{ov.languages.map((l) => <Panel key={l.lang} ov={ov} lang={l.lang} label={l.label} />)}</div>
    </section>
  );
}
