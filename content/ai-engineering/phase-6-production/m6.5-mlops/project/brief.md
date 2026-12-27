# Project: Keep the Ticket Router Healthy

## The real problem

Before the assistant answers anything, a small classifier routes each Kora support ticket to a team: billing, delivery, returns or technical. It was trained once, months ago, from a notebook nobody can find. It worked well, until Kora launched a smart kettle with a phone app. Since then, tickets about pairing, firmware and the app have been landing with the billing and delivery teams, customers wait days for the right person, and nobody noticed for weeks.

You build the operations around the model: every training run tracked, every model versioned in a registry with the data it came from, weekly monitoring that notices when the world changes, retraining on fresh data, and a gate that refuses a new model that would be worse.

## What you get

From the project files:

- `tickets.py`: twelve weeks of tickets, 400 a week, with `week(n)` for week `n` and `golden()` for a fixed, hand-checked test set of 400 tickets that must never be used for training. A ticket's correct team is known one week after it arrives, when an agent has handled it. The app launches in week 7 (`LAUNCH_WEEK`).
- `ticket_model.py`: the classifier (Naive Bayes, small and fast): `train(rows)`, `predict(model, text)`, `accuracy`, `macro_f1`, `tokens`. A model is a plain dict you can save as JSON.
- `mlops_check.py`: runs your pipeline and checks everything it wrote.

## What you build: `pipeline.py`

Running `python pipeline.py` simulates weeks 3 to 12 and writes to `out/`:

1. **At the start of week 3**, train the first model on weeks 1 and 2 (their labels are known), and register it as `v1` in production.
2. **Every week from 3 to 12**:
   - route that week's tickets with the production model;
   - measure drift on the new tickets: the share of words the model has never seen (out-of-vocabulary rate) and the population stability index (PSI) of the predicted team mix against a reference;
   - measure the production model's accuracy on last week's tickets, whose labels have just arrived;
   - decide whether to retrain: only on labelled evidence (last week's tickets drifted or accuracy fell below a floor you choose), and not more often than you can justify;
   - when retraining, train a candidate on recent labelled weeks, never on the golden set, and run it through the **gate**;
   - append a line to `out/weekly.jsonl`: `week`, `model_version` (the model that served the week), `oov_rate`, `psi`, `accuracy_last_week`, `drift`, `retrained`, `promoted`.
3. **Track every training run** in `out/runs.jsonl`: `run_id`, `week`, `params`, `data_fingerprint` (a SHA-256 of the training rows, the same whatever their order), `metrics` (at least `golden_accuracy`), `code_version`.
4. **Keep a registry** in `out/registry.json`: `{"versions": [{"version", "run_id", "data_fingerprint", "metrics", "status", "registered_week"}]}` with status `production`, `archived` or `rejected`, exactly one in production, and each model saved as `out/models/<version>.json`.
5. **The gate** is a function in `pipeline.py`: `gate(candidate, current)` takes two dicts with `golden_accuracy` and `recent_accuracy` (accuracy on recent labelled tickets held out from training) and returns `True` only if the candidate is no more than 0.01 worse on the golden set and at least as good on recent data.

`python mlops_check.py` must show no problems. Among other things it checks that you raise no drift alarm before the launch, notice it in week 7 or 8, promote a retrained model in week 8 or 9, and that the model serving weeks 10 to 12 routes at least 85% of tickets correctly.

## The write-up: `MLOPS.md` (about one page)

- A chart or table of your weekly signals (out-of-vocabulary rate, PSI, accuracy) and what each showed, and when.
- Why you chose your thresholds, and how you avoided false alarms in weeks 3 to 6.
- Why the PSI of predicted teams barely moved when the app launched, while the out-of-vocabulary rate jumped. What does that tell you about choosing drift signals?
- What would happen with a two-week label delay, or if agents mislabelled tickets, and how you would protect the pipeline (Module 5.1's labelling practices).
- How this maps onto real tools: an experiment tracker such as MLflow, a model registry, a scheduler, a data store for snapshots.

## Out of scope

A real tracking server or scheduler; files stand in for them. Lesson 1 shows where the real tools fit.

## Hints

- Write the fingerprint, PSI and gate first, as small functions; exercises 1 to 4 build all of them.
- Keep a holdout from your training weeks to measure `recent_accuracy` fairly, for both the candidate and the current model.
- After you promote a new model, its reference for drift should describe the world it was trained for, not the old one.
- Look at the numbers in weeks 3 to 6 before you choose thresholds: that is what "normal" looks like.
