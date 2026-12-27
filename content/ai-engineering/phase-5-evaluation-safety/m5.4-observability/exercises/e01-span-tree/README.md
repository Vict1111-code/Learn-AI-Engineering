# E01. Span tree: reading one trace

**Scenario.** A user says the assistant took ages to answer. You pull their trace: a flat list of spans, each with a parent. Before any dashboard, you need to read one trace well: rebuild the tree, see where the time went, and sum what it cost.

Only the Python standard library is needed.

**Task.** In `solution.py`. A span is a dict with `span_id`, `parent_id` (None for the root), `name`, `kind`, `start_ms`, `end_ms` and `attrs`.

- `children(spans)`: a dict from each span id to the list of its children's ids, sorted by `start_ms`. Every span appears as a key, with `[]` if it has no children.
- `render(spans)`: a list of lines, depth first from the root, children in start order. Each line is two spaces per level of depth, then `name`, a space and the duration in ms, like `  llm.step1 2161ms`.
- `self_time(spans, span_id)`: the span's duration minus the summed durations of its direct children, never below 0.
- `critical_path(spans)`: starting at the root, repeatedly move to the child with the longest duration (first in start order on a tie). Return the list of names visited, root first.
- `summary(spans)`: `{"duration_ms", "llm_calls", "tool_calls", "tokens", "cost_usd"}` where duration is the root's, tokens is input plus output tokens over `llm` spans, and `cost_usd` is the sum of their `cost_usd`, rounded to 6 places.

**What if** you only looked at the root span's duration? You would know the answer took 14 seconds, not that 10 of them were one tool call timing out.
