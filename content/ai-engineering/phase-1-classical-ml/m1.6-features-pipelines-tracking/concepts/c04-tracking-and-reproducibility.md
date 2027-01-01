---
id: c04
title: "Tracking: knowing which run you can trust"
minutes: 55
---

## In plain words

A good kitchen writes every experiment on a card: which flour, how long in the oven, who baked it, and how it tasted. Without the card, the best cake of the month can never be baked again. Experiment tracking is that card for models: the settings, the data version, the code version, the seed and the score of every run. Reproducible means that someone else who follows the card gets the same cake. Remember: write it down while you run it, because you will not remember it later.

## Concept

After two weeks of experiments you will have forty results and one question: "which settings, code and data gave us 0.84, and can we get it again?" **Experiment tracking** writes down, for every run, what went in and what came out. **Reproducibility** means someone else, or you in three months, can run it again and get the same answer. Both are cheap if you begin on day one and nearly impossible to rebuild afterwards. You write a one-file tracker in Exercise E04.

## Deep dive

**What to record for every run.**

| In | Out |
|---|---|
| Parameters (all of them, including defaults you rely on) | Metrics, with their spread across folds or seeds |
| Data version | The fitted pipeline file, for runs worth keeping |
| Code version (git commit) and whether there were uncommitted changes | Plots and the error table |
| Seeds and library versions | A one-line note: why you ran it |

The note matters more than it looks. "Try depth 8 because errors were in small regions" is what you will want to read later.

**Data versions.** A file called `final_v3.csv` can change without its name changing. Compute a **hash**: a short fingerprint of the content. If one cell changes, the fingerprint changes. Store it with each run.

**Seeds make a run repeatable. They do not make it right.** A fixed seed gives the same split and the same model every time, which is good for debugging. But a score from one seed is one draw from a range. Before you believe that B beats A, run both with several seeds or folds and compare the *ranges* (lesson three of Module 1.4). Choosing the best seed is choosing luck.

**The test set is not a leaderboard.** If you log the test score of forty runs and keep the best, you have tuned on the test set. Log validation scores while you explore, and use the test set once at the end.

**Append, never overwrite.** Failed and disappointing runs are information: they stop you, or a colleague, from trying the same thing again. A tracker that lets you edit history is a diary with torn pages.

**Tools.** MLflow, Weights & Biases and similar tools add a web page, charts and storage for model files. The idea is the same as your JSON Lines file: runs, parameters, metrics, artifacts. Start with a file, and move to a tool when more than one person needs to see the runs.

**Never log secrets or personal data.** Parameters often come from a config file that also holds an API key. Log named settings, not the whole config.

## Technical example

```python
import hashlib
import json

import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.model_selection import train_test_split

rng = np.random.default_rng(11)
X = rng.normal(size=(1000, 8))
y = ((X[:, 0] + X[:, 1] * X[:, 2] + rng.normal(scale=1.0, size=1000)) > 0).astype(int)

def data_version(*arrays):
    h = hashlib.sha256()
    for a in arrays:
        h.update(str((a.shape, a.dtype.str)).encode())
        h.update(a.tobytes())
    return h.hexdigest()[:12]

def run(params, seed):
    A, B, a, b = train_test_split(X, y, test_size=0.2, random_state=seed, stratify=y)
    return RandomForestClassifier(n_estimators=60, random_state=seed, n_jobs=1, **params).fit(A, a).score(B, b)

for params in ({"max_depth": 4}, {"max_depth": 8}):
    scores = [run(params, seed) for seed in range(8)]
    print(json.dumps(params), "mean", round(np.mean(scores), 3), "min", round(min(scores), 3), "max", round(max(scores), 3))
print("same seed twice gives the same score:", run({"max_depth": 4}, 0) == run({"max_depth": 4}, 0))

before = data_version(X, y)
X2 = X.copy()
X2[17, 3] += 0.001
print("one changed cell changes the data version:", before != data_version(X2, y))
```

Running it prints:

```text
{"max_depth": 4} mean 0.72 min 0.68 max 0.765
{"max_depth": 8} mean 0.731 min 0.705 max 0.78
same seed twice gives the same score: True
one changed cell changes the data version: True
```

Look at the two rows together. Depth 8 has a slightly higher mean (0.731 against 0.720), but each setting moves by about eight points across eight seeds: from 0.680 to 0.765 for depth 4, and from 0.705 to 0.780 for depth 8. If you had run each once, you could have seen depth 4 "win" by six points or lose by ten. One run each proves nothing. The last two lines show the two safeguards: the same seed repeats exactly, and changing a single cell by 0.001 gives a different data version, so a silent change to the data cannot hide.

## Real-life scenario

A team's churn model scores 0.84 in the Tuesday demo. On Thursday the same notebook gives 0.79, and a customer meeting is tomorrow. What if they had no tracker? They would spend the night changing settings at random. With one, they compare the two runs in a minute: the parameters are identical and the data version is different. Someone had re-exported the file with a different date filter. They restore the right data, get 0.84 back, and add the data version to the report. The difference between the two nights is one line of JSON per run.

## Common mistakes

- Recording the score but not the data or code version.
- Comparing single runs and calling the higher number better.
- Picking the best seed.
- Overwriting `results.csv` on each run.
- Logging a whole config that includes a password or an API key.

## Check yourself

1. Two runs have the same parameters and different scores. List three things that could differ.
2. Why is "seed 7 gave the best result" not a finding?
3. What if you logged only the runs that worked? What would a new colleague do next week?
4. How would your tracker show that the data changed, even if the file name did not?
