import type { FileSpec } from "./fs.ts";
import { Shell, type World } from "./shell.ts";

export type Check = { name: string } & (
  | { stdout: string } | { stdout_has: string } | { stdout_lacks: string }
  | { exists: string } | { missing: string } | { mode: string; path: string }
  | { file: string; equals: string } | { file: string; has: string } | { file: string; lacks: string } | { status: number });
export interface Case { name: string; files?: FileSpec[]; checks: Check[] }
export interface ShellSpec { user?: string; cwd?: string; files?: FileSpec[]; cases: Case[] }
export interface CheckResult { name: string; ok: boolean; hint: string }

const tidy = (s: string) => s.split("\n").map((l) => l.replace(/\s+$/, "")).join("\n").replace(/\n+$/, "");
const show = (s: string) => { const t = tidy(s); return !t ? "(nothing)" : t.length > 400 ? t.slice(0, 400) + "\n…" : t; };
const list = (v: string) => v.split("\n").map((x) => x.trim()).filter(Boolean);

/** Each case starts from fresh files, so a script that only works on one example does not pass. */
export const world = (spec: ShellSpec, c?: Case): World => ({ user: spec.user, cwd: spec.cwd, files: [...(spec.files ?? []), ...(c?.files ?? [])] });

export function runChecks(spec: ShellSpec, script: string): { ok: boolean; passed: number; total: number; output: string; results: CheckResult[] } {
  const results: CheckResult[] = [];
  const log: string[] = [];
  for (const c of spec.cases) {
    const sh = new Shell(world(spec, c));
    const start = sh.cwd;
    const r = sh.runScript(script);
    sh.cwd = start;
    log.push(`── ${c.name}`, show(r.screen));
    const text = (p: string) => { const f = sh.fs.get(sh.abs(p)); return f?.type === "f" ? f.content : null; };
    for (const k of c.checks) {
      let ok = false, hint = "";
      if ("stdout" in k) { ok = tidy(r.stdout) === tidy(k.stdout); hint = `Expected:\n${show(k.stdout)}\nYour script printed:\n${show(r.stdout)}`; }
      else if ("stdout_has" in k) { const miss = list(k.stdout_has).filter((x) => !r.stdout.includes(x)); ok = !miss.length; hint = `Not in your output: ${miss.join(", ")}`; }
      else if ("stdout_lacks" in k) { const bad = list(k.stdout_lacks).filter((x) => r.stdout.includes(x)); ok = !bad.length; hint = `Should not be in your output: ${bad.join(", ")}`; }
      else if ("exists" in k) { const miss = list(k.exists).filter((p) => !sh.fs.get(sh.abs(p))); ok = !miss.length; hint = `Missing: ${miss.join(", ")}`; }
      else if ("missing" in k) { const bad = list(k.missing).filter((p) => sh.fs.get(sh.abs(p))); ok = !bad.length; hint = `Still there: ${bad.join(", ")}`; }
      else if ("mode" in k) {
        const bad = list(k.path).filter((p) => sh.fs.get(sh.abs(p))?.mode !== parseInt(k.mode, 8));
        ok = !bad.length; hint = bad.map((p) => `${p} is ${sh.fs.get(sh.abs(p))?.mode.toString(8) ?? "missing"}, expected ${k.mode}`).join("\n");
      } else if ("file" in k) {
        const t = text(k.file);
        if (t === null) hint = `${k.file} does not exist`;
        else if ("equals" in k) { ok = tidy(t) === tidy(k.equals); hint = `${k.file} should contain:\n${show(k.equals)}\nIt contains:\n${show(t)}`; }
        else if ("has" in k) { const miss = list(k.has).filter((x) => !t.includes(x)); ok = !miss.length; hint = `Not in ${k.file}: ${miss.join(", ")}`; }
        else { const bad = list(k.lacks).filter((x) => t.includes(x)); ok = !bad.length; hint = `Should not be in ${k.file}: ${bad.join(", ")}`; }
      } else { ok = r.status === k.status; hint = `Exit status was ${r.status}, expected ${k.status}`; }
      results.push({ name: spec.cases.length > 1 ? `${c.name}: ${k.name}` : k.name, ok, hint: ok ? "" : hint });
    }
  }
  const passed = results.filter((x) => x.ok).length;
  const output = [...results.map((x) => `${x.ok ? "✓" : "✗"} ${x.name}${x.ok ? "" : "\n" + x.hint.split("\n").map((l) => "    " + l).join("\n")}`), "", ...log].join("\n");
  return { ok: passed === results.length && results.length > 0, passed, total: results.length, output, results };
}
