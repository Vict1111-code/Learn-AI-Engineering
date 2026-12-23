// The check file written by the page and the page's own reading of its RESULT line must agree. Needs Python with torch and pytest.
import { spawnSync } from "node:child_process";
import { mkdtempSync, readFileSync, readdirSync, existsSync, writeFileSync } from "node:fs";
import { tmpdir } from "node:os";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";
import { checkFile, checkFileName, pipInstall, readResult } from "../src/localCheck.ts";

const content = join(dirname(fileURLToPath(import.meta.url)), "../../content");
const exercises = readdirSync(content, { recursive: true }).filter((p) => p.endsWith("test_solution.py")).map((p) => join(content, dirname(p)))
  .filter((d) => /^(import|from) torch/m.test(readFileSync(join(d, "test_solution.py"), "utf8"))).sort();
let bad = 0;
const check = (name, ok, detail = "") => { console.log(`${ok ? "ok  " : "FAIL"} ${name}${ok ? "" : "\n" + detail}`); if (!ok) bad++; };
const run = (id, solution, tests) => {
  const d = mkdtempSync(join(tmpdir(), "lc-"));
  writeFileSync(join(d, "solution.py"), solution);
  writeFileSync(join(d, checkFileName(id)), checkFile(id, tests));
  const r = spawnSync("python", [checkFileName(id)], { cwd: d, encoding: "utf8" });
  return r.stdout + r.stderr;
};
check("exercises found", exercises.length > 0);
for (const d of exercises) {
  const id = d.split(/[\\/]/).pop(), read = (f) => readFileSync(join(d, f), "utf8"), tests = read("test_solution.py");
  const good = read("reference.py"), out = run(id, good, tests), r = await readResult(out, good, tests);
  check(`${id}: reference passes and its result is accepted`, !r.error && r.passed === r.total && r.total > 3, out + JSON.stringify(r));
  const s = await readResult(run(id, read("starter.py"), tests), read("starter.py"), tests);
  check(`${id}: starter is reported as failing`, !s.error && s.passed < s.total, JSON.stringify(s));
  check(`${id}: a result for other code is refused`, "error" in await readResult(out, good + "\n# changed", tests));
}
const d = exercises[0], tests = readFileSync(join(d, "test_solution.py"), "utf8"), good = readFileSync(join(d, "reference.py"), "utf8");
const win = "# ₦ é 模型 🙂\r\n" + good.replace(/\n/g, "\r\n") + "\r\n\r\n", winOut = run("e01-x", win, tests);
check("Windows line endings and other alphabets", !(await readResult(winOut, win.replace(/\r\n/g, "\n").trimEnd(), tests)).error, winOut);
const broken = await readResult(run("e01-x", "def f(:\n", tests), "def f(:\n", tests);
check("a syntax error counts as a failure", !broken.error && broken.passed === 0 && broken.total > 0, JSON.stringify(broken));
check("text without a RESULT line is refused", "error" in await readResult("13 passed", good, tests));
check("transformers is installed only when the tests import it", pipInstall("from transformers import AutoConfig\nimport torch") === "pip install torch transformers numpy pytest"
  && pipInstall("import torch") === "pip install torch numpy pytest" && checkFile("e01-x", "from transformers import X").includes("pip install torch transformers numpy pytest"));
process.exit(bad ? 1 : 0);
