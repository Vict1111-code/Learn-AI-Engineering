import copy


class RunTracker:
    def __init__(self):
        self._runs = {}

    def log(self, params, metrics, data_fingerprint, code_version):
        run_id = f"run-{len(self._runs) + 1:03d}"
        self._runs[run_id] = {"run_id": run_id, "params": copy.deepcopy(params), "metrics": copy.deepcopy(metrics),
                              "data_fingerprint": data_fingerprint, "code_version": code_version}
        return run_id

    def get(self, run_id):
        return copy.deepcopy(self._runs[run_id])

    def best(self, metric, mode="max", where=None):
        best = None
        for run_id, run in self._runs.items():
            if metric not in run["metrics"]:
                continue
            if where and any(run["params"].get(k) != v for k, v in where.items()):
                continue
            value = run["metrics"][metric]
            if best is None or (value > best[1] if mode == "max" else value < best[1]):
                best = (run_id, value)
        return best[0] if best else None

    def compare(self, a, b):
        ra, rb = self._runs[a], self._runs[b]
        names = sorted(set(ra["params"]) | set(rb["params"]))
        params = {n: (ra["params"].get(n), rb["params"].get(n)) for n in names
                  if ra["params"].get(n) != rb["params"].get(n)}
        metrics = {n: round(rb["metrics"][n] - ra["metrics"][n], 4)
                   for n in sorted(set(ra["metrics"]) & set(rb["metrics"]))}
        return {"params": params, "metrics": metrics}

    def reproducible(self, a, b):
        ra, rb = self._runs[a], self._runs[b]
        return all(ra[k] == rb[k] for k in ("params", "data_fingerprint", "code_version"))
