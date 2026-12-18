import { createContext, useContext, useEffect, useState } from "react";
import { api, checkOverview, notFound, type Language, type Overview } from "./api";
import { Guard, Loaded, Notice } from "./components";
import { useLoad, useRoute, type Route } from "./lib";
import { OverviewPage } from "./pages/Overview";
import { BoardPage } from "./pages/Board";
import { CasesPage } from "./pages/Cases";
import { CasePage } from "./pages/Case";
import { ScorePage } from "./pages/Score";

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

const NAV = [
  { href: "#/", label: "Overview", page: "" },
  { href: "#/cases/python", label: "Cases", page: "cases" },
  { href: "#/score", label: "Score your scanner", page: "score" },
];
const SECTION: Record<string, string> = { case: "cases", board: "" };

function Page({ route }: { route: Route }) {
  const [top = "", ...rest] = route.parts;
  switch (top) {
    case "": if (rest.length) throw notFound(); return <OverviewPage />;
    case "board": return <BoardPage args={rest} />;
    case "cases": return <CasesPage args={rest} q={route.q} />;
    case "case": return <CasePage args={rest} q={route.q} />;
    case "score": return <ScorePage args={rest} />;
    default: throw notFound();
  }
}

/** Errors thrown while a page renders (a bad link, say) are shown in place of the page. */
class PageErrors extends Guard {}

export function App() {
  const route = useRoute();
  const [ov, retry] = useLoad("overview", (signal) => api<Overview>("/api/overview", { signal }).then(checkOverview), { keep: true });
  const [crash, setCrash] = useState<unknown>(null);
  useEffect(() => {  // a failure in an event handler or a promise still reaches the person
    const onError = (e: ErrorEvent) => setCrash(e.error ?? e.message);
    const onRejection = (e: PromiseRejectionEvent) => { e.preventDefault(); setCrash(e.reason); };
    window.addEventListener("error", onError);
    window.addEventListener("unhandledrejection", onRejection);
    return () => { window.removeEventListener("error", onError); window.removeEventListener("unhandledrejection", onRejection); };
  }, []);
  useEffect(() => setCrash(null), [route.path]);
  useEffect(() => {  // a file dropped outside the drop box must never make the browser leave the app
    const stop = (e: DragEvent) => e.preventDefault();
    window.addEventListener("dragover", stop);
    window.addEventListener("drop", stop);
    return () => { window.removeEventListener("dragover", stop); window.removeEventListener("drop", stop); };
  }, []);
  const section = SECTION[route.parts[0] ?? ""] ?? route.parts[0] ?? "";
  return (
    <>
      <div id="busy" aria-hidden="true" />
      <header>
        <h1><a href="#/">groundtruth-pqc</a> <span>crypto inventory benchmark</span></h1>
        <nav aria-label="Main">
          {NAV.map((n) => <a key={n.page} href={n.href} aria-current={n.page === section ? "page" : undefined}>{n.label}</a>)}
        </nav>
      </header>
      <main id="view">
        {crash ? <Notice error={crash} /> : (
          <Loaded load={ov} retry={retry}>
            {(data) => (
              <OverviewContext.Provider value={data}>
                <PageErrors resetKey={route.path + "?" + route.q}><Page route={route} /></PageErrors>
              </OverviewContext.Provider>
            )}
          </Loaded>
        )}
      </main>
    </>
  );
}
