# E07. Read a shadow deployment

**Scenario.** The retrained ticket router passed the gate on golden and recent data, but Funmi, who leads support, wants to see it on real tickets before any customer is routed by it. So for a week it runs in **shadow**: every ticket goes to the live model, whose answer is used, and a copy goes to the new model, whose answer is only recorded. Some tickets are later labelled by the agents who handled them. You write the report that says whether the shadow model is ready for a canary.

Only the Python standard library is needed (`math`).

**Task.** In `solution.py`. Each record is a dict with `live` and `shadow` (the team each model chose), `live_ms` and `shadow_ms` (how long each took) and `truth` (the right team, or `None` if not labelled yet).

- `agreement(records)`: the share of records where the two models chose the same team, rounded to 4 places; `1.0` if there are no records.
- `disagreements(records, top=3)`: the most common `(live, shadow)` pairs where they differ, as a list of `(live, shadow, count)`, most common first, ties by `live` then `shadow` alphabetically, at most `top` of them.
- `accuracy(records, which)`: `which` is `"live"` or `"shadow"`: the share of labelled records where that model was right, rounded to 4 places; `None` if no record is labelled.
- `p95(values)`: the 95th percentile by the nearest-rank rule: the value at position `ceil(0.95 * n)` (counting from 1) of the sorted list; `None` for an empty list.
- `shadow_report(records, min_labelled=50, max_latency_ratio=1.2)`: a dict with `agreement`, `live_accuracy`, `shadow_accuracy`, `live_p95`, `shadow_p95`, `labelled` (how many are labelled) and `decision`, the first that applies:
  1. `"wait for labels"` if fewer than `min_labelled` records are labelled;
  2. `"too slow"` if the shadow p95 is above `max_latency_ratio` times the live p95;
  3. `"ready for canary"` if the shadow accuracy is at least the live accuracy;
  4. `"not better"` otherwise.

**Why this is a piece of the project.** The project's pipeline promotes a model from numbers on stored data. A shadow week is the extra step a careful team adds between that gate and the canary of Module 6.4: real inputs, no risk to users.

**What if** the two models agree on 97% of tickets? Then the whole difference between them lives in the other 3%, and that is where you look: `disagreements` shows which teams the new model sends tickets to instead, and the labelled ones among them say who was right.

**What if** the shadow model calls a paid provider? Shadow traffic doubles the cost of every request for the week. Shadow a sample (say 10% of tickets) if the budget cannot take it, and never let the shadow call slow down or break the live answer.
