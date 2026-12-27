# E02. Compact a long conversation without losing what matters

**Scenario.** Your support assistant's conversations sometimes run for an hour. When the history outgrows its budget, the assistant must keep working without forgetting the order number or what it promised. You write the compaction step: keep pinned facts and the most recent turns word for word, summarise the older turns, never separate a tool result from the call that produced it, and shrink the recent window only as far as needed.

Only the Python standard library is needed. The summariser and the token counter are passed in, so they can be faked in tests and replaced by a model and a tokenizer later.

**Task.** A turn is a dict with at least `role` (`"user"`, `"assistant"`, `"tool"`) and `text`, and optionally `"pinned": True`. A turn with role `"tool"` is the result of the turn **just before it** and the two must stay together.

Write `compact(history, budget, keep_last, summarise, count)`, where `summarise(turns)` returns a string and `count(turn)` returns a turn's tokens. Return a dict `{"history": [...], "summarised": n}`:

1. If the total tokens of `history` are within `budget`, return it unchanged (a new list is fine) with `summarised` 0, and do not call `summarise`.
2. Otherwise choose the recent window: the last `keep_last` turns, moved back one turn at a time while it would start with a `"tool"` turn (so the call is kept with its result).
3. **Pinned** turns are never summarised: any pinned turn before the window is kept word for word.
4. Every other turn before the window is passed, in order, to **one** call of `summarise`, and replaced by a single turn `{"role": "summary", "text": <its result>}`.
5. The new history is: the summary turn (only if at least one turn was summarised), then the pinned turns from before the window in order, then the window.
6. If the new history is still over `budget`, try again with a window one turn smaller (`keep_last - 1`, then fewer), down to a window of 1. If even that does not fit, raise `ValueError`.
7. `summarised` is the number of turns that went into the summary that was returned.

**What if** the window could start with a tool result? The model would read "trace TR-55 opened" with no idea what it was answering, and most provider APIs reject a tool result whose call is missing.
