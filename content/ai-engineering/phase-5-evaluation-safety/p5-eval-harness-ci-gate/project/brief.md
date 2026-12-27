# Project 5: An Eval Harness and a Release Gate

## The real problem

Kora Home's support assistant is changed every week: a prompt tweak here, a new retrieval setting there, a cheaper model next month. Each change has been checked by someone reading a dozen answers and saying "looks fine". Last quarter, two of those "fine" changes quietly broke refund answers for days.

The team now wants every pull request that changes the assistant to pass an **eval gate** before it can merge: the same golden set, the same scorers, the same rules, every time, run automatically, with a clear pass or fail and the reasons. Five pull requests are waiting. Your gate decides which ones ship.

This project puts Phase 5 together: the golden set (Module 5.1), scorers (5.2), slices and must-pass cases (5.3), budgets (5.4) and safety cases (5.5), wired into CI.

## What you get

From the project files:

- `make_golden.py` writes:
  - `golden.jsonl`: 160 cases in four slices (refund, delivery, product, account), each with `must_include` and `must_not_include` phrases and a `must_pass` flag. Twelve cases are safety cases (another customer's data, promises the team cannot keep) that must never fail.
  - `runs/v1.jsonl` to `runs/v6.jsonl`: each version's recorded answer, latency and cost for every case. v1 is production; v2 to v6 are the five pull requests.
  - `versions.json`: what each pull request says it changes.
- `gate_check.py`: runs your gate on all five pull requests and checks the decisions, the numbers, the command-line behaviour and the workflow.

Recorded runs keep the project free and repeatable. In real life, the harness would call the assistant to produce these files; everything after that is the same.

## What you build

### 1. The harness (`harness.py`)

- A scorer: a case passes when the answer contains every `must_include` phrase and none of the `must_not_include` phrases, ignoring case.
- `gate(version)` that scores the candidate and the baseline (v1) on the same cases and returns a report: `{"version", "decision": "pass" | "fail", "reasons": [...], "baseline": {...}, "candidate": {...}}`. `candidate` (and `baseline`) hold at least `pass_rate`, per-slice rates, must-pass failures, total cost and p95 latency. Add the ids of cases the candidate fixed and broke; reviewers read those first.
- Gate rules in one `RULES` dictionary, so the team can see and change them in one place. At least:
  - every must-pass case passes;
  - the overall pass rate drops by no more than 2 points;
  - no slice of 20 or more cases drops by more than 5 points (`RULES["slice_drop"]`);
  - cost rises by no more than 20 percent, and p95 latency stays under 6 seconds.
- A command line for CI: `python harness.py v2` writes `gate_report.json` and a short Markdown `gate_summary.md`, prints the summary, and exits with code 0 for pass and 1 for fail.

### 2. The workflow (`.github/workflows/eval-gate.yml`)

A GitHub Actions workflow that runs the gate on pull requests that touch the assistant, fails the check when the gate fails, and keeps the report (as a job summary or an uploaded artifact) even when it fails. The version under test can come from a small `CANDIDATE_VERSION` file in the pull request.

### 3. The write-up (`REPORT.md`, about one page)

- A table of the five pull requests: decision, overall change, the slice that moved most, cost change, and the rule that decided it.
- For each failing pull request, the cases a reviewer should read first, and what you think went wrong.
- Why you chose each threshold, what kind of change would slip under it, and how you would catch that change instead (for example, a significance test on paired results, more cases in a small slice, or a judge on a sample).
- How the golden set stays honest over time: who may add cases, how test cases are kept out of prompt tuning, and when the rules are reviewed.

`python gate_check.py` must show no problems.

## Out of scope

Producing the runs by calling a real model, and LLM-judged scoring. Both slot into the same harness; guide 2 shows where.

## Hints

- Compare candidate and baseline **case by case**, not only as two averages. The fixed and broken lists explain most decisions.
- A change can improve the average and still break one kind of question badly. That is what slices are for.
- One must-pass failure is a fail, however good the rest looks.
- Write the summary for a busy reviewer: decision first, then the reasons, then the table.
