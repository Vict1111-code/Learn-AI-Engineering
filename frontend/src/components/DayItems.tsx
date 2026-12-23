import type { PlanItem } from "../types";

const kind = { concept: "Read", exercise: "Practise", project: "Build" };
export default function DayItems({ items, moduleId }: { items: PlanItem[]; moduleId: string }) {
  return (
    <ul className="mt-3 space-y-2 text-sm">
      {items.map((i) => (
        <li key={i.kind + i.id} className={i.done ? "text-slate-500" : ""}>
          <span aria-hidden="true">{i.done ? "✓ " : "○ "}</span><span className="sr-only">{i.done ? "Done: " : "To do: "}</span>
          <a className="text-sky-700 underline" href={`#/module/${moduleId}/${i.id}`}><span className="font-medium">{kind[i.kind]}:</span> {(i.title ?? i.id).replace(/^E\d+\.\s*/, "")}</a>
        </li>))}
    </ul>
  );
}
