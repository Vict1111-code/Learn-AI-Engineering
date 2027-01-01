import { useState, type ReactNode } from "react";
import { runPractice, type RunResult } from "../py";
import CodeInput from "./CodeInput";
import { Button } from "./ui";

/** A worked example with its own Run button. The learner can run it as written, or change it and run it again. */
export default function RunnableCode({ code, children }: { code: string; children: ReactNode }) {
  const [editing, setEditing] = useState(false);
  const [text, setText] = useState(code);
  const [out, setOut] = useState<RunResult | null>(null);
  const [busy, setBusy] = useState(false);
  const run = async () => {
    if (busy) return;
    setBusy(true); setOut(null);
    try { setOut(await runPractice(editing ? text : code)); } finally { setBusy(false); }
  };
  return (
    // The block stays inside the lesson's prose so it looks like every other code block; the controls do not.
    <div className="my-5 [&>pre]:mb-0">
      {editing ? <div className="not-prose"><CodeInput value={text} onChange={setText} onRun={run} label="example code" /></div> : children}
      <div className="not-prose mt-2 flex flex-wrap items-center gap-2">
        <Button onClick={run} disabled={busy}>{busy ? "Running…" : "▶ Run this example"}</Button>
        <Button variant="ghost" onClick={() => { setEditing(!editing); setOut(null); }}>{editing ? "Back to the original" : "Change it and run"}</Button>
        {editing && text !== code && <Button variant="ghost" onClick={() => setText(code)}>Reset</Button>}
        {busy && <span className="text-xs text-slate-500">The first run loads Python in your browser. This can take a minute on a slow connection.</span>}
      </div>
      {out && /\b(sklearn|scikit)/.test(code) && <p className="not-prose mt-2 text-xs text-slate-500">Your browser has a different version of scikit-learn, so the last digit of a score can differ from the lesson. The lesson's point stays the same.</p>}
      {out && <pre role="status" className={`not-prose mt-2 max-h-80 overflow-auto whitespace-pre-wrap rounded-lg p-3 text-sm wrap-anywhere ${out.ok ? "bg-slate-100 text-slate-900" : "bg-rose-50 text-rose-900"}`}>{out.output || "(it ran and printed nothing)"}</pre>}
    </div>
  );
}
