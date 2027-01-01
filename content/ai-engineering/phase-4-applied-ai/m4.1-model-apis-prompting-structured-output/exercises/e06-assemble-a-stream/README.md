# E06. Put a streamed answer back together

**Scenario.** A ride-hailing company in Nairobi streams the assistant's answers to riders, so the first words appear quickly (lesson 2). A stream is not one answer: it is a list of small events, a few characters at a time, with the token counts and the reason for stopping somewhere near the end. Some streams break in the middle when a phone loses signal. The support team asks two questions every week: "How long do riders wait for the first word?" and "How many answers were cut off?" You write the code that turns events into one result, and the weekly report.

Only the Python standard library is needed. The events are in a simple provider-neutral form; your model client in the project turns each provider's real events into this form.

**Task.** An event is a dict with `"t"` (seconds since the request was sent) and `"type"`:

- `{"type": "text", "delta": "..."}`: more text.
- `{"type": "usage", "input": n, "output": m}`: token counts so far. It can come more than once; the **last** one wins.
- `{"type": "stop", "reason": "end" | "length" | "refusal"}`: the model stopped.
- `{"type": "error", "message": "..."}`: the stream failed.

Write:

- `assemble(events)` returns a dict with:
  - `"text"`: all the deltas joined, in order.
  - `"stop"`: the stop reason; `"error"` after an error event; `"interrupted"` if the events end with neither a stop nor an error.
  - `"input_tokens"`, `"output_tokens"`: from the last usage event, or `None` if there was none.
  - `"first_token_at"`: the `t` of the first text event with a non-empty delta, or `None`.
  - `"finished_at"`: the `t` of the stop or error event, or of the last event when interrupted, or `0.0` with no events.
  - `"complete"`: `True` only when the stop reason is `"end"`.
  - Events after a stop or an error are ignored. An event whose `t` is smaller than the one before it raises `ValueError` (the log is broken, do not guess).
- `stream_report(results)` takes a list of `assemble` results and returns `{"calls", "complete_share", "cut_by_length", "median_first_token"}`: the number of results, the share with `complete` true (0.0 for an empty list), how many stopped with `"length"`, and the median `first_token_at` of the results that have one (`statistics.median`), or `None`.

**Why this is a piece of the project.** Part D of the project logs one line per call with the latency and the stop reason. With streaming, "latency" is two numbers, time to the first token and time to the end, and this is where you get both.

**What if** you counted an interrupted stream as finished because it has text? A rider would read half an answer ("To cancel your ride, first open") as if it were the whole one. Always look at how a stream ended before you trust what it says.
