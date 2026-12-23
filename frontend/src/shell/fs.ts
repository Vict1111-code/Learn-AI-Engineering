/** A tiny in-memory Linux file system for the practice terminal. Nothing here touches the learner's computer. */
export interface Dir { type: "d"; mode: number; owner: string; group: string; children: Map<string, Node> }
export interface File { type: "f"; mode: number; owner: string; group: string; content: string }
export type Node = Dir | File;
export interface FileSpec { path: string; content?: string; mode?: string | number; owner?: string; dir?: boolean }

export const dir = (owner: string, mode = 0o755): Dir => ({ type: "d", mode, owner, group: owner, children: new Map() });
export const file = (owner: string, content = "", mode = 0o644): File => ({ type: "f", mode, owner, group: owner, content });

/** Bytes, not characters: `ls -l` and `wc -c` count bytes. */
export const byteLength = (s: string) => new TextEncoder().encode(s).length;
export const byText = (a: string, b: string) => (a < b ? -1 : a > b ? 1 : 0);

export class FS {
  root: Dir = dir("root");

  norm(path: string, cwd: string): string {
    const out: string[] = [];
    for (const part of (path.startsWith("/") ? path : `${cwd}/${path}`).split("/")) {
      if (!part || part === ".") continue;
      if (part === "..") out.pop(); else out.push(part);
    }
    return "/" + out.join("/");
  }
  get(abs: string): Node | null {
    let n: Node = this.root;
    for (const p of abs.split("/").filter(Boolean)) {
      if (n.type !== "d") return null;
      const next: Node | undefined = n.children.get(p);
      if (!next) return null;
      n = next;
    }
    return n;
  }
  split(abs: string): [string, string] { const i = abs.lastIndexOf("/"); return [abs.slice(0, i) || "/", abs.slice(i + 1)]; }
  parent(abs: string): Dir | null { const p = this.get(this.split(abs)[0]); return p?.type === "d" ? p : null; }
  put(abs: string, node: Node) { this.parent(abs)!.children.set(this.split(abs)[1], node); }
  remove(abs: string) { this.parent(abs)?.children.delete(this.split(abs)[1]); }
  mkdirp(abs: string, owner: string) {
    let at = "";
    for (const p of abs.split("/").filter(Boolean)) { at += "/" + p; if (!this.get(at)) this.put(at, dir(owner)); }
  }
  clone(n: Node, owner: string): Node {
    if (n.type === "f") return { ...n, owner, group: owner };
    return { ...n, owner, group: owner, children: new Map([...n.children].map(([k, v]) => [k, this.clone(v, owner)])) };
  }
  load(specs: FileSpec[], cwd: string, owner: string) {
    for (const f of specs) {
      const abs = this.norm(f.path, cwd);
      const who = f.owner ?? owner;
      if (f.dir) this.mkdirp(abs, who);
      else { this.mkdirp(this.split(abs)[0], who); this.put(abs, file(who, f.content ?? "")); }
      if (f.mode !== undefined) this.get(abs)!.mode = parseInt(String(f.mode), 8);
    }
  }
}
