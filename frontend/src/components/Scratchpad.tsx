import { useEffect, useState } from "react";
import { onPyStatus, runPractice, type RunResult } from "../py";
import CodeInput from "./CodeInput";
import { Button } from "./ui";

/** The lesson's examples that can run in a page. The first line of a block says so if it cannot (docs/CONTENT_GUIDE.md). */
export const canRun = (code: string) => !/^#.*(real terminal|needs the internet|not runnable)/i.test(code);
export const runnable = (markdown: string) => [...markdown.matchAll(/```python\n([\s\S]*?)```/g)].map((m) => m[1]).filter(canRun);

/** Runs the lesson's own examples, and anything the learner tries, in the page. */
export default function Scratchpad({ markdown }: { markdown: string }) {
  const examples = runnable(markdown);
  const [code, setCode] = useState(examples[0] ?? 'print("hello")\n');
  const [out, setOut] = useState<RunResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("");
  useEffect(() => { onPyStatus(setStatus); return () => onPyStatus(() => {}); }, []);
  const run = async () => { if (busy) return; setBusy(true); setOut(null); try { setOut(await runPractice(code)); } finally { setBusy(false); } };
  return (
    <div>
      <div className="mb-2 flex flex-wrap items-center justify-between gap-2">
        <h3 className="text-sm font-medium">Try it: run the examples, then change them</h3>
        {examples.length > 1 && (
          <label className="flex items-center gap-2 text-sm">Load
            <select defaultValue={0} onChange={(e) => { setCode(examples[Number(e.target.value)]); setOut(null); }} className="rounded-md border border-slate-300 bg-white px-2 py-1">
              {examples.map((_, i) => <option key={i} value={i}>example {i + 1} of {examples.length}</option>)}
            </select></label>
        )}
      </div>
      <CodeInput value={code} onChange={setCode} onRun={run} label="practice code" />
      <div className="mt-2 flex items-center gap-3"><Button onClick={run} disabled={busy}>{busy ? "Running…" : "Run"}</Button>{status && <span className="text-xs text-slate-500">{status}</span>}</div>
      <pre role="status" className={`mt-2 max-h-80 overflow-auto whitespace-pre-wrap rounded-lg p-3 text-sm wrap-anywhere ${out ? (out.ok ? "bg-slate-100" : "bg-rose-50 text-rose-900") : ""}`}>{out && (out.output || "(it ran and printed nothing)")}</pre>
    </div>
  );
}
