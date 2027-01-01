---
id: c03
title: Wiring the gate into CI, and keeping it honest
minutes: 40
---

## In plain words

A fire check that runs only when somebody remembers will be skipped on the busiest day. Good checks run by themselves, every time, and nobody can quietly remove a page from the checklist. In software this is continuous integration: the gate runs on every proposed change, and the change cannot go in until it passes. Changes to the test cases and the limits need a second person to agree, and every exception is written down. Remember this: a gate that anyone can skip or edit quietly is no gate at all.

## Concept

A gate only protects you if it runs every time, without anyone remembering to run it. That means **continuous integration (CI)**: on every pull request that changes the assistant, a CI job runs the harness, and the pull request cannot merge unless the job passes. On GitHub this is a **workflow** file in `.github/workflows/` plus a **branch protection rule** that marks the job as a required check.

The other half is trust over time. A golden set that anyone can quietly edit, thresholds that drift whenever a change fails, and overrides with no record turn a gate back into a formality.

## Deep dive

**The workflow.** A minimal GitHub Actions workflow for this project:

- triggers on `pull_request`, optionally only when files that affect the assistant change (prompts, retrieval config, model settings, the golden set, the harness);
- checks out the code, sets up Python, and runs `python harness.py <candidate>`;
- lets the exit code decide: 0 passes the check, 1 fails it. Never add `|| true` or `continue-on-error`, which make every gate pass;
- keeps the evidence with `if: always()`: write the Markdown summary to the job summary (`$GITHUB_STEP_SUMMARY`) and upload `gate_report.json` as an artifact, so a failing run still shows why.

Set `permissions: contents: read` and a `timeout-minutes`, so a stuck run does not burn hours.

**Live runs in CI.** When the harness calls a real model, it needs an API key. Store it as a repository **secret**, give it the smallest scope and a spending limit, and do not expose it to pull requests from forks, which anyone can open. Cache model outputs by a hash of (model, prompt, case input) so unchanged cases are free on the next run, and keep the full golden run for merges to the main branch if it is slow or expensive, with a smaller smoke set on every push.

**Make the result visible.** Post the summary where people look: the job summary, or a short comment on the pull request with the decision, reasons and a link to the full report. If people have to dig through logs, they will not.

**Keep the golden set honest.**

- **Ownership**: name who may add, change or remove cases, and review golden-set changes like code, in their own pull requests. A pull request that changes both the prompt and the cases that test it should be questioned.
- **Split use**: tune prompts on a dev split; keep the gate's cases for gating. If people iterate against gate cases, the gate measures memorisation.
- **Growth from incidents**: every production incident (Module 5.4) and red-team finding (Module 5.5) adds cases, especially must-pass ones.
- **Versioning**: give the golden set a version; when it changes, re-score the baseline so comparisons stay fair.

**Keep the rules honest.** Thresholds change in their own pull request, with a reason, never in the same pull request as the change they would block. Review them every few months against the history of decisions: how many failures were real, how many were overridden.

**Overrides.** Sometimes a team must ship despite a failing gate (an urgent security fix that costs a little quality). Allow it, but make it explicit: a named approver, a written reason in the pull request, and a follow-up ticket. Count overrides; a rising count means the rules or the cases need work.

## Real-life scenario

A legal-tech startup added an eval gate in CI and, within a month, quality incidents dropped sharply. Six months later, one slipped through: a citation-format regression. The review found that the golden set had been edited 14 times in the same pull requests as prompt changes, often to "fix" cases that the new prompt failed, and nobody had noticed because the diffs were long. They moved the golden set to a folder owned by the evaluation lead, required a separate approval for changes to it, and added a check that failed any pull request touching both prompts and golden cases. The next regression of that kind was blocked.

**What if** they had treated the golden set as ordinary test data anyone could edit in passing? The gate would have kept passing while measuring less and less.

## Check yourself

1. What makes a CI job a gate rather than a report?
2. Why use `if: always()` on the steps that publish the report?
3. Name two rules that keep a golden set honest over months.
4. How should a team handle shipping a change that fails the gate?
