import { useCallback, useEffect, useState } from "react";
import { api, draftKeyFor, post, repoKey } from "../api";
import { useAuth } from "../auth";
import CodeInput from "../components/CodeInput";
import DayItems from "../components/DayItems";
import Markdown from "../components/Markdown";
import Scratchpad, { runnable } from "../components/Scratchpad";
import Terminal from "../components/Terminal";
import VideoCard from "../components/Video";
import { Button, Card, ErrorBox, Progress } from "../components/ui";
import { useCourse } from "../course";
import { checkFile, checkFileName, pipInstall, readResult } from "../localCheck";
import { onPyStatus, runExercise, type RunResult } from "../py";
import { runChecks } from "../shell/checks.ts";
import type { AppConfig, AuditReport, Exercise, GitHubConfig, ModuleDetail, Resource, Submission } from "../types";

type Tab = "plan" | "learn" | "examples" | "practice" | "project" | "resources";

/** `item` is a lesson id, an exercise id or "project", from an address such as #/module/cy01/c02. */
export default function ModulePage({ id, item }: { id: string; item?: string }) {
  const [m, setM] = useState<ModuleDetail | null>(null);
  const [err, setErr] = useState("");
  const [picked, setTab] = useState<Tab | null>(null);
  const load = useCallback(() => api<ModuleDetail>(`/modules/${id}`).then(setM).catch((e) => setErr(e.message)), [id]);
  useEffect(() => { load(); }, [load]);
  const { choose } = useCourse();
  const courseId = m?.course_id;
  useEffect(() => { if (courseId) choose(courseId); }, [courseId, choose]);
  if (err) return <div className="space-y-3"><ErrorBox message={err} /><a className="text-sm text-sky-700 underline" href="#/curriculum">← Back to curriculum</a></div>;
  if (!m) return <p className="text-slate-500">Loading…</p>;
  const tabs: [Tab, string][] = m.kind === "project"
    ? [["project", "Project"], ["learn", "Guides"], ["examples", "Example report"],
       ...(m.exercises.length ? [["practice", `Exercises ${m.exercises.filter((e) => e.passed).length}/${m.exercises.length}`] as [Tab, string]] : []),
       ["resources", "Links"]]
    : [["learn", "Concepts"], ["examples", "Examples"], ["practice", `Exercises ${m.exercises.filter((e) => e.passed).length}/${m.exercises.length}`], ["project", "Project"], ["resources", "Videos & links"]];
  if (m.plan.length) tabs.unshift(["plan", `Daily plan ${m.plan.filter((d) => d.done).length}/${m.plan.length}`]);
  const linked: Tab | null = item === "project" ? "project" : m.concepts.some((c) => c.id === item) ? "learn" : m.exercises.some((e) => e.id === item) ? "practice" : null;
  const tab = picked ?? linked ?? tabs[0][0];
  return (
    <div className="space-y-5">
      <div>
        <a className="text-sm text-sky-700 underline" href="#/curriculum">← Curriculum</a>
        <h1 className="mt-1 text-2xl font-semibold">{m.id} · {m.title} <span className="text-base font-normal text-slate-500">{m.hours} h</span></h1>
        <p className="mt-1 max-w-3xl text-slate-600">{m.summary}</p>
        {m.passed && <p className="mt-2 text-sm font-medium text-emerald-700">✓ Passed with {m.best_score}/100</p>}
      </div>
      <nav className="flex flex-wrap gap-1 border-b border-slate-200" aria-label="Module sections">
        {tabs.map(([k, t]) => <button key={k} onClick={() => setTab(k)} className={`-mb-px border-b-2 px-3 py-2 text-sm font-medium ${tab === k ? "border-slate-900 text-slate-900" : "border-transparent text-slate-500 hover:text-slate-800"}`}>{t}</button>)}
      </nav>
      {tab === "plan" && <Plan m={m} />}
      {tab === "learn" && <Learn m={m} first={item} reload={load} />}
      {tab === "examples" && <Card>
        {m.scratchpad === "python" && runnable(m.examples_markdown).length > 0 && <p className="mb-4 rounded-lg bg-sky-50 p-3 text-sm text-sky-900">Every example with a Run button runs here in your browser. Run it, read what it prints, then change one number and run it again.</p>}
        <Markdown run={m.scratchpad === "python"}>{m.examples_markdown || "No examples yet."}</Markdown></Card>}
      {tab === "practice" && <Practice m={m} first={item} reload={load} />}
      {tab === "project" && <Project m={m} reload={load} />}
      {tab === "resources" && <Resources m={m} />}
    </div>
  );
}

function Plan({ m }: { m: ModuleDetail }) {
  const titles: Record<string, string> = Object.fromEntries([...m.concepts, ...m.exercises].map((x) => [x.id, x.title]));
  const now = m.plan.find((d) => !d.done)?.day;
  return (
    <ol className="space-y-3">
      {m.plan.map((d) => (
        <li key={d.day}><Card className={d.day === now ? "border-sky-300" : ""}>
          <h2 className="font-semibold">{d.done ? "✓ " : ""}Day {d.day}: {d.title}</h2>
          {d.focus && <p className="mt-1 text-sm text-slate-600">{d.focus}</p>}
          <DayItems moduleId={m.id} items={d.items.map((i) => ({ ...i, title: titles[i.id] ?? m.project?.title ?? "Module project" }))} />
        </Card></li>
      ))}
    </ol>
  );
}

const EMPTY = { cases: [{ name: "lesson", checks: [] }] };

function LessonLinks({ title, note, items }: { title: string; note?: string; items: Resource[] }) {
  if (!items.length) return null;
  return (
    <div className="mt-6 rounded-lg bg-slate-50 p-4">
      <h3 className="mb-2 font-semibold">{title}</h3>
      {note && <p className="mb-3 text-sm text-slate-600">{note}</p>}
      <ul className="space-y-2 text-sm">{items.map((x) => <li key={x.url}><a className="font-medium text-sky-700 underline" href={x.url} target="_blank" rel="noopener noreferrer">{x.title} ↗</a>{x.type && <span className="text-slate-500"> ({x.type})</span>}{x.why && <span className="text-slate-600"> {x.why}</span>}</li>)}</ul>
    </div>
  );
}

function Learn({ m, first, reload }: { m: ModuleDetail; first?: string; reload: () => void }) {
  const [open, setOpen] = useState((m.concepts.find((c) => c.id === first) ?? m.concepts[0])?.id ?? "");
  const c = m.concepts.find((x) => x.id === open);
  const videos = m.videos.filter((v) => v.use_with?.includes(open));
  const further = [...m.resources, ...m.github_examples].filter((x) => x.use_with?.includes(open));
  const practice = m.related_practice.filter((x) => x.use_with?.includes(open));
  const read = (cid: string) => post(`/modules/${m.id}/concepts/${cid}/read`).then(reload);
  return (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-5 md:grid-cols-[240px_minmax(0,1fr)]">
      <aside className="space-y-4">
        <Card>
          <h3 className="mb-2 text-sm font-semibold">You will be able to</h3>
          <ul className="list-disc space-y-1 pl-4 text-sm text-slate-600">{m.objectives.map((o) => <li key={o}>{o}</li>)}</ul>
        </Card>
        <ol className="space-y-1">
          {m.concepts.map((x, i) => (
            <li key={x.id}><button onClick={() => setOpen(x.id)} className={`w-full rounded-lg px-3 py-2 text-left text-sm ${open === x.id ? "bg-slate-900 text-white" : "bg-white hover:bg-slate-100"}`}>
              {m.concepts_read.includes(x.id) ? "✓ " : `${i + 1}. `}{x.title}{x.minutes ? <span className="opacity-60"> · {x.minutes}m</span> : null}</button></li>
          ))}
        </ol>
      </aside>
      {c && (
        <Card>
          <h2 className="mb-2 text-xl font-semibold">{c.title}</h2>
          {videos.length > 0 && <div className="mb-5 space-y-3">{videos.map((v) => <VideoCard key={v.title} v={v} />)}</div>}
          <Markdown run={m.scratchpad === "python"}>{c.markdown}</Markdown>
          <LessonLinks title="Go further" items={further} />
          {m.exercises.some((e) => e.kind === "shell") && <div className="mt-6"><Terminal key={c.id} spec={EMPTY} title="Try the commands from this lesson" /></div>}
          {m.scratchpad === "python" && runnable(c.markdown).length > 0 && <div className="mt-6"><Scratchpad key={c.id} markdown={c.markdown} /></div>}
          <LessonLinks title="More practice" note="Optional. These tasks are on GitHub, and the platform does not score them." items={practice} />
          <div className="mt-5"><Button disabled={m.concepts_read.includes(c.id)} onClick={() => read(c.id)}>{m.concepts_read.includes(c.id) ? "Marked as read" : "Mark as read"}</Button></div>
        </Card>
      )}
    </div>
  );
}

function Practice({ m, first, reload }: { m: ModuleDetail; first?: string; reload: () => void }) {
  const [sel, setSel] = useState((m.exercises.find((e) => e.id === first) ?? m.exercises[0])?.id ?? "");
  const [gh, setGh] = useState<GitHubConfig | null>(null);
  useEffect(() => { api<AppConfig>("/config").then((c) => setGh(c.github)).catch(() => {}); }, []);
  const ex = m.exercises.find((e) => e.id === sel);
  if (!ex) return <p>No exercises yet.</p>;
  return (
    <div className="grid grid-cols-[minmax(0,1fr)] gap-5 md:grid-cols-[240px_minmax(0,1fr)]">
      <ol className="space-y-1">
        {m.exercises.map((e, i) => <li key={e.id}><button onClick={() => setSel(e.id)} className={`w-full rounded-lg px-3 py-2 text-left text-sm ${sel === e.id ? "bg-slate-900 text-white" : "bg-white hover:bg-slate-100"}`}>{e.passed ? "✓ " : `${i + 1}. `}{e.title.replace(/^E\d+\.\s*/, "")}</button></li>)}
      </ol>
      <ExercisePanel key={ex.id} moduleId={m.id} ex={ex} gh={gh} reload={reload} />
    </div>
  );
}

function ExercisePanel({ moduleId, ex, gh, reload }: { moduleId: string; ex: Exercise; gh: GitHubConfig | null; reload: () => void }) {
  const draftKey = draftKeyFor(moduleId, ex.id);
  const { state } = useAuth();
  const isOwner = state.kind === "ready" && state.me.role === "owner";
  const [code, setCode] = useState(() => { try { return localStorage.getItem(draftKey) ?? ex.starter_code; } catch { return ex.starter_code; } });
  const [res, setRes] = useState<RunResult | null>(null);
  const [busy, setBusy] = useState(false);
  const [status, setStatus] = useState("");
  const [msg, setMsg] = useState("");          // the repo it was saved to
  const [savedUrl, setSavedUrl] = useState("");
  const [err, setErr] = useState("");
  const [solution, setSolution] = useState("");
  const [resultLine, setResultLine] = useState("");
  const [saving, setSaving] = useState(false);
  const local = ex.runtime === "local";
  useEffect(() => { onPyStatus(setStatus); }, []);
  useEffect(() => { try { localStorage.setItem(draftKey, code); } catch { /* ignore */ } }, [code, draftKey]);
  const base = `/modules/${moduleId}/exercises/${ex.id}`;
  const fileName = ex.kind === "shell" ? "solution.sh" : "solution.py";

  const run = async () => {
    if (busy) return;
    setBusy(true); setErr(""); setMsg(""); setRes(null);
    try {
      let r: RunResult;
      if (ex.shell) r = runChecks(ex.shell, code);
      else if (local) {
        const got = await readResult(resultLine, code, ex.test_code);
        if ("error" in got) { setErr(got.error); return; }
        r = { ok: got.passed === got.total, ...got, output: "Reported from your computer." };
      } else r = await runExercise(code, ex.test_code);
      setRes(r);
      await post(base + "/attempts", { code, passed: r.ok, tests_passed: r.passed, tests_total: r.total });
      if (r.ok && gh?.auto_save) await sync();
      reload();
    } catch (e) { setErr((e as Error).message); } finally { setBusy(false); }
  };
  const sync = async () => {
    setErr(""); setMsg("");
    try { const r = await post<{ path: string; repo: string; url?: string }>(base + "/sync"); setMsg(r.repo); setSavedUrl(r.url ?? `https://github.com/${r.repo}`); }
    catch (e) { setErr(`Not saved to GitHub: ${(e as Error).message}`); }
  };
  // Three ways to save: the learner's connected repo, the owner's repo set on the server, or GitHub's own website.
  const toServer = !!gh?.repo || isOwner;
  const save = toServer ? <Button variant="ghost" onClick={sync} disabled={!ex.passed || busy}>Save to GitHub</Button>
    : gh?.available ? <a className="rounded-lg border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50" href="#/settings/github">Connect GitHub to save</a>
    : <Button variant="ghost" onClick={() => setSaving(true)} disabled={!ex.passed}>Save to my GitHub</Button>;
  const reveal = async () => {
    setErr("");
    try { setSolution((await api<{ code: string }>(base + "/solution")).code); } catch (e) { setErr((e as Error).message); }
  };
  return (
    <div className="space-y-4">
      <Card><Markdown>{ex.readme_markdown}</Markdown></Card>
      {local && (
        <Card>
          <h3 className="mb-1 font-medium">This exercise runs on your computer</h3>
          <p className="mb-3 text-sm text-slate-600">It needs PyTorch, which does not run in the browser. A normal laptop is enough.</p>
          <ol className="list-decimal space-y-2 pl-5 text-sm">
            <li>Save both files in one new folder:
              <span className="mt-1 flex flex-wrap gap-2">
                <Button variant="ghost" onClick={() => download("solution.py", code)}>Download solution.py</Button>
                <Button variant="ghost" onClick={() => download(checkFileName(ex.id), checkFile(ex.id, ex.test_code))}>Download {checkFileName(ex.id)}</Button>
              </span></li>
            <li>Install once: <code className="rounded bg-slate-100 px-1">{pipInstall(ex.test_code)}</code></li>
            <li>Edit solution.py, then run <code className="rounded bg-slate-100 px-1">python {checkFileName(ex.id)}</code> until all tests pass.</li>
            <li>Paste your finished code into the editor below, and the last line of the output into the result box.</li>
          </ol>
        </Card>
      )}
      {ex.shell && <Card><Terminal spec={ex.shell} /></Card>}
      <Card>
        <p className="mb-1 text-sm font-medium">{fileName}{ex.shell && <span className="font-normal text-slate-500">: put your final commands here, one per line</span>}</p>
        <CodeInput language={ex.kind} label={`${fileName} code editor`} value={code} onChange={setCode} onRun={run} />
        <p className="mt-1 hidden text-xs text-slate-500 sm:block">{local ? "" : "Ctrl+Enter (⌘+Enter on Mac) runs the tests. "}Tab indents; press Esc then Tab to leave the editor.</p>
        {local && (
          <label className="mt-3 block text-sm font-medium">Result line
            <input value={resultLine} onChange={(e) => setResultLine(e.target.value)} placeholder="RESULT 13/13 0a1b2c3d4e5f" spellCheck={false}
              className="mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 font-mono text-sm font-normal" />
          </label>
        )}
        <div className="mt-3 flex flex-wrap items-center gap-2">
          <Button onClick={run} disabled={busy || (local && !resultLine.trim())}>{local ? "Record result" : busy ? "Running…" : "Run tests"}</Button>
          <Button variant="ghost" onClick={() => setCode(ex.starter_code)}>Reset to starter</Button>
          {save}
          <Button variant="ghost" onClick={reveal} disabled={!ex.solution_unlocked}>{ex.solution_unlocked ? "Show reference solution" : `Solution unlocks after 2 failed tries (${ex.failed_attempts}/2)`}</Button>
          {status && !local && <span className="text-xs text-slate-500">{status}</span>}
        </div>
        {res && (
          <div className={`mt-3 rounded-lg border p-3 ${res.ok ? "border-emerald-200 bg-emerald-50" : "border-rose-200 bg-rose-50"}`}>
            <div className="mb-1 text-sm font-medium">{res.ok ? `✓ All ${res.total} tests passed` : `✗ ${res.passed}/${res.total} tests passed`}</div>
            <pre className="max-h-64 overflow-auto whitespace-pre-wrap text-xs">{res.output}</pre>
          </div>
        )}
        {saving && <SaveToGitHub path={`${moduleId}/${ex.id}/${fileName}`} code={code} />}
        {msg && <p role="status" className="mt-3 text-sm text-emerald-700">Saved to <a className="underline" href={savedUrl} target="_blank" rel="noopener noreferrer">{msg} ↗</a></p>}
        {err && <div className="mt-3"><ErrorBox message={err} /></div>}
        {solution && <div className="mt-3"><Markdown>{"```" + (ex.shell ? "bash" : "python") + "\n" + solution + "\n```"}</Markdown></div>}
        <p className="mt-3 text-xs text-slate-500">{local ? "The code in the result line ties it to this exact solution." : "Tests run in your browser."} Results are self-reported to the platform, so the graded project audit is what unlocks the next module.</p>
      </Card>
    </div>
  );
}

/** Used only while the platform has no GitHub App: members save through GitHub's own website. */
function SaveToGitHub({ path, code }: { path: string; code: string }) {
  const [repo, setRepo] = useState(() => { try { return localStorage.getItem(repoKey()) ?? ""; } catch { return ""; } });
  const clean = repo.trim().replace(/^https:\/\/github\.com\//, "").replace(/(\.git)?\/*$/, "");
  const ok = /^[\w.-]+\/[\w.-]+$/.test(clean);
  const open = () => { try { localStorage.setItem(repoKey(), clean); } catch { /* ignore */ } window.open(`https://github.com/${clean}/new/main?filename=${encodeURIComponent(path)}&value=${encodeURIComponent(code)}`, "_blank", "noopener"); };
  return (
    <div className="mt-3 rounded-lg border border-slate-200 p-3 text-sm">
      <p className="mb-2">GitHub opens with this file filled in. Press <b>Commit changes</b> there to save it. If the file already exists, open it in your repo and edit it instead.</p>
      <div className="flex flex-wrap gap-2">
        <input aria-label="your GitHub repo" value={repo} onChange={(e) => setRepo(e.target.value)} placeholder="your-name/my-solutions" className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2" />
        <Button onClick={open} disabled={!ok}>Open GitHub</Button>
      </div>
      <p className="mt-2 text-xs text-slate-500">The repo must already exist, with a README and a main branch. Create one at <a className="underline" href="https://github.com/new" target="_blank" rel="noopener noreferrer">github.com/new</a>.</p>
    </div>
  );
}

function download(name: string, content: string) {
  const url = URL.createObjectURL(new Blob([content], { type: "text/plain" }));
  const a = Object.assign(document.createElement("a"), { href: url, download: name });
  a.click();
  setTimeout(() => URL.revokeObjectURL(url), 1000);
}

function Project({ m, reload }: { m: ModuleDetail; reload: () => void }) {
  const [url, setUrl] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [report, setReport] = useState<AuditReport | null>(null);
  const [subs, setSubs] = useState<Submission[]>([]);
  const [cfg, setCfg] = useState<AppConfig | null>(null);
  const loadSubs = useCallback(() => api<Submission[]>(`/modules/${m.id}/submissions`).then(setSubs).catch(() => {}), [m.id]);
  useEffect(() => { loadSubs(); api<AppConfig>("/config").then(setCfg).catch(() => {}); }, [loadSubs]);
  const p = m.project;
  if (!p) return <p>This module has no project yet.</p>;
  const left = m.exercises.filter((e) => !e.passed).length;
  const submit = async () => {
    setBusy(true); setErr("");
    try { setReport(await post<AuditReport>(`/modules/${m.id}/submit`, { repo_url: url.trim() })); loadSubs(); reload(); }
    catch (e) { setErr((e as Error).message); } finally { setBusy(false); }
  };
  return (
    <div className="space-y-4">
      <Card><Markdown>{p.brief_markdown}</Markdown></Card>
      {p.files.length > 0 && (
        <Card>
          <h3 className="mb-1 font-medium">Project files</h3>
          <p className="mb-3 text-sm text-slate-600">Save these in your project folder. Do not edit them.</p>
          <ul className="space-y-2">{p.files.map((f) => (
            <li key={f.name} className="flex flex-wrap items-center justify-between gap-2"><code className="text-sm">{f.name}</code>
              <Button variant="ghost" onClick={() => download(f.name, f.content)}>Download {f.name}</Button></li>))}</ul>
        </Card>
      )}
      <Card>
        <h3 className="mb-2 font-medium">How you are graded (pass mark {p.rubric.pass_mark}/100)</h3>
        <table className="w-full text-sm"><tbody>
          {p.rubric.criteria.map((c) => <tr key={c.id} className="border-t border-slate-100 align-top"><td className="py-2 pr-3 font-medium">{c.id}</td><td className="py-2 pr-3 text-slate-600">{c.description}</td><td className="py-2 text-right font-mono">{c.points}</td></tr>)}
        </tbody></table>
      </Card>
      <Card>
        <h3 className="mb-2 font-medium">Submit for audit</h3>
        <p className="mb-3 text-sm text-slate-600">Push your project to GitHub, then paste the repo (or folder) URL, e.g. <code className="break-all">https://github.com/you/solutions/tree/main/{m.id}-project</code>.</p>
        {left > 0 && <p className="mb-3 text-sm text-amber-700">Finish the {left} remaining exercise{left > 1 ? "s" : ""} first.</p>}
        {cfg && !cfg.audit_configured && <p className="mb-3 text-sm text-amber-700">The server has no OPENAI_API_KEY, so audits will be refused until it is set.</p>}
        <div className="flex gap-2">
          <input aria-label="repository url" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://github.com/owner/repo" className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm" />
          <Button onClick={submit} disabled={busy || !url.trim() || left > 0}>{busy ? "Auditing… (up to a minute)" : "Submit project"}</Button>
        </div>
        {err && <div className="mt-3"><ErrorBox message={err} /></div>}
      </Card>
      {report && <Report r={report} />}
      {subs.length > 0 && (
        <Card>
          <h3 className="mb-2 font-medium">Previous attempts</h3>
          <ul className="space-y-1 text-sm">{subs.map((s) => <li key={s.id} className="flex justify-between"><span className="truncate text-slate-600">{s.repo_url}</span><span className={s.passed ? "font-medium text-emerald-700" : "font-medium text-rose-700"}>{s.score}/100 {s.passed ? "passed" : "not yet"}</span></li>)}</ul>
        </Card>
      )}
    </div>
  );
}

function Report({ r }: { r: AuditReport }) {
  const list = (title: string, items: string[]) => items.length ? <div><h4 className="mb-1 text-sm font-semibold">{title}</h4><ul className="list-disc space-y-1 pl-5 text-sm text-slate-700">{items.map((x, i) => <li key={i}>{x}</li>)}</ul></div> : null;
  return (
    <Card className={r.passed ? "border-emerald-300" : "border-rose-300"}>
      <div className="mb-3 flex items-baseline justify-between">
        <h3 className="text-lg font-semibold">{r.passed ? "Passed" : "Not yet. Revise and resubmit."}</h3>
        <div className="text-3xl font-semibold">{r.score}<span className="text-base text-slate-500">/100</span></div>
      </div>
      <Progress value={r.score} max={100} />
      <p className="mt-3 text-sm">{r.summary}</p>
      <div className="mt-4 space-y-4">
        {list("What was expected", r.expected)}{list("What you covered", r.covered)}{list("What is missing", r.missing)}
        {list("Red flags", r.red_flags)}{list("Next steps", r.next_steps)}
        <table className="w-full text-sm"><tbody>{r.criteria.map((c) => (
          <tr key={c.id} className="border-t border-slate-100 align-top"><td className="py-2 pr-3 font-medium">{c.id}</td><td className="py-2 pr-3 text-slate-600">{c.feedback}<div className="text-xs text-slate-400">{c.evidence}</div></td><td className="py-2 text-right font-mono">{c.points}/{c.max}</td></tr>
        ))}</tbody></table>
      </div>
      {r.repo?.truncated && <p className="mt-3 text-xs text-amber-700">Some files were not read because of size limits, so the audit may under-score big repos.</p>}
    </Card>
  );
}

function Resources({ m }: { m: ModuleDetail }) {
  const links = (title: string, items: Resource[]) => items.length ? (
    <Card><h3 className="mb-3 font-medium">{title}</h3><ul className="space-y-3">{items.map((r) => (
      <li key={r.url}><a className="font-medium text-sky-700 underline" href={r.url} target="_blank" rel="noopener noreferrer">{r.title} ↗</a>{r.type && <span className="ml-2 text-xs text-slate-500">{r.type}</span>}{r.why && <p className="text-sm text-slate-600">{r.why}</p>}</li>))}</ul></Card>
  ) : null;
  return (
    <div className="space-y-4">
      {m.videos.length > 0 && <div className="grid gap-3 md:grid-cols-2">{m.videos.map((v) => <VideoCard key={v.title} v={v} />)}</div>}
      {links("Read more", m.resources)}{links("GitHub examples", m.github_examples)}{links("More practice (from your learning-platform repo)", m.related_practice)}
    </div>
  );
}
