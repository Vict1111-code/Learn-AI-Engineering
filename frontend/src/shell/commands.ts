import { byText, byteLength, dir, file, type Dir, type File, type Node } from "./fs.ts";
import { ShellError } from "./parse.ts";
import type { Shell } from "./shell.ts";

export interface IO { stdin: string | null; out: (s: string) => void; err: (s: string) => void }
export type Command = (sh: Shell, args: string[], io: IO) => number;

const lines = (s: string) => { if (!s) return []; const a = s.split("\n"); if (a[a.length - 1] === "") a.pop(); return a; };
const unlines = (a: string[]) => (a.length ? a.join("\n") + "\n" : "");

/** GNU-style options: -rf, -n5, -n 5, --recursive. `val` lists the short options that take a value. */
function opts(name: string, args: string[], flags: string, val = "", long: Record<string, string> = {}) {
  const o: Record<string, string | true> = {};
  const rest: string[] = [];
  for (let i = 0; i < args.length; i++) {
    const a = args[i];
    if (a === "--") { rest.push(...args.slice(i + 1)); break; }
    if (a.startsWith("--")) {
      const [k, v] = a.slice(2).split("=");
      if (!long[k]) throw new ShellError(`${name}: unrecognized option '${a}'\nTry 'man ${name}' to see what this terminal supports.`);
      o[long[k]] = v ?? true;
    } else if (a.length > 1 && a[0] === "-") {
      for (let j = 1; j < a.length; j++) {
        const c = a[j];
        if (val.includes(c)) {
          const v = a.slice(j + 1) || args[++i];
          if (v === undefined) throw new ShellError(`${name}: option requires an argument -- '${c}'`);
          o[c] = v; break;
        }
        if (!flags.includes(c)) throw new ShellError(`${name}: invalid option -- '${c}'\nTry 'man ${name}' to see what this terminal supports.`);
        o[c] = true;
      }
    } else rest.push(a);
  }
  return { o, rest };
}

const CLASSES: Record<string, string> = { digit: "0-9", alpha: "A-Za-z", alnum: "A-Za-z0-9", space: "\\s", upper: "A-Z", lower: "a-z", punct: "!-\\/:-@\\[-`{-~" };
/** grep's basic and extended patterns, written as a JavaScript pattern. */
export function toRegex(p: string, extended: boolean, flags = ""): RegExp {
  let r = "";
  for (let i = 0; i < p.length; i++) {
    const c = p[i];
    if (c === "[") {
      let j = i + 1;
      if (p[j] === "^") j++;
      if (p[j] === "]") j++;
      while (j < p.length && p[j] !== "]") j = p.startsWith("[:", j) ? p.indexOf(":]", j) + 2 : j + 1;
      if (j >= p.length) throw new ShellError("grep: Unmatched [, [^, [:, [., or [=");
      r += "[" + p.slice(i + 1, j).replace(/\\/g, "\\\\").replace(/^(\^?)\]/, "$1\\]").replace(/\[:(\w+):\]/g, (_, k) => CLASSES[k] ?? "") + "]";
      i = j;
    } else if (c === "\\") {
      const n = p[++i] ?? "\\";
      if (/[wWsSbB<>]/.test(n)) r += n === "<" || n === ">" ? "\\b" : "\\" + n;
      else if (!extended && "|+?(){}".includes(n)) r += n;
      else r += n.replace(/[.*+?^${}()|[\]\\/]/, "\\$&");
    } else if (!extended && "|+?(){}".includes(c)) r += "\\" + c;
    else if (!extended && c === "*" && (r === "" || r === "^")) r += "\\*";
    else r += c;
  }
  try { return new RegExp(r, flags); } catch { throw new ShellError("invalid regular expression"); }
}
const escapeRe = (s: string) => s.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
export const globRe = (g: string) => new RegExp("^" + g.replace(/\[!/g, "[^").replace(/[.+^${}()|\\]/g, (c, i) => (c === "^" && g[i - 1] === "[" ? c : "\\" + c)).replace(/\*/g, "[^/]*").replace(/\?/g, "[^/]") + "$");

const bits = (m: number) => ["r", "w", "x"].map((c, i) => (m & (4 >> i) ? c : "-")).join("");
export function modeText(n: Node): string {
  const s = [bits(n.mode >> 6), bits(n.mode >> 3), bits(n.mode)].map((x) => x.split(""));
  if (n.mode & 0o4000) s[0][2] = s[0][2] === "x" ? "s" : "S";
  if (n.mode & 0o2000) s[1][2] = s[1][2] === "x" ? "s" : "S";
  if (n.mode & 0o1000) s[2][2] = s[2][2] === "x" ? "t" : "T";
  return (n.type === "d" ? "d" : "-") + s.flat().join("");
}
export function applyMode(spec: string, n: Node): number {
  if (/^[0-7]{1,4}$/.test(spec)) return parseInt(spec, 8);
  let mode = n.mode;
  for (const part of spec.split(",")) {
    const m = /^([ugoa]*)([-+=])([rwxXst]*)$/.exec(part);
    if (!m) throw new ShellError(`chmod: invalid mode: '${spec}'\nTry 'man chmod' for examples.`, 1);
    const who = !m[1] || m[1].includes("a") ? "ugo" : m[1];
    for (const w of new Set(who)) {
      const shift = { u: 6, g: 3, o: 0 }[w as "u" | "g" | "o"];
      let b = 0;
      for (const c of m[3]) b |= { r: 4, w: 2, x: 1, X: n.type === "d" || n.mode & 0o111 ? 1 : 0, s: 0, t: 0 }[c as "r"] ?? 0;
      if (m[2] === "=") mode = (mode & ~(7 << shift)) | (b << shift);
      else if (m[2] === "+") mode |= b << shift;
      else mode &= ~(b << shift);
    }
    if (m[3].includes("s")) for (const [w, bit] of [["u", 0o4000], ["g", 0o2000]] as const) if (who.includes(w)) mode = m[2] === "-" ? mode & ~bit : mode | bit;
    if (m[3].includes("t")) mode = m[2] === "-" ? mode & ~0o1000 : mode | 0o1000;
  }
  return mode;
}

/** Runs `f` over each named file, or over standard input when there are none. */
function inputs(sh: Shell, name: string, files: string[], io: IO, f: (text: string, label: string | null) => void): number {
  if (!files.length) { if (io.stdin === null) throw new ShellError(`${name}: no file given and nothing is piped in. In a real terminal it would wait for you to type; press Ctrl+C there.`, 1); f(io.stdin, null); return 0; }
  let status = 0;
  for (const p of files) {
    if (p === "-") { f(io.stdin ?? "", null); continue; }
    const r = sh.read(p);
    if (typeof r === "string") { io.err(`${name}: ${p}: ${r}`); status = 1; } else f(r.content, p);
  }
  return status;
}

const cmpKey = (o: Record<string, string | true>, k?: { from: number; to: number; n: boolean; r: boolean }) => {
  const sep = typeof o.t === "string" ? o.t : null;
  const key = (l: string) => {
    if (!k) return l;
    const f = sep ? l.split(sep) : l.match(/\s*\S+/g) ?? [];
    return f.slice(k.from - 1, k.to).join(sep ?? "");
  };
  const num = (s: string) => parseFloat(/^\s*(-?\d*\.?\d+)/.exec(s)?.[1] ?? "0");
  const numeric = !!o.n || !!k?.n;
  return (a: string, b: string) => { const x = key(a), y = key(b); return (numeric ? num(x) - num(y) : byText(x, y)) * (k?.r ? -1 : 1); };
};

function ranges(name: string, list: string): (i: number) => boolean {
  const rs = list.split(",").map((p) => {
    const m = /^(\d*)(-?)(\d*)$/.exec(p);
    if (!m || (!m[1] && !m[3])) throw new ShellError(`${name}: invalid field range`, 1);
    return [Number(m[1] || 1), m[2] ? Number(m[3] || Infinity) : Number(m[1])];
  });
  return (i) => rs.some(([a, b]) => i >= a && i <= b);
}
const expandSet = (s: string) => {
  let t = s.replace(/\[:(\w+):\]/g, (_, k) => ({ upper: "A-Z", lower: "a-z", digit: "0-9", space: " \t\n", alpha: "A-Za-z", alnum: "A-Za-z0-9" } as Record<string, string>)[k] ?? "").replace(/\\n/g, "\n").replace(/\\t/g, "\t");
  t = t.replace(/([^\n])-([^\n])/g, (_, a: string, b: string) => { let r = ""; for (let c = a.charCodeAt(0); c <= b.charCodeAt(0); c++) r += String.fromCharCode(c); return r; });
  return [...t];
};

function remove(sh: Shell, args: string[], io: IO) {
  const { o, rest } = opts("rm", args, "rRfiv", "", { recursive: "r", force: "f" });
  if (!rest.length && !o.f) { io.err("rm: missing operand"); return 1; }
  let st = 0;
  for (const p of rest) {
    const abs = sh.abs(p), n = sh.fs.get(abs);
    if (!n) { if (!o.f) { io.err(`rm: cannot remove '${p}': No such file or directory`); st = 1; } continue; }
    if (n.type === "d" && !(o.r || o.R)) { io.err(`rm: cannot remove '${p}': Is a directory`); st = 1; continue; }
    if (abs === "/" || sh.cwd === abs || sh.cwd.startsWith(abs + "/")) { io.err(`rm: refusing to remove '${p}': you are inside it`); st = 1; continue; }
    sh.fs.remove(abs);
  }
  return st;
}

function copyMove(name: "cp" | "mv"): Command {
  return (sh, args, io) => {
    const { o, rest } = opts(name, args, name === "cp" ? "rRapfiv" : "fniv", "", { recursive: "r" });
    if (rest.length < 2) { io.err(rest.length ? `${name}: missing destination file operand after '${rest[0]}'` : `${name}: missing file operand`); return 1; }
    const dest = rest.pop()!;
    const dAbs = sh.abs(dest), dNode = sh.fs.get(dAbs);
    if (rest.length > 1 && dNode?.type !== "d") { io.err(`${name}: target '${dest}': ${dNode ? "Not a directory" : "No such file or directory"}`); return 1; }
    let st = 0;
    for (const src of rest) {
      const sAbs = sh.abs(src), n = sh.fs.get(sAbs);
      if (!n) { io.err(`${name}: cannot stat '${src}': No such file or directory`); st = 1; continue; }
      if (name === "cp" && n.type === "d" && !(o.r || o.R || o.a)) { io.err(`cp: -r not specified; omitting directory '${src}'`); st = 1; continue; }
      const to = dNode?.type === "d" ? sh.fs.norm(sh.fs.split(sAbs)[1], dAbs) : dAbs;
      if (to === sAbs) { io.err(`${name}: '${src}' and '${dest}' are the same file`); st = 1; continue; }
      if (to.startsWith(sAbs + "/")) { io.err(`${name}: cannot ${name === "cp" ? "copy" : "move"} '${src}' into itself`); st = 1; continue; }
      if (!sh.fs.parent(to) || (dest.endsWith("/") && !dNode && n.type === "f")) { io.err(`${name}: cannot create regular file '${dest}': No such file or directory`); st = 1; continue; }
      if (name === "mv") { sh.fs.remove(sAbs); sh.fs.put(to, n); }
      else {
        const old = sh.fs.get(to), c = sh.fs.clone(n, sh.user);
        if (old?.type === "f" && c.type === "f" && !(o.p || o.a)) c.mode = old.mode;      // like cp: an existing file keeps its permissions
        sh.fs.put(to, c);
      }
    }
    return st;
  };
}

function find(sh: Shell, args: string[], io: IO): number {
  const starts: string[] = [];
  let i = 0;
  while (i < args.length && !/^[-!(]/.test(args[i])) starts.push(args[i++]);
  let maxdepth = Infinity, mindepth = 0;
  type T = (n: Node, path: string) => boolean;
  const groups: T[][] = [[]];
  let neg = false, exec: string[] | null = null;
  const add = (t: T) => { const no = neg; neg = false; groups[groups.length - 1].push(no ? (n, p) => !t(n, p) : t); };
  const need = (a: string) => { const v = args[++i]; if (v === undefined) throw new ShellError(`find: missing argument to \`${a}'`, 1); return v; };
  for (; i < args.length; i++) {
    const a = args[i];
    if (a === "!" || a === "-not") neg = !neg;
    else if (a === "-o" || a === "-or") groups.push([]);
    else if (a === "-a" || a === "-and" || a === "-print") continue;
    else if (a === "-maxdepth") maxdepth = Number(need(a));
    else if (a === "-mindepth") mindepth = Number(need(a));
    else if (a === "-name" || a === "-iname") { const g = globRe(need(a)); const re = a === "-iname" ? new RegExp(g.source, "i") : g; add((_, p) => re.test(p.split("/").pop() || p)); }
    else if (a === "-type") { const t = need(a); if (t !== "f" && t !== "d") throw new ShellError(`find: Unknown argument to -type: ${t}`, 1); add((n) => n.type === t); }
    else if (a === "-user") { const u = need(a); add((n) => n.owner === u); }
    else if (a === "-empty") add((n) => (n.type === "f" ? !n.content : !n.children.size));
    else if (a === "-perm") {
      const v = need(a), m = /^([-/]?)([0-7]{1,4})$/.exec(v);
      let want: number;
      if (m) want = parseInt(m[2], 8);
      else if (/^[-/]?[ugoa]*[+=][rwxst]+/.test(v)) want = applyMode(v.replace(/^[-/]/, ""), { ...file("x"), mode: 0 });
      else throw new ShellError(`find: invalid mode '${v}'`, 1);
      const how = /^[-/]/.exec(v)?.[0] ?? "";
      add((n) => (how === "-" ? (n.mode & want) === want : how === "/" ? !want || (n.mode & want) !== 0 : n.mode === want));
    } else if (a === "-size") {
      const m = /^([-+]?)(\d+)([ckMG]?)$/.exec(need(a));
      if (!m) throw new ShellError("find: Invalid argument to -size", 1);
      const unit = { "": 512, c: 1, k: 1024, M: 1048576, G: 1073741824 }[m[3] as "c"]!, want = Number(m[2]);
      add((n) => { const s = Math.ceil((n.type === "f" ? byteLength(n.content) : 4096) / unit); return m[1] === "+" ? s > want : m[1] === "-" ? s < want : s === want; });
    } else if (a === "-exec") { exec = []; for (i++; i < args.length && args[i] !== ";" && args[i] !== "+"; i++) exec.push(args[i]); if (i >= args.length) throw new ShellError("find: missing argument to `-exec'. End it with \\;", 1); }
    else throw new ShellError(`find: unknown predicate \`${a}'\nTry 'man find' to see what this terminal supports.`, 1);
  }
  let st = 0;
  const hits: string[] = [];
  const walk = (n: Node, path: string, depth: number) => {
    if (depth >= mindepth && groups.some((g) => g.every((t) => t(n, path)))) hits.push(path);
    if (n.type === "d" && depth < maxdepth) for (const k of [...n.children.keys()].sort(byText)) walk(n.children.get(k)!, path.endsWith("/") ? path + k : `${path}/${k}`, depth + 1);
  };
  for (const s of starts.length ? starts : ["."]) {
    const n = sh.fs.get(sh.abs(s));
    if (!n) { io.err(`find: '${s}': No such file or directory`); st = 1; } else walk(n, s, 0);
  }
  if (!exec) io.out(unlines(hits));
  else if (args[i - 1] === "+" || args.includes("+")) { if (hits.length) sh.exec(exec.flatMap((x) => (x === "{}" ? hits : [x])), io); }
  else for (const h of hits) sh.exec(exec.map((x) => x.replaceAll("{}", h)), io);
  return st;
}

function grep(sh: Shell, args: string[], io: IO): number {
  const { o, rest } = opts("grep", args, "ivcnrRlLhHEFwxoqs", "emf", { "ignore-case": "i", count: "c", recursive: "r", color: "_" });
  let pats: string[] | null = null;
  if (typeof o.f === "string") { const f = sh.read(o.f); if (typeof f === "string") { io.err(`grep: ${o.f}: ${f}`); return 2; } pats = lines(f.content); }
  const pat = pats ? "" : typeof o.e === "string" ? o.e : rest.shift();
  if (pat === undefined) { io.err("Usage: grep [OPTION]... PATTERNS [FILE]..."); return 2; }
  const one = (x: string) => (o.F ? escapeRe(x) : toRegex(x, !!o.E).source);
  let src = pats ? (pats.length ? pats.map((x) => `(?:${one(x)})`).join("|") : "(?!)") : one(pat);
  if (o.w) src = `(?<!\\w)(?:${src})(?!\\w)`;
  if (o.x) src = `^(?:${src})$`;
  const re = new RegExp(src, o.i ? "gi" : "g");
  let hit = false, st = 0;
  const targets: [string, string][] = [];
  if (o.r || o.R) {
    const walk = (n: Node, p: string) => { if (n.type === "f") targets.push([p, n.content]); else for (const k of [...n.children.keys()].sort(byText)) walk(n.children.get(k)!, p ? `${p}/${k}` : k); };
    for (const p of rest.length ? rest : [""]) { const n = sh.fs.get(sh.abs(p || ".")); if (!n) { io.err(`grep: ${p}: No such file or directory`); st = 2; } else walk(n, p.replace(/\/$/, "")); }
  } else {
    const seen = inputs(sh, "grep", rest, { ...io, err: o.s ? () => {} : io.err }, (t, l) => targets.push([l ?? "(standard input)", t]));
    if (seen) st = 2;
  }
  const label = !o.h && (!!o.H || rest.length > 1 || ((!!o.r || !!o.R) && !(rest.length === 1 && sh.fs.get(sh.abs(rest[0]))?.type === "f")));
  const max = typeof o.m === "string" ? Number(o.m) : Infinity;
  for (const [name, text] of targets) {
    let count = 0;
    const out: string[] = [];
    const pre = (n: number) => (label ? name + ":" : "") + (o.n ? n + ":" : "");
    lines(text).forEach((l, idx) => {
      if (count >= max) return;
      re.lastIndex = 0;
      if (re.test(l) === !!o.v) return;
      re.lastIndex = 0;
      count++;
      if (o.o && !o.v) { for (const m of l.matchAll(re)) if (m[0]) out.push(pre(idx + 1) + m[0]); } else out.push(pre(idx + 1) + l);
    });
    if (count) hit = true;
    if (o.q) continue;
    if (o.l) { if (count) io.out(name + "\n"); } else if (o.L) { if (!count) io.out(name + "\n"); }
    else if (o.c) io.out((label ? name + ":" : "") + count + "\n");
    else io.out(unlines(out));
  }
  return st && !(o.q && hit) ? st : hit ? 0 : 1;
}

function ls(sh: Shell, args: string[], io: IO): number {
  const { o, rest } = opts("ls", args, "laA1RhdStrF", "", { all: "a" });
  const size = (n: Node) => (n.type === "f" ? byteLength(n.content) : 4096);
  const human = (b: number) => { if (b < 1024) return String(b); let u = -1; do { b /= 1024; u++; } while (b >= 1024); return (b < 10 ? (Math.ceil(b * 10) / 10).toFixed(1) : String(Math.ceil(b))) + "KMGT"[u]; };
  const show = (list: [string, Node][], total: boolean) => {
    list.sort(([a], [b]) => byText(a, b));
    if (o.S) list.sort(([, a], [, b]) => size(b) - size(a));
    if (o.r) list.reverse();
    const nm = ([k, n]: [string, Node]) => k + (o.F && n.type === "d" ? "/" : o.F && n.mode & 0o111 ? "*" : "");
    if (!o.l) { io.out(unlines(list.map(nm))); return; }
    if (total) { const kb = list.reduce((s, [, n]) => s + Math.ceil(size(n) / 4096) * 4, 0); io.out(`total ${o.h && kb ? human(kb * 1024) : kb}\n`); }
    const rows = list.map((e) => [modeText(e[1]), e[1].type === "d" ? String(2 + [...e[1].children.values()].filter((c) => c.type === "d").length) : "1", e[1].owner, e[1].group, o.h ? human(size(e[1])) : String(size(e[1])), "Jan 12 09:00", nm(e)]);
    const w = [1, 2, 3, 4].map((c) => Math.max(0, ...rows.map((r) => r[c].length)));
    io.out(unlines(rows.map((r) => `${r[0]} ${r[1].padStart(w[0])} ${r[2].padEnd(w[1])} ${r[3].padEnd(w[2])} ${r[4].padStart(w[3])} ${r[5]} ${r[6]}`)));
  };
  const entries = (d: Dir, abs: string): [string, Node][] => [
    ...(o.a ? [[".", d], ["..", sh.fs.get(sh.fs.split(abs)[0]) ?? d]] as [string, Node][] : []),
    ...[...d.children].filter(([k]) => o.a || o.A || !k.startsWith("."))];
  let st = 0;
  const files: [string, Node][] = [], dirs: [string, Dir][] = [];
  for (const p of rest.length ? rest : ["."]) {
    const n = sh.fs.get(sh.abs(p));
    if (!n) { io.err(`ls: cannot access '${p}': No such file or directory`); st = 2; }
    else if (n.type === "f" || o.d) files.push([p, n]);
    else if (!sh.may(n, 4)) { io.err(`ls: cannot open directory '${p}': Permission denied`); st = 2; }
    else dirs.push([p, n]);
  }
  if (files.length) show(files, false);
  let first = !files.length;
  const list = (p: string, d: Dir) => {
    if (dirs.length > 1 || files.length || o.R) { io.out(`${first ? "" : "\n"}${p}:\n`); }
    first = false;
    show(entries(d, sh.abs(p)), true);
    if (o.R) for (const [k, n] of [...d.children].sort(([a], [b]) => byText(a, b))) if (n.type === "d" && (o.a || !k.startsWith("."))) list(`${p.replace(/\/$/, "")}/${k}`, n);
  };
  for (const [p, d] of dirs.sort(([a], [b]) => byText(a, b))) list(p, d);
  return st;
}

function sed(sh: Shell, args: string[], io: IO): number {
  const { o, rest } = opts("sed", args, "nErs", "e");
  if (args.includes("-i")) throw new ShellError("sed: -i is not available here; write to a new file with > instead");
  const prog = typeof o.e === "string" ? o.e : rest.shift();
  if (!prog) { io.err("Usage: sed [OPTION]... {script} [input-file]..."); return 1; }
  const ext = !!(o.E || o.r);
  const m = /^(?:(\d+|\$)(?:,(\d+|\$))?|\/((?:\\.|[^/])*)\/)?\s*(?:([pd])|s(.)((?:\\.|(?!\5).)*)\5((?:\\.|(?!\5).)*)\5([gip]*))\s*$/.exec(prog);
  if (!m) throw new ShellError(`sed: this terminal supports s/old/new/, Np, N,Mp, Nd, /text/p and /text/d. It cannot run: ${prog}`, 1);
  const re = m[4] ? null : toRegex(m[6], ext, (m[8].includes("g") ? "g" : "") + (m[8].includes("i") ? "i" : ""));
  const by = m[3] !== undefined ? toRegex(m[3], ext) : null;
  let all = "";
  const st = inputs(sh, "sed", rest, io, (t) => { all += t; });
  const ls_ = lines(all), last = ls_.length;
  const no = (v: string | undefined) => (v === "$" ? last : Number(v));
  const out: string[] = [];
  ls_.forEach((l, i) => {
    const n = i + 1;
    const sel = by ? by.test(l) : m[1] ? (m[2] ? n >= no(m[1]) && n <= no(m[2]) : n === no(m[1])) : true;
    if (m[4] === "d") { if (!sel && !o.n) out.push(l); return; }
    if (m[4] === "p") { if (!o.n) out.push(l); if (sel) out.push(l); return; }
    let r = l, changed = false;
    if (sel) r = l.replace(re!, (...g) => { changed = true; return m[7].replace(/\\(\d)|\\n|\\(.)|&/g, (x, d, c) => (d ? g[Number(d)] ?? "" : x === "&" ? g[0] : x === "\\n" ? "\n" : c)); });
    if (!o.n) out.push(r);
    if (changed && m[8].includes("p")) out.push(r);
  });
  io.out(unlines(out));
  return st;
}

const headTail = (name: "head" | "tail"): Command => (sh, args, io) => {
  const { o, rest } = opts(name, args.map((a, i) => (args[i - 1] === "-n" ? a : a.replace(/^-(\d+)$/, "-n$1"))), "qvf", "nc");
  const v = String(o.n ?? "10");
  if (!/^[-+]?\d+$/.test(v)) { io.err(`${name}: invalid number of lines: '${v}'`); return 1; }
  let first = true;
  return inputs(sh, name, rest, io, (t, l) => {
    if (rest.length > 1 && !o.q) { io.out(`${first ? "" : "\n"}==> ${l ?? "standard input"} <==\n`); first = false; }
    const a = lines(t), n = Math.abs(Number(v));
    io.out(unlines(name === "head" ? (v[0] === "-" ? a.slice(0, a.length - n) : a.slice(0, n)) : v[0] === "+" ? a.slice(Math.max(0, n - 1)) : n ? a.slice(-n) : []));
  });
};

const escapes = (s: string) => s.replace(/\\(n|t|\\|e|0)/g, (_, c) => ({ n: "\n", t: "\t", "\\": "\\", e: "\x1b", 0: "\0" } as Record<string, string>)[c]);

export const COMMANDS: Record<string, Command> = {
  pwd: (sh, _, io) => { io.out(sh.cwd + "\n"); return 0; },
  cd: (sh, args, io) => {
    const p = args[0] === "-" ? sh.vars.OLDPWD ?? sh.cwd : args[0] ?? sh.home, abs = sh.abs(p), n = sh.fs.get(abs);
    if (args.length > 1) { io.err("bash: cd: too many arguments"); return 1; }
    if (!n || n.type !== "d") { io.err(`bash: cd: ${p}: ${n ? "Not a directory" : "No such file or directory"}`); return 1; }
    if (!sh.may(n, 1)) { io.err(`bash: cd: ${p}: Permission denied`); return 1; }
    sh.vars.OLDPWD = sh.cwd; sh.cwd = abs; if (args[0] === "-") io.out(abs + "\n");
    return 0;
  },
  ls, find, grep, sed,
  cat: (sh, args, io) => {
    const { o, rest } = opts("cat", args, "nA");
    let n = 0;
    return inputs(sh, "cat", rest, io, (t) => io.out(o.n ? unlines(lines(t).map((l) => `${String(++n).padStart(6)}\t${l}`)) : t));
  },
  echo: (_, args, io) => {
    let nl = true, esc = false;
    while (/^-[neE]+$/.test(args[0] ?? "")) { const f = args.shift()!; if (f.includes("n")) nl = false; if (f.includes("e")) esc = true; }
    const s = args.join(" ");
    io.out((esc ? escapes(s) : s) + (nl ? "\n" : ""));
    return 0;
  },
  printf: (_, args, io) => {
    const f = args.shift();
    if (f === undefined) { io.err("printf: usage: printf format [arguments]"); return 2; }
    do {
      io.out(escapes(f).replace(/%(-?)(\d*)([sd%])/g, (_m, left, w, c) => { if (c === "%") return "%"; const v = args.shift() ?? (c === "d" ? "0" : ""); return left ? v.padEnd(Number(w)) : v.padStart(Number(w)); }));
    } while (args.length && /%-?\d*[sd]/.test(f));
    return 0;
  },
  mkdir: (sh, args, io) => {
    const { o, rest } = opts("mkdir", args, "pv", "m", { parents: "p" });
    if (!rest.length) { io.err("mkdir: missing operand"); return 1; }
    let st = 0;
    for (const p of rest) {
      const abs = sh.abs(p), n = sh.fs.get(abs);
      if (n && !(o.p && n.type === "d")) { io.err(`mkdir: cannot create directory '${p}': File exists`); st = 1; }
      else if (o.p) sh.fs.mkdirp(abs, sh.user);
      else if (!sh.fs.parent(abs)) { io.err(`mkdir: cannot create directory '${p}': No such file or directory`); st = 1; }
      else sh.fs.put(abs, dir(sh.user));
      if (typeof o.m === "string") { const made = sh.fs.get(abs); if (made) made.mode = applyMode(o.m, made); }
    }
    return st;
  },
  rmdir: (sh, args, io) => {
    let st = 0;
    for (const p of args) {
      const n = sh.fs.get(sh.abs(p));
      const why = !n ? "No such file or directory" : n.type !== "d" ? "Not a directory" : n.children.size ? "Directory not empty" : "";
      if (why) { io.err(`rmdir: failed to remove '${p}': ${why}`); st = 1; } else sh.fs.remove(sh.abs(p));
    }
    return st;
  },
  touch: (sh, args, io) => {
    if (!args.length) { io.err("touch: missing file operand"); return 1; }
    let st = 0;
    for (const p of args) if (!sh.fs.get(sh.abs(p))) { const r = sh.write(p, "", false); if (r) { io.err(`touch: cannot touch '${p}': ${r}`); st = 1; } }
    return st;
  },
  rm: remove, cp: copyMove("cp"), mv: copyMove("mv"),
  wc: (sh, args, io) => {
    const { o, rest } = opts("wc", args, "lwcm");
    const all = !(o.l || o.w || o.c || o.m), rows: [number[], string | null][] = [];
    const st = inputs(sh, "wc", rest, io, (t, l) => rows.push([[...(all || o.l ? [(t.match(/\n/g) ?? []).length] : []), ...(all || o.w ? [t.split(/\s+/).filter(Boolean).length] : []), ...(o.m ? [[...t].length] : []), ...(all || o.c ? [byteLength(t)] : [])], l]));
    if (rest.length > 1) rows.push([rows.reduce<number[]>((s, [r]) => r.map((x, i) => x + (s[i] ?? 0)), []), "total"]);
    const bytes = rest.reduce((s, p) => { const r = sh.read(p); return s + (typeof r === "string" ? 0 : byteLength(r.content)); }, 0);
    const w = rows[0]?.[0].length === 1 && rest.length <= 1 ? 1 : rest.length ? String(bytes).length : 7;
    io.out(rows.map(([r, l]) => r.map((x) => String(x).padStart(w)).join(" ") + (l ? " " + l : "") + "\n").join(""));
    return st;
  },
  sort: (sh, args, io) => {
    const { o, rest } = opts("sort", args, "nrufbsV", "kto");
    let k;
    if (typeof o.k === "string") {
      const m = /^(\d+)([nr]*)(?:,(\d+)([nr]*))?$/.exec(o.k);
      if (!m) { io.err(`sort: this terminal supports -k N and -k N,M, not '${o.k}'`); return 2; }
      const f = m[2] + (m[4] ?? "");
      k = { from: Number(m[1]), to: m[3] ? Number(m[3]) : Infinity, n: f.includes("n"), r: f.includes("r") };
    }
    let t = "";
    const st = inputs(sh, "sort", rest, io, (x) => { t += x && !x.endsWith("\n") ? x + "\n" : x; });
    const main = cmpKey(o, k), rev = o.r ? -1 : 1;
    const a = lines(t).sort((x, y) => (main(x, y) || (o.u || o.s ? 0 : byText(x, y))) * rev);
    io.out(unlines(o.u ? a.filter((l, i) => !i || main(a[i - 1], l) !== 0) : a));
    return st ? 2 : 0;
  },
  uniq: (sh, args, io) => {
    const { o, rest } = opts("uniq", args, "cdui");
    return inputs(sh, "uniq", rest.slice(0, 1), io, (t) => {
      const g: [string, number][] = [];
      for (const l of lines(t)) { const p = g[g.length - 1]; if (p && (o.i ? p[0].toLowerCase() === l.toLowerCase() : p[0] === l)) p[1]++; else g.push([l, 1]); }
      io.out(unlines(g.filter(([, n]) => (o.d ? n > 1 : true) && (o.u ? n === 1 : true)).map(([l, n]) => (o.c ? `${String(n).padStart(7)} ${l}` : l))));
    });
  },
  head: headTail("head"), tail: headTail("tail"),
  cut: (sh, args, io) => {
    const { o, rest } = opts("cut", args, "s", "dfc");
    if (typeof o.c === "string") { const ok = ranges("cut", o.c); return inputs(sh, "cut", rest, io, (t) => io.out(unlines(lines(t).map((l) => [...l].filter((_, i) => ok(i + 1)).join(""))))); }
    if (typeof o.f !== "string") { io.err("cut: you must specify a list of bytes, characters, or fields"); return 1; }
    const d = typeof o.d === "string" ? o.d : "\t";
    if (d.length !== 1) { io.err("cut: the delimiter must be a single character"); return 1; }
    const ok = ranges("cut", o.f);
    return inputs(sh, "cut", rest, io, (t) => io.out(unlines(lines(t).filter((l) => !o.s || l.includes(d)).map((l) => (l.includes(d) ? l.split(d).filter((_, i) => ok(i + 1)).join(d) : l)))));
  },
  tr: (_, args, io) => {
    const { o, rest } = opts("tr", args, "dsc");
    const a = expandSet(rest[0] ?? ""), b = expandSet(rest[1] ?? "");
    const inA = (c: string) => a.includes(c) !== !!o.c;
    let s = [...(io.stdin ?? "")];
    if (o.d) s = s.filter((c) => !inA(c));
    else if (b.length) s = s.map((c) => (inA(c) ? b[Math.min(o.c ? b.length - 1 : a.indexOf(c), b.length - 1)] : c));
    if (o.s) { const set = b.length ? b : a; s = s.filter((c, i) => !(i && c === s[i - 1] && set.includes(c))); }
    io.out(s.join(""));
    return 0;
  },
  tee: (sh, args, io) => {
    const { o, rest } = opts("tee", args, "a");
    io.out(io.stdin ?? "");
    for (const p of rest) { const r = sh.write(p, io.stdin ?? "", !!o.a); if (r) { io.err(`tee: ${p}: ${r}`); return 1; } }
    return 0;
  },
  chmod: (sh, args, io) => {
    const flags = args.filter((a) => /^-[Rv]+$/.test(a) || a === "--recursive"), rest = args.filter((a) => !flags.includes(a));
    const spec = rest.shift();
    if (!spec || !rest.length) { io.err(spec ? `chmod: missing operand after '${spec}'` : "chmod: missing operand"); return 1; }
    const deep = flags.some((f) => f.includes("R") || f === "--recursive");
    let st = 0;
    const set = (n: Node) => { n.mode = applyMode(spec, n); if (deep && n.type === "d") for (const c of n.children.values()) set(c); };
    for (const p of rest) {
      const n = sh.fs.get(sh.abs(p));
      if (!n) { io.err(`chmod: cannot access '${p}': No such file or directory`); st = 1; }
      else if (n.owner !== sh.user && sh.user !== "root") { io.err(`chmod: changing permissions of '${p}': Operation not permitted`); st = 1; }
      else set(n);
    }
    return st;
  },
  stat: (sh, args, io) => {
    const { o, rest } = opts("stat", args, "", "c");
    let st = 0;
    for (const p of rest) {
      const n = sh.fs.get(sh.abs(p));
      if (!n) { io.err(`stat: cannot statx '${p}': No such file or directory`); st = 1; continue; }
      const f = typeof o.c === "string" ? o.c : "  File: %n\n  Size: %s\nAccess: (0%a/%A)  Uid: %U  Gid: %G";
      io.out(f.replace(/%([aAnsUGF])/g, (_, c) => ({ a: n.mode.toString(8), A: modeText(n), n: p, s: String(n.type === "f" ? byteLength(n.content) : 4096), U: n.owner, G: n.group, F: n.type === "d" ? "directory" : "regular file" } as Record<string, string>)[c]) + "\n");
    }
    return st;
  },
  xargs: (sh, args, io) => {
    let n = Infinity, I = "";
    while (args[0]?.startsWith("-")) { const a = args.shift()!; if (a === "-n") n = Number(args.shift()); else if (a === "-I") I = args.shift() ?? "{}"; else if (a !== "-r") throw new ShellError(`xargs: this terminal supports -n and -I, not '${a}'`); }
    const cmd = args.length ? args : ["echo"], input = io.stdin ?? "";
    const items = I ? lines(input).map((l) => l.trim()) : input.split(/\s+/).filter(Boolean);
    let st = 0;
    if (I) for (const it of items) st = sh.exec(cmd.map((c) => c.replaceAll(I, it)), { ...io, stdin: "" }) || st;
    else for (let i = 0; i < Math.max(items.length, 1); i += n) st = sh.exec([...cmd, ...items.slice(i, i + n)], { ...io, stdin: "" }) || st;
    return st ? 123 : 0;
  },
  basename: (_, args, io) => { let b = (args[0] ?? "").replace(/\/+$/, "").split("/").pop()!; if (args[1] && b !== args[1] && b.endsWith(args[1])) b = b.slice(0, -args[1].length); io.out(b + "\n"); return 0; },
  dirname: (_, args, io) => { const p = (args[0] ?? "").replace(/\/+$/, ""), i = p.lastIndexOf("/"); io.out((i < 0 ? "." : p.slice(0, i) || "/") + "\n"); return 0; },
  whoami: (sh, _, io) => { io.out(sh.user + "\n"); return 0; },
  id: (sh, _, io) => { io.out(`uid=1000(${sh.user}) gid=1000(${sh.user}) groups=1000(${sh.user})\n`); return 0; },
  hostname: (_s, _a, io) => { io.out("practice\n"); return 0; },
  uname: (_, args, io) => { io.out(args.includes("-a") ? "Linux practice 6.8.0 (practice terminal in your browser)\n" : "Linux\n"); return 0; },
  true: () => 0, false: () => 1, ":": () => 0,
  export: (sh, args) => { for (const a of args) { const i = a.indexOf("="); if (i > 0) sh.vars[a.slice(0, i)] = a.slice(i + 1); } return 0; },
  set: (sh, args) => { for (const a of args) { if (a === "-e") sh.errexit = true; else if (a === "+e") sh.errexit = false; else throw new ShellError(`set: this terminal supports set -e, not '${a}'`); } return 0; },
  history: (sh, _, io) => { io.out(unlines(sh.history.map((h, i) => `${String(i + 1).padStart(5)}  ${h}`))); return 0; },
  help: (_s, _a, io) => { io.out(`Commands in this practice terminal:\n  ${Object.keys(COMMANDS).filter((c) => /^[a-z]/.test(c)).sort().join(" ")}\n\nType 'man grep' (or any command) for a short guide.\nNothing here touches your real computer.\n`); return 0; },
  man: (_, args, io) => { const m = MAN[args[0] ?? ""]; if (!args[0]) { io.out("What manual page do you want? For example, try 'man ls'.\n"); return 1; } if (!m) { io.err(`No manual entry for ${args[0]}`); return 16; } io.out(m + "\n"); return 0; },
  bash: (sh, args, io) => {
    const p = args.shift();
    if (!p) { io.err("bash: give a script to run, for example: bash check.sh"); return 1; }
    const f = sh.read(p);
    if (typeof f === "string") { io.err(`bash: ${p}: ${f}`); return f.startsWith("Perm") ? 126 : 127; }
    return sh.script(f.content, io, args);
  },
};
COMMANDS.sh = COMMANDS.bash; COMMANDS.egrep = (sh, a, io) => grep(sh, ["-E", ...a], io); COMMANDS.less = COMMANDS.more = COMMANDS.cat;

const MAN: Record<string, string> = {
  ls: "ls: list what is in a folder\n  ls              names only\n  ls -l           permissions, owner, size\n  ls -a           include hidden files (names that start with a dot)\n  ls -lh          sizes a person can read",
  cd: "cd: move to another folder\n  cd notes        into notes\n  cd ..           up one level\n  cd              back to your home folder\n  cd -            back to where you were",
  pwd: "pwd: print the folder you are in",
  cat: "cat: print files\n  cat a.txt\n  cat -n a.txt    with line numbers",
  mkdir: "mkdir: make folders\n  mkdir notes\n  mkdir -p a/b/c  make every missing folder on the way",
  touch: "touch: create an empty file if it does not exist",
  cp: "cp: copy\n  cp a.txt b.txt\n  cp -r folder copy   copy a whole folder",
  mv: "mv: move or rename\n  mv old.txt new.txt\n  mv a.txt folder/",
  rm: "rm: delete. There is no recycle bin.\n  rm a.txt\n  rm -r folder    delete a folder and everything in it",
  grep: "grep: keep the lines that match\n  grep error log.txt\n  grep -i error log.txt      ignore upper and lower case\n  grep -v error log.txt      lines that do NOT match\n  grep -c error log.txt      count the lines\n  grep -r password folder    search every file in a folder\n  grep -E 'one|two' log.txt  either word\n  grep -o 'pattern' file     only the matching part\n  grep -vxFf known.txt all.txt   lines of all.txt that are not in known.txt",
  find: "find: look for files by name, type, size or permission\n  find . -name '*.txt'\n  find . -type d              folders only\n  find . -size +10k           bigger than 10 KB\n  find . -type f -perm /004   files that everyone can read\n  find . -perm -4000          setuid programs\n  find . -name '*.sh' -exec chmod 700 {} \\;",
  chmod: "chmod: change permissions\n  chmod 640 file      owner rw, group r, others nothing\n  chmod u+x run.sh    let the owner run it\n  chmod o-r file      others may not read it\n  chmod -R o-rwx dir  a folder and everything in it",
  wc: "wc: count\n  wc -l file    lines\n  wc -w file    words\n  wc -c file    bytes",
  sort: "sort: put lines in order\n  sort -n   by number\n  sort -r   backwards\n  sort -u   drop repeats\n  sort -t: -k3 -n   by the third field, separated by :",
  uniq: "uniq: join repeated lines that are next to each other, so sort first\n  sort names | uniq -c    count each one",
  head: "head: the first lines\n  head -n 5 file", tail: "tail: the last lines\n  tail -n 5 file\n  tail -n +2 file   everything from line 2",
  cut: "cut: keep some columns\n  cut -d' ' -f1 log.txt    first word\n  cut -d, -f2,4 data.csv   columns 2 and 4",
  tr: "tr: change or delete characters\n  tr a-z A-Z\n  tr -d ' '\n  tr -s ' '   squeeze repeated spaces into one",
  sed: "sed: edit text as it passes\n  sed 's/old/new/'    first match on each line\n  sed 's/old/new/g'   every match\n  sed -n '3p'         only line 3",
  stat: "stat: details of a file\n  stat -c '%a %n' file    permissions as a number, then the name",
  xargs: "xargs: turn lines of input into arguments\n  find . -name '*.tmp' | xargs rm",
  echo: "echo: print text\n  echo hello > a.txt    write it to a file\n  echo more >> a.txt    add to the end",
  tee: "tee: write to a file and also pass the text on\n  sort names | tee sorted.txt",
  bash: "bash: run a script\n  bash check.sh",
};
export type { File };
