import { createClient, type SupabaseClient } from "@supabase/supabase-js";
import { createContext, useCallback, useContext, useEffect, useState, type ReactNode } from "react";
import { api, ApiError, setTokenSource, setUserKey, getToken } from "./api";

export interface Me { id: string; email: string | null; role: "owner" | "member" }
type AuthConfig = { mode: "supabase"; url: string; key: string } | { mode: "token" | "none" };
export type AuthState =
  | { kind: "loading" }
  | { kind: "error"; message: string }
  | { kind: "signed_out"; notice?: string }
  | { kind: "needs_token" }
  | { kind: "new_password" }
  | { kind: "refused"; message: string }
  | { kind: "ready"; me: Me };

/** Shown in this order, and only when switched on in Supabase. */
const PROVIDERS = [{ id: "google", name: "Google" }, { id: "github", name: "GitHub" }] as const;
export type Provider = (typeof PROVIDERS)[number];

interface AuthValue { state: AuthState; client: SupabaseClient | null; providers: Provider[]; signOut: () => Promise<void>; refresh: () => Promise<void>; passwordSaved: () => void }
const Ctx = createContext<AuthValue | null>(null);
export const useAuth = () => { const v = useContext(Ctx); if (!v) throw new Error("useAuth outside AuthProvider"); return v; };

/** Where Supabase sends people back after an email link or another sign-in service. */
export const returnUrl = (reset = false) => `${location.origin}/${reset ? "?reset=1" : ""}`;

/** Errors from an expired email link or a cancelled Google or GitHub sign-in come back in the address bar. */
function takeUrlError(): string | undefined {
  const q = new URLSearchParams(location.search), h = new URLSearchParams(location.hash.slice(1));
  const msg = q.get("error_description") ?? h.get("error_description") ?? undefined;
  if (msg) history.replaceState(null, "", "/");
  return msg;
}

export function AuthProvider({ children }: { children: ReactNode }) {
  const [state, setState] = useState<AuthState>({ kind: "loading" });
  const [client, setClient] = useState<SupabaseClient | null>(null);
  const [mode, setMode] = useState<AuthConfig["mode"]>("none");
  const [providers, setProviders] = useState<Provider[]>([]);

  const loadMe = useCallback(async () => {
    try {
      const me = await api<Me>("/me");
      setUserKey(me.id);
      setState({ kind: "ready", me });
    } catch (e) {
      const err = e as ApiError;
      if (err.status === 403) setState({ kind: "refused", message: err.message });
      else if (err.status === 401) setState({ kind: "signed_out", notice: err.message });
      else setState({ kind: "error", message: err.message });
    }
  }, []);

  useEffect(() => {
    let off = () => {};
    let gone = false;
    (async () => {
      const cfg = await api<AuthConfig>("/auth/config");
      if (gone) return;
      setMode(cfg.mode);
      if (cfg.mode !== "supabase") {
        setTokenSource(async () => getToken());
        if (cfg.mode === "token" && !getToken()) return setState({ kind: "needs_token" });
        try { const me = await api<Me>("/me"); setUserKey(me.id); setState({ kind: "ready", me }); }
        catch (e) { setState((e as ApiError).status === 401 ? { kind: "needs_token" } : { kind: "error", message: (e as Error).message }); }
        return;
      }
      const urlError = takeUrlError();
      const wantsReset = new URLSearchParams(location.search).has("reset");
      const sb = createClient(cfg.url, cfg.key, { auth: { flowType: "pkce", detectSessionInUrl: true, persistSession: true, autoRefreshToken: true } });
      setTokenSource(async () => (await sb.auth.getSession()).data.session?.access_token ?? "");
      setClient(sb);
      fetch(`${cfg.url}/auth/v1/settings`, { headers: { apikey: cfg.key } }).then((r) => r.json())
        .then((s) => setProviders(PROVIDERS.filter((p) => s?.external?.[p.id]))).catch(() => {});
      let resetting = wantsReset;
      let current = "";
      const sub = sb.auth.onAuthStateChange((event, session) => {
        // Supabase asks callers not to call it back from inside this callback, so defer.
        setTimeout(() => {
          if (gone) return;
          if (event === "PASSWORD_RECOVERY") resetting = true;
          if (!session) { resetting = false; if (wantsReset) history.replaceState(null, "", "/"); current = ""; setUserKey(""); return setState({ kind: "signed_out", notice: event === "INITIAL_SESSION" ? urlError ?? (wantsReset ? "That reset link has expired or was opened in a different browser. Request a new one here." : undefined) : undefined }); }
          if (resetting) { resetting = false; history.replaceState(null, "", "/"); current = session.user.id; return setState({ kind: "new_password" }); }
          if (session.user.id === current) return; // token refresh, tab focus
          current = session.user.id;
          loadMe();
        }, 0);
      });
      off = () => sub.data.subscription.unsubscribe();
    })().catch((e) => { if (!gone) setState({ kind: "error", message: (e as Error).message }); });
    return () => { gone = true; off(); };
  }, [loadMe]);

  const signOut = async () => {
    // "local" signs out this browser only and works even if the network call fails.
    if (client) await client.auth.signOut({ scope: "local" });
    location.hash = "/";
  };
  return <Ctx.Provider value={{ state, client: mode === "supabase" ? client : null, providers, signOut, refresh: loadMe, passwordSaved: () => { loadMe(); } }}>{children}</Ctx.Provider>;
}
