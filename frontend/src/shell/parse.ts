/** Splits a command line the way bash does, for the part of the language the course uses. */
export class ShellError extends Error { status: number; constructor(m: string, status = 2) { super(m); this.status = status; } }

/** A piece of a word. `q` means quoted: no globbing and no splitting. */
export type Part = { t: "lit"; v: string; q: boolean } | { t: "var"; v: string; q: boolean } | { t: "sub"; v: string; q: boolean };
export type Word = Part[];
export interface Redir { fd: 1 | 2; op: ">" | ">>" | "<" | ">&" | "<<"; target: Word }
export interface Cmd { assigns: [string, Word][]; words: Word[]; redirs: Redir[] }
export interface Item { pipe: Cmd[]; negate: boolean; next: "&&" | "||" | ";" | null }

type Tok = { t: "word"; w: Word; raw: string } | { t: "op"; v: string } | { t: "doc"; w: Word };
const RESERVED = new Set(["if", "then", "else", "elif", "fi", "for", "while", "until", "do", "done", "case", "esac", "function", "[[", "{", "}", "select"]);

function readSub(s: string, i: number): [string, number] {   // s[i] is just after "$("
  let depth = 1, q = "";
  const start = i;
  for (; i < s.length; i++) {
    const c = s[i];
    if (q) { if (c === q) q = ""; else if (c === "\\" && q === '"') i++; continue; }
    if (c === "'" || c === '"') q = c;
    else if (c === "\\") i++;
    else if (c === "(") depth++;
    else if (c === ")" && --depth === 0) return [s.slice(start, i), i + 1];
  }
  throw new ShellError("unexpected end of file: a $( is never closed");
}

function readVar(s: string, i: number, q: boolean): [Part, number] {   // s[i] === "$"
  const n = s[i + 1] ?? "";
  if (n === "(") {
    if (s[i + 2] === "(") throw new ShellError("$(( )) arithmetic is not available in this practice terminal");
    const [v, j] = readSub(s, i + 2);
    return [{ t: "sub", v, q }, j];
  }
  if (n === "{") {
    const end = s.indexOf("}", i);
    const name = end === -1 ? "" : s.slice(i + 2, end);
    if (!/^(\w+|[?#@*])$/.test(name)) throw new ShellError(`\${${name}}: this form is not available in this practice terminal`);
    return [{ t: "var", v: name, q }, end + 1];
  }
  const m = /^([A-Za-z_]\w*|[0-9?#@*])/.exec(s.slice(i + 1));
  return m ? [{ t: "var", v: m[1], q }, i + 1 + m[1].length] : [{ t: "lit", v: "$", q }, i + 1];
}

/** The body of a <<WORD block. With a quoted word it is plain text; otherwise $NAME and $(...) are filled in. */
function docBody(body: string, plain: boolean): Word {
  const w: Word = [{ t: "lit", v: "", q: true }];
  for (let i = 0; i < body.length;) {
    if (!plain && body[i] === "$") { const [p, j] = readVar(body, i, true); w.push(p); i = j; continue; }
    if (!plain && body[i] === "\\" && /[$`\\]/.test(body[i + 1] ?? "")) i++;
    const last = w[w.length - 1];
    if (last.t === "lit") last.v += body[i++]; else w.push({ t: "lit", v: body[i++], q: true });
  }
  return w;
}

export function tokenize(s: string): Tok[] {
  const toks: Tok[] = [];
  const docs: { tok: { t: "doc"; w: Word }; end: string; plain: boolean }[] = [];
  let i = 0;
  while (i < s.length) {
    const c = s[i];
    if (c === " " || c === "\t" || c === "\r") { i++; continue; }
    if (c === "\\" && s[i + 1] === "\n") { i += 2; continue; }
    if (c === "#") { while (i < s.length && s[i] !== "\n") i++; continue; }
    if (c === "\n") {
      toks.push({ t: "op", v: "\n" }); i++;
      for (const d of docs.splice(0)) {
        let body = "";
        for (;;) {
          if (i >= s.length) throw new ShellError(`the << block is never closed: put ${d.end} on a line by itself`);
          const e = s.indexOf("\n", i), ln = s.slice(i, e === -1 ? s.length : e);
          i = e === -1 ? s.length : e + 1;
          if (ln === d.end) break;
          body += ln + "\n";
        }
        d.tok.w = docBody(body, d.plain);
      }
      continue;
    }
    const here = /^<<\s*(['"]?)([A-Za-z_]\w*)\1/.exec(s.slice(i));
    if (here) { const tok: Tok = { t: "doc", w: [] }; toks.push(tok); docs.push({ tok: tok as { t: "doc"; w: Word }, end: here[2], plain: !!here[1] }); i += here[0].length; continue; }
    const op = /^(&&|\|\||2>&1|2>>|2>|1>|>>|&>|>&2|[|;&<>()])/.exec(s.slice(i));
    if (op) { toks.push({ t: "op", v: op[1] }); i += op[1].length; continue; }
    const w: Word = [];
    const start = i;
    const lit = (v: string, q: boolean) => { const last = w[w.length - 1]; if (last?.t === "lit" && last.q === q) last.v += v; else w.push({ t: "lit", v, q }); };
    while (i < s.length && !/[\s|;&<>()]/.test(s[i])) {
      const ch = s[i];
      if (ch === "'") {
        const e = s.indexOf("'", i + 1);
        if (e === -1) throw new ShellError("unexpected end of file: a ' quote is never closed");
        lit(s.slice(i + 1, e), true); i = e + 1;
      } else if (ch === '"') {
        i++; lit("", true);
        while (s[i] !== '"') {
          if (i >= s.length) throw new ShellError('unexpected end of file: a " quote is never closed');
          if (s[i] === "\\" && /["\\$`\n]/.test(s[i + 1] ?? "")) { if (s[i + 1] !== "\n") lit(s[i + 1], true); i += 2; }
          else if (s[i] === "$") { const [p, j] = readVar(s, i, true); w.push(p); i = j; }
          else lit(s[i++], true);
        }
        i++;
      } else if (ch === "\\") { if (s[i + 1] !== "\n") lit(s[i + 1] ?? "\\", true); i += 2; }
      else if (ch === "$") { const [p, j] = readVar(s, i, false); w.push(p); i = j; }
      else if (ch === "`") throw new ShellError("backquotes: use $(command) instead");
      else { lit(ch, false); i++; }
    }
    toks.push({ t: "word", w, raw: s.slice(start, i) });
  }
  if (docs.length) throw new ShellError(`the << block is never closed: put ${docs[0].end} on a line by itself`);
  return toks;
}

export function parse(src: string): Item[] {
  const toks = tokenize(src);
  const items: Item[] = [];
  let i = 0;
  const near = (v: string) => new ShellError(`syntax error near unexpected token \`${v === "\n" ? "newline" : v}'`);
  const isOp = (...v: string[]) => { const t = toks[i]; return t?.t === "op" && v.includes(t.v); };
  const skipNl = () => { while (isOp("\n")) i++; };
  while (i < toks.length) {
    if (isOp("\n")) { i++; continue; }
    const pipe: Cmd[] = [];
    let negate = false;
    if (toks[i].t === "word" && (toks[i] as { raw: string }).raw === "!") { negate = true; i++; }
    for (;;) {
      const cmd: Cmd = { assigns: [], words: [], redirs: [] };
      for (; i < toks.length; i++) {
        const t = toks[i];
        if (t.t === "word") {
          if (!cmd.words.length && RESERVED.has(t.raw)) throw new ShellError(`'${t.raw}' blocks are real bash, but this practice terminal does not run them`);
          const a = /^([A-Za-z_]\w*)=/.exec(t.raw);
          if (a && !cmd.words.length) {
            const first = t.w[0] as { v: string; q: boolean };
            cmd.assigns.push([a[1], [{ t: "lit", v: first.v.slice(a[0].length), q: first.q }, ...t.w.slice(1)]]);
          } else cmd.words.push(t.w);
          continue;
        }
        if (t.t === "doc") { cmd.redirs.push({ fd: 1, op: "<<", target: t.w }); continue; }
        if (t.v === "2>&1") { cmd.redirs.push({ fd: 2, op: ">&", target: [{ t: "lit", v: "1", q: true }] }); continue; }
        if (t.v === ">&2") { cmd.redirs.push({ fd: 1, op: ">&", target: [{ t: "lit", v: "2", q: true }] }); continue; }
        if (/^(2>>|2>|1>|>>|&>|[<>])$/.test(t.v)) {
          const n = toks[++i];
          if (n?.t !== "word") throw near(n?.t === "op" ? n.v : "\n");
          if (t.v === "&>") { cmd.redirs.push({ fd: 1, op: ">", target: n.w }, { fd: 2, op: ">&", target: [{ t: "lit", v: "1", q: true }] }); continue; }
          cmd.redirs.push({ fd: t.v.startsWith("2") ? 2 : 1, op: t.v === "<" ? "<" : t.v.endsWith(">>") ? ">>" : ">", target: n.w });
          continue;
        }
        break;
      }
      if (!cmd.words.length && !cmd.assigns.length && !cmd.redirs.length) throw near(isOp("\n") || i >= toks.length ? "\n" : (toks[i] as { v: string }).v);
      pipe.push(cmd);
      if (isOp("|")) { i++; skipNl(); if (i >= toks.length) throw new ShellError("unexpected end of file: nothing follows the |"); continue; }
      break;
    }
    if (toks[i]?.t === "doc") throw new ShellError("syntax error near <<");
    if (isOp("(", ")")) throw near((toks[i] as { v: string }).v);
    if (isOp("&")) throw new ShellError("running commands in the background with & is not available in this practice terminal");
    let next: Item["next"] = null;
    if (isOp("&&", "||")) { next = (toks[i] as { v: "&&" | "||" }).v; i++; skipNl(); if (i >= toks.length) throw new ShellError("unexpected end of file"); }
    else if (isOp(";", "\n")) { next = ";"; i++; }
    items.push({ pipe, negate, next });
  }
  return items;
}
