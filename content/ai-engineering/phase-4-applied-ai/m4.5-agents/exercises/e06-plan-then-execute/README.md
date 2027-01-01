# E06. Plan, then execute: dependencies, checked steps and one re-plan

**Scenario.** The complaint investigator's planner (a model call with structured output) writes a plan like "s1: count this week's tickets by category; s2: get delivery stats for the region in s1's result; s3: compare with last week". Your code, not the model, runs the plan: it checks the plan before anything happens, runs each step only when the steps it needs are done, passes results from one step to the next, checks every result, and asks the planner for a new plan at most once when a step fails.

Only the Python standard library is needed.

**Task.** A step is a dict: `id` (a string), `tool` (a name in `tools`), `args` (a dict), optional `needs` (a list of step ids, default empty) and optional `expect` (a list of keys that the result dict must contain, default empty). An argument value that is a string of the form `"$ID.KEY"` means "the value of `KEY` in the result of step `ID`"; step `ID` must then be in this step's `needs`.

Write `run_plan(plan, tools, replan, max_replans=1)`, where `tools` maps a name to a function called with the arguments as keywords, and `replan(failed_id, error, results)` returns a new list of steps that replaces **every step not yet done**. Return a dict `{"status", "results", "order", "replans", "error"}`:

1. **Check the plan before running anything** (and check each new plan the same way, where the ids of finished steps also count as known). Raise `ValueError` if two steps share an id (also with a finished step), a step needs an unknown id, a `"$ID.KEY"` argument names a step that is not in `needs`, or the needs form a cycle.
2. **Order.** Repeatedly run the **first** step in list order whose needs are all done. `order` lists the ids in the order they ran.
3. **Run a step.** Replace the `"$ID.KEY"` arguments, then call the tool. A step fails when the tool name is unknown (`"unknown tool NAME"`), the tool raises (`"<ExceptionName>: <message>"`), or the result is missing an expected key (`"missing key KEY"`, the first one in `expect` order). Otherwise store the result in `results[id]`.
4. **On a failure**, the error text is `"STEP_ID: <reason>"`. If fewer than `max_replans` re-plans have been made, call `replan(step_id, error_text, dict(results))`, count it, check the new plan and carry on with it. Otherwise stop with status `"failed"` and that error text.
5. When no steps are left, status `"done"` and `error` `None`.

**Why this is a piece of the project.** Part A asks for plan and execute with re-planning. This is the executor half: the planner may be a model, but the rules that keep the plan honest (no cycles, no step running before its inputs exist, a limited number of re-plans) live here, in code you can test with a fake planner.

**What if** the planner writes a step that needs itself, or s2 needs s3 and s3 needs s2? Without the check, your executor would wait forever for a step that can never start, or run steps in the wrong order. Checking first means nothing has happened yet when you find out.

**What if** there were no limit on re-plans? A tool that is down would fail, the planner would write the same plan again, and the loop would run until the budget was gone. One or two re-plans, then a clear failure, is a better answer.
