import { useCallback, useEffect, useState } from "react";
import { api, localToday, post } from "../api";
import DayItems from "../components/DayItems";
import { Button, Card, ErrorBox, Progress, StatusBadge } from "../components/ui";
import type { Dashboard as D } from "../types";

const dayLabel = (iso: string) => ["Su", "Mo", "Tu", "We", "Th", "Fr", "Sa"][new Date(iso + "T12:00:00").getDay()];

export default function Dashboard({ course }: { course: string }) {
  const [d, setD] = useState<D | null>(null);
  const [err, setErr] = useState("");
  const [minutes, setMinutes] = useState(60);
  const [note, setNote] = useState("");
  const load = useCallback(() => api<D>(`/dashboard?today=${localToday()}&course=${encodeURIComponent(course)}`).then(setD).catch((e) => setErr(e.message)), [course]);
  useEffect(() => { load(); }, [load]);

  const log = async () => {
    setErr("");
    try { await post("/study-log", { day: localToday(), minutes, note, module_id: d?.next_unit && d.next_unit.status !== "locked" ? d.next_unit.id : null }); setNote(""); load(); }
    catch (e) { setErr((e as Error).message); }
  };
  if (err && !d) return <ErrorBox message={err} />;
  if (!d) return <p className="text-slate-500">Loading…</p>;
  const max = Math.max(60, ...d.last_7_days.map((x) => x.minutes));
  return (
    <div className="space-y-6">
      {err && <ErrorBox message={err} />}
      <div className="grid gap-4 sm:grid-cols-4">
        {[["Streak", `${d.streak_days} day${d.streak_days === 1 ? "" : "s"}`], ["XP", String(d.xp)], ["Today", `${d.minutes_today} min`], ["Total study", `${(d.minutes_total / 60).toFixed(1)} h`]].map(([k, v]) =>
          <Card key={k}><div className="text-xs uppercase tracking-wide text-slate-500">{k}</div><div className="text-2xl font-semibold">{v}</div></Card>)}
      </div>
      <Card>
        <div className="mb-2 flex justify-between text-sm"><span className="font-medium">Course progress</span><span>{d.units_passed}/{d.units_total} modules · {d.hours_passed}/{d.hours_total} h</span></div>
        <Progress value={d.units_passed} max={d.units_total} />
        {d.next_unit && (
          <p className="mt-3 flex items-center gap-2 text-sm">Next: <a className="font-medium text-sky-700 underline" href={`#/module/${d.next_unit.id}`}>{d.next_unit.id} · {d.next_unit.title}</a> <StatusBadge s={d.next_unit.status} /></p>
        )}
      </Card>
      {d.next_day && (
        <Card className="border-sky-300">
          <div className="flex flex-wrap items-baseline justify-between gap-2">
            <h2 className="text-lg font-semibold">Day {d.next_day.day}: {d.next_day.title}</h2>
            <span className="text-sm text-slate-500">{d.next_day.days_done} of {d.next_day.days_total} days done in {d.next_day.module_id}</span>
          </div>
          {d.next_day.focus && <p className="mt-1 text-sm text-slate-600">{d.next_day.focus}</p>}
          <DayItems items={d.next_day.items} moduleId={d.next_day.module_id} />
          <a className="mt-4 inline-block rounded-lg bg-slate-900 px-3 py-1.5 text-sm font-medium text-white hover:bg-slate-700" href={`#/module/${d.next_day.module_id}/${d.next_day.items.find((i) => !i.done)?.id ?? ""}`}>Continue</a>
        </Card>
      )}
      <div className="grid gap-4 md:grid-cols-2">
        <Card>
          <h3 className="mb-3 font-medium">Last 7 days</h3>
          <div className="flex h-32 items-end gap-2">
            {d.last_7_days.map((x) => (
              <div key={x.day} className="flex flex-1 flex-col items-center gap-1">
                <div className="w-full rounded-t bg-emerald-500" style={{ height: `${(100 * x.minutes) / max}%`, minHeight: x.minutes ? 4 : 0 }} title={`${x.minutes} min`} />
                <span className="text-xs text-slate-500">{dayLabel(x.day)}</span>
              </div>
            ))}
          </div>
        </Card>
        <Card>
          <h3 className="mb-3 font-medium">Log today's study</h3>
          <div className="flex flex-wrap items-center gap-2">
            <input aria-label="minutes" type="number" min={5} max={720} step={5} value={minutes} onChange={(e) => setMinutes(Number(e.target.value))} className="w-24 rounded-lg border border-slate-300 px-2 py-1.5 text-sm" />
            <span className="text-sm text-slate-500">minutes</span>
            <input aria-label="note" placeholder="What did you cover?" value={note} onChange={(e) => setNote(e.target.value)} maxLength={500} className="min-w-0 flex-1 rounded-lg border border-slate-300 px-2 py-1.5 text-sm" />
            <Button onClick={log} disabled={!(minutes > 0)}>Log</Button>
          </div>
          <p className="mt-2 text-xs text-slate-500">Your streak counts every day with at least one logged session.</p>
        </Card>
      </div>
    </div>
  );
}
