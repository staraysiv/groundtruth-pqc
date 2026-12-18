import { Component, useEffect, useRef, type ReactNode } from "react";
import { AppError } from "./api";
import type { Load } from "./lib";

let lastFocused = "";

/** The page's heading: names the browser tab, and takes focus when a new page opens so screen readers announce it. */
export function Heading({ title, children }: { title: string; children?: ReactNode }) {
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
  return <h2 ref={ref} tabIndex={-1}>{children ?? title}</h2>;
}

export function Table({ caption, head, children, empty }: { caption: string; head: ReactNode; children: ReactNode[]; empty: string }) {
  return (
    <div className="scroll">
      <table>
        <caption className="sr">{caption}</caption>
        <thead><tr>{head}</tr></thead>
        <tbody>{children.length ? children : <tr><td colSpan={20} className="dim">{empty}</td></tr>}</tbody>
      </table>
    </div>
  );
}

/** A table row that opens `href` when clicked anywhere; the link in its first cell serves keyboards and screen readers. */
export function LinkRow({ href, children, ...rest }: { href: string; children: ReactNode; hidden?: boolean }) {
  return (
    <tr className="click" {...rest} onClick={(e) => {
      const t = e.target as HTMLElement;
      if (t.closest("a, button, input, select, label") || String(window.getSelection())) return;
      window.location.hash = href;
    }}>{children}</tr>
  );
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

export function Bar({ value, max, width, bad }: { value: number; max: number; width: number; bad?: boolean }) {
  // React sets style through the DOM, which the page's Content-Security-Policy allows
  return <span className={`bar ${bad ? "bad" : ""}`} aria-hidden="true" style={{ width: Math.round((max ? value / max : 0) * width) }} />;
}
