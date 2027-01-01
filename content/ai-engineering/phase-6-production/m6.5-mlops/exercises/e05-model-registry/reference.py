STAGES = ("staging", "production", "archived")


class Registry:
    def __init__(self):
        self._models = {}      # name -> list of version dicts
        self._history = {}     # name -> list of (version, old, new)

    def _get(self, name, version):
        versions = self._models[name]
        if not isinstance(version, int) or not 1 <= version <= len(versions):
            raise KeyError(version)
        return versions[version - 1]

    def _move(self, name, v, new):
        old = v["stage"]
        if old != new:
            v["stage"] = new
            self._history[name].append((v["version"], old, new))

    def register(self, name, run_id, metrics):
        versions = self._models.setdefault(name, [])
        self._history.setdefault(name, [])
        versions.append({"version": len(versions) + 1, "run_id": run_id, "metrics": dict(metrics), "stage": "none"})
        return len(versions)

    def stage(self, name, version):
        return self._get(name, version)["stage"]

    def info(self, name, version):
        v = self._get(name, version)
        return {"version": v["version"], "run_id": v["run_id"], "metrics": dict(v["metrics"]), "stage": v["stage"]}

    def promote(self, name, version, stage):
        if stage not in STAGES:
            raise ValueError(stage)
        v = self._get(name, version)
        if stage == "production" and v["stage"] != "production":
            current = self.production(name)
            if current is not None:
                self._move(name, self._get(name, current), "archived")
        self._move(name, v, stage)

    def production(self, name):
        for v in self._models.get(name, []):
            if v["stage"] == "production":
                return v["version"]
        return None

    def history(self, name):
        return list(self._history.get(name, []))

    def rollback(self, name):
        current = self.production(name)
        for version, old, new in reversed(self._history.get(name, [])):
            if old == "production" and new == "archived" and version != current:
                self.promote(name, version, "production")
                return version
        raise ValueError("nothing to roll back to")
