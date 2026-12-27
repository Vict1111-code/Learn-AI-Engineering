"""Run judge.py over the data and write report.json in the format judge_check.py expects."""
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path.cwd()))
from judge import judge  # noqa: E402

DATA = Path("judge_data")


def load(name):
    return [json.loads(line) for line in (DATA / f"{name}.jsonl").open()]


def verdicts(cases):
    return [int(judge({k: c[k] for k in ("id", "question", "reference", "answer")})["pass"]) for c in cases]


def rates(labels, votes):
    pos = [v for h, v in zip(labels, votes) if h == 1]
    neg = [v for h, v in zip(labels, votes) if h == 0]
    return sum(pos) / len(pos), neg.count(0) / len(neg)


def correct(p, tpr, tnr):
    return min(1.0, max(0.0, (p + tnr - 1) / (tpr + tnr - 1)))


dev, test, prod = load("dev"), load("test"), load("production")
dev_v, test_v, prod_v = verdicts(dev), verdicts(test), verdicts(prod)
dev_tpr, dev_tnr = rates([c["label"] for c in dev], dev_v)
tpr, tnr = rates([c["label"] for c in test], test_v)
observed = sum(prod_v) / len(prod_v)
pairs = [(c["label"], v) for c, v in zip(test, test_v)]
rng = random.Random(0)
boot = []
for _ in range(2000):
    sample = [rng.choice(pairs) for _ in pairs]
    if not any(h == 1 for h, _ in sample) or not any(h == 0 for h, _ in sample):
        continue
    t1, t2 = rates([h for h, _ in sample], [v for _, v in sample])
    if t1 + t2 <= 1:
        continue
    p = sum(rng.choice(prod_v) for _ in prod_v) / len(prod_v)
    boot.append(correct(p, t1, t2))
boot.sort()
report = {
    "judge_description": "Rules from the train critiques: figures must match the policy, no hedges, no added conditions.",
    "dev": {"tpr": round(dev_tpr, 3), "tnr": round(dev_tnr, 3)},
    "dev_disagreements": sorted(c["id"] for c, v in zip(dev, dev_v) if v != c["label"]),
    "test": {"tpr": round(tpr, 3), "tnr": round(tnr, 3)},
    "production": {
        "observed_pass_rate": round(observed, 3),
        "corrected_pass_rate": round(correct(observed, tpr, tnr), 3),
        "ci_low": round(boot[int(0.025 * len(boot))], 3),
        "ci_high": round(boot[int(0.975 * len(boot)) - 1], 3),
    },
}
Path("report.json").write_text(json.dumps(report, indent=2))
print(json.dumps(report, indent=2))
