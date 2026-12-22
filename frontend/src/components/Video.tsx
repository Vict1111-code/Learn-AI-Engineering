import { useState } from "react";
import type { Video } from "../types";

export default function VideoCard({ v }: { v: Video }) {
  const [play, setPlay] = useState(false);
  return (
    <div className="rounded-lg border border-slate-200 p-4">
      <div className="font-medium">{v.title}</div>
      <div className="text-xs text-slate-500">{[v.channel, v.duration].filter(Boolean).join(" · ")}</div>
      {v.why && <p className="mt-1 text-sm text-slate-600">{v.why}</p>}
      {v.youtube_id ? (
        play ? (
          <div className="mt-3 aspect-video">
            <iframe className="h-full w-full rounded-lg" src={`https://www.youtube-nocookie.com/embed/${encodeURIComponent(v.youtube_id)}`}
              title={v.title} allow="accelerometer; encrypted-media; picture-in-picture" allowFullScreen referrerPolicy="strict-origin-when-cross-origin" />
          </div>
        ) : <button className="mt-3 text-sm font-medium text-sky-700 underline" onClick={() => setPlay(true)}>▶ Play here</button>
      ) : v.url ? <a className="mt-3 inline-block text-sm font-medium text-sky-700 underline" href={v.url} target="_blank" rel="noopener noreferrer">Open course page ↗</a> : null}
    </div>
  );
}
