# Project: Build and Validate a Policy Judge

## The real problem

Kora Home wants a weekly number for "how often does the support assistant state our policy correctly?". Nobody can read 1,000 answers a week, so the team wants a judge. The head of support has been burned before by a dashboard nobody could explain, and asks for three things: show me the judge agrees with our expert, show me where it does not, and do not give me its raw pass rate as if it were the truth.

You build that judge, measure it against an expert's labels on held-out data, and report a corrected weekly pass rate with an honest interval.

## What you get

From the project files:

- `make_answers.py` writes `judge_data/`: 40 train, 80 dev and 120 test answers labelled by an expert (pass or fail, with a short critique), and 1,000 production answers with no labels. Each answer comes with the question and the current policy as a reference. A few expert labels are honest mistakes, as in real data.
- `judge_check.py` imports your judge, runs it on every dev, test and production answer, recomputes everything and compares it with your report.

## What you build

### 1. The judge (`judge.py`)

A function `judge(case) -> {"pass": bool, "critique": str}`. It receives only `id`, `question`, `reference` and `answer`.

- **With an API key**: an LLM judge following lesson 3. One criterion (states the current policy correctly with no added conditions or contradictions), a critique before the verdict, the policy reference in the prompt, and few-shot examples **from the train split only**. Pin the model and cache the verdicts to a file so reruns are free and repeatable.
- **Without an API key**: a code-based judge built from the train split's critiques (lesson 1). That is a legitimate choice for a criterion this concrete, and it teaches the same validation steps.

Either way, iterate on the **dev** split only. Read every disagreement with the expert and decide whether the judge, the rules or the label is wrong.

### 2. Validation (`report.json`)

```json
{
  "judge_description": "one sentence",
  "dev": {"tpr": 0.0, "tnr": 0.0},
  "dev_disagreements": ["dv0012", "..."],
  "test": {"tpr": 0.0, "tnr": 0.0},
  "production": {"observed_pass_rate": 0.0, "corrected_pass_rate": 0.0, "ci_low": 0.0, "ci_high": 0.0}
}
```

Pass is the positive class. Measure test once, after you stop changing the judge. Correct the production pass rate with the test TPR and TNR (lesson 4), and give a bootstrap 95% interval that resamples both the labelled test set and the production verdicts.

### 3. The write-up (`REPORT.md`, about one page)

- The judge's design and the three most useful changes you made on dev, each with a disagreement that prompted it.
- A table of dev and test TPR and TNR, and the corrected production pass rate with its interval.
- Which expert labels you think are mistakes, and why you did not "fix" them in the test set.
- One known weakness of the judge and how you would monitor it (for example, a fresh monthly sample of 50 labels).
- If you used an LLM: the cost of one weekly run, and a position or verbosity check on dev.

`python judge_check.py` must show no problems: test TPR and TNR of at least 0.85, report numbers that match, no test data inside `judge.py`, and an interval that contains your corrected rate.

## Out of scope

Pairwise comparison of two assistants (lesson 5 and Module 5.1's project) and production monitoring (Module 5.4).

## Hints

- Matching the figures gets you a long way, but not all the way. Read the dev disagreements.
- Some long, friendly answers are wrong, and some correct answers contain no digits at all.
- Do not tune on test. If test rates disappoint, write that down; do not go back and iterate.
