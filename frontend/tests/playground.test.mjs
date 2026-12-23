// Runs exercises through the real Pyodide runtime and the real pyRunner.py.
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
// Exercises that need only the standard library (numpy is not bundled) and touch what browsers do differently: asyncio, files.
const m03 = "content/ai-engineering/phase-0-foundations/m0.3-apis-and-async/exercises";
const dirs = [...readdirSync(join(root, m03)).sort().map((e) => `${m03}/${e}`),
  "content/ai-engineering/phase-1-classical-ml/m1.6-features-pipelines-tracking/exercises/e04-run-tracker",
  "content/ai-engineering/phase-1-classical-ml/m1.7-data-labeling-quality/exercises/e01-annotator-agreement", "content/ai-engineering/phase-1-classical-ml/m1.7-data-labeling-quality/exercises/e02-combine-votes", "content/ai-engineering/phase-1-classical-ml/m1.7-data-labeling-quality/exercises/e04-data-checks",
  "content/ai-engineering/phase-2-deep-learning/m2.1-neural-networks-backprop/exercises/e04-autograd-engine",
  "content/ai-engineering/phase-3-transformers-llms/m3.1-tokenization/exercises/e03-chunks-and-special-tokens",
  "content/ai-engineering/phase-3-transformers-llms/m3.1-tokenization/exercises/e04-tokens-in-production",
  "content/ai-engineering/phase-3-transformers-llms/m3.4-pretraining-scaling/exercises/e01-flops-and-memory",
  "content/ai-engineering/phase-3-transformers-llms/m3.4-pretraining-scaling/exercises/e03-clean-the-data",
  "content/ai-engineering/phase-3-transformers-llms/m3.5-post-training/exercises/e01-chat-data",
  "content/ai-engineering/phase-3-transformers-llms/m3.5-post-training/exercises/e04-verifiable-rewards",
  "content/ai-engineering/phase-3-transformers-llms/m3.6-inference/exercises/e04-latency-and-throughput"];
let id = 1;
for (const d of dirs) {
  const read = (f) => readFileSync(join(root, d, f), "utf8");
  const go = (f) => run(read(f), read("test_solution.py"), id++).toJs({ dict_converter: Object.fromEntries });
  const ex = d.split("/").pop(), ref = go("reference.py"), start = go("starter.py");
  check(`${ex} reference passes (${ref.passed}/${ref.total})`, ref.ok && ref.passed > 0, ref.output);
  check(`${ex} starter fails`, !start.ok, start.output);
}
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
