import { useCallback, useEffect, useState, type FormEvent } from "react";
import { api, post } from "../api";
import { useAuth } from "../auth";
import GitHubAccount, { GitHubAppSetup } from "../components/GitHubAccount";
import { Button, Card, ErrorBox } from "../components/ui";
import type { AppConfig } from "../types";

/** `github` is what GitHub sent back after someone signed in there. */
export default function Settings({ github }: { github?: { code: string; state: string } }) {
  const { state } = useAuth();
  const [cfg, setCfg] = useState<AppConfig | null>(null);
  const [err, setErr] = useState("");
  useEffect(() => { api<AppConfig>("/config").then(setCfg).catch((e) => setErr(e.message)); }, []);
  if (state.kind !== "ready") return null;
  const { me } = state;
  const row = (ok: boolean, text: string) => <li className="flex items-center gap-2"><span>{ok ? "✅" : "⚠️"}</span>{text}</li>;
  return (
    <div className="max-w-2xl space-y-4">
      {me.email && <Card><h2 className="mb-1 text-lg font-semibold">Your account</h2><p className="text-sm text-slate-600">{me.email} · {me.role === "owner" ? "Owner" : "Member"}</p></Card>}
      <GitHubAccount {...github} />
      {me.email && me.role === "owner" && <People />}
      {err && <ErrorBox message={err} />}
      {cfg && (
        <Card>
          <h2 className="mb-2 text-lg font-semibold">Server status</h2>
          <ul className="space-y-1 text-sm">
            {row(true, `Pass mark: ${cfg.pass_mark}/100`)}
            {row(cfg.audit_configured, cfg.audit_configured ? "AI project audit is configured" : "AI audit not configured: the server needs OPENAI_API_KEY")}
            {me.role === "owner" && (cfg.github_sync_configured || !cfg.github.available) && row(cfg.github_sync_configured, cfg.github_sync_configured ? `Your own exercises are pushed to ${cfg.solutions_repo} until you connect your GitHub` : "No shared owner repo is set (GITHUB_TOKEN and SOLUTIONS_REPO)")}
            {row(cfg.github.available, cfg.github.available ? "Learners can connect their own GitHub" : "Learners cannot connect their own GitHub yet")}
          </ul>
          {me.role === "owner" && !cfg.github.available && <GitHubAppSetup />}
        </Card>
      )}
    </div>
  );
}

function People() {
  const [people, setPeople] = useState<{ email: string }[] | null>(null);
  const [email, setEmail] = useState("");
  const [err, setErr] = useState("");
  const load = useCallback(() => api<{ email: string }[]>("/members").then(setPeople).catch((e) => setErr(e.message)), []);
  useEffect(() => { load(); }, [load]);
  const act = async (f: () => Promise<unknown>) => { setErr(""); try { await f(); await load(); } catch (e) { setErr((e as Error).message); } };
  const invite = (e: FormEvent) => { e.preventDefault(); act(async () => { await post("/members", { email: email.trim() }); setEmail(""); }); };
  return (
    <Card>
      <h2 className="mb-1 text-lg font-semibold">People</h2>
      <p className="mb-3 text-sm text-slate-600">Add someone's email, then send them this site's link. They sign in with that address and get their own progress. No email is sent for you.</p>
      <form onSubmit={invite} className="mb-3 flex gap-2">
        <input aria-label="email to invite" type="email" required placeholder="friend@example.com" value={email} onChange={(e) => setEmail(e.target.value)} className="min-w-0 flex-1 rounded-lg border border-slate-300 px-3 py-2 text-sm" />
        <Button type="submit">Add</Button>
      </form>
      {err && <ErrorBox message={err} />}
      {people && (people.length ? (
        <ul className="divide-y divide-slate-100 text-sm">{people.map((p) => (
          <li key={p.email} className="flex items-center justify-between py-2"><span className="truncate">{p.email}</span>
            <button onClick={() => { act(() => api(`/members/${encodeURIComponent(p.email)}`, { method: "DELETE" })); }} className="text-rose-700 underline" aria-label={`Remove ${p.email}`}>Remove</button></li>))}</ul>
      ) : <p className="text-sm text-slate-500">Nobody else has access.</p>)}
      <p className="mt-3 text-xs text-slate-500">Removing someone blocks them at once. Their progress is kept in case you add them back.</p>
    </Card>
  );
}
