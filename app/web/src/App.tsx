import { createContext, useContext, useEffect, useState } from "react";
import { api, checkOverview, notFound, type Language, type Overview } from "./api";
import { Guard, Loaded, Notice } from "./components";
import { applyTheme, enc, savedTheme, useLoad, useRoute, type Route, type Theme } from "./lib";
import { Search } from "./search";
import { OverviewPage } from "./pages/Overview";
import { BoardPage } from "./pages/Board";
import { CasesPage } from "./pages/Cases";
import { CasePage } from "./pages/Case";
import { ScorePage } from "./pages/Score";
import { HistoryPage } from "./pages/History";

const OverviewContext = createContext<Overview | null>(null);

export function useOverview(): Overview {
  const ov = useContext(OverviewContext);
  if (!ov) throw new Error("useOverview outside the app");
  return ov;
}

export function useLanguage(lang: string | undefined): Language {
  const ov = useOverview();
  const l = ov.languages.find((x) => x.lang === lang);
  if (!l) throw notFound(`There is no language "${String(lang).slice(0, 40)}". The languages are ${ov.languages.map((x) => x.label).join(", ")}.`);
  return l;
}

function Page({ route }: { route: Route }) {
  const [top = "", ...rest] = route.parts;
  switch (top) {
    case "": if (rest.length) throw notFound(); return <OverviewPage />;
    case "board": return <BoardPage key={rest[0]} args={rest} />;
    case "cases": return <CasesPage key={rest[0]} args={rest} q={route.q} />;
    case "case": return <CasePage key={rest.join("/")} args={rest} q={route.q} />;
    case "history": return <HistoryPage key={rest[0]} args={rest} q={route.q} />;
    case "score": return <ScorePage args={rest} />;
    default: throw notFound();
  }
}

// ---- shell -----------------------------------------------------------------------------------

function Sidebar({ route, ov, open, onClose }: { route: Route; ov: Overview | null; open: boolean; onClose: () => void }) {
  const [top = "", lang] = route.parts;
  const here = (page: string, l?: string) => (top === page || (page === "cases" && top === "case")) && (l === undefined || l === lang);
  const link = (href: string, label: string, on: boolean, sub = false) => (
    <a key={href} href={href} className={sub ? "nav-sub" : "nav-item"} aria-current={on ? "page" : undefined} onClick={onClose}>{label}</a>
  );
  const langs = ov?.languages ?? [];
  const cases = langs.reduce((s, l) => s + l.cases, 0);
  const scanners = Object.keys(ov?.names ?? {}).length;
  return (
    <aside className={open ? "sidebar open" : "sidebar"} aria-label="Sections">
      <a className="brand" href="#/" onClick={onClose}>
        <span className="brand-mark" aria-hidden="true">GT</span>
        <span><b>groundtruth-pqc</b><small>Crypto inventory benchmark</small></span>
      </a>
      <nav aria-label="Main">
        {link("#/", "Overview", top === "")}
        <div className="nav-group">
          <span className="nav-label" id="nav-boards">Leaderboards</span>
          <div role="group" aria-labelledby="nav-boards">{langs.map((l) => link(`#/board/${enc(l.lang)}`, l.label, here("board", l.lang), true))}</div>
        </div>
        <div className="nav-group">
          <span className="nav-label" id="nav-cases">Cases</span>
          <div role="group" aria-labelledby="nav-cases">{langs.map((l) => link(`#/cases/${enc(l.lang)}`, l.label, here("cases", l.lang), true))}</div>
        </div>
        <div className="nav-group">
          <span className="nav-label" id="nav-history">Score history</span>
          <div role="group" aria-labelledby="nav-history">{langs.map((l) => link(`#/history/${enc(l.lang)}`, l.label, here("history", l.lang), true))}</div>
        </div>
        {link("#/score", "Score your scanner", top === "score")}
      </nav>
      {ov && <p className="sidebar-foot">{cases} cases, {scanners} scanners<br />Running on this machine only</p>}
    </aside>
  );
}

function Crumbs({ route, ov }: { route: Route; ov: Overview | null }) {
  const [top = "", lang, id] = route.parts;
  const label = ov?.languages.find((l) => l.lang === lang)?.label ?? lang;
  const trail: [string, string | null][] =
    top === "" ? [["Overview", null]]
      : top === "board" ? [["Leaderboards", null], [label ?? "", null]]
        : top === "cases" ? [["Cases", null], [label ?? "", null]]
          : top === "case" ? [["Cases", null], [label ?? "", `#/cases/${enc(lang ?? "")}`], [id ?? "", null]]
            : top === "history" ? [["Score history", null], [label ?? "", null]]
            : top === "score" ? [["Score your scanner", null]]
              : [["Not found", null]];
  return (
    <nav className="crumbs" aria-label="Breadcrumb">
      <ol>
        {trail.map(([t, href], i) => (
          <li key={i}>{href ? <a href={href}>{t}</a> : <span aria-current={i === trail.length - 1 ? "page" : undefined}>{t}</span>}</li>
        ))}
      </ol>
    </nav>
  );
}

function ThemeSwitch() {
  const [theme, setTheme] = useState<Theme>(savedTheme);
  const next: Theme = theme === "dark" ? "light" : "dark";
  return <button className="theme-btn" aria-label={`Switch to the ${next} theme`} onClick={() => { applyTheme(next); setTheme(next); }}>{theme === "dark" ? "Light" : "Dark"}</button>;
}

export function App() {
  const route = useRoute();
  const [ov, retry] = useLoad("overview", (signal) => api<Overview>("/api/overview", { signal }).then(checkOverview), { keep: true });
  const [crash, setCrash] = useState<unknown>(null);
  const [menu, setMenu] = useState(false);
  useEffect(() => {  // a failure in an event handler or a promise still reaches the person
    const onError = (e: ErrorEvent) => setCrash(e.error ?? e.message);
    const onRejection = (e: PromiseRejectionEvent) => { e.preventDefault(); setCrash(e.reason); };
    window.addEventListener("error", onError);
    window.addEventListener("unhandledrejection", onRejection);
    return () => { window.removeEventListener("error", onError); window.removeEventListener("unhandledrejection", onRejection); };
  }, []);
  useEffect(() => { setCrash(null); setMenu(false); }, [route.path]);
  useEffect(() => {  // a file dropped outside the drop box must never make the browser leave the app
    const stop = (e: DragEvent) => e.preventDefault();
    window.addEventListener("dragover", stop);
    window.addEventListener("drop", stop);
    return () => { window.removeEventListener("dragover", stop); window.removeEventListener("drop", stop); };
  }, []);
  const data = ov.state === "ready" ? ov.data : null;
  return (
    <div className="shell">
      <div id="busy" aria-hidden="true" />
      <Sidebar route={route} ov={data} open={menu} onClose={() => setMenu(false)} />
      <div className="workspace">
        <header className="topbar">
          <button className="menu-btn" aria-label="Menu" aria-expanded={menu} onClick={() => setMenu((m) => !m)}><span aria-hidden="true" /></button>
          <Crumbs route={route} ov={data} />
          {data && <OverviewContext.Provider value={data}><Search /></OverviewContext.Provider>}
          <ThemeSwitch />
        </header>
        <main id="view">
          {crash ? <Notice error={crash} /> : (
            <Loaded load={ov} retry={retry}>
              {(d) => (
                <OverviewContext.Provider value={d}>
                  <Guard resetKey={route.path + "?" + route.q}><Page route={route} /></Guard>
                </OverviewContext.Provider>
              )}
            </Loaded>
          )}
        </main>
      </div>
    </div>
  );
}
