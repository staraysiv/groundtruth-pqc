import { act, cleanup, fireEvent, render, screen, within } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";
import { MAX_UPLOAD } from "./api";
import { clearCache, parseHash, pct } from "./lib";
import { readUpload } from "./pages/Score";
import { searchHits } from "./search";
import { sortRows, toCsv, type Column } from "./table";

const OVERVIEW = {
  languages: [{ lang: "python", label: "Python", cases: 2, assets: 2 }, { lang: "go", label: "Go", cases: 1, assets: 1 }],
  leaderboards: {
    python: [{ scanner: "a", name: "Scanner A", version: "1", overall: { f1: 0.5, precision: 1, recall: 0.33 }, categories: {}, negative_fp: 0, cbom: null }],
    go: [],
  },
  crosscheck: { total: 0, hits: {} },
  names: { a: "Scanner A" },
};
const CASES = [
  { id: "d01_rsa", category: "direct", families: ["RSA"], found_by: ["a"] },
  { id: "d02_ml_kem", category: "direct", families: ["ML-KEM"], found_by: [] },
];

function serve(routes: Record<string, unknown>) {
  vi.stubGlobal("fetch", vi.fn(async (url: string) => {
    const path = url.split("?")[0]!;
    const key = url in routes ? url : path;
    if (!(key in routes)) return new Response(JSON.stringify({ error: "not found" }), { status: 404 });
    const v = routes[key];
    if (v instanceof Error) throw new TypeError("Failed to fetch");
    return new Response(JSON.stringify(v), { status: 200 });
  }));
}

async function open(hash: string) {
  window.location.hash = hash;
  render(<App />);
  await act(async () => { await new Promise((r) => setTimeout(r, 0)); });
}

beforeEach(() => { window.scrollTo = () => {}; clearCache(); });
afterEach(() => { cleanup(); vi.unstubAllGlobals(); });

test("parseHash survives malformed addresses", () => {
  expect(parseHash("#/case/python/d05_md5?s=x").parts).toEqual(["case", "python", "d05_md5"]);
  expect(parseHash("#/case/%E0%A4%A").parts).toEqual(["\u0000"]);
  expect(parseHash("").parts).toEqual([]);
  expect(pct(0.734)).toBe("73%");
  expect(pct(null)).toBe("—");
  expect(pct(NaN)).toBe("—");
});

test("uploads are checked before sending", async () => {
  await expect(readUpload(new Blob([]), "a.json")).rejects.toThrow("a.json is empty");
  const big = { size: MAX_UPLOAD + 1 } as Blob;
  await expect(readUpload(big, "big.json")).rejects.toThrow("the limit is 64 MB");
  expect((await readUpload(new Blob(["{}"]), "ok.json")).byteLength).toBe(2);
});

test("the overview shows each scanner and language", async () => {
  serve({ "/api/overview": OVERVIEW });
  await open("#/");
  const table = within(await screen.findByRole("table"));
  expect(table.getByText("Scanner A")).toBeTruthy();
  expect(table.getByText("50%").className).toContain("best");
  expect(screen.getByRole("img", { name: /Python: Scanner A leads with 50% F1/ })).toBeTruthy();
  expect(document.title).toBe("Overview · groundtruth-pqc");
  expect(screen.getByRole("navigation", { name: "Breadcrumb" }).textContent).toBe("Overview");
});

test("a bad link says so instead of breaking", async () => {
  serve({ "/api/overview": OVERVIEW });
  await open("#/board/klingon");
  expect(await screen.findByText("No such page")).toBeTruthy();
  expect(screen.getByText(/There is no language "klingon"/)).toBeTruthy();
  expect(document.querySelector("[data-crash]")).toBeNull();
});

test("a stopped server gets a way to try again", async () => {
  serve({ "/api/overview": new Error("down") });
  await open("#/");
  expect(await screen.findByText(/Can't reach the app/)).toBeTruthy();
  serve({ "/api/overview": OVERVIEW });
  fireEvent.click(screen.getByText("Try again"));
  expect(within(await screen.findByRole("table")).getByText("Scanner A")).toBeTruthy();
});

test("the case list filters as you type", async () => {
  serve({ "/api/overview": OVERVIEW, "/api/cases": CASES });
  await open("#/cases/python");
  expect(await screen.findByText("d01_rsa")).toBeTruthy();
  fireEvent.change(screen.getByLabelText("Filter by case name or algorithm"), { target: { value: "mlkem" } });
  expect(screen.queryByText("d01_rsa")).toBeNull();
  expect(screen.getByText("d02_ml_kem")).toBeTruthy();
  expect(screen.getByText("1 of 2")).toBeTruthy();
  expect(window.location.hash).toBe("#/cases/python?q=mlkem");
  fireEvent.change(screen.getByLabelText("Filter by case name or algorithm"), { target: { value: "zzz" } });
  expect(screen.getByText(/No cases match/)).toBeTruthy();
});

type R = { name: string; v: number | null };
const COLS: Column<R>[] = [
  { key: "name", header: "Name", sort: (r) => r.name, cell: (r) => r.name },
  { key: "v", header: "Value", numeric: true, sort: (r) => r.v, cell: (r) => r.v },
];

test("sorting keeps missing values last and is stable", () => {
  const rows: R[] = [{ name: "b", v: 2 }, { name: "a", v: null }, { name: "c", v: 2 }, { name: "d10", v: 1 }, { name: "d9", v: 3 }];
  expect(sortRows(rows, COLS, { key: "v", dir: "desc" }).map((r) => r.name)).toEqual(["d9", "b", "c", "d10", "a"]);
  expect(sortRows(rows, COLS, { key: "v", dir: "asc" }).map((r) => r.name)).toEqual(["d10", "b", "c", "d9", "a"]);
  expect(sortRows(rows, COLS, { key: "name", dir: "asc" }).map((r) => r.name)).toEqual(["a", "b", "c", "d9", "d10"]);
});

test("CSV quotes what it must and defuses spreadsheet formulas", () => {
  const csv = toCsv([{ name: '=HYPERLINK("x")', v: -1 }, { name: "a, b", v: null }, { name: "@SUM(A1)", v: 3 }], COLS);
  expect(csv).toBe('Name,Value\r\n"\'=HYPERLINK(""x"")",-1\r\n"a, b",\r\n\'@SUM(A1),3\r\n');
});

test("global search finds scanners, algorithms by language, and cases", () => {
  const cases = { python: CASES, go: [{ id: "d05_ml_kem_go", category: "direct", families: ["ML-KEM"], found_by: [] }] };
  const hits = searchHits("mlkem", OVERVIEW as never, cases);
  expect(hits.map((h) => h.label)).toEqual(["ML-KEM in Python", "ML-KEM in Go", "d02_ml_kem", "d05_ml_kem_go"]);
  expect(hits[1]!.href).toBe("#/cases/go?q=ML-KEM");
  expect(searchHits("scanner a", OVERVIEW as never, {})[0]).toMatchObject({ group: "Scanners", href: "#/board/python" });
  expect(searchHits("   ", OVERVIEW as never, cases)).toEqual([]);
});
