import { useEffect, useState, type ComponentType } from "react";

export interface CodeInputProps { value: string; onChange: (code: string) => void; onRun: () => void; label: string; language?: "python" | "shell" }

/** Loads the code editor only when an exercise is opened. If it cannot load, a plain text box keeps the exercise usable. */
export default function CodeInput(props: CodeInputProps) {
  const [Editor, setEditor] = useState<ComponentType<CodeInputProps> | null>(null);
  const [failed, setFailed] = useState(false);
  useEffect(() => {
    let on = true;
    import("./CodeEditor").then((m) => { if (on) setEditor(() => m.default); }).catch(() => { if (on) setFailed(true); });
    return () => { on = false; };
  }, []);
  if (Editor) return <Editor {...props} />;
  if (!failed) return <div className="flex h-[22rem] items-center justify-center rounded-lg bg-slate-950 text-sm text-slate-400">Loading editor…</div>;
  return (
    <textarea aria-label={props.label} spellCheck={false} value={props.value} onChange={(e) => props.onChange(e.target.value)}
      onKeyDown={(e) => { if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) { e.preventDefault(); props.onRun(); } }}
      className="h-[22rem] w-full rounded-lg bg-slate-950 p-3 font-mono text-base text-slate-100 sm:text-sm" />
  );
}
