"""Twelve weeks of Kora's ticket router: train, track, register, monitor, retrain and gate.

Run: python pipeline.py     (writes out/runs.jsonl, out/registry.json, out/models/, out/weekly.jsonl)
Standard library only.
"""
import hashlib
import json
import math
import random
import shutil
from collections import Counter
from pathlib import Path

import ticket_model as M
import tickets as T

OUT = Path("out")
CODE_VERSION = "pipeline-1.0"
OOV_ALARM = 0.02          # share of words the production model has never seen
PSI_ALARM = 0.1           # change in the mix of predicted teams
ACCURACY_FLOOR = 0.75     # accuracy on last week's labelled tickets
TRAIN_WEEKS = 3           # train on the three most recent labelled weeks
COOLDOWN = 2              # weeks between retrains


def fingerprint(rows):
    """Order-independent SHA-256 of the training rows."""
    lines = sorted(json.dumps([r["id"], r["text"], r["team"]]) for r in rows)
    return hashlib.sha256("\n".join(lines).encode()).hexdigest()


def oov_rate(model, rows):
    vocab = set(model["vocab"])
    words = [w for r in rows for w in M.tokens(r["text"])]
    return round(sum(w not in vocab for w in words) / len(words), 4) if words else 0.0


def team_mix(model, rows):
    counts = Counter(M.predict(model, r["text"]) for r in rows)
    return [max(counts[t] / len(rows), 1e-4) for t in T.TEAMS]


def psi(expected, actual):
    return round(sum((a - e) * math.log(a / e) for e, a in zip(expected, actual)), 4)


def gate(candidate, current):
    """Promote only if the candidate is no worse on the golden set (within 0.01) and at least as good on recent data."""
    return (candidate["golden_accuracy"] >= current["golden_accuracy"] - 0.01
            and candidate["recent_accuracy"] >= current["recent_accuracy"])


def split(rows, share=0.2, seed=0):
    rng = random.Random(seed)
    held = set(rng.sample([r["id"] for r in rows], int(len(rows) * share)))
    return [r for r in rows if r["id"] not in held], [r for r in rows if r["id"] in held]


class Pipeline:
    def __init__(self):
        if OUT.exists():
            shutil.rmtree(OUT)
        (OUT / "models").mkdir(parents=True)
        self.golden = T.golden()
        self.registry = {"versions": []}
        self.production = None
        self.last_retrain = -99

    def log_run(self, record):
        with open(OUT / "runs.jsonl", "a") as f:
            f.write(json.dumps(record) + "\n")

    def train(self, week, weeks):
        labelled = [r for w in weeks for r in T.week(w)]
        train_rows, holdout = split(labelled, seed=week)
        model = M.train(train_rows)
        run_id = f"run-w{week:02d}"
        metrics = {"golden_accuracy": M.accuracy(model, self.golden), "golden_macro_f1": M.macro_f1(model, self.golden),
                   "recent_accuracy": M.accuracy(model, holdout)}
        self.log_run({"run_id": run_id, "week": week, "params": {"alpha": model["alpha"], "train_weeks": weeks},
                      "data_fingerprint": fingerprint(train_rows), "metrics": metrics, "code_version": CODE_VERSION})
        return model, run_id, metrics, holdout, fingerprint(train_rows)

    def register(self, model, run_id, metrics, fp, week, status):
        version = f"v{len(self.registry['versions']) + 1}"
        (OUT / "models" / f"{version}.json").write_text(json.dumps(model))
        entry = {"version": version, "run_id": run_id, "data_fingerprint": fp, "metrics": metrics,
                 "status": status, "registered_week": week}
        if status == "production":
            for v in self.registry["versions"]:
                if v["status"] == "production":
                    v["status"] = "archived"
            self.production = (version, model, metrics)
        self.registry["versions"].append(entry)
        return version

    def run(self):
        model, run_id, metrics, _, fp = self.train(3, [1, 2])
        self.register(model, run_id, metrics, fp, 3, "production")
        self.reference_mix = team_mix(model, T.week(1) + T.week(2))
        for week in range(3, T.WEEKS + 1):
            version, model, metrics = self.production
            current, labelled = T.week(week), T.week(week - 1)
            oov, last_oov = oov_rate(model, current), oov_rate(model, labelled)
            p = psi(self.reference_mix, team_mix(model, current))
            acc = M.accuracy(model, labelled)
            drift = oov > OOV_ALARM or p > PSI_ALARM
            retrained = promoted = False
            labelled_drift = last_oov > OOV_ALARM or acc < ACCURACY_FLOOR
            if labelled_drift and week - self.last_retrain >= COOLDOWN:
                weeks = list(range(max(1, week - TRAIN_WEEKS), week))
                cand, run_id, cand_metrics, holdout, fp = self.train(week, weeks)
                current_metrics = {"golden_accuracy": metrics["golden_accuracy"],
                                   "recent_accuracy": M.accuracy(model, holdout)}
                retrained, self.last_retrain = True, week
                if gate(cand_metrics, current_metrics):
                    promoted = True
                    self.register(cand, run_id, cand_metrics, fp, week, "production")
                    self.reference_mix = team_mix(cand, labelled)          # the newest week, not the old mix
                else:
                    self.register(cand, run_id, cand_metrics, fp, week, "rejected")
            with open(OUT / "weekly.jsonl", "a") as f:
                f.write(json.dumps({"week": week, "model_version": version, "oov_rate": oov, "psi": p,
                                    "accuracy_last_week": acc, "drift": drift, "retrained": retrained,
                                    "promoted": promoted}) + "\n")
        (OUT / "registry.json").write_text(json.dumps(self.registry, indent=2))


if __name__ == "__main__":
    Pipeline().run()
    for line in open(OUT / "weekly.jsonl"):
        print(line.strip())
