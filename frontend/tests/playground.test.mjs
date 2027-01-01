// Runs exercises through the real Pyodide runtime and the real pyRunner.py.
// Needs a Python with pytest on PATH: its pure-Python packages are copied into Pyodide. Only the website lessons use the CDN.
import { execFileSync } from "node:child_process";
import { readFileSync, readdirSync, statSync, existsSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { loadPyodide } from "pyodide";
import { prepare } from "../src/pyPackages.ts";      // the same code the page uses. Node 22.18+ reads TypeScript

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
  "content/ai-engineering/phase-3-transformers-llms/m3.6-inference/exercises/e04-latency-and-throughput",
  "content/ai-engineering/phase-3-transformers-llms/m3.7-hugging-face-open-models/exercises/e03-model-cards-and-configs",
  "content/ai-engineering/phase-4-applied-ai/m4.1-model-apis-prompting-structured-output/exercises/e01-retries-with-backoff",
  "content/ai-engineering/phase-4-applied-ai/m4.1-model-apis-prompting-structured-output/exercises/e02-token-accounting",
  "content/ai-engineering/phase-4-applied-ai/m4.1-model-apis-prompting-structured-output/exercises/e03-validate-and-repair",
  "content/ai-engineering/phase-4-applied-ai/m4.1-model-apis-prompting-structured-output/exercises/e04-prompt-regression-tests"];
// Modules whose exercises all run on NumPy, pandas or the standard library: every exercise folder is checked.
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.3-pytorch-fundamentals/exercises/e05-shape-calculator");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.3-pytorch-fundamentals/exercises/e06-model-summary");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.3-pytorch-fundamentals/exercises/e07-mini-loader");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.3-pytorch-fundamentals/exercises/e08-resume-exactly");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.4-cnns-image-classification/exercises/e05-crop-and-prepare");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.4-cnns-image-classification/exercises/e06-flips-and-crops");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.4-cnns-image-classification/exercises/e07-plan-a-cnn");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.4-cnns-image-classification/exercises/e08-shift-robustness");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.5-sequences-embeddings/exercises/e05-bag-of-words");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.5-sequences-embeddings/exercises/e06-sentence-similarity");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.5-sequences-embeddings/exercises/e07-rnn-by-hand");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.5-sequences-embeddings/exercises/e08-fading-memory");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.6-regularization-debugging/exercises/e05-safe-log-loss");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.6-regularization-debugging/exercises/e06-scale-on-the-past");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.6-regularization-debugging/exercises/e07-the-first-broken-number");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.6-regularization-debugging/exercises/e08-weight-decay-by-hand");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.7-gpu-compute/exercises/e05-half-precision-traps");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.7-gpu-compute/exercises/e06-count-the-parameters");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.7-gpu-compute/exercises/e07-accumulate-by-hand");
dirs.push("content/ai-engineering/phase-2-deep-learning/m2.7-gpu-compute/exercises/e08-epochs-steps-and-the-bill");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.2-attention-transformer-block/exercises/e05-attention-for-three");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.2-attention-transformer-block/exercises/e06-order-blind");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.2-attention-transformer-block/exercises/e07-feed-forward-by-hand");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.2-attention-transformer-block/exercises/e08-norms-and-shapes");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.3-gpt-from-scratch/exercises/e05-count-the-gpt");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.3-gpt-from-scratch/exercises/e06-next-token-loss");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.3-gpt-from-scratch/exercises/e07-bigram-baseline");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.3-gpt-from-scratch/exercises/e08-the-sampling-dial");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.6-inference/exercises/e05-pages-for-the-cache");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.6-inference/exercises/e06-prefill-and-decode-on-paper");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.6-inference/exercises/e07-stop-the-loops");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.6-inference/exercises/e08-static-or-continuous-batching");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.7-hugging-face-open-models/exercises/e05-render-a-chat-template");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.7-hugging-face-open-models/exercises/e06-score-answers-fairly");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.7-hugging-face-open-models/exercises/e07-read-a-safetensors-header");
dirs.push("content/ai-engineering/phase-3-transformers-llms/m3.7-hugging-face-open-models/exercises/e08-pin-the-generation-settings");
const applied = ["phase-3-transformers-llms/m3.8-paper-reading", "phase-3-transformers-llms/m3.5-post-training", "phase-3-transformers-llms/m3.4-pretraining-scaling", "phase-3-transformers-llms/m3.1-tokenization", "phase-2-deep-learning/m2.2-optimization-stability", "phase-2-deep-learning/m2.1-neural-networks-backprop", "phase-0-foundations/m0.1-python-data-work", "phase-0-foundations/m0.2-dev-tooling", "phase-0-foundations/m0.4-math-foundations", "phase-1-classical-ml/m1.1-ml-workflow-baselines", "phase-1-classical-ml/m1.2-linear-and-logistic-regression", "phase-1-classical-ml/m1.3-trees-forests-boosting", "phase-1-classical-ml/m1.4-evaluation-and-error-analysis", "phase-1-classical-ml/m1.5-unsupervised-learning", "phase-1-classical-ml/m1.6-features-pipelines-tracking", "phase-1-classical-ml/m1.7-data-labeling-quality", "phase-4-applied-ai/m4.2-embeddings-vector-search", "phase-4-applied-ai/m4.3-rag-pipeline-retrieval-quality", "phase-4-applied-ai/m4.4-tool-use-function-calling", "phase-4-applied-ai/m4.5-agents", "phase-4-applied-ai/m4.6-model-context-protocol", "phase-4-applied-ai/m4.7-context-engineering-multimodal", "phase-5-evaluation-safety/m5.1-eval-design-golden-datasets", "phase-5-evaluation-safety/m5.2-scoring-methods", "phase-5-evaluation-safety/m5.3-component-agent-evals", "phase-5-evaluation-safety/m5.4-observability", "phase-5-evaluation-safety/m5.5-security-red-teaming", "phase-6-production/m6.1-service-architecture-data-stores", "phase-6-production/m6.2-cost-latency-control", "phase-6-production/m6.3-serving-open-weight-models", "phase-6-production/m6.4-cicd-containers-releases", "phase-6-production/m6.5-mlops", "phase-6-production/m6.6-reliability"].map((m) => `content/ai-engineering/${m}`);
for (const m of applied) dirs.push(...readdirSync(join(root, m, "exercises")).sort().map((e) => `${m}/exercises/${e}`));
const cyber = ["phase-1-computers-code-web/cy02-python-basics", "phase-1-computers-code-web/cy03-python-and-the-web", "phase-2-security/cy04-security-basics", "phase-2-security/cy05-website-weaknesses", "phase-2-security/cy06-computer-weaknesses", "phase-2-security/cy07-defending"].map((m) => `content/ai-cybersecurity/${m}`);
for (const m of cyber) dirs.push(...readdirSync(join(root, m, "exercises")).sort().map((e) => `${m}/exercises/${e}`));
const chain = ["phase-1-foundations/bc01-hashes-keys-signatures", "phase-1-foundations/bc02-blocks-mining-bitcoin"].map((m) => `content/blockchain/${m}`);
for (const m of chain) dirs.push(...readdirSync(join(root, m, "exercises")).sort().map((e) => `${m}/exercises/${e}`));
const wheel = async (name) => new Uint8Array(readFileSync(join(root, "frontend/public/wheels", name)));
let id = 1;
for (const d of dirs) {
  const read = (f) => readFileSync(join(root, d, f), "utf8");
  const go = async (f) => {
    await prepare(py, read(f) + read("test_solution.py"), wheel);
    return run(read(f), read("test_solution.py"), id++).toJs({ dict_converter: Object.fromEntries });
  };
  const ex = d.split("/").pop(), ref = await go("reference.py"), start = await go("starter.py");
  check(`${ex} reference passes (${ref.passed}/${ref.total})`, ref.ok && ref.passed > 0, ref.output);
  check(`${ex} starter fails`, !start.ok, start.output);
}

// The scratchpad must show what the lesson says, in the learner's own browser.
const practice = (code) => py.globals.get("run_practice")(code).toJs({ dict_converter: Object.fromEntries });
const lines = (t) => t.trim().split("\n").map((l) => l.trimEnd()).filter((l) => !/^\s*[~^]+\s*$/.test(l)).join("\n");
const notHere = /^#.*(real terminal|needs the internet)/i;         // the first line of a block that the page does not offer
for (const m of [...cyber, ...chain]) for (const f of [...readdirSync(join(root, m, "concepts")).sort().map((c) => `concepts/${c}`), "examples.md"]) {
  const pairs = [...readFileSync(join(root, m, f), "utf8").matchAll(/```python\n((?:(?!```)[\s\S])*)```\n\nIt (prints|stops with):\n\n```text\n([\s\S]*?)```/g)].filter(([, code]) => !notHere.test(code));
  const wrong = [];
  for (const [, code, how, want] of pairs) {
    await prepare(py, code, wheel);
    const r = practice(code);
    if (r.ok !== (how === "prints") || lines(r.output) !== lines(want)) wrong.push(`quoted: ${want}\nactual: ${r.output}`);
  }
  check(`${m.split("/").pop()} ${f}: ${pairs.length} examples in the scratchpad`, wrong.length === 0, wrong.join("\n"));
}
// AI Engineering: every Python block that a lesson or the worked examples offer with a Run button must run in the page,
// and print what the lesson quotes. Blocks that need PyTorch say "real terminal" on their first line and are not offered.
const aie = join(root, "content/ai-engineering");
for (const ph of readdirSync(aie).filter((x) => x.startsWith("phase-")).sort()) for (const mod of readdirSync(join(aie, ph)).sort()) {
  const m = join(aie, ph, mod);
  const files = [...(existsSync(join(m, "concepts")) ? readdirSync(join(m, "concepts")).sort().map((c) => `concepts/${c}`) : []), "examples.md"].filter((f) => existsSync(join(m, f)));
  const wrong = [];
  let count = 0;
  for (const f of files) {
    const text = readFileSync(join(m, f), "utf8");
    const quoted = new Map([...text.matchAll(/```python\n((?:(?!```)[\s\S])*)```((?:(?!```)[\s\S]){0,600}?)```text\n([\s\S]*?)```/g)].map((q) => [q.index, [q[2], q[3]]]));
    for (const b of text.matchAll(/```python\n((?:(?!```)[\s\S])*)```/g)) {
      const code = b[1];
      if (/^#.*(real terminal|needs the internet|not runnable)/i.test(code) || /SystemExit|sys\.exit/.test(code)) continue;
      count++;
      await prepare(py, code, wheel);
      const r = practice(code);
      const [gap, want] = quoted.get(b.index) ?? ["", undefined];
      const stops = /It stops with/.test(gap);
      if (r.ok === stops) wrong.push(`${f}: ${stops ? "should stop but ran" : "did not run"}\n${r.output.slice(-800)}`);
      // The page's scikit-learn is another version, so its scores may differ in the last digits: those blocks only have to run.
      else if (want !== undefined && !stops && !/\bsklearn\b/.test(code) && (/print/.test(gap) || !gap.trim()) && lines(r.output) !== lines(want)) wrong.push(`${f}\nquoted: ${want}\nactual: ${r.output}`);
    }
  }
  if (count) check(`${mod}: ${count} runnable examples run in the page`, wrong.length === 0, wrong.join("\n"));
}
check("input() explains itself", practice("name = input('?')").output.includes("cannot ask questions"), "");
check("sys.exit shows its message", practice("import sys\nsys.exit('no such file')").output.trim() === "no such file", "");
// A learner may open a website lesson first. Nothing else has then refreshed Python's memory of which packages exist.
for (const code of ["from flask import Flask\nprint(Flask('x').name)", "from werkzeug.security import generate_password_hash as g\nprint(g('a')[:6])"]) {
  const fresh = await loadPyodide();
  fresh.runPython(readFileSync(join(root, "frontend/src/pyRunner.py"), "utf8"));
  await prepare(fresh, code, wheel);
  const r = fresh.globals.get("run_practice")(code).toJs({ dict_converter: Object.fromEntries });
  check(`first thing in a new page: ${code.split("\n")[0]}`, r.ok, r.output);
}
console.log(`${n} checks, ${bad} failed`);
process.exit(bad ? 1 : 0);
