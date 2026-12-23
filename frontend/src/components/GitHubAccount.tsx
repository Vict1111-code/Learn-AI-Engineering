import { useCallback, useEffect, useState } from "react";
import { api, post } from "../api";
import { Button, Card, ErrorBox } from "./ui";

type Status = { available: boolean; connected: false }
  | { available: true; connected: true; login: string; installed: boolean; repo_choice_url: string; repos: { name: string; private: boolean }[]; repo: string | null; auto_save: boolean };
type Pending = { module_id: string; exercise_id: string }[];

const NEW_REPO = `https://github.com/new?${new URLSearchParams({ name: "my-learning-solutions", description: "My exercise solutions" })}`;
/** GitHub's sign-in code works once, and React runs effects twice in development. */
let used = "";

export default function GitHubAccount({ code, state }: { code?: string; state?: string }) {
  const [s, setS] = useState<Status | null>(null);
  const [pending, setPending] = useState<Pending>([]);
  const [err, setErr] = useState("");
  const [msg, setMsg] = useState("");
  const [busy, setBusy] = useState("");
  const [leaving, setLeaving] = useState(false);
  const load = useCallback(async () => { setS(await api<Status>("/github")); setPending(await api<Pending>("/github/pending")); }, []);
  const act = useCallback(async (label: string, f: () => Promise<unknown>) => {
    setErr(""); setMsg(""); setBusy(label);
    try { await f(); } catch (e) { setErr((e as Error).message); } finally { setBusy(""); }
  }, []);

  useEffect(() => {
    act("Checking GitHub…", async () => {
      if (code && state && used !== code) {
        used = code;
        history.replaceState(null, "", "#/settings/github");
        try { await post("/github/connect", { code, state }); } catch (e) { await load(); throw e; }
      }
      await load();
    });
  }, [code, state, act, load]);

  if (s && !s.available) return null;
  const start = () => act("Opening GitHub…", async () => { location.href = (await post<{ url: string }>("/github/start")).url; });
  const change = (body: { repo?: string; auto_save?: boolean }) => act("Saving…", async () => { await api("/github", { method: "PUT", body: JSON.stringify(body) }); await load(); });
  const saveAll = () => act("Saving…", async () => {
    let n = 0;
    try {
      for (const p of pending) { setBusy(`Saving ${n + 1} of ${pending.length}…`); await post(`/modules/${p.module_id}/exercises/${p.exercise_id}/sync`); n++; }
      setMsg(`Saved ${n} solution${n === 1 ? "" : "s"}.`);
    } finally { await load(); }
  });
  const leave = () => act("Disconnecting…", async () => { await api("/github", { method: "DELETE" }); setLeaving(false); await load(); });

  return (
    <Card>
      <h2 className="mb-1 text-lg font-semibold">Your GitHub</h2>
      {s && !s.connected && (
        <div className="space-y-3 text-sm text-slate-600">
          <p>Save your exercise solutions to your own GitHub account. You choose the repository, and the platform can open only what you allow. You can create a free account on the next screen if you have none.</p>
          <Button onClick={start} disabled={!!busy}>Connect GitHub</Button>
        </div>
      )}
      {s?.connected && !s.installed && (
        <div className="space-y-3 text-sm text-slate-600">
          <p>Signed in as <b className="text-slate-900">{s.login}</b>. Now choose where your solutions go.</p>
          <ol className="list-decimal space-y-2 pl-5">
            <li><a className="text-sky-700 underline" href={NEW_REPO} target="_blank" rel="noopener noreferrer">Create a repository ↗</a> for your solutions, or use one you already have. Private is fine.</li>
            <li>Give the platform access. Pick your own account, then <b>Only select repositories</b>, and choose that one.</li>
          </ol>
          <a className="inline-block rounded-lg bg-slate-900 px-3 py-1.5 font-medium text-white hover:bg-slate-700" href={s.repo_choice_url}>Choose the repository on GitHub</a>
        </div>
      )}
      {s?.connected && s.installed && (
        <div className="space-y-4 text-sm">
          <p className="text-slate-600">Connected as <b className="text-slate-900">{s.login}</b>.</p>
          <label className="block"><span className="mb-1 block font-medium">Save my solutions to</span>
            <select value={s.repo ?? ""} disabled={!!busy} onChange={(e) => change({ repo: e.target.value })} className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2">
              {!s.repo && <option value="" disabled>Choose a repository</option>}
              {s.repos.map((r) => <option key={r.name} value={r.name}>{r.name}{r.private ? " (private)" : ""}</option>)}
            </select></label>
          <p className="text-slate-600">Not in the list? <a className="text-sky-700 underline" href={s.repo_choice_url}>Allow another repository on GitHub</a>. Every course gets its own folder.</p>
          {s.repo && <>
            <label className="flex items-start gap-2"><input type="checkbox" className="mt-1" checked={s.auto_save} disabled={!!busy} onChange={(e) => change({ auto_save: e.target.checked })} />
              <span>Save automatically each time I pass an exercise</span></label>
            {pending.length > 0 && <Button onClick={saveAll} disabled={!!busy}>{`Save ${pending.length} passed exercise${pending.length === 1 ? "" : "s"} now`}</Button>}
          </>}
        </div>
      )}
      {s?.connected && (
        <div className="mt-4 border-t border-slate-100 pt-3 text-sm">
          {leaving ? (
            <div className="flex flex-wrap items-center gap-3"><span>This ends the platform's access. Files already in your repository stay there.</span>
              <button className="font-medium text-rose-700 underline" disabled={!!busy} onClick={leave}>Disconnect</button>
              <button className="text-slate-600 underline" onClick={() => setLeaving(false)}>Keep it</button></div>
          ) : <button className="text-slate-600 underline" onClick={() => setLeaving(true)}>Disconnect GitHub</button>}
        </div>
      )}
      <div role="status" className="text-sm">{busy && <p className="mt-3 text-slate-500">{busy}</p>}{msg && <p className="mt-3 text-emerald-700">{msg}</p>}</div>
      {err && <div className="mt-3"><ErrorBox message={err} /></div>}
    </Card>
  );
}

/** For the owner: opens GitHub's form with every setting filled in, because one wrong box is hard to find later. */
export function GitHubAppSetup() {
  const back = `${location.origin}/api/github/callback`;
  const q = new URLSearchParams({ description: "Saves exercise solutions to a repository the learner chooses.", url: location.origin, "callback_urls[]": back, setup_url: back,
    setup_on_update: "true", request_oauth_on_install: "false", public: "true", webhook_active: "false", contents: "write" });
  return (
    <details className="mt-3 rounded-lg border border-slate-200 p-3 text-sm text-slate-600">
      <summary className="cursor-pointer font-medium text-slate-900">Let learners connect their own GitHub</summary>
      <ol className="mt-3 list-decimal space-y-2 pl-5">
        <li><a className="text-sky-700 underline" href={`https://github.com/settings/apps/new?${q}`} target="_blank" rel="noopener noreferrer">Create the GitHub App ↗</a>. The form is filled in for <b>{location.origin}</b>, so open this page on your real site first. Learners will see the name you give it.</li>
        <li>On the app's page, copy the <b>Client ID</b>, press <b>Generate a new client secret</b>, and press <b>Generate a private key</b> (a file downloads).</li>
        <li>Put them on the server as <code>GITHUB_APP_CLIENT_ID</code>, <code>GITHUB_APP_CLIENT_SECRET</code> and <code>GITHUB_APP_PRIVATE_KEY</code> (the whole text of the file). Never paste them in a chat or in the code.</li>
        <li>Run <code>supabase/migrations/0003_github_links.sql</code> on your database, then deploy again.</li>
      </ol>
    </details>
  );
}
