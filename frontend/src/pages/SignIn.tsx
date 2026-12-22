import { useState, type FormEvent, type ReactNode } from "react";
import { setToken } from "../api";
import { returnUrl, useAuth, type Provider } from "../auth";
import { Button, Card, ErrorBox } from "../components/ui";

const field = "mt-1 w-full rounded-lg border border-slate-300 px-3 py-2 text-sm focus:border-slate-900 focus:outline-none";
const MIN = 10;

const Shell = ({ title, children }: { title: string; children: ReactNode }) => (
  <main className="mx-auto flex min-h-screen max-w-sm flex-col justify-center px-4 py-10">
    <p className="mb-4 text-center text-lg font-semibold">Learn AI Engineering</p>
    <Card><h1 className="mb-4 text-xl font-semibold">{title}</h1>{children}</Card>
  </main>
);

type View = "in" | "up" | "forgot";
const friendly = (m: string) =>
  /invalid login credentials/i.test(m) ? "Wrong email or password." :
  /email not confirmed/i.test(m) ? "Confirm your email first: open the link we sent you." :
  /not authorized/i.test(m) ? "This server can't send email to that address yet. Use another sign-in option, or ask the owner to set up email sending." :
  /rate limit/i.test(m) ? "Too many emails were sent. Wait an hour, then try again." : m;

export function SignIn({ notice }: { notice?: string }) {
  const { client, providers } = useAuth();
  const [view, setView] = useState<View>("in");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState("");
  const [info, setInfo] = useState("");
  if (!client) return null;
  const go = (v: View) => { setView(v); setErr(""); setInfo(""); setPassword(""); };

  const submit = async (e: FormEvent) => {
    e.preventDefault();
    setBusy(true); setErr(""); setInfo("");
    const addr = email.trim();
    try {
      if (view === "in") {
        const { error } = await client.auth.signInWithPassword({ email: addr, password });
        if (error) throw error;
      } else if (view === "up") {
        const { data, error } = await client.auth.signUp({ email: addr, password, options: { emailRedirectTo: returnUrl() } });
        if (error) throw error;
        if (!data.session) setInfo(`Check ${addr} for a confirmation link and open it in this browser. If you already have an account, sign in instead.`);
      } else {
        const { error } = await client.auth.resetPasswordForEmail(addr, { redirectTo: returnUrl(true) });
        if (error) throw error;
        setInfo(`If ${addr} has an account, a reset link is on its way. Open it in this browser.`);
      }
    } catch (x) { setErr(friendly((x as Error).message)); } finally { setBusy(false); }
  };
  const withProvider = async (provider: Provider["id"]) => {
    setErr("");
    const { error } = await client.auth.signInWithOAuth({ provider, options: { redirectTo: returnUrl() } });
    if (error) setErr(error.message);
  };
  const link = (v: View, text: string) => <button type="button" onClick={() => go(v)} className="text-sky-700 underline">{text}</button>;
  return (
    <Shell title={view === "in" ? "Sign in" : view === "up" ? "Create your account" : "Reset your password"}>
      {notice && !err && !info && <p className="mb-4 rounded-lg bg-amber-50 p-3 text-sm text-amber-800">{notice}</p>}
      {view !== "forgot" && providers.length > 0 && <>
        <div className="space-y-2">{providers.map((p) => (
          <button key={p.id} type="button" onClick={() => { withProvider(p.id); }} className="w-full rounded-lg border border-slate-300 bg-white px-3 py-2 text-sm font-medium hover:bg-slate-50">Continue with {p.name}</button>))}</div>
        <p className="my-4 text-center text-xs text-slate-500">or use your email</p>
      </>}
      <form onSubmit={submit} className="space-y-3">
        <label className="block text-sm font-medium">Email
          <input className={field} type="email" autoComplete="email" required value={email} onChange={(e) => setEmail(e.target.value)} /></label>
        {view !== "forgot" && <label className="block text-sm font-medium">Password
          <input className={field} type="password" required minLength={view === "up" ? MIN : undefined} autoComplete={view === "up" ? "new-password" : "current-password"} value={password} onChange={(e) => setPassword(e.target.value)} />
          {view === "up" && <span className="mt-1 block text-xs font-normal text-slate-500">At least {MIN} characters.</span>}</label>}
        {err && <ErrorBox message={err} />}
        {info && <p role="status" className="rounded-lg bg-emerald-50 p-3 text-sm text-emerald-800">{info}</p>}
        <Button type="submit" disabled={busy}>{busy ? "One moment…" : view === "in" ? "Sign in" : view === "up" ? "Create account" : "Send reset link"}</Button>
      </form>
      <div className="mt-4 flex flex-wrap justify-between gap-2 text-sm">
        {view === "in" ? <>{link("up", "Create an account")}{link("forgot", "Forgot password?")}</> : link("in", "Back to sign in")}
      </div>
      {view === "up" && <p className="mt-3 text-xs text-slate-500">Use the address you were invited with. Anyone else will be refused after signing in.</p>}
    </Shell>
  );
}

export function NewPassword() {
  const { client, passwordSaved } = useAuth();
  const [password, setPassword] = useState("");
  const [err, setErr] = useState("");
  const [busy, setBusy] = useState(false);
  const save = async (e: FormEvent) => {
    e.preventDefault(); setBusy(true); setErr("");
    const { error } = await client!.auth.updateUser({ password });
    setBusy(false);
    if (error) setErr(error.message); else passwordSaved();
  };
  return (
    <Shell title="Choose a new password">
      <form onSubmit={save} className="space-y-3">
        <label className="block text-sm font-medium">New password
          <input className={field} type="password" required minLength={MIN} autoComplete="new-password" value={password} onChange={(e) => setPassword(e.target.value)} /></label>
        {err && <ErrorBox message={err} />}
        <Button type="submit" disabled={busy}>Save password</Button>
      </form>
    </Shell>
  );
}

export function Refused({ message }: { message: string }) {
  const { signOut, refresh } = useAuth();
  return (
    <Shell title="No access yet">
      <p className="mb-4 text-sm text-slate-700">{message}</p>
      <div className="flex gap-2"><Button onClick={() => { refresh(); }}>Check again</Button><Button variant="ghost" onClick={() => { signOut(); }}>Sign out</Button></div>
    </Shell>
  );
}

export function TokenGate() {
  const [t, setT] = useState("");
  return (
    <Shell title="Enter your access token">
      <form className="space-y-3" onSubmit={(e) => { e.preventDefault(); setToken(t.trim()); location.reload(); }}>
        <label className="block text-sm font-medium">PLATFORM_API_TOKEN
          <input className={field} type="password" required autoComplete="off" value={t} onChange={(e) => setT(e.target.value)} /></label>
        <Button type="submit">Continue</Button>
      </form>
    </Shell>
  );
}
