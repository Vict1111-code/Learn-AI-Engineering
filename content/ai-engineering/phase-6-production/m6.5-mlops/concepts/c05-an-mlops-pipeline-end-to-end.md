---
id: c05
title: An MLOps pipeline end to end
minutes: 40
---

## In plain words

Think of a bus company's Monday routine. A mechanic checks every bus, writes the results in the same book, fixes what is broken, and sends out only the buses that pass the check. Nobody has to remember to do it, because it happens every Monday in the same order. An MLOps pipeline is that routine for your model: check the data, decide, retrain if needed, test, and promote or refuse. The thing to remember: if you run the same week twice, you should get the same result.

## Concept

The pieces from the earlier lessons fit into one pipeline. Here is how a small team would run the ticket router for real, with the tools that usually play each part:

| Part | What it does | Typical tools |
| --- | --- | --- |
| Data store and snapshots | Keeps every week's tickets and labels, immutable | A database or object storage with versioned paths |
| Scheduler | Runs the weekly job: monitor, decide, maybe retrain | Airflow, Prefect, Dagster, a cloud scheduler, a CI cron job |
| Experiment tracker | Records every training run | MLflow Tracking, Weights & Biases, or a table |
| Model registry | Versions, lineage, status, the production pointer | MLflow Model Registry, a cloud registry, or a table |
| Evaluation | Golden set and recent holdout, by slice | Your own scripts (Module 5.1) |
| Serving | Loads the production version | The application (Module 6.1), or a model server |
| Monitoring | Weekly signals, alarms, dashboards | Your own job, a monitoring tool, a dashboard |

The weekly job, in order: load last week's labels and this week's inputs; compute drift and quality; log a monitoring record; decide whether to retrain, with a reason; if so, train, log the run, evaluate, gate, register, and promote through a canary; then report what happened.

## Deep dive

**One job, small steps.** Write each step as a function with plain inputs and outputs (data in, numbers or files out), so each can be tested on its own and rerun after a failure. The project's `pipeline.py` has the same shape.

**Make it rerunnable.** If the weekly job fails halfway, running it again must not train twice or register a duplicate version. Give each week's run a key (the week number) and skip steps already done for that key: the idempotency idea from Module 6.1.

**Reproducible by default.** Every run records parameters, data fingerprint, code version and seed. Running the pipeline twice on the same data gives identical files, which the project's rubric checks. Then a result you see is a result you can trust.

**Tests for the pipeline itself.** Unit tests for the fingerprint, drift measures and the gate (the exercises in this module); a small end-to-end test on a few weeks of synthetic data; and the checks in CI (Module 6.4), so a change to the pipeline cannot ship if it breaks them. This is Google's level 2: CI/CD for the pipeline.

**Ownership and reports.** Each model has an owner. The weekly job sends a short report: signals, decisions and reasons, the model in production. A human reads it in a minute, and the history of reports becomes the model's diary.

**Privacy and retention.** Snapshots of production data are personal data when tickets are (Module 5.4). Keep them only as long as the models trained on them are in use, restrict access, and redact what training does not need.

**Start small.** For one model, a scheduled script writing to files and a dashboard over them is enough, and is what the project builds. Move to dedicated tools when you have several models, several people, or audit requirements. The practices carry over; the files become tables and services.

## Technical example

A weekly report from monitoring records, the kind the job would post to the team:

```python
weekly = [
    {"week": 6, "model": "v1", "oov": 0.000, "acc_last_week": 0.85, "drift": False, "retrained": False},
    {"week": 7, "model": "v1", "oov": 0.074, "acc_last_week": 0.84, "drift": True, "retrained": False},
    {"week": 8, "model": "v1", "oov": 0.072, "acc_last_week": 0.62, "drift": True, "retrained": True},
    {"week": 9, "model": "v2", "oov": 0.004, "acc_last_week": 0.89, "drift": False, "retrained": False},
]
for w in weekly:
    action = "retrained and gated" if w["retrained"] else ("watching" if w["drift"] else "no action")
    print(f"week {w['week']}: {w['model']}, unseen words {w['oov']:.1%}, accuracy {w['acc_last_week']:.0%} -> {action}")
```

It prints:

```text
week 6: v1, unseen words 0.0%, accuracy 85% -> no action
week 7: v1, unseen words 7.4%, accuracy 84% -> watching
week 8: v1, unseen words 7.2%, accuracy 62% -> retrained and gated
week 9: v2, unseen words 0.4%, accuracy 89% -> no action
```

Week 7 raises the alarm on inputs alone; week 8 has the labels that confirm it and the data to fix it.

## Real-life scenario

A two-person team at an insurance startup ran six small models (claim routing, fraud flags, document type detection and others) from notebooks. They moved them to one scheduled job per model, each writing runs and registry entries to a shared database table, with a dashboard of weekly signals and a one-paragraph report to a team channel. It took three weeks. Over the next year they caught four drift events within a week each, and their auditor's questions about lineage took minutes to answer.

**What if** they had first spent months setting up a full MLOps platform? Nothing would have been monitored in the meantime, and they would have discovered which practices they needed only after choosing the tools. Practices first, tools when the practices outgrow files.

## Common mistakes

- One big script that cannot be rerun or tested in parts.
- A pipeline that retrains twice when it is rerun after a failure.
- No tests for the pipeline code, so a refactor silently changes the gate.
- Reports nobody reads, or no reports at all.
- Keeping production snapshots forever.

## Check yourself

1. List the steps of the weekly job in order.
2. How do you make the job safe to rerun after a failure halfway?
3. What would you add to move from Google's level 1 to level 2?
4. When is a file-based setup enough, and when would you move to dedicated tools?
