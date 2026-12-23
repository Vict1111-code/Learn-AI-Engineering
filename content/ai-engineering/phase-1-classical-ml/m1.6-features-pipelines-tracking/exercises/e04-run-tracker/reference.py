import hashlib
import json
import math
from pathlib import Path


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True).encode()).hexdigest()[:12]


class RunTracker:
    def __init__(self, path):
        self.path = Path(path)

    def log(self, params, metrics, data_version, note=""):
        if not all(math.isfinite(v) for v in metrics.values()):
            raise ValueError("Metrics must be finite numbers.")
        number = len(self.runs()) + 1
        run_id = f"{number:04d}-{fingerprint({'params': params, 'data_version': data_version})}"
        row = {"run_id": run_id, "params": params, "metrics": metrics, "data_version": data_version, "note": note}
        with self.path.open("a", encoding="utf-8") as f:
            f.write(json.dumps(row, sort_keys=True) + "\n")
        return run_id

    def runs(self):
        if not self.path.exists():
            return []
        return [json.loads(line) for line in self.path.read_text(encoding="utf-8").splitlines() if line.strip()]

    def best(self, metric, higher_is_better=True):
        rows = [r for r in self.runs() if metric in r["metrics"]]
        if not rows:
            return None
        pick = max if higher_is_better else min
        return pick(rows, key=lambda r: r["metrics"][metric])     # max and min keep the first of equals

    def diff(self, run_id_a, run_id_b):
        by_id = {r["run_id"]: r for r in self.runs()}
        a, b = by_id[run_id_a], by_id[run_id_b]
        names = sorted(set(a["params"]) | set(b["params"]))
        out = {n: (a["params"].get(n), b["params"].get(n)) for n in names if a["params"].get(n) != b["params"].get(n)}
        if a["data_version"] != b["data_version"]:
            out["data_version"] = (a["data_version"], b["data_version"])
        return out
