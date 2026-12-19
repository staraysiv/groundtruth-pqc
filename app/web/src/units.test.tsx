// Unit checks for the front end's helpers and shared components. The pages themselves are covered by
// app.test.tsx here and by tests/test_app.py in headless Chrome.
import { act, cleanup, fireEvent, render, renderHook, screen } from "@testing-library/react";
import { afterEach, expect, test, vi } from "vitest";
import { AppError, api, checkOverview, notFound, type Overview } from "./api";
import { F1Chart } from "./chart";
import { Bar, GradeLegend, Guard, Loaded, Notice, Pill, Score, Stat } from "./components";
import { applyTheme, clearCache, grade, isAppError, norm, num, parseHash, pct, savedTheme, useLoad, useRoute } from "./lib";

afterEach(() => { cleanup(); vi.unstubAllGlobals(); vi.useRealTimers(); clearCache(); window.location.hash = ""; });

const json = (body: unknown, status = 200) => new Response(JSON.stringify(body), { status });
const fails = async (p: Promise<unknown>) => { try { await p; } catch (e) { return e as AppError; } throw new Error("did not fail"); };

test("number helpers treat anything that isn't a finite number as missing", () => {
  expect([num(3), num(NaN), num("3"), num(null), num(Infinity)]).toEqual([3, 0, 0, 0, 0]);
  expect([pct(0), pct(0.456), pct(1), pct(null), pct(NaN), pct("x")]).toEqual(["0%", "46%", "100%", "—", "—", "—"]);
  expect(norm("ML-KEM_768 x")).toBe("mlkem768x");
});

test("grade puts scores in five equal bands, each band's lower edge inclusive", () => {
  expect([0, 0.199, 0.2, 0.4, 0.599, 0.6, 0.8, 1].map(grade)).toEqual([0, 0, 1, 2, 2, 3, 4, 4]);
  expect([-0.5, 1.7].map(grade)).toEqual([0, 4]);  // out of range is clamped, not dropped
  expect([null, undefined, NaN, "0.5"].map(grade)).toEqual([null, null, null, null]);
});

test("parseHash splits the page, its arguments and the query", () => {
  const r = parseHash("#/case/python/d01%20x?s=a&q=b");
  expect([r.path, r.parts, r.q.get("s"), r.q.get("q")]).toEqual(["case/python/d01%20x", ["case", "python", "d01 x"], "a", "b"]);
  expect(parseHash("").parts).toEqual([]);
  expect(parseHash("#board/go/").parts).toEqual(["board", "go"]);
});

test("useRoute follows the address bar", () => {
  const { result } = renderHook(() => useRoute());
  expect(result.current.parts).toEqual([]);
  act(() => { window.location.hash = "#/board/go"; window.dispatchEvent(new HashChangeEvent("hashchange")); });
  expect(result.current.parts).toEqual(["board", "go"]);
});

test("api returns the JSON body and turns every failure into a message for people", async () => {
  vi.stubGlobal("fetch", vi.fn(async () => json({ ok: 1 })));
  expect(await api("/api/x")).toEqual({ ok: 1 });
  expect(vi.mocked(fetch).mock.calls[0]![1]).toMatchObject({ cache: "no-store" });

  vi.stubGlobal("fetch", vi.fn(async () => { throw new TypeError("Failed to fetch"); }));
  const down = await fails(api("/api/x"));
  expect([down.message.startsWith("Can't reach the app."), down.retry, down.notFound]).toEqual([true, true, false]);

  vi.stubGlobal("fetch", vi.fn(async () => json({ error: "no case d99" }, 404)));
  const missing = await fails(api("/api/x"));
  expect([missing.message, missing.retry, missing.notFound]).toEqual(["no case d99", false, true]);

  vi.stubGlobal("fetch", vi.fn(async () => json({ error: "bad upload" }, 400)));
  expect((await fails(api("/api/x"))).retry).toBe(false);  // the person has to change what they sent
  vi.stubGlobal("fetch", vi.fn(async () => json({ error: "crashed" }, 500)));
  expect((await fails(api("/api/x"))).retry).toBe(true);
  vi.stubGlobal("fetch", vi.fn(async () => new Response("<html>", { status: 502 })));
  const garbled = await fails(api("/api/x"));
  expect([garbled.message, garbled.notFound]).toEqual(["The app sent an answer this page can't read (HTTP 502).", false]);
  vi.stubGlobal("fetch", vi.fn(async () => json("just a string")));
  expect((await fails(api("/api/x"))).message).toContain("can't read (HTTP 200)");
});

test("api gives up after 30 seconds, but a caller's own abort passes through untouched", async () => {
  const hang = vi.fn((_: string, init: RequestInit) => new Promise<Response>((_, reject) =>
    init.signal!.addEventListener("abort", () => reject(new DOMException("aborted", "AbortError")))));
  vi.stubGlobal("fetch", hang);
  vi.useFakeTimers();
  const slow = fails(api("/api/x"));
  await vi.advanceTimersByTimeAsync(30_000);
  expect((await slow).message).toBe("The app took more than 30 seconds to answer.");
  const ctl = new AbortController();
  const mine = fails(api("/api/x", { signal: ctl.signal }));
  ctl.abort();
  const e = await mine;
  expect([e instanceof AppError, (e as Error).name]).toEqual([false, "AbortError"]);
});

test("checkOverview fills in what may be missing and refuses what can't be", () => {
  const o = checkOverview({ languages: [{ lang: "c", label: "C", cases: 1, assets: 1 }], leaderboards: {}, names: {} } as unknown as Overview);
  expect([o.leaderboards.c, o.crosscheck]).toEqual([[], { total: 0, hits: {} }]);
  expect(() => checkOverview({ languages: null } as unknown as Overview)).toThrow(/look incomplete/);
  expect([notFound().notFound, notFound().retry, notFound().message, isAppError(notFound()), isAppError(new Error())])
    .toEqual([true, false, "There is no page at this address.", true, false]);
});

test("useLoad drops stale answers, caches when asked, and retries on demand", async () => {
  let resolve: Record<string, (v: string) => void> = {};
  const fetcher = vi.fn((key: string) => () => new Promise<string>((r) => { resolve[key] = r; }));
  const { result, rerender } = renderHook(({ k }) => useLoad(k, fetcher(k), { keep: true }), { initialProps: { k: "a" } });
  expect(result.current[0]).toEqual({ state: "loading" });
  rerender({ k: "b" });
  await act(async () => { resolve.b!("new"); });
  await act(async () => { resolve.a!("old"); });
  expect(result.current[0]).toEqual({ state: "ready", data: "new" });  // the answer for "a" arrives last and is dropped
  rerender({ k: "a" });
  await act(async () => { resolve.a!("A"); });
  rerender({ k: "b" });
  expect(result.current[0]).toEqual({ state: "ready", data: "new" });  // kept: no second fetch
  const calls = fetcher.mock.calls.length;
  act(() => result.current[1]());
  expect([result.current[0].state, fetcher.mock.calls.length > calls]).toEqual(["loading", true]);
  await act(async () => { resolve.b!("again"); });
  expect(result.current[0]).toEqual({ state: "ready", data: "again" });

  const err = renderHook(() => useLoad("e", () => Promise.reject(new AppError("nope"))));
  await act(async () => {});
  expect(err.result.current[0]).toMatchObject({ state: "error", error: { message: "nope" } });
});

test("Score shows the value in its band, outlines the best, and a dash when missing", () => {
  render(<><Score value={0.72} best /><Score value={0.05} /><Score value={null} /></>);
  const top = screen.getByText("72%");
  expect([top.className, top.title]).toEqual(["grade g3 top", "72%, in the 60–80% band; best in this column"]);
  expect(screen.getByText("5%").className).toBe("grade g0");
  expect(screen.getByText("—").className).toBe("dim");
});

test("the small shared pieces render what they are given", () => {
  const { container } = render(<>
    <GradeLegend /><Pill kind="bad" title="t">missed</Pill><Pill>plain</Pill>
    <Bar value={3} max={4} width={100} bad /><Bar value={3} max={0} width={100} />
    <Stat value={5} label="cases" href="#/cases" /><Stat value={6} label="assets" />
  </>);
  expect([...container.querySelectorAll(".grade-legend .grade")].map((e) => e.textContent)).toEqual(["0–20%", "20–40%", "40–60%", "60–80%", "80–100%"]);
  expect([screen.getByText("missed").className, screen.getByText("missed").title, screen.getByText("plain").className]).toEqual(["pill bad", "t", "pill "]);
  const bars = container.querySelectorAll<HTMLElement>(".bar");
  expect([bars[0]!.style.width, bars[0]!.className, bars[1]!.style.width]).toEqual(["75px", "bar bad", "0px"]);
  expect([screen.getByText("5").closest("a")?.getAttribute("href"), screen.getByText("6").closest("a")]).toEqual(["#/cases", null]);
});

test("Notice explains known errors, offers a retry only when it can help, and reports bugs", () => {
  const retry = vi.fn();
  render(<Notice error={new AppError("Server down")} onRetry={retry} />);
  fireEvent.click(screen.getByText("Try again"));
  expect([retry.mock.calls.length, screen.getByRole("heading").textContent, document.title]).toEqual([1, "Something went wrong", "Error · groundtruth-pqc"]);
  cleanup();
  render(<Notice error={notFound("No case d99")} />);
  expect([screen.getByRole("heading").textContent, screen.queryByText("Try again")]).toEqual(["No such page", null]);
  cleanup();
  const log = vi.spyOn(console, "error").mockImplementation(() => {});
  render(<Notice error={new TypeError("x is undefined")} />);
  expect(screen.getByRole("alert").textContent).toContain("Something in this page broke (x is undefined)");
  expect([log.mock.calls.length > 0, screen.getByRole("alert").hasAttribute("data-crash")]).toEqual([true, true]);
  log.mockRestore();
});

test("Loaded shows loading, the error or the page, and marks the page busy while loading", () => {
  const { rerender } = render(<Loaded load={{ state: "loading" }} retry={() => {}}>{(d: string) => d}</Loaded>);
  expect([screen.getByText("Loading…").getAttribute("aria-busy"), document.body.classList.contains("busy")]).toEqual(["true", true]);
  rerender(<Loaded load={{ state: "ready", data: "the page" }} retry={() => {}}>{(d: string) => d}</Loaded>);
  expect([screen.getByText("the page").textContent, document.body.classList.contains("busy")]).toEqual(["the page", false]);
  rerender(<Loaded load={{ state: "error", error: new AppError("gone") }} retry={() => {}}>{(d: string) => d}</Loaded>);
  expect(screen.getByRole("alert").textContent).toContain("gone");
});

test("Guard catches a page that throws and clears once the address changes", () => {
  const log = vi.spyOn(console, "error").mockImplementation(() => {});
  const Boom = () => { throw new Error("kaboom"); };
  const { rerender } = render(<Guard resetKey="a"><Boom /></Guard>);
  expect(screen.getByRole("alert").textContent).toContain("kaboom");
  rerender(<Guard resetKey="b"><p>fine</p></Guard>);
  expect(screen.getByText("fine")).toBeTruthy();
  log.mockRestore();
});

test("the F1 chart sorts best first, draws bars to scale and opens a scanner's cases on click", () => {
  const ov = {
    languages: [{ lang: "go", label: "Go", cases: 1, assets: 1 }, { lang: "c", label: "C", cases: 1, assets: 1 }],
    leaderboards: {
      go: [{ scanner: "lo", name: "Low", overall: { f1: 0.25, precision: 1, recall: 0.14 } },
           { scanner: "hi", name: "A very long scanner name indeed", overall: { f1: 0.5 } },
           { scanner: "none", name: "No score", overall: { f1: null } },
           { scanner: "zero", name: "Zero", overall: { f1: 0 } }],
      c: [],
    },
    names: {}, crosscheck: { total: 0, hits: {} },
  } as unknown as Overview;
  const { container } = render(<F1Chart ov={ov} />);
  const [go, c] = [...container.querySelectorAll("svg")];
  expect([...go!.querySelectorAll(".name")].map((t) => t.textContent)).toEqual(["A very long scanner nam…", "Low", "Zero"]);
  expect(go!.getAttribute("aria-label")).toBe("Go: A very long scanner name indeed leads with 50% F1. The table below lists every value.");
  expect(c!.getAttribute("aria-label")).toContain("C: no results");
  const marks = [...go!.querySelectorAll<SVGPathElement>(".mark")].map((p) => p.getAttribute("d"));
  expect(marks[0]).toBe("M172,11h141a4,4 0 0 1 4,4v4a4,4 0 0 1 -4,4h-141z");  // 0.5 × 290px, rounded only at the data end
  expect(marks[2]).toBe("");  // a zero score draws nothing
  expect([...go!.querySelectorAll(".value")].map((t) => t.textContent)).toEqual(["50%"]);  // only the leader is labelled
  const low = go!.querySelectorAll(".row")[1]!;
  fireEvent.mouseEnter(low);
  expect([low.getAttribute("class"), [...go!.querySelectorAll(".value")].map((t) => t.textContent)]).toEqual(["row on", ["50%", "25%"]]);
  expect(low.querySelector("title")!.textContent).toBe("Low: F1 25%, precision 100%, recall 14%");
  fireEvent.click(low);
  expect(window.location.hash).toBe("#/cases/go?s=lo");
});

test("the theme is light until the person picks dark, and the pick is remembered", () => {
  localStorage.clear();
  expect(savedTheme()).toBe("light");
  applyTheme("dark");
  expect(document.documentElement.dataset.theme).toBe("dark");
  expect(savedTheme()).toBe("dark");
  applyTheme("light");
  expect(savedTheme()).toBe("light");
  vi.stubGlobal("localStorage", { getItem: () => { throw new Error("blocked"); }, setItem: () => { throw new Error("blocked"); } });
  expect(savedTheme()).toBe("light");
  applyTheme("dark");  // storage blocked: the page still switches
  expect(document.documentElement.dataset.theme).toBe("dark");
  delete document.documentElement.dataset.theme;
  vi.unstubAllGlobals();
  history.replaceState(null, "", "/?theme=dark#/");  // the address wins over what was saved
  expect(savedTheme()).toBe("dark");
  history.replaceState(null, "", "/");
});
