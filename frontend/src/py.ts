export interface RunResult { ok: boolean; passed: number; total: number; output: string }

let worker: Worker | null = null;
let nextId = 1;
let statusCb: (s: string) => void = () => {};
export const onPyStatus = (cb: (s: string) => void) => { statusCb = cb; };

function start(): Worker {
  const w = new Worker(new URL("./pyWorker.ts", import.meta.url), { type: "module" });
  w.addEventListener("message", (e) => { if (e.data?.type === "status") statusCb(e.data.text); });
  return w;
}

/** Runs a learner's own code, without tests. */
export const runPractice = (code: string) => runExercise(code, null);

/** Runs the exercise tests in a Web Worker so an infinite loop can be killed after `timeoutMs`. */
export function runExercise(solution: string, tests: string | null, timeoutMs = 60_000): Promise<RunResult> {
  worker ??= start();
  const w = worker;
  const id = nextId++;
  return new Promise((resolve) => {
    // The clock starts when the code starts. Downloading Python can take minutes on a slow connection.
    let timer: ReturnType<typeof setTimeout> | undefined;
    const startClock = () => { timer = setTimeout(() => {
      w.terminate();
      worker = null;
      resolve({ ok: false, passed: 0, total: 0, output: `Stopped: the code ran for more than ${timeoutMs / 1000}s. Check for an infinite loop.` });
    }, timeoutMs); };
    const onMsg = (e: MessageEvent) => {
      const d = e.data;
      if (d?.type === "started" && d.id === id) startClock();
      if (d?.type === "fatal") { clearTimeout(timer); w.removeEventListener("message", onMsg); worker = null; resolve({ ok: false, passed: 0, total: 0, output: `Could not start Python in the browser: ${d.error}` }); }
      if (d?.type === "result" && d.id === id) { clearTimeout(timer); w.removeEventListener("message", onMsg); resolve(d.result as RunResult); }
    };
    w.addEventListener("message", onMsg);
    w.postMessage({ id, solution, tests });
  });
}
