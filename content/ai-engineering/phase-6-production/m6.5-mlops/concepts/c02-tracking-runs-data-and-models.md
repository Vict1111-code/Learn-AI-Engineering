---
id: c02
title: Tracking runs, data and models
minutes: 45
---

## In plain words

A good cook writes down each attempt at a new soup: how much pepper, which pot, which market the tomatoes came from, and how it tasted. Months later, when someone asks for "the soup from the wedding", the cook can make it again. A training run is one attempt, and the tracker is the notebook. The registry is the shelf where the finished soups stand with their labels, and one of them is marked "what we serve today". The thing to remember: if you cannot say how a model was made, you cannot make it again or safely replace it.

## Concept

To trust a model in production, you must be able to answer: **what is it, and how was it made?** Three records answer that.

- **Runs.** Every training run records its parameters (settings such as the learning rate or smoothing), its metrics (accuracy, F1 and so on, on named datasets), the version of the code, the data it used, and its outputs (the model file, plots). An **experiment tracker** stores these and lets you compare runs. MLflow's tracking component, for example, records parameters, metrics, code versions and output files for each run.
- **Data versions.** The training data is identified by a **fingerprint** (a hash over the rows, independent of their order) or a snapshot id, so you know exactly what a model saw, and whether two models saw the same thing.
- **The model registry.** Each model you might deploy gets a version, a link to the run that made it, its evaluation results and a status: candidate, production, archived, rejected. The registry is where deployment looks to find "the production model", and where rollback finds "the previous one".

Together they give **lineage**: from a prediction in production, to the model version, to the run, to the data and code. That is what makes a model reproducible, auditable and safe to replace.

## Deep dive

**What a run must record.** At minimum: parameters, the data fingerprint, the code version (a commit), the metrics on named datasets, the random seeds, and the environment (library versions). Leave out any one and "train it again" can give a different model. Store the model file itself, or its checksum and location, with the run.

**Fingerprints, not file hashes.** Hash what the model sees: the rows and the fields used, in a canonical form, sorted, so that re-exporting the same data in another order gives the same fingerprint (exercise 2). For very large data, fingerprint a manifest of partitions and their row counts and checksums, or use a data versioning tool that does this for you.

**Snapshots.** A fingerprint tells you whether data changed; a snapshot lets you get it back. Keep the training data of every production model, at least until that model is retired, in storage that cannot be overwritten. When data must be deleted for privacy reasons (Module 5.4's retention rules), record that the snapshot was deleted, and why, in the registry.

**Evaluation results belong with the version.** Store, on each registered version, its scores on the fixed golden set and on recent data, overall and by slice. The promotion gate (lesson 4) compares these numbers; incident reviews read them; the project's checker recomputes the golden score from the saved model to make sure the registry tells the truth.

**Model cards.** A short document per model version: what it is for and not for, what data trained it, how it was evaluated, known weaknesses (slices where it is worse), and who owns it. It turns the registry entry into something a product manager or auditor can read.

**Reproducibility in practice.** Fix random seeds; pin library versions (Module 6.4's lock files and images); record hardware where it matters (results on GPUs can differ slightly between runs). Test it: train the same run twice and compare. A pipeline that cannot reproduce its own models cannot tell a real improvement from noise.

## Technical example

Fingerprint two exports of the same training data in different orders, and a third with one relabelled ticket:

```python
import hashlib, json

def fingerprint(rows):
    lines = sorted(json.dumps([r["id"], r["text"], r["team"]]) for r in rows)
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()[:16]

rows = [
    {"id": "t1", "text": "card charged twice", "team": "billing"},
    {"id": "t2", "text": "parcel two days late", "team": "delivery"},
    {"id": "t3", "text": "app will not pair with kettle", "team": "delivery"},
]
export_a = rows
export_b = list(reversed(rows))
fixed = [rows[0], rows[1], {**rows[2], "team": "technical"}]
print("export A:  ", fingerprint(export_a))
print("export B:  ", fingerprint(export_b))
print("relabelled:", fingerprint(fixed))
```

It prints:

```text
export A:   890820a954b7fa31
export B:   890820a954b7fa31
relabelled: 3fbf779ab00c0cfc
```

The two exports are the same data, and the fingerprint says so. Correcting one label changes it, so a model trained after the fix is recorded as trained on different data, which it was.

## Real-life scenario

A healthcare startup was asked by a hospital's auditor which data had trained the triage model used on a particular patient eight months earlier. Because each prediction logged the model version, the registry linked the version to a run, and the run recorded a data snapshot id, the team answered in an hour, including the evaluation results by age group that the auditor asked for next. A competitor asked the same question needed six weeks and could not answer it fully.

**What if** they had logged only the model version, with no data fingerprint or snapshot? They could have said which model it was, but not what it had learned from, which was the question that mattered.

## Common mistakes

- Logging metrics but not parameters, data or code version.
- Hashing files instead of the rows the model sees.
- Overwriting the training data after training.
- A registry with no statuses, so nobody knows which version is live.
- Evaluation results kept in a notebook instead of on the registered version.
- Never testing whether a run can be reproduced.

## Check yourself

1. List what a training run must record to be reproducible.
2. Why should a data fingerprint ignore row order?
3. What does a model registry add beyond a folder of model files?
4. An auditor asks which data trained the model behind one prediction. What must you have logged?
