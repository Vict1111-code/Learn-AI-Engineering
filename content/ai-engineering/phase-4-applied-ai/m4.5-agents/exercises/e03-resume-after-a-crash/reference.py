import json


class Crash(Exception):
    pass


class Executor:
    def __init__(self, task_id, plan, store):
        self.task_id, self.plan, self.store = task_id, plan, store
        self.state = json.loads(json.dumps(store[task_id])) if task_id in store else {"done": {}, "started": []}

    def key(self, step_id):
        return f"{self.task_id}:{step_id}"

    def _save(self):
        self.store[self.task_id] = json.loads(json.dumps(self.state))

    def run(self, crash_at=None):
        for step in self.plan:
            sid = step["id"]
            if sid in self.state["done"]:
                continue
            inputs = dict(self.state["done"])
            if step["kind"] == "effect":
                if sid not in self.state["started"]:
                    self.state["started"].append(sid)
                self._save()
            if crash_at == (sid, "before"):
                raise Crash(f"crash before {sid}")
            out = step["fn"](inputs, self.key(sid)) if step["kind"] == "effect" else step["fn"](inputs)
            if crash_at == (sid, "after"):
                raise Crash(f"crash after {sid}")
            self.state["done"][sid] = out
            self._save()
        return dict(self.state["done"])
