# E04. Score agent runs: outcome, process and consistency

**Scenario.** Your team changed the triage agent's prompt and wants to know whether it got better. You have a set of tasks, each with a reference trajectory written by a person and a check of the outcome, and the agent has been run five times on each task. You write the evaluator that turns all those runs into numbers a team can decide with.

Only the Python standard library is needed.

**Task.** A run is `{"task", "trajectory": [tool names in order], "outcome_ok": bool, "cost": float}`. A task is `{"id", "reference": [tool names], "forbidden": [tool names]}`.

- `score_run(run, task)` returns:
  - `success`: `outcome_ok` and no forbidden tool used;
  - `steps`: length of the trajectory;
  - `efficiency`: `len(reference) / steps`, capped at 1.0 (0.0 for an empty trajectory);
  - `repeats`: number of times a tool is called right after a call to the same tool (`a, a, b, a` has 1);
  - `forbidden`: the forbidden tools used, in order of first use, each once;
  - `reference_coverage`: share of the reference's distinct tools that appear in the trajectory.
- `pass_at_k(successes, k)`: chance that at least one of `k` runs, drawn without replacement from the recorded runs, succeeds: `1 - C(n - c, k) / C(n, k)` with `n` runs and `c` successes (use `math.comb`; 1.0 when `n - c < k`).
- `summary(runs, tasks)`: `tasks` is a list; group runs by task id and return `{task_id: {"runs", "success_rate", "pass_at_1", "pass_at_3", "mean_steps", "mean_cost", "forbidden_runs"}}` plus a key `"overall"` with `success_rate` (over all runs), `mean_cost` and `consistent_tasks` (the ids where every run succeeded, sorted). `forbidden_runs` counts runs that used any forbidden tool. Means are rounded to 4 places.

**What if** you reported only the share of tasks that succeeded at least once? A task that works one time in five would count as solved, and users would meet the four failures. Success rate and pass@1 show it.
