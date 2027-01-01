---
id: c04
title: Reliability over many runs, and testing the tests
minutes: 50
---

## In plain words

A new okada rider who gets you home safely once has not yet shown that he is safe every day. You want to know how often he gets it right over many trips. Agents are the same: the same task can go right on one run and wrong on the next. So you run each task several times and ask two questions: will at least one try work, and will every try work? And you test your tests by hiding bugs on purpose and seeing whether they catch them. Remember this: one good run is luck until many runs agree.

## Concept

Run the same agent on the same task twice and you can get two different trajectories. Sampling, tool timing and small context differences all add up. So one run per task tells you what *can* happen, not what *usually* happens. Two numbers describe repeated runs:

- **pass@k**: the chance that at least one of k runs succeeds. Right when one success is enough, such as a coding assistant offering several attempts.
- **pass^k** ("pass hat k"): the chance that all k runs succeed. Right when every attempt reaches a real person, such as a support agent. τ-bench introduced it to measure consistency.

With a per-run success rate p and independent runs, pass^k is about p to the power k. Anthropic's agent-eval guide gives the example: 75 percent per run is only about 42 percent for three in a row. At k = 1 the two numbers are the same; as k grows, pass@k rises and pass^k falls.

The second idea of this lesson is about the suite itself: **how do you know your checks would catch a bug?** You plant bugs on purpose and see.

## Deep dive

**Estimating from n runs.** Run each task n times (say 8) and count successes c. Unbiased estimates, without re-running:

- pass@k = 1 − C(n − c, k) / C(n, k)
- pass^k = C(c, k) / C(n, k)

where C(a, b) is "a choose b". Average each over tasks. Report the per-run success rate as well, because the gap between it and pass^k is the story: an agent with a decent average and a poor pass^k is unreliable, not bad.

**How many runs?** More runs narrow the uncertainty, but cost grows linearly. A practical pattern: 3 runs per task in everyday CI, 8 to 10 before a release or a model switch, and every flaky task (sometimes passing, sometimes failing) investigated by reading its failing transcripts. A flaky task is a finding about the agent, not noise to average away.

**Budgets are part of the outcome.** Track steps (tool calls), tokens, wall-clock time and cost per run, and fail runs that blow a budget. An agent that succeeds after 40 calls is a cost and latency problem, and often a sign it is looping.

**Capability and regression suites.** Anthropic's guide separates two kinds of eval:

- a **capability** suite of hard tasks the agent does not yet pass, where a low pass rate is expected and gives the team something to climb;
- a **regression** suite of tasks it already handles, which should stay near 100 percent and blocks any change that breaks one.

When a capability task is passed reliably, it moves into the regression suite.

**Testing the tests: mutation testing.** Software teams judge a test suite by changing the code on purpose (a *mutant*: flip a comparison, skip a check) and seeing whether any test fails. If none does, the tests have a blind spot. The same works for agent evals:

1. Take an agent you trust and make variants, each with one realistic bug: ignores a failed identity check, books the next slot, cancels every appointment that day, loops on a read tool, misreads the date on some runs.
2. Run your suite on the trusted agent: it must pass everything (**no false alarms**).
3. Run it on each variant: each must fail at least one task (**no missed bugs**).
4. The share of mutants caught is your suite's **mutation score**.

A suite that scores 100 percent on mutants is not perfect, but a suite that misses a planted bug certainly has a blind spot, and you know exactly which. The project in this module is this exercise.

## Technical example

Eight runs on each of four tasks. The average looks fine; pass^k shows the risk:

```python
from math import comb

runs = {
    "book":     [1, 1, 1, 1, 1, 1, 1, 1],
    "cancel":   [1, 1, 0, 1, 1, 1, 1, 0],
    "reschedule": [1, 0, 1, 1, 0, 1, 0, 1],
    "lookup":   [1, 1, 1, 1, 1, 1, 1, 1],
}
for k in (1, 3, 8):
    at = sum(1 - comb(len(r) - sum(r), k) / comb(len(r), k) for r in runs.values()) / len(runs)
    hat = sum(comb(sum(r), k) / comb(len(r), k) for r in runs.values()) / len(runs)
    print(f"k={k}: pass@k {at:.3f}  pass^k {hat:.3f}")

mutants = {"skips_identity_check": True, "cancels_whole_day": False, "books_next_slot": True,
           "loops_on_reads": True, "misreads_date_sometimes": True}
caught = sum(mutants.values())
print(f"mutation score {caught}/{len(mutants)}; missed: {[m for m, c in mutants.items() if not c]}")
```

It prints:

```text
k=1: pass@k 0.844  pass^k 0.844
k=3: pass@k 0.996  pass^k 0.634
k=8: pass@k 1.000  pass^k 0.500
mutation score 4/5; missed: ['cancels_whole_day']
```

Per run the agent succeeds 84 percent of the time. Asked to handle all three of a patient's requests in a row, it manages about 63 percent; over eight, exactly half the tasks survive. And the suite has one blind spot: nothing checks that other patients' appointments are left alone.

## Real-life scenario

A team switched their returns agent to a cheaper model and ran their 120-task regression suite once per task: 97 percent, same as before. A week later complaints about wrong refunds doubled. Rerunning with 8 runs per task showed the new model's pass^8 was 61 percent against the old model's 88 percent: it was right most of the time on every task, but unreliable on a third of them. The suite now runs 3 times per task on every change and 8 times before any model switch, and blocks a release if pass^3 drops by more than 3 points.

**What if** they had also mutation-tested the suite? One planted bug, "refunds the full order instead of the returned item", went uncaught, which showed their checks compared refund *happened* but not refund *amount*. That was the very bug behind half the complaints.

## Common mistakes

- Running each task once and treating the result as the agent's quality.
- Averaging away flaky tasks instead of reading their failing transcripts.
- Reporting pass@k for a customer-facing agent, where pass^k is the risk that matters.
- Ignoring step, token and time budgets until the bill arrives.
- Trusting a suite that has never been shown to catch a planted bug.

## Check yourself

1. An agent succeeds 90 percent of the time per run. Roughly what is pass^5? Which product would care?
2. With n = 8 runs and c = 6 successes, compute pass^2.
3. What is the difference between a capability suite and a regression suite, and when does a task move between them?
4. Your suite passes every mutant you planted except one. What do you do next?
