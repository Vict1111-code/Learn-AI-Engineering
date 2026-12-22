import { useEffect, useState } from "react";
import Dashboard from "./pages/Dashboard";
import CurriculumPage from "./pages/Curriculum";
import ModulePage from "./pages/Module";
import Settings from "./pages/Settings";

function useHash() {
  const [h, setH] = useState(location.hash.slice(1) || "/");
  useEffect(() => { const f = () => setH(location.hash.slice(1) || "/"); addEventListener("hashchange", f); return () => removeEventListener("hashchange", f); }, []);
  return h;
}

export default function App() {
  const hash = useHash();
  const [, a, b] = hash.split("/");
  let page = <Dashboard />;
  if (a === "curriculum") page = <CurriculumPage />;
  else if (a === "module" && b) page = <ModulePage key={b} id={decodeURIComponent(b)} />;
  else if (a === "settings") page = <Settings />;
  const link = (to: string, text: string, active: boolean) =>
    <a href={`#${to}`} className={`rounded-md px-3 py-1.5 text-sm font-medium ${active ? "bg-slate-900 text-white" : "text-slate-600 hover:bg-slate-200"}`}>{text}</a>;
  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center gap-2 px-4 py-3">
          <span className="mr-4 text-lg font-semibold">Learn AI Engineering</span>
          {link("/", "Dashboard", a === "")}
          {link("/curriculum", "Curriculum", a === "curriculum" || a === "module")}
          {link("/settings", "Settings", a === "settings")}
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-6">{page}</main>
    </div>
  );
}
