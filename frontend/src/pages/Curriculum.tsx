import { useEffect, useState } from "react";
import { api } from "../api";
import { Card, ErrorBox, Progress, StatusBadge } from "../components/ui";
import type { Curriculum } from "../types";

export default function CurriculumPage({ course }: { course: string }) {
  const [c, setC] = useState<Curriculum | null>(null);
  const [err, setErr] = useState("");
  useEffect(() => { api<Curriculum>(`/curriculum?course=${encodeURIComponent(course)}`).then(setC).catch((e) => setErr(e.message)); }, [course]);
  if (err) return <ErrorBox message={err} />;
  if (!c) return <p className="text-slate-500">Loading…</p>;
  return (
    <div className="space-y-8">
      <p className="text-sm text-slate-600">Each module ends with a project. You unlock the next module only when the AI audit scores your project <b>{c.pass_mark}/100</b> or more.</p>
      {c.phases.map((ph) => (
        <section key={ph.id}>
          <h2 className="text-lg font-semibold">Phase {ph.number}: {ph.title} <span className="text-sm font-normal text-slate-500">· {ph.hours} h</span></h2>
          <p className="mb-3 text-sm text-slate-600">{ph.goal}</p>
          <div className="grid gap-3 md:grid-cols-2">
            {ph.modules.map((m) => {
              const open = m.status !== "locked" && m.has_content;
              const inner = (
                <Card className={open ? "transition hover:border-slate-400" : "opacity-70"}>
                  <div className="flex items-start justify-between gap-2">
                    <div><div className="text-xs text-slate-500">{m.id} · {m.hours} h</div><div className="font-medium">{m.title}</div></div>
                    <StatusBadge s={m.status} />
                  </div>
                  {m.exercises_total > 0 && <div className="mt-3"><Progress value={m.exercises_passed} max={m.exercises_total} /><div className="mt-1 text-xs text-slate-500">{m.exercises_passed}/{m.exercises_total} exercises{m.best_score !== null ? ` · best project score ${m.best_score}` : ""}</div></div>}
                </Card>
              );
              return open ? <a key={m.id} href={`#/module/${m.id}`}>{inner}</a> : <div key={m.id}>{inner}</div>;
            })}
          </div>
        </section>
      ))}
      {c.certifications?.length > 0 && (
        <section>
          <h2 className="text-lg font-semibold">Outside certifications you can aim for</h2>
          <p className="mb-3 text-sm text-slate-600">Exams run by other organisations, which employers know. They are optional and cost money. Each one was checked on its provider's own page on the date shown; check the page again before you book.</p>
          <div className="grid gap-3 md:grid-cols-2">
            {c.certifications.map((x) => (
              <Card key={x.url}>
                <div className="text-xs text-slate-500">{x.provider}{x.level ? ` · ${x.level}` : ""}{x.fits_after ? ` · fits after ${x.fits_after}` : ""}</div>
                <a className="font-medium text-sky-700 underline" href={x.url} target="_blank" rel="noopener noreferrer">{x.title} ↗</a>
                <p className="mt-1 text-sm text-slate-600">{x.why}</p>
                <p className="mt-1 text-xs text-slate-400">Checked {x.checked}</p>
              </Card>
            ))}
          </div>
        </section>
      )}
    </div>
  );
}
