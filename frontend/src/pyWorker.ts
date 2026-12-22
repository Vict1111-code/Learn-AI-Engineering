/// <reference lib="webworker" />
import { loadPyodide, version, type PyodideInterface } from "pyodide";
import runnerSource from "./pyRunner.py?raw";

let py: PyodideInterface | null = null;
const post = (m: unknown) => (self as unknown as Worker).postMessage(m);

async function boot() {
  post({ type: "status", text: "Loading Python (first time only)…" });
  py = await loadPyodide({ indexURL: `https://cdn.jsdelivr.net/pyodide/v${version}/full/` });
  post({ type: "status", text: "Loading numpy, pandas, pytest…" });
  await py.loadPackage(["numpy", "pandas", "pytest"]);
  py.runPython(runnerSource);
  post({ type: "status", text: "" });
}
const ready = boot().catch((e) => post({ type: "fatal", error: String(e) }));

self.onmessage = async (ev: MessageEvent<{ id: number; solution: string; tests: string }>) => {
  await ready;
  if (!py) return;
  const { id, solution, tests } = ev.data;
  try {
    const fn = py.globals.get("run_exercise");
    const proxy = fn(solution, tests, id);
    const res = proxy.toJs({ dict_converter: Object.fromEntries });
    proxy.destroy?.();
    post({ type: "result", id, result: res });
  } catch (e) {
    post({ type: "result", id, result: { ok: false, passed: 0, total: 0, output: String(e) } });
  }
};
