import { useEffect, useState } from "react";
import Dashboard from "./pages/Dashboard";
import CurriculumPage from "./pages/Curriculum";
import ModulePage from "./pages/Module";
import Settings from "./pages/Settings";
import { NewPassword, Refused, SignIn, TokenGate } from "./pages/SignIn";
import { useAuth, type Me } from "./auth";
import { CourseProvider, useCourse } from "./course";
import { ErrorBox } from "./components/ui";

function useHash() {
  const [h, setH] = useState(location.hash.slice(1) || "/");
  useEffect(() => { const f = () => setH(location.hash.slice(1) || "/"); addEventListener("hashchange", f); return () => removeEventListener("hashchange", f); }, []);
  return h;
}

export default function App() {
  const { state } = useAuth();
  switch (state.kind) {
    case "loading": return <p className="p-10 text-center text-slate-500">Loading…</p>;
    case "error": return <div className="mx-auto max-w-lg p-10"><ErrorBox message={`Could not reach the server: ${state.message}`} /></div>;
    case "signed_out": return <SignIn notice={state.notice} />;
    case "needs_token": return <TokenGate />;
    case "new_password": return <NewPassword />;
    case "refused": return <Refused message={state.message} />;
    case "ready": return <CourseProvider key={state.me.id}><Shell me={state.me} /></CourseProvider>;
  }
}

function Shell({ me }: { me: Me }) {
  const { signOut } = useAuth();
  const hash = useHash();
  const { courses, course, choose } = useCourse();
  useEffect(() => { document.title = course ? `Learn ${course.title}` : "Learn"; }, [course]);
  const [, a, b, item, extra] = hash.split("/");
  const pick = (id: string) => { choose(id); if (a === "module") location.hash = "/curriculum"; };
  let page = course ? <Dashboard key={course.id} course={course.id} /> : <p className="text-slate-500">Loading…</p>;
  if (a === "curriculum" && course) page = <CurriculumPage key={course.id} course={course.id} />;
  else if (a === "module" && b) page = <ModulePage key={`${b}/${item ?? ""}`} id={decodeURIComponent(b)} item={item && decodeURIComponent(item)} />;
  else if (a === "settings") page = <Settings github={b === "github" && item && extra ? { code: decodeURIComponent(item), state: decodeURIComponent(extra) } : undefined} />;
  const link = (to: string, text: string, active: boolean) =>
    <a href={`#${to}`} className={`rounded-md px-3 py-1.5 text-sm font-medium ${active ? "bg-slate-900 text-white" : "text-slate-600 hover:bg-slate-200"}`}>{text}</a>;
  return (
    <div className="min-h-screen">
      <header className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl flex-wrap items-center gap-2 px-4 py-3">
          {courses.length > 1 ? (
            <label className="mr-2 flex items-center gap-2 text-lg font-semibold">Learn
              <select aria-label="course" value={course?.id ?? ""} onChange={(e) => pick(e.target.value)} className="rounded-md border border-slate-300 bg-white px-2 py-1 text-base font-semibold">
                {courses.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
              </select></label>
          ) : <span className="mr-4 text-lg font-semibold">{course ? `Learn ${course.title}` : "Learn"}</span>}
          {link("/", "Dashboard", a === "")}
          {link("/curriculum", "Curriculum", a === "curriculum" || a === "module")}
          {link("/settings", "Settings", a === "settings")}
          {me.email && (
            <div className="ml-auto flex min-w-0 items-center gap-3">
              <span className="hidden truncate text-sm text-slate-600 sm:block" title={me.email}>{me.email}</span>
              <button onClick={() => { signOut(); }} className="shrink-0 rounded-md border border-slate-300 px-3 py-1.5 text-sm font-medium text-slate-700 hover:bg-slate-50">Sign out</button>
            </div>
          )}
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-4 py-6">{page}</main>
    </div>
  );
}
