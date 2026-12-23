import { useEffect, useRef, useState } from "react";
import { world, type ShellSpec } from "../shell/checks.ts";
import { Shell } from "../shell/shell.ts";

/** A place to try commands on the exercise's files. It runs in the page and cannot reach the learner's computer. */
export default function Terminal({ spec, title = "Terminal: try things here first" }: { spec: ShellSpec; title?: string }) {
  const sh = useRef<Shell>(null!);
  sh.current ??= new Shell(world(spec, spec.cases[0]));
  const [log, setLog] = useState<{ prompt: string; line: string; out: string }[]>([]);
  const [line, setLine] = useState("");
  const [at, setAt] = useState(-1);
  const box = useRef<HTMLDivElement>(null);
  const input = useRef<HTMLInputElement>(null);
  useEffect(() => { box.current?.scrollTo({ top: box.current.scrollHeight }); }, [log]);
  const s = sh.current;
  const where = s.cwd === s.home ? "~" : s.cwd.startsWith(s.home + "/") ? "~" + s.cwd.slice(s.home.length) : s.cwd;
  const prompt = `${s.user}@practice:${where}$`;

  const run = (text: string) => {
    setAt(-1); setLine("");
    if (text.trim() === "clear") { s.history.push("clear"); setLog([]); return; }
    const out = s.run(text).screen;
    setLog((l) => [...l.slice(-200), { prompt, line: text, out }]);
  };
  const recall = (step: number) => {
    const n = Math.max(-1, Math.min(s.history.length - 1, at + step));
    setAt(n); setLine(n < 0 ? "" : s.history[s.history.length - 1 - n]);
  };
  const reset = () => { sh.current = new Shell(world(spec, spec.cases[0])); setLog([]); setLine(""); input.current?.focus(); };

  return (
    <div>
      <div className="mb-1 flex items-center justify-between gap-2">
        <p className="text-sm font-medium">{title}</p>
        <button onClick={reset} className="text-sm font-medium text-sky-700 underline">Start again with fresh files</button>
      </div>
      <div ref={box} onClick={() => { if (!getSelection()?.toString()) input.current?.focus(); }}
        className="h-72 overflow-auto rounded-lg bg-slate-950 p-3 font-mono text-base leading-relaxed text-slate-100 sm:text-sm">
        <p className="text-slate-400">Type a command and press Enter. Try <b className="text-slate-200">ls</b>, or <b className="text-slate-200">help</b> for the list.</p>
        <div role="log" aria-label="terminal output">
          {log.map((e, i) => <div key={i}><div className="wrap-anywhere"><span className="text-emerald-400">{e.prompt}</span> <span className="whitespace-pre-wrap">{e.line}</span></div>{e.out && <pre className="whitespace-pre-wrap wrap-anywhere">{e.out.replace(/\n$/, "")}</pre>}</div>)}
        </div>
        <label className="flex gap-2"><span className="shrink-0 text-emerald-400">{prompt}</span>
          <input ref={input} value={line} aria-label="command" autoCapitalize="off" autoCorrect="off" autoComplete="off" spellCheck={false}
            onChange={(e) => setLine(e.target.value)} className="min-w-0 flex-1 bg-transparent outline-none"
            onPaste={(e) => { const t = e.clipboardData.getData("text").trim(); if (t.includes("\n")) { e.preventDefault(); run(line + t); } }}
            onKeyDown={(e) => {
              if (e.key === "Enter") run(line);
              else if (e.key === "ArrowUp") { e.preventDefault(); recall(1); }
              else if (e.key === "ArrowDown") { e.preventDefault(); recall(-1); }
            }} /></label>
      </div>
      <p className="mt-1 text-xs text-slate-500">These files exist only on this page, so you cannot break anything. ↑ brings back earlier commands.</p>
    </div>
  );
}
