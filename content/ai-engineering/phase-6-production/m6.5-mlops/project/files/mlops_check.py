"""Run pipeline.py and check what it recorded: runs, a registry, saved models, weekly monitoring, retraining
and the promotion gate.

Usage: python mlops_check.py      (standard library only; needs tickets.py, ticket_model.py and pipeline.py beside it)
Every check prints PASS or FAIL. Results go to mlops_report.json.
"""
import json
import re
import subprocess
import sys
from pathlib import Path

import ticket_model as M
import tickets as T

bad = 0
results = []


def check(name, ok, detail=""):
    global bad
    bad += not ok
    results.append({"check": name, "ok": bool(ok), "detail": detail})
    print(("PASS  " if ok else "FAIL  ") + name + (f"  ({detail})" if detail and not ok else ""))


def finish():
    json.dump(results, open("mlops_report.json", "w"), indent=2)
    print(f"\n{bad} problem(s)" if bad else "\nAll checks pass.")
    sys.exit(1 if bad else 0)


proc = subprocess.run([sys.executable, "pipeline.py"], capture_output=True, text=True, timeout=600)
check("pipeline.py runs without errors", proc.returncode == 0, proc.stderr.strip()[-300:])
out = Path("out")
files = {name: out / name for name in ("runs.jsonl", "registry.json", "weekly.jsonl")}
missing = [n for n, p in files.items() if not p.exists()]
check("out/ holds runs.jsonl, registry.json and weekly.jsonl", not missing, ", ".join(missing))
if proc.returncode or missing:
    finish()

runs = [json.loads(line) for line in files["runs.jsonl"].read_text().splitlines() if line.strip()]
registry = json.loads(files["registry.json"].read_text())
weekly = [json.loads(line) for line in files["weekly.jsonl"].read_text().splitlines() if line.strip()]
versions = registry.get("versions", [])

# --- tracking and registry
need_run = {"run_id", "week", "params", "data_fingerprint", "metrics", "code_version"}
incomplete = [r.get("run_id", "?") for r in runs if not need_run <= set(r)]
check("every run records its id, week, parameters, data fingerprint, metrics and code version",
      runs and not incomplete, ", ".join(incomplete) or "no runs")
run_ids = {r.get("run_id") for r in runs}
orphans = [v.get("version") for v in versions if v.get("run_id") not in run_ids]
check("every registered version points to a logged run", versions and not orphans, ", ".join(map(str, orphans)) or "no versions")
bad_fp = [v.get("version") for v in versions if not re.fullmatch(r"[0-9a-f]{64}", str(v.get("data_fingerprint", "")))]
check("every version carries a SHA-256 data fingerprint", not bad_fp, ", ".join(map(str, bad_fp)))
fps = [v.get("data_fingerprint") for v in versions]
check("different training data gives different fingerprints", len(set(fps)) == len(fps))
prod = [v for v in versions if v.get("status") == "production"]
check("exactly one version is in production", len(prod) == 1, f"{len(prod)} found")

golden = T.golden()
models, mismatch = {}, []
for v in versions:
    path = out / "models" / f"{v.get('version')}.json"
    if not path.exists():
        mismatch.append(f"{v.get('version')}: no model file")
        continue
    models[v["version"]] = json.loads(path.read_text())
    real = M.accuracy(models[v["version"]], golden)
    said = v.get("metrics", {}).get("golden_accuracy")
    if said is None or abs(real - said) > 0.005:
        mismatch.append(f"{v['version']}: registry says {said}, model scores {real}")
check("each saved model scores on the golden set what the registry says", not mismatch, "; ".join(mismatch))

# --- monitoring
weeks = [w.get("week") for w in weekly]
check("weekly monitoring covers weeks 3 to 12", weeks == list(range(3, 13)), str(weeks))
if weeks != list(range(3, 13)):
    finish()
false_alarms = [w["week"] for w in weekly if w["week"] < T.LAUNCH_WEEK and w.get("drift")]
check("no drift alarm before the launch (weeks 3 to 6)", not false_alarms, str(false_alarms))
caught = [w["week"] for w in weekly if T.LAUNCH_WEEK <= w["week"] <= T.LAUNCH_WEEK + 1 and w.get("drift")]
check("the launch is flagged as drift in week 7 or 8", bool(caught))
fields = {"week", "model_version", "oov_rate", "psi", "accuracy_last_week", "drift", "retrained", "promoted"}
check("every week records the model version, the drift signals and what was done",
      all(fields <= set(w) for w in weekly))

# --- retraining and recovery
promotions = [w["week"] for w in weekly if w.get("promoted")]
check("a retrained model is promoted in week 8 or 9", any(8 <= p <= 9 for p in promotions), str(promotions))
retrains = sum(bool(w.get("retrained")) for w in weekly)
check("no more than 3 retrains in 10 weeks", retrains <= 3, f"{retrains} retrains")
late = []
for w in weekly:
    if w["week"] >= 10:
        model = models.get(w.get("model_version"))
        late.append(M.accuracy(model, T.week(w["week"])) if model else 0.0)
avg = round(sum(late) / len(late), 4) if late else 0.0
check("the model serving weeks 10 to 12 routes at least 85% correctly", avg >= 0.85, f"{avg}")
if prod and versions:
    first = versions[0].get("metrics", {}).get("golden_accuracy", 1)
    check("the production model is no worse on the golden set than the first one",
          prod[0].get("metrics", {}).get("golden_accuracy", 0) >= first - 0.01)

# --- the gate
try:
    sys.path.insert(0, ".")
    from pipeline import gate
    cases = [
        ({"golden_accuracy": 0.86, "recent_accuracy": 0.90}, {"golden_accuracy": 0.80, "recent_accuracy": 0.65}, True),
        ({"golden_accuracy": 0.70, "recent_accuracy": 0.95}, {"golden_accuracy": 0.80, "recent_accuracy": 0.65}, False),
        ({"golden_accuracy": 0.86, "recent_accuracy": 0.60}, {"golden_accuracy": 0.80, "recent_accuracy": 0.65}, False),
    ]
    wrong = [i for i, (c, cur, want) in enumerate(cases) if bool(gate(c, cur)) != want]
    check("gate() promotes a better model and blocks one that is worse on golden or recent data", not wrong,
          f"cases {wrong}")
except Exception as e:
    check("pipeline.py defines gate(candidate, current)", False, repr(e))
finish()
