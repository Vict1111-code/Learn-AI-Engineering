import { COMMANDS, globRe, type IO } from "./commands.ts";
import { byText, FS, file, type File, type FileSpec, type Node } from "./fs.ts";
import { parse, ShellError, type Cmd, type Word } from "./parse.ts";

export interface Result { stdout: string; stderr: string; status: number; /** Both streams in the order they were written. */ screen: string }
export interface World { user?: string; cwd?: string; files?: FileSpec[] }
class Exit extends Error { code: number; constructor(code: number) { super("exit"); this.code = code; } }
const MAX_STEPS = 5000;

export class Shell {
  fs = new FS();
  user: string;
  home: string;
  cwd: string;
  vars: Record<string, string>;
  args: string[] = [];
  status = 0;
  errexit = false;
  history: string[] = [];
  private steps = 0;
  private depth = 0;

  constructor(w: World = {}) {
    this.user = w.user ?? "student";
    this.home = `/home/${this.user}`;
    this.cwd = w.cwd ?? this.home;
    this.vars = { HOME: this.home, USER: this.user, SHELL: "/bin/bash", PATH: "/usr/local/bin:/usr/bin:/bin" };
    this.fs.mkdirp("/home", "root"); this.fs.mkdirp("/tmp", "root"); this.fs.get("/tmp")!.mode = 0o1777;
    this.fs.mkdirp(this.home, this.user); this.fs.mkdirp(this.cwd, this.user);
    this.fs.load(w.files ?? [], this.cwd, this.user);
  }

  abs(p: string) { return this.fs.norm(p, this.cwd); }
  may(n: Node, bit: 1 | 2 | 4): boolean { return this.user === "root" || ((n.mode >> (n.owner === this.user ? 6 : 0)) & bit) !== 0; }
  read(p: string): File | string {
    const n = this.fs.get(this.abs(p));
    if (!n) return "No such file or directory";
    if (n.type === "d") return "Is a directory";
    return this.may(n, 4) ? n : "Permission denied";
  }
  /** Returns an error message, or "" when it worked. */
  write(p: string, text: string, append: boolean): string {
    const abs = this.abs(p);
    if (abs === "/dev/null") return "";
    const n = this.fs.get(abs), parent = this.fs.parent(abs);
    if (n?.type === "d") return "Is a directory";
    if (n) { if (!this.may(n, 2)) return "Permission denied"; n.content = (append ? n.content : "") + text; return ""; }
    if (!parent) return "No such file or directory";
    if (!this.may(parent, 2)) return "Permission denied";
    this.fs.put(abs, file(this.user, text));
    return "";
  }

  /** One line typed at the prompt. */
  run(line: string): Result { if (line.trim()) this.history.push(line.trim()); return this.capture((io) => this.script(line, io)); }
  runScript(src: string): Result { return this.capture((io) => this.script(src, io)); }
  private capture(f: (io: IO) => number): Result {
    let stdout = "", stderr = "", screen = "";
    this.steps = 0;
    const io: IO = { stdin: null, out: (s) => { stdout += s; screen += s; }, err: (s) => { stderr += s + "\n"; screen += s + "\n"; } };
    const status = f(io);
    return { stdout, stderr, status, screen };
  }

  script(src: string, io: IO, args: string[] = []): number {
    if (++this.depth > 20) { this.depth--; io.err("bash: scripts are calling each other without end"); return 1; }
    const outer = { args: this.args, errexit: this.errexit };
    this.args = args;
    try { return (this.status = this.list(src, io)); }
    catch (e) {
      if (e instanceof Exit) return (this.status = e.code);
      if (e instanceof ShellError) { io.err(`bash: ${e.message}`); return (this.status = e.status); }
      throw e;
    } finally { this.args = outer.args; this.errexit = outer.errexit; this.depth--; }
  }

  private list(src: string, io: IO): number {
    let skip = false;
    for (const it of parse(src)) {
      if (!skip) {
        this.status = this.pipeline(it.pipe, io);
        if (it.negate) this.status = this.status ? 0 : 1;
        else if (this.errexit && this.status && it.next !== "&&" && it.next !== "||") throw new Exit(this.status);
      }
      skip = it.next === "&&" ? this.status !== 0 : it.next === "||" ? this.status === 0 : false;
    }
    return this.status;
  }

  private pipeline(cmds: Cmd[], io: IO): number {
    let stdin = io.stdin, st = 0;
    const solo = cmds.length === 1;
    const cwd = this.cwd, vars = { ...this.vars };
    cmds.forEach((c, i) => {
      let buf = "";
      const last = i === cmds.length - 1;
      if (i) { this.cwd = cwd; this.vars = { ...vars }; }
      st = this.simple(c, { stdin, out: last ? io.out : (s) => { buf += s; }, err: io.err });
      stdin = buf;
    });
    if (!solo) { this.cwd = cwd; this.vars = vars; }       // like bash: each part of a pipe has its own shell
    return st;
  }

  private simple(c: Cmd, io: IO): number {
    if (++this.steps > MAX_STEPS) throw new ShellError("stopped: too many commands. Is something running without end?", 1);
    const argv = c.words.flatMap((w) => this.expand(w, io));
    for (const [k, w] of c.assigns) { const v = this.text(w, io); this.vars[k] = v; }
    let { stdin, out, err } = io;
    const sink = (path: string, append: boolean) => {
      const bad = this.write(path, "", append);
      if (bad) { io.err(`bash: ${path}: ${bad}`); return null; }
      return (s: string) => { this.write(path, s, true); };
    };
    for (const r of c.redirs) {
      if (r.op === "<<") { stdin = this.text(r.target, io); continue; }
      const t = this.expand(r.target, io);
      if (t.length !== 1) { io.err("bash: ambiguous redirect"); return 1; }
      if (r.op === "<") { const f = this.read(t[0]); if (typeof f === "string") { io.err(`bash: ${t[0]}: ${f}`); return 1; } stdin = f.content; continue; }
      if (r.op === ">&") { if (r.fd === 2) { const o = out; err = (s) => o(s + "\n"); } else { const e = err; out = (s) => { for (const l of s.replace(/\n$/, "").split("\n")) e(l); }; } continue; }
      const f = sink(t[0], r.op === ">>");
      if (!f) return 1;
      if (r.fd === 1) out = f; else err = (s) => f(s + "\n");
    }
    return argv.length ? this.exec(argv, { stdin, out, err }) : 0;
  }

  exec(argv: string[], io: IO): number {
    if (++this.steps > MAX_STEPS) throw new ShellError("stopped: too many commands. Is something running without end?", 1);
    const [name, ...args] = argv;
    if (name === "exit") throw new Exit(Number(args[0] ?? this.status));
    if (name.includes("/")) {
      const base = name.split("/").pop()!, f = this.read(name);
      if (typeof f === "string") {
        if (/^\/(usr\/)?bin\//.test(name) && Object.hasOwn(COMMANDS, base)) return this.exec([base, ...args], io);
        io.err(`bash: ${name}: ${f}`); return f.startsWith("No") ? 127 : 126;
      }
      if (!this.may(f, 1)) { io.err(`bash: ${name}: Permission denied`); return 126; }
      return this.script(f.content, io, args);
    }
    const cmd = Object.hasOwn(COMMANDS, name) ? COMMANDS[name] : undefined;
    if (!cmd) { io.err(`bash: ${name}: command not found`); return 127; }
    try { return cmd(this, args, io); }
    catch (e) { if (e instanceof ShellError) { io.err(e.message); return e.status; } throw e; }
  }

  private value(name: string): string {
    if (name === "?") return String(this.status);
    if (name === "#") return String(this.args.length);
    if (name === "@" || name === "*") return this.args.join(" ");
    if (name === "PWD") return this.cwd;
    if (/^\d$/.test(name)) return name === "0" ? "bash" : this.args[Number(name) - 1] ?? "";
    return this.vars[name] ?? "";
  }
  private substitute(src: string, io: IO): string {
    let s = "";
    const cwd = this.cwd, vars = { ...this.vars };
    this.script(src, { stdin: io.stdin, out: (x) => { s += x; }, err: io.err }, this.args);
    this.cwd = cwd; this.vars = vars;
    return s.replace(/\n+$/, "");
  }
  private text(w: Word, io: IO): string {
    return w.map((p) => (p.t === "lit" ? (p.q ? p.v : p.v.replace(/^~(?=\/|$)/, this.home)) : p.t === "var" ? this.value(p.v) : this.substitute(p.v, io))).join("");
  }

  /** Variables, $(...), word splitting, then wildcards: the order bash uses. */
  private expand(w: Word, io: IO): string[] {
    const fields: { s: string; glob: string; wild: boolean }[] = [];
    let open = false;
    const add = (s: string, q: boolean) => {
      if (!open) { fields.push({ s: "", glob: "", wild: false }); open = true; }
      const f = fields[fields.length - 1];
      f.s += s; f.glob += q ? s.replace(/[*?[\]\\]/g, "\\$&") : s; if (!q && /[*?[]/.test(s)) f.wild = true;
    };
    w.forEach((p, i) => {
      if (p.t === "lit") { add(i === 0 && !p.q ? p.v.replace(/^~(?=\/|$)/, this.home) : p.v, p.q); return; }
      const v = p.t === "var" ? this.value(p.v) : this.substitute(p.v, io);
      if (p.q) { add(v, true); return; }
      const parts = v.split(/[ \t\n]+/);
      parts.forEach((x, j) => { if (j) open = false; if (x) add(x, false); });
    });
    return fields.flatMap((f) => { if (!f.wild) return [f.s]; const m = this.glob(f.glob); return m.length ? m : [f.s]; });
  }

  private glob(pattern: string): string[] {
    const abs = pattern.startsWith("/");
    let at = [abs ? "/" : ""];
    for (const seg of pattern.split("/").filter(Boolean)) {
      const plain = seg.replace(/\\(.)/g, "$1");
      const wild = /(^|[^\\])[*?[]/.test(seg);
      const re = wild ? globRe(seg.replace(/\\(.)/g, "$1")) : null;
      at = at.flatMap((b) => {
        const n = this.fs.get(this.abs(b || "."));
        if (n?.type !== "d") return [];
        const names = re ? [...n.children.keys()].filter((k) => re.test(k) && (seg.startsWith(".") || !k.startsWith("."))).sort(byText) : n.children.has(plain) || plain === ".." || plain === "." ? [plain] : [];
        return names.map((k) => (b && !b.endsWith("/") ? `${b}/${k}` : b + k));
      });
    }
    return pattern.endsWith("/") ? at.filter((p) => this.fs.get(this.abs(p))?.type === "d").map((p) => p + "/") : at;
  }
}
