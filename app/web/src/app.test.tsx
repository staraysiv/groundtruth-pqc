import { act, cleanup, fireEvent, render, screen } from "@testing-library/react";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import { App } from "./App";
import { MAX_UPLOAD } from "./api";
import { clearCache, parseHash, pct } from "./lib";
import { readUpload } from "./pages/Score";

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
  expect(await screen.findByText("Scanner A")).toBeTruthy();
  expect(screen.getByText("50%").className).toContain("best");
  expect(document.title).toBe("Overview · groundtruth-pqc");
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
  expect(await screen.findByText("Scanner A")).toBeTruthy();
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
