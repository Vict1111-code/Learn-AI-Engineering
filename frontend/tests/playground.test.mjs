// Runs exercises that use asyncio through the real Pyodide runtime and the real pyRunner.py.
// Needs a Python with pytest on PATH: its pure-Python packages are copied into Pyodide, so no CDN is used.
import { execFileSync } from "node:child_process";
import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { loadPyodide } from "pyodide";

const root = join(dirname(fileURLToPath(import.meta.url)), "../..");
const site = execFileSync("python", ["-c", "import pytest,os;print(os.path.dirname(os.path.dirname(pytest.__file__)))"]).toString().trim();
const py = await loadPyodide();
const copy = (src, dst) => {
  if (statSync(src).isDirectory()) {
    py.FS.mkdirTree(dst);
    for (const f of readdirSync(src)) if (f !== "__pycache__") copy(join(src, f), `${dst}/${f}`);
  } else if (/\.(py|typed)$/.test(src)) py.FS.writeFile(dst, readFileSync(src));
};
for (const pkg of ["pytest", "_pytest", "pluggy", "iniconfig", "packaging", "pygments", "py.py"])
  if (existsSync(join(site, pkg))) copy(join(site, pkg), `/deps/${pkg}`);
py.FS.mkdirTree('/deps');
py.runPython("import sys; sys.path.insert(0, '/deps')");
py.runPython(readFileSync(join(root, "frontend/src/pyRunner.py"), "utf8"));
const run = py.globals.get("run_exercise");

let bad = 0, n = 0;
const check = (name, ok, detail) => { n++; if (!ok) { bad++; console.log(`FAIL ${name}\n${detail}`); } else console.log(`ok   ${name}`); };
const dir = join(root, "content/phase-0-foundations/m0.3-apis-and-async/exercises");
let id = 1;
for (const ex of readdirSync(dir).sort()) {
  const read = (f) => readFileSync(join(dir, ex, f), "utf8");
  const go = (f) => run(read(f), read("test_solution.py"), id++).toJs({ dict_converter: Object.fromEntries });
  const ref = go("reference.py"), start = go("starter.py");
  check(`${ex} reference passes (${ref.passed}/${ref.total})`, ref.ok && ref.passed > 0, ref.output);
  check(`${ex} starter fails`, !start.ok, start.output);
}
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
