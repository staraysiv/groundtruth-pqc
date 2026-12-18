import { useMemo, useState, type ReactNode } from "react";

export interface Column<T> {
  key: string;
  header: string;
  /** Right-aligned, tabular numbers. */
  numeric?: boolean;
  /** The value to sort by; null sorts last in both directions. Leave out to make the column unsortable. */
  sort?: (row: T) => number | string | null | undefined;
  /** The value written to CSV; defaults to the sort value. */
  csv?: (row: T) => number | string | null | undefined;
  cell: (row: T) => ReactNode;
  /** This column names the row (rendered as a row header for screen readers). */
  rowHeader?: boolean;
}

type Sort = { key: string; dir: "asc" | "desc" } | null;

export function sortRows<T>(rows: T[], columns: Column<T>[], sort: Sort): T[] {
  const col = sort && columns.find((c) => c.key === sort.key);
  if (!col?.sort) return rows;
  const get = col.sort, sign = sort!.dir === "asc" ? 1 : -1;
  return rows
    .map((row, i) => ({ row, i, v: get(row) }))
    .sort((a, b) => {
      const an = a.v == null || a.v === "", bn = b.v == null || b.v === "";
      if (an || bn) return an === bn ? a.i - b.i : an ? 1 : -1;  // missing values last, whatever the direction
      const d = typeof a.v === "number" && typeof b.v === "number" ? a.v - b.v : String(a.v).localeCompare(String(b.v), undefined, { numeric: true });
      return d * sign || a.i - b.i;
    })
    .map((x) => x.row);
}

/** CSV with a guard against spreadsheet formula injection: a cell that starts with = + - @ is kept as text. */
export function toCsv<T>(rows: T[], columns: Column<T>[]): string {
  const cols = columns.filter((c) => c.csv || c.sort);
  const cell = (v: unknown) => {
    let s = v == null ? "" : String(v);
    if (/^[=+\-@\t\r]/.test(s) && !/^-?\d+(\.\d+)?$/.test(s)) s = "'" + s;
    return /[",\n\r]/.test(s) ? `"${s.replace(/"/g, '""')}"` : s;
  };
  const lines = [cols.map((c) => cell(c.header)).join(",")];
  for (const r of rows) lines.push(cols.map((c) => cell((c.csv ?? c.sort)!(r))).join(","));
  return lines.join("\r\n") + "\r\n";
}

function download(name: string, text: string) {
  const url = URL.createObjectURL(new Blob(["﻿" + text], { type: "text/csv;charset=utf-8" }));  // BOM: Excel reads UTF-8
  const a = document.createElement("a");
  a.href = url;
  a.download = name.replace(/[^\w.-]+/g, "-") + ".csv";
  document.body.append(a);
  a.click();
  a.remove();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

export function DataTable<T>({ rows, columns, rowKey, caption, empty, exportName, href, initialSort = null, toolbar, maxHeight = true }: {
  rows: T[];
  columns: Column<T>[];
  rowKey: (row: T) => string;
  caption: string;
  empty: ReactNode;
  exportName?: string;
  /** Makes the whole row open this address; the row-header cell carries the link for keyboards. */
  href?: (row: T) => string;
  initialSort?: Sort;
  toolbar?: ReactNode;
  maxHeight?: boolean;
}) {
  const [sort, setSort] = useState<Sort>(initialSort);
  const sorted = useMemo(() => sortRows(rows, columns, sort), [rows, columns, sort]);
  const flip = (c: Column<T>) => setSort((s) => (s?.key === c.key ? { key: c.key, dir: s.dir === "asc" ? "desc" : "asc" } : { key: c.key, dir: c.numeric ? "desc" : "asc" }));
  return (
    <div className="table-card">
      {(toolbar || exportName) && (
        <div className="table-toolbar">
          <div className="table-toolbar-main">{toolbar ?? <span className="dim">{rows.length} {rows.length === 1 ? "row" : "rows"}</span>}</div>
          {exportName && <button className="btn-secondary" onClick={() => download(exportName, toCsv(sorted, columns))} disabled={!rows.length}>Export CSV</button>}
        </div>
      )}
      <div className={maxHeight ? "table-scroll tall" : "table-scroll"}>
        <table>
          <caption className="sr">{caption}{sort ? `, sorted by ${columns.find((c) => c.key === sort.key)?.header} ${sort.dir === "asc" ? "ascending" : "descending"}` : ""}</caption>
          <thead>
            <tr>
              {columns.map((c) => {
                const on = sort?.key === c.key;
                return (
                  <th key={c.key} scope="col" className={c.numeric ? "n" : undefined} aria-sort={on ? (sort!.dir === "asc" ? "ascending" : "descending") : undefined}>
                    {c.sort ? (
                      <button className="sort" onClick={() => flip(c)} title={`Sort by ${c.header}`}>
                        {c.header}<span className={`sort-icon ${on ? sort!.dir : ""}`} aria-hidden="true" />
                      </button>
                    ) : c.header}
                  </th>
                );
              })}
            </tr>
          </thead>
          <tbody>
            {sorted.length ? sorted.map((r) => {
              const go = href?.(r);
              return (
                <tr key={rowKey(r)} className={go ? "click" : undefined} onClick={go ? (e) => {
                  const t = e.target as HTMLElement;
                  if (t.closest("a, button, input, select, label") || String(window.getSelection())) return;
                  window.location.hash = go;
                } : undefined}>
                  {columns.map((c) => {
                    const content = c.rowHeader && go ? <a className="go" href={go}>{c.cell(r)}</a> : c.cell(r);
                    return c.rowHeader
                      ? <th key={c.key} scope="row" className={c.numeric ? "n" : undefined}>{content}</th>
                      : <td key={c.key} className={c.numeric ? "n" : undefined}>{content}</td>;
                  })}
                </tr>
              );
            }) : <tr><td colSpan={columns.length} className="empty">{empty}</td></tr>}
          </tbody>
        </table>
      </div>
    </div>
  );
}
