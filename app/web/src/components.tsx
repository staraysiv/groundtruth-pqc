import { Component, useEffect, useRef, type ReactNode } from "react";
import { AppError } from "./api";
import { BANDS, grade, pct, type Load } from "./lib";

let lastFocused = "";

/** The page's header: title, a line of context and the page's actions. It names the browser tab, and its heading takes
    focus when a new page opens so screen readers announce it. */
export function PageHeader({ title, heading, subtitle, actions, tag }: {
  title: string; heading?: ReactNode; subtitle?: ReactNode; actions?: ReactNode; tag?: ReactNode;
}) {
  const ref = useRef<HTMLHeadingElement>(null);
  useEffect(() => {
    document.title = `${title} · groundtruth-pqc`;
    const path = window.location.hash.split("?")[0] ?? "";
    if (path !== lastFocused) {
      lastFocused = path;
      window.scrollTo(0, 0);
      ref.current?.focus({ preventScroll: true });
    }
  }, [title]);
  return (
    <div className="page-header">
      <div>
        <h2 ref={ref} tabIndex={-1}>{heading ?? title}{tag && <> {tag}</>}</h2>
        {subtitle && <p className="subtitle">{subtitle}</p>}
      </div>
      {actions && <div className="page-actions">{actions}</div>}
    </div>
  );
}

export function Stat({ value, label, href }: { value: ReactNode; label: ReactNode; href?: string }) {
  const body = <><b>{value}</b><small>{label}</small></>;
  return href ? <a className="stat" href={href}>{body}</a> : <div className="stat">{body}</div>;
}

export function Notice({ error, onRetry }: { error: unknown; onRetry?: () => void }) {
  const known = error instanceof AppError;
  if (!known) console.error(error);
  const msg = known ? error.message
    : `Something in this page broke (${(error as Error)?.message ?? String(error)}). Reload the page; if it keeps happening, please report it.`;
  useEffect(() => { document.title = "Error · groundtruth-pqc"; }, []);
  return (
    <div className="notice" role="alert" data-crash={known ? undefined : ""}>
      <h2 tabIndex={-1} ref={(h) => h?.focus()}>{known && error.notFound ? "No such page" : "Something went wrong"}</h2>
      <p>{msg}</p>
      <div className="row">
        {(!known || error.retry) && <button className="primary" onClick={() => (known && onRetry ? onRetry() : window.location.reload())}>Try again</button>}
        <a href="#/">Go to the overview</a>
      </div>
    </div>
  );
}

/** Shows what a Load holds: a quiet loading line, the error, or the page. */
export function Loaded<T>({ load, retry, children }: { load: Load<T>; retry: () => void; children: (data: T) => ReactNode }) {
  useEffect(() => {
    document.body.classList.toggle("busy", load.state === "loading");
    return () => document.body.classList.remove("busy");
  }, [load.state]);
  if (load.state === "loading") return <p className="dim" aria-busy="true">Loading…</p>;
  if (load.state === "error") return <Notice error={load.error} onRetry={retry} />;
  return <>{children(load.data)}</>;
}

/** Catches a bug in any page so the person gets a way out instead of a blank screen. */
export class Guard extends Component<{ resetKey: string; children: ReactNode }, { error: unknown }> {
  state = { error: null as unknown };
  static getDerivedStateFromError(error: unknown) { return { error }; }
  componentDidUpdate(prev: { resetKey: string }) {
    if (prev.resetKey !== this.props.resetKey && this.state.error) this.setState({ error: null });
  }
  render() { return this.state.error ? <Notice error={this.state.error} /> : this.props.children; }
}

export function Pill({ kind, title, children }: { kind?: "good" | "bad" | "warn" | "label"; title?: string; children: ReactNode }) {
  return <span className={`pill ${kind ?? ""}`} title={title}>{children}</span>;
}

export function Score({ value, best }: { value: number | null | undefined; best?: boolean }) {
  const g = grade(value);
  if (g == null) return <span className="dim">—</span>;
  return <span className={`grade g${g}${best ? " top" : ""}`} title={`${pct(value)}, in the ${BANDS[g]} band${best ? "; best in this column" : ""}`}>{pct(value)}</span>;
}

export function GradeLegend() {
  return (
    <div className="grade-legend" aria-hidden="true">
      <span className="dim">Score bands</span>
      {BANDS.map((b, i) => <span key={b} className={`grade g${i}`}>{b}</span>)}
    </div>
  );
}

export function Bar({ value, max, width, bad }: { value: number; max: number; width: number; bad?: boolean }) {
  // React sets style through the DOM, which the page's Content-Security-Policy allows
  return <span className={`bar ${bad ? "bad" : ""}`} aria-hidden="true" style={{ width: Math.round((max ? value / max : 0) * width) }} />;
}
