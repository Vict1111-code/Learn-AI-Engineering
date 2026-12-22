import { useEffect, useState } from "react";
import { api, getToken, setToken } from "../api";
import { Button, Card, ErrorBox } from "../components/ui";
import type { AppConfig } from "../types";

export default function Settings() {
  const [token, setT] = useState(getToken());
  const [cfg, setCfg] = useState<AppConfig | null>(null);
  const [err, setErr] = useState("");
  const load = () => api<AppConfig>("/config").then(setCfg).catch((e) => setErr(e.message));
  useEffect(() => { load(); }, []);
  const row = (ok: boolean, text: string) => <li className="flex items-center gap-2"><span>{ok ? "✅" : "⚠️"}</span>{text}</li>;
  return (
    <div className="max-w-2xl space-y-4">
      <Card>
        <h2 className="mb-2 text-lg font-semibold">API token</h2>
        <p className="mb-3 text-sm text-slate-600">Only needed if the server sets <code>PLATFORM_API_TOKEN</code>. It is stored in this browser only.</p>
        <input className="mb-3 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm" type="password" value={token} onChange={(e) => setT(e.target.value)} autoComplete="off" />
        <Button onClick={() => { setToken(token); setErr(""); load(); }}>Save</Button>
      </Card>
      {err && <ErrorBox message={err} />}
      {cfg && (
        <Card>
          <h2 className="mb-2 text-lg font-semibold">Server status</h2>
          <ul className="space-y-1 text-sm">
            {row(true, `Pass mark: ${cfg.pass_mark}/100`)}
            {row(cfg.audit_configured, cfg.audit_configured ? "AI project audit is configured" : "AI audit not configured: the server needs ANTHROPIC_API_KEY")}
            {row(cfg.github_sync_configured, cfg.github_sync_configured ? `Exercise sync to ${cfg.solutions_repo}` : "GitHub sync not configured: the server needs GITHUB_TOKEN and SOLUTIONS_REPO")}
          </ul>
        </Card>
      )}
    </div>
  );
}
