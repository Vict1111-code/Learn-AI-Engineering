// Runs jobs from stdin in the browser practice terminal and prints the results as JSON. Used by scripts/verify_shell.py.
import { readFileSync } from "node:fs";
import { Shell } from "../src/shell/shell.ts";
import { runChecks } from "../src/shell/checks.ts";
const jobs = JSON.parse(readFileSync(0, "utf8"));
console.log(JSON.stringify(jobs.map((j) => {
  if (j.spec) { const { ok, results } = runChecks(j.spec, j.script); return { ok, results }; }
  const sh = new Shell(j.world);
  const r = sh.runScript(j.script);
  return { stdout: r.stdout, status: r.status };
})));
