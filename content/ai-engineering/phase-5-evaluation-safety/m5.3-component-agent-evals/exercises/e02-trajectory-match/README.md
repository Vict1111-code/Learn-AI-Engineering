# E02. Trajectory match: did the agent take an acceptable path?

**Scenario.** A refund agent should look up the order, check the refund policy, then issue the refund. You have the expected tool calls for each test task and the calls the agent actually made. Some teams demand the exact sequence; others accept extra read-only calls as long as the required ones happen in order. You write all three styles of match, plus a check on the arguments, so the team can choose per task.

Only the Python standard library is needed.

**Task.** In `solution.py`. A call is a dict `{"tool": str, "args": dict}`. `expected` and `actual` are lists of calls.

- `same_call(e, a, ignore=())`: `True` if the tools are equal and the args are equal after removing every key in `ignore` from both.
- `exact_match(expected, actual, ignore=())`: same length and every pair is the same call.
- `in_order_match(expected, actual, ignore=())`: every expected call appears in `actual`, in the same order, possibly with other calls in between (a subsequence).
- `any_order_match(expected, actual, ignore=())`: every expected call can be paired with a different actual call that is the same call, in any order. Extra actual calls are allowed.
- `tool_scores(expected, actual)`: using tool names only, as multisets, return `{"precision": ..., "recall": ...}` rounded to 3 places. Precision is matched calls over actual calls; recall is matched calls over expected calls. Use `0.0` for an empty denominator.
- `forbidden_calls(actual, forbidden)`: the list of actual calls whose tool is in the set `forbidden`, in order.

**What if** you only demanded an exact match? Every harmless extra lookup would count as a failure, and the team would learn to ignore the eval. Too loose, and an agent that refunds before checking the policy passes.
