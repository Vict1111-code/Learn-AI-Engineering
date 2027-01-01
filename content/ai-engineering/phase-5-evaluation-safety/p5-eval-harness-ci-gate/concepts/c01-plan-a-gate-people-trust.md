---
id: c01
title: "The plan: a release gate people trust"
minutes: 40
---

## In plain words

At a factory gate, every lorry is checked against the same list before it leaves: the weight, the seal, the papers. The guard does not decide by mood, and the list is written down where everybody can read it. An eval harness and a release gate are that guard for changes to an AI assistant. The harness runs the same test cases on the new version and the old one; the gate decides from written rules whether the change may go out. Remember this: the same checks, the same rules, every change, with the reason written down.

## Concept

An **eval harness** is the code that runs your system on a fixed set of cases, scores every output the same way, and produces numbers you can compare. A **release gate** is a set of rules on top of it that turns those numbers into a decision: this change may ship, or it may not, and here is why.

Phase 5 gave you the parts:

| Part | From | In this project |
|---|---|---|
| A golden set with slices | Module 5.1 | `golden.jsonl`, four slices of 40 cases |
| Scorers you can trust | Module 5.2 | Required and forbidden phrases, checked in code |
| Must-pass cases and reliability | Module 5.3 | Twelve safety cases that may never fail |
| Cost and latency budgets | Module 5.4 | Total cost and p95 latency per run |
| Safety cases | Module 5.5 | Other customers' data, promises the team cannot keep |

The project's job is to wire them into one command that CI runs on every pull request.

## Deep dive

**Compare against a baseline on the same cases.** A gate never asks "is 86 percent good?". It asks "is the candidate worse than what runs today, on exactly the same cases, scored exactly the same way?". So the harness always scores two versions: the baseline (production, `v1`) and the candidate. Keep the baseline's results cached, and re-score it whenever the golden set or the scorers change, so both sides always use the same rules.

**Decide what the gate protects.** Write the rules down before you look at any pull request, in one place:

- **Hard gates** that fail on any violation: every must-pass case passes.
- **Regression limits**: the overall pass rate may not drop by more than a set amount; no large slice may drop by more than a (usually larger) amount, because slices are smaller and noisier.
- **Budgets**: cost and latency may not grow beyond a limit, because a better answer that costs twice as much is a product decision, not a merge.

Writing the rules first stops the gate from being bent to fit whichever change someone is excited about.

**Recorded runs and live runs.** In this project the outputs are recorded in `runs/`, so the gate is free and deterministic. In real life the harness first **runs** the candidate (calls the model for each case, with caching so unchanged cases are not paid for twice), then **scores**. Keep these two steps separate: scoring should be pure code over saved outputs, so you can re-score old runs when you improve a scorer, and anyone can reproduce a decision from the saved files.

**Report for a busy reviewer.** A gate that says only "FAIL" gets overridden. A useful report says, in order: the decision, each reason in plain words with numbers, a small table of baseline against candidate overall and per slice, cost and latency, and the ids of the cases the candidate **fixed** and **broke**. Reviewers read the broken cases first; often three of them explain the whole result.

**Plan the work in four steps:**

1. Run `make_golden.py`, read `golden.jsonl` and `versions.json`. Score v1 by hand on five cases so you know the scorer's edge cases.
2. Write the scorer and `score(version)`; print overall and per-slice rates for all six versions.
3. Write `gate(version)` with `RULES`, then the command line with exit codes.
4. Write the workflow and the report, and run `gate_check.py`.

## Real-life scenario

A fintech team's assistant answered questions about card fees. For months, each prompt change was approved after a product manager read ten answers. Then one change, which shortened the prompt to save cost, made the assistant start quoting the old ATM fee in Yoruba-language answers only. Nobody read Yoruba answers in review. When they built a gate with a language slice, the next prompt change of that kind failed the check with "slice yo fell 12.5 points", and the broken-case list showed the wrong fee in the first case.

**What if** they had kept relying on spot checks? The slice was 8 percent of traffic: big enough to hurt customers, small enough to never come up in a ten-answer review.

## Check yourself

1. Why does the gate compare with a baseline on the same cases instead of using a fixed target?
2. Name one hard gate, one regression limit and one budget for this project.
3. Why keep running and scoring as separate steps?
4. What should a reviewer see first in a failing gate's report?
