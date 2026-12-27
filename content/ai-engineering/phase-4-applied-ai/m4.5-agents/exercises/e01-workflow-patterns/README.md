# E01. Workflow patterns: chain, route, vote and refine

**Scenario.** Before anyone builds an agent at your e-commerce company, you build the four workflows that handle most support work: a chain with a check between steps, a router, a vote across several independent checks, and an evaluator loop that improves a draft until it passes. Each takes model calls as plain functions, so they can be tested with fakes and wired to real models later.

Only the Python standard library is needed.

**Task.**

- `chain(steps, gates, value)`: `steps` is a list of functions, `gates` a list of the same length of functions returning `True` or `False` (or `None` for no check). Feed `value` through each step in order; after a step, if its gate returns `False`, raise `GateFailed(index, output)` (a class you define, a subclass of `Exception`, with attributes `index` and `output`). Return the final output.
- `route(message, classify, handlers, default)`: call `classify(message)`; call the handler for that label, or `default` when the label has no handler. Return `(label, result)`.
- `vote(checks, value, quorum)`: run every check (each returns `True` or `False`) and return `True` when at least `quorum` of them return `True`. Every check must run, even after the quorum is reached (you log them all).
- `refine(draft, improve, judge, max_rounds)`: `judge(text)` returns `(ok, feedback)`. While the judge is not satisfied and fewer than `max_rounds` improvements have been made, call `improve(text, feedback)`. Return `(text, rounds, ok)` where `rounds` is the number of `improve` calls and `ok` the judge's last verdict.

**What if** `refine` had no `max_rounds`? A judge that can never be satisfied (a rule that contradicts another rule) would keep the loop, and your bill, running forever. Every loop that calls a model needs a limit.
